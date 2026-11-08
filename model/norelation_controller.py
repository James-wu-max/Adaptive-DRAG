"""Ordinary sentence selection/sufficiency/gap control without explicit relation state."""
import hashlib,json,re,unicodedata
from .coverage_budget_drag import CoverageBudgetDRAG,fit_evidence_budget,make_evidence_pool
from .s2g_drag import _candidate_sentences


def normalize(text):return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',str(text)).casefold()))
def grounded(text,phrase):return bool(normalize(phrase)) and (' '+normalize(phrase)+' ') in (' '+normalize(text)+' ')


def strict_object(text):
    match=re.search(r'\{.*\}',str(text),re.S)
    if not match:return {}
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result and result[key]!=value:raise ValueError('conflicting_duplicate_key')
            result[key]=value
        return result
    try:
        value=json.loads(match.group(),object_pairs_hook=unique)
        return value if isinstance(value,dict) else {}
    except (ValueError,TypeError):return {}


def next_gap_query(question,gap,queries,retained):
    if not isinstance(gap,dict):return None,None
    target=gap.get('target','').strip();slot=gap.get('slot','').strip().replace('_',' ')
    if not slot:return None,None
    anchor=question+' '+' '.join(r['title']+' '+r['sentence'] for r in retained)
    trusted=grounded(anchor,target)
    options=[f'{target} {slot}' if trusted else f'{question} {slot}',f'{question} {slot} evidence']
    seen={normalize(q) for q in queries}
    return next((q for q in options if normalize(q) not in seen),None),trusted


class NoRelationDRAG(CoverageBudgetDRAG):
    max_control_calls=4
    protect_coverage=False

    def _messages(self,item,candidates,feedback,retained):
        system=(
            'You are one retrieval controller. Do not give the final answer. Output ONE valid JSON object only; no markdown. '
            'Select at most8 integer CANDIDATE ids. Reconsider previously selected sentences; they are not mandatory. '
            'Preserve exact entity identity, time qualifiers and adjacent context needed for pronouns. '
            'Use only original sentences; do not copy, rewrite or invent facts. '
            'Judge sufficiency using ONLY your picked evidence. Missing facts, unresolved ambiguity or conflicts mean enough:false. '
            'Return exactly three JSON keys: pick, enough, gap. '
            'pick is an ordered array of at most8 integer ids, most useful first. enough is a boolean. '
            'If enough:true, gap must be null. Otherwise gap is null when no useful follow-up is available, or an object '
            'with exactly target, slot, where. target is an entity phrase already in QUESTION or picked evidence; '
            'slot is the missing fact to search for, not an asserted answer. where is pool when existing candidates '
            'can fill the gap by reselection, or search when new retrieval is needed. '
            'The final evidence package must fit900 tokens including titles/query. Keep useful adjacent sentences yourself. '
            'No other JSON keys or explanations. Close the object.\n'
            'Synthetic format example (unrelated to the actual question):\n'
            'Question: Where was the director of Film A born? Candidates: [1] Film A was directed by Person B. '
            '[2] Person B was born in City C.\n'
            'Example output: {"pick":[1,2],"enough":true,"gap":null}\n'
            'If candidate2 were absent: {"pick":[1],"enough":false,"gap":{"target":"Person B","slot":"birthplace","where":"search"}}\n'
            'Now produce only the JSON for the actual QUESTION and CANDIDATES. Do not reuse example entities or ids.'
        )
        state={'retained_ids':[r['global_id'] for r in retained],'feedback':feedback}
        sentences='\n'.join(f"[{r['global_id']}] (Title: {r['title']}) {r['sentence']}" for r in candidates)
        return [{'role':'system','content':system},{'role':'user','content':f'QUESTION:\n{item.question}\nSTATE:\n{json.dumps(state,ensure_ascii=False,separators=(",",":"))}\nCANDIDATES:\n{sentences}'}]

    def s2g_query_pool(self,item):
        memory={};key_to_id={};retained=[];queries=[];trace=[];feedback=[];control=0;pending=item.question;no_progress=0;stop='MAX_CONTROL_CALLS';pending_grounded=None
        while control<4:
            fresh=[];query_log=None
            if pending is not None:
                if len(queries)>=4:stop='MAX_RETRIEVALS';break
                if normalize(pending) in {normalize(q) for q in queries}:stop='NO_NEW_QUERY';break
                queries.append(pending);hits=self._search(pending);span_cursors={}
                for row in _candidate_sentences(hits,36,12):
                    key=int(row['corpus_index']),int(row['sentence_id'])
                    if key not in key_to_id:
                        sid=len(key_to_id)+1;key_to_id[key]=sid;contents=str(row['hit']['contents']);start=contents.find(row['sentence'],span_cursors.get(key[0],contents.find('\n')+1));span_cursors[key[0]]=start+len(row['sentence']);assert start>=0
                        memory[sid]=dict(row,global_id=sid,char_span=[start,start+len(row['sentence'])],sentence_sha256=hashlib.sha256(row['sentence'].encode()).hexdigest())
                    fresh.append(key_to_id[key])
                query_log={'query':pending,'query_is_hypothesis':control>0,'target_grounded':pending_grounded}
            ids=list(dict.fromkeys([r['global_id'] for r in retained]+fresh+list(memory)))[:36]
            candidates=[memory[v] for v in ids];original_count=len(candidates);messages=self._messages(item,candidates,feedback,retained)
            while candidates and self._raw_prompt_tokens(messages)>3800:
                candidates.pop();messages=self._messages(item,candidates,feedback,retained)
            if not candidates:stop='BUDGET_EXHAUSTED';break
            self.phase='norelation_controller';prompt,output=self._generate_messages(messages);control+=1
            raw=strict_object(output);before={r['global_id'] for r in retained};reasons=[];parse_failed=not raw
            proposed=raw.get('pick');visible={r['global_id'] for r in candidates}
            if not isinstance(proposed,list) or any(type(v) is not int or v not in visible for v in proposed):
                reasons.append('invalid_selected_pointers');proposed=[r['global_id'] for r in retained]
            proposed=list(dict.fromkeys(proposed))
            if len(proposed)>8:reasons.append('sentence_cap_removed_pointers')
            selected=proposed[:8]
            retained,_=fit_evidence_budget(list(memory.values()),selected,[],900,lambda rows:self._evidence_tokens(item.question,rows),False)
            removed=[sid for sid in selected if sid not in {r['global_id'] for r in retained}]
            if removed:reasons.append('selected_evidence_removed_by_budget')
            if not retained:reasons.append('empty_retained_evidence')
            if parse_failed:reasons.append('parse_failure')
            gap=raw.get('gap');enough=raw.get('enough') is True
            valid_gap=gap is None or (isinstance(gap,dict) and set(gap)=={'target','slot','where'} and isinstance(gap['target'],str) and isinstance(gap['slot'],str) and bool(gap['slot'].strip()) and gap['where'] in ['search','pool'])
            if set(raw)!={'pick','enough','gap'} or type(raw.get('enough')) is not bool or not valid_gap:reasons.append('invalid_controller_schema')
            if enough and gap is not None:reasons.append('sufficient_gap_contradiction')
            accepted=enough and not reasons;after={r['global_id'] for r in retained};no_progress=0 if after-before else no_progress+1
            trace.append({'control_call':control,'retrieval_calls':len(queries),'query':query_log,'candidate_ids':[r['global_id'] for r in candidates],'candidates_trimmed':original_count-len(candidates),'trimmed_candidate_ids':ids[len(candidates):],'raw_input_tokens':self._raw_prompt_tokens(messages),'prompt':prompt,'raw_output':output,'parsed_output':raw,'selected_before_filter':raw.get('pick'),'selected_before_budget':selected,'selected_after_budget':[r['global_id'] for r in retained],'budget_removed_ids':removed,'budget_mode':'independent_sentence_units_no_group_protection','base_guard_reasons':reasons,'enough_reported':enough,'enough_accepted':accepted,'gap':gap,'new_retained_ids':sorted(after-before),'no_progress_count':no_progress,'evidence_tokens':self._evidence_tokens(item.question,retained),'evidence':[{k:v for k,v in r.items() if k!='hit'} for r in retained]})
            if accepted:stop='SUFFICIENT';break
            if parse_failed:stop='PARSE_FAILURE';break
            if control>=4:stop='MAX_CONTROL_CALLS';break
            if no_progress>=2:stop='NO_NEW_EVIDENCE';break
            feedback=[gap] if valid_gap and gap is not None else []
            if valid_gap and gap is not None and gap['where']=='pool':pending=None;continue
            if len(queries)>=4:stop='MAX_RETRIEVALS';break
            pending,pending_grounded=next_gap_query(item.question,gap if valid_gap else None,queries,retained)
            if pending is None:stop='NO_NEW_QUERY';break
        item.update_output('NoRelation_Candidate_Registry',[{k:v for k,v in row.items() if k!='hit'} for row in memory.values()]);item.update_output('NoRelation_Trace',trace);item.update_output('NoRelation_Stop_Reason',stop);item.update_output('NoRelation_Control_Calls',control);item.update_output('NoRelation_Retrieval_Calls',len(queries));item.update_output('NoRelation_Evidence',[{k:v for k,v in r.items() if k!='hit'} for r in retained]);item.update_output('Coverage_Evidence_Tokens',self._evidence_tokens(item.question,retained));item.update_output('Coverage_Token_Budget',900);item.update_output('NoRelation_Final_Sufficient',stop=='SUFFICIENT');item.update_output('NoRelation_Budget_Mode','independent_sentence_units_no_group_protection')
        return make_evidence_pool(item.question,retained)
