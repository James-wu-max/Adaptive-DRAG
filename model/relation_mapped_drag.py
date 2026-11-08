"""Relation-D v2 format:  single controller, question-grounded frozen needs, post-budget relation gate."""
from __future__ import annotations
import hashlib,json,re,unicodedata
from .coverage_budget_drag import CoverageBudgetDRAG,fit_evidence_budget,make_evidence_pool
from .s2g_drag import _candidate_sentences


def norm(text):
    return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',str(text)).casefold()))


def has(text,phrase):
    return bool(norm(phrase)) and (' '+norm(phrase)+' ') in (' '+norm(text)+' ')


def strict_object(text):
    match=re.search(r'\{.*\}',str(text),re.S)
    if not match:return {}
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result and result[k]!=v:raise ValueError('conflicting_duplicate_key')
            result[k]=v
        return result
    try:
        value=json.loads(match.group(),object_pairs_hook=unique)
        return value if isinstance(value,dict) else {}
    except (ValueError,TypeError):return {}


def validate_plan(raw,question):
    need,paths=raw.get('need'),raw.get('paths')
    if raw.get('u') is True:return None,'explicit_plan_uncertain'
    if not isinstance(need,list) or not 1<=len(need)<=6:return None,'requirement_count_or_type'
    ids=[]
    for row in need:
        if not isinstance(row,list) or len(row) not in (4,5) or not all(isinstance(v,str) and v.strip() for v in row):return None,'invalid_requirement'
        if row[0] in ids:return None,'duplicate_requirement_id'
        ids.append(row[0])
        for entity in (row[1],row[3]):
            if not entity.startswith('?') and not has(question,entity):return None,'requirement_entity_not_question_grounded'
    if not isinstance(paths,list) or not 1<=len(paths)<=2:return None,'path_count_or_type'
    if any(not isinstance(p,list) or not p or any(not isinstance(v,str) for v in p) or len(p)!=len(set(p)) or any(v not in ids for v in p) for p in paths):return None,'invalid_path'
    return {'need':need,'paths':paths},None


def id_list(value):
    if type(value) is int:return [value]
    return list(dict.fromkeys(value)) if isinstance(value,list) and all(type(v) is int for v in value) else []


def parse_bindings(raw,registry,question):
    result={};errors=[]
    if not isinstance(raw,dict):return {},['binding_type']
    for var,value in raw.items():
        if not isinstance(var,str) or not var.startswith('?') or not isinstance(value,list) or len(value)!=2 or not isinstance(value[0],str):errors.append('invalid_binding');continue
        name,source=value
        refs=['q'] if source=='q' else id_list(source)
        if not refs:errors.append('binding_has_no_source');continue
        texts=[question if v=='q' else registry.get(v,{}).get('title','')+' '+registry.get(v,{}).get('sentence','') for v in refs]
        if any(v!='q' and v not in registry for v in refs) or not any(has(t,name) for t in texts):errors.append('binding_not_grounded');continue
        result[var]={'entity':name,'sources':refs}
    return result,errors


def relation_gate(plan,raw,bindings,evidence,question):
    retained={r['global_id']:r for r in evidence};states=raw.get('state',{});cover=raw.get('cover',{});paths=[]
    if not isinstance(states,dict) or not isinstance(cover,dict):return {'pass':False,'paths':[],'missing':['invalid_mapping']}
    needs={r[0]:r for r in plan['need']};missing=[]
    for path in plan['paths']:
        reasons={}
        for rid in path:
            row=needs[rid];refs=id_list(cover.get(rid));why=[]
            if str(states.get(rid,'')).upper() not in ('S','SUPPORTED'):why.append('relation_not_supported')
            if not refs:why.append('empty_cover')
            if any(v not in retained for v in refs):why.append('support_not_retained')
            for entity in (row[1],row[3]):
                if entity.startswith('?'):
                    b=bindings.get(entity)
                    if not b:why.append('unbound_variable:'+entity);continue
                    if any(s!='q' and s not in retained for s in b['sources']):why.append('binding_source_not_retained:'+entity)
            subject=bindings.get(row[1],{}).get('entity') if row[1].startswith('?') else row[1]
            object_name=bindings.get(row[3],{}).get('entity') if row[3].startswith('?') else row[3]
            available=[retained[v] for v in refs if v in retained]
            # Only reject obvious role/attribute mismatches. This is not semantic entailment verification.
            if subject and available:
                scoped=[r for r in available if has(r['title']+' '+r['sentence'],subject)]
                source_ids=bindings.get(row[1],{}).get('sources',[])
                scoped+= [r for r in available if any(s in retained and retained[s]['corpus_index']==r['corpus_index'] for s in source_ids if s!='q')]
                if not scoped:why.append('subject_not_in_mapped_source')
                pred=norm(row[2]);texts=' '.join(r['sentence'] for r in scoped)
                if ('birth' in pred or 'born' in pred) and scoped and not re.search(r'\b(born|birth|native)\b',texts,re.I):why.append('birth_attribute_not_in_scoped_source')
                if 'father' in pred and scoped and not re.search(r'\b(father|son|daughter|child|parent)\b',texts,re.I):why.append('father_relation_not_in_scoped_source')
                if 'mother' in pred and scoped and not re.search(r'\b(mother|son|daughter|child|parent)\b',texts,re.I):why.append('mother_relation_not_in_scoped_source')
            if object_name and available and not any(has(r['title']+' '+r['sentence'],object_name) for r in available):why.append('object_not_in_mapped_source')
            if len(row)==5:
                condition=row[4];years=re.findall(r'\b(?:1[0-9]{3}|20[0-9]{2})\b',condition)
                evidence_text=' '.join(r['title']+' '+r['sentence'] for r in available)
                observed=[int(y) for y in re.findall(r'\b(?:1[0-9]{3}|20[0-9]{2})\b',evidence_text)]
                if years:
                    for year in map(int,years):
                        ok=(any(v<year for v in observed) if re.search(r'\b(before|earlier|prior)\b',condition,re.I) else any(v>year for v in observed) if re.search(r'\b(after|later)\b',condition,re.I) else year in observed)
                        if not ok:why.append('time_condition_not_supported')
                elif not has(evidence_text,condition):why.append('unverified_scope_condition')
            if why:reasons[rid]=list(dict.fromkeys(why));missing.append(rid)
        paths.append({'relations':path,'pass':not reasons,'reasons':reasons})
    return {'pass':any(p['pass'] for p in paths),'paths':paths,'missing':list(dict.fromkeys(missing))}


class RelationMappedDRAG(CoverageBudgetDRAG):
    gate_enabled=True
    max_control_calls=4

    def _messages(self,item,candidates,plan,bindings,feedback,retained):
        system=(
          'You are one retrieval controller. Do not give the final answer. Output ONE valid JSON object only; no markdown. '
          'Use the smallest necessary plan: 1 to 6 need rows, never pad or repeat. '
          'Each need row is a JSON ARRAY [id,subject,attribute,object], with optional fifth time/scope string. '
          'Use ids r1..r6. Each subject/object must be an exact entity from QUESTION or a ?variable. '
          'Derive needs from QUESTION, not retrieved facts. Include both sides and the exact compared attribute. '
          'paths contains 1 or 2 alternative lists; every id in one path is required together. '
          'If planning is ambiguous or needs exceed6, set u:true; do not invent extra rows. '
          'When STATE.frozen_plan is present, preserve it and OMIT need and paths. '
          'pick: at most8 integer CANDIDATE ids. Preserve necessary adjacent context. '
          'cover: each relation id maps to a list of picked supporting ids, or [] when missing. '
          'bind: each ?variable maps to EXACTLY [entity_string,[integer_source_ids]], or [entity_string,"q"] for QUESTION. '
          'Omit unknown bindings. A plain string is NOT a binding. Never quote an id list as text. '
          'state: each plan relation maps to S(supported), M(missing), U(uncertain), or C(conflict). '
          'Only actual picked evidence supports enough:true; identity, role, time and the whole path must agree. '
          'Otherwise enough:false and gap:[missing_relation_id,"search"] for new retrieval, or "pool" for reselection. '
          'The final evidence package must fit900 tokens including titles/query. '
          'Use each JSON key once. Close every array and object. No copied evidence sentences or explanations.\n'
          'Synthetic format example (unrelated to the actual question):\n'
          'Question: Where was the director of Film A born? Candidates: [1] Film A was directed by Person B. [2] Person B was born in City C.\n'
          'Example output:\n'
          '{"need":[["r1","Film A","director","?d"],["r2","?d","birthplace","?p"]],"paths":[["r1","r2"]],'
          '"pick":[1,2],"cover":{"r1":[1],"r2":[2]},"bind":{"?d":["Person B",[1]],"?p":["City C",[2]]},'
          '"state":{"r1":"S","r2":"S"},"enough":true,"gap":null}\nEnd example.\n'
          'If candidate2 were absent, omit ?p, pick only1, set cover.r2:[], state.r2:"M", enough:false, gap:["r2","search"]. '
          'Now produce only the JSON for the actual QUESTION and CANDIDATES below. Do not reuse example entities or ids.'
        )
        state={'frozen_plan':plan,'prior_bindings':bindings,'retained_ids':[x['global_id'] for x in retained],'feedback':feedback}
        text='\n'.join(f"[{r['global_id']}] (Title: {r['title']}) {r['sentence']}" for r in candidates)
        return [{'role':'system','content':system},{'role':'user','content':f'QUESTION:\n{item.question}\nSTATE:\n{json.dumps(state,ensure_ascii=False,separators=(",",":"))}\nCANDIDATES:\n{text}'}]

    def s2g_query_pool(self,item):
        # All state is question-local, including frozen plan and cached evidence mappings.
        memory={};key_to_id={};retained=[];bindings={};known={};queries=[];trace=[];plan=None;plan_uncertain=False;feedback=[];control=0;pending=item.question;stop='MAX_CONTROL_CALLS';no_progress=0
        while control<self.max_control_calls:
            fresh=[];query_log=None
            if pending is not None:
                if len(queries)>=4:stop='MAX_RETRIEVALS';break
                if norm(pending) in {norm(q) for q in queries}:stop='NO_NEW_QUERY';break
                queries.append(pending);hits=self._search(pending);span_cursors={}
                for row in _candidate_sentences(hits,36,12):
                    key=(int(row['corpus_index']),int(row['sentence_id']))
                    if key not in key_to_id:
                        sid=len(key_to_id)+1;key_to_id[key]=sid;contents=str(row['hit']['contents']);start=contents.find(row['sentence'],span_cursors.get(key[0],contents.find('\n')+1));span_cursors[key[0]]=start+len(row['sentence'])
                        assert start>=0
                        memory[sid]=dict(row,global_id=sid,char_span=[start,start+len(row['sentence'])],sentence_sha256=hashlib.sha256(row['sentence'].encode()).hexdigest())
                    fresh.append(key_to_id[key])
                query_log={'query':pending,'query_is_hypothesis':False,'source_relation':feedback[0] if feedback else None}
            ids=list(dict.fromkeys([r['global_id'] for r in retained]+fresh+list(memory)))[:36]
            candidates=[memory[v] for v in ids];original_count=len(candidates)
            messages=self._messages(item,candidates,plan,bindings,feedback,retained)
            while candidates and self._raw_prompt_tokens(messages)>3800:
                candidates.pop();messages=self._messages(item,candidates,plan,bindings,feedback,retained)
            if not candidates:stop='BUDGET_EXHAUSTED';break
            self.phase='relation_controller';prompt,output=self._generate_messages(messages);control+=1;before_relation_state=json.dumps({'bindings':bindings,'known':known},sort_keys=True);raw=strict_object(output);previous=retained;before={r['global_id'] for r in retained};base_reasons=[];parse_failed=not raw
            proposed=raw.get('pick');visible={r['global_id'] for r in candidates}
            pointer_ok=isinstance(proposed,list) and all(type(v) is int and v in visible for v in proposed)
            if not pointer_ok:
                base_reasons.append('invalid_selected_pointers');proposed=[r['global_id'] for r in retained]
            proposed=list(dict.fromkeys(proposed))
            if len(proposed)>8:base_reasons.append('sentence_cap_removed_pointers')
            selected_ids=proposed[:8];cover=raw.get('cover',{}) if isinstance(raw.get('cover',{}),dict) else {}
            groups=[id_list(v) for v in cover.values() if id_list(v) and all(i in selected_ids for i in id_list(v))]
            retained,dropped=fit_evidence_budget(list(memory.values()),selected_ids,groups,900,lambda rows:self._evidence_tokens(item.question,rows),True)
            if [r['global_id'] for r in retained]!=selected_ids:base_reasons.append('selected_evidence_removed_by_budget')
            if not retained:base_reasons.append('empty_retained_evidence')
            if parse_failed:base_reasons.append('parse_failure')
            if not isinstance(raw.get('state',{}),dict) or not isinstance(raw.get('bind',{}),dict) or not isinstance(raw.get('cover',{}),dict):base_reasons.append('invalid_controller_schema')
            states=raw.get('state',{}) if isinstance(raw.get('state',{}),dict) else {}
            current_plan,planning_error=(validate_plan(raw,item.question) if plan is None else (plan,None))
            if plan is None:
                if current_plan:plan=current_plan
                else:plan_uncertain=True
            elif raw.get('u') is True or ('need' in raw and raw['need']!=plan['need']) or ('paths' in raw and raw['paths']!=plan['paths']):
                plan_uncertain=True;planning_error='frozen_plan_changed_or_uncertain'
            parsed_bind,binding_errors=parse_bindings(raw.get('bind',{}),memory,item.question);bindings.update(parsed_bind)
            enough=raw.get('enough') is True;gap=raw.get('gap');gap_id=gap[0] if isinstance(gap,list) and gap and isinstance(gap[0],str) else gap if isinstance(gap,str) else None
            if enough and gap is not None:base_reasons.append('sufficient_gap_contradiction')
            report=relation_gate(plan,raw,bindings,retained,item.question) if plan and not plan_uncertain else {'pass':False,'paths':[],'missing':[]}
            gate_active=self.gate_enabled and plan is not None and not plan_uncertain
            gate_veto=gate_active and enough and not report['pass'];restored=False
            # One deterministic union attempt preserves every original picked sentence; no free LLM repair.
            repaired_relations=[]
            if gate_active and not report['pass'] and not base_reasons:
                for path in plan['paths']:
                    repair_cover=dict(cover);repair_states=dict(states);changed=[]
                    for rid in path:
                        saved=known.get(rid)
                        if saved and str(states.get(rid,'')).upper() in ('S','SUPPORTED','M','MISSING') and all(bindings.get(v,{}).get('entity')==entity for v,entity in saved['bindings'].items()):
                            if not id_list(repair_cover.get(rid)) or str(states.get(rid,'')).upper() in ('M','MISSING'):
                                repair_cover[rid]=saved['ids'];repair_states[rid]='S';changed.append(rid)
                    trial_raw=dict(raw,cover=repair_cover,state=repair_states)
                    union=list(dict.fromkeys(selected_ids+[v for rid in path for v in id_list(repair_cover.get(rid))]))
                    if len(union)<=8 and all(v in memory for v in union):
                        regs=[id_list(repair_cover.get(rid)) for rid in path if id_list(repair_cover.get(rid))]
                        trial,dd=fit_evidence_budget(list(memory.values()),union,regs,900,lambda rows:self._evidence_tokens(item.question,rows),True)
                        test=relation_gate(plan,trial_raw,bindings,trial,item.question)
                        if len(trial)==len(union) and not dd and test['pass']:retained=trial;report=test;restored=True;repaired_relations=changed;break
            accepted=enough and not base_reasons and (not gate_active or report['pass'])
            fallback_rows=raw.get('need',[]) if isinstance(raw.get('need',[]),list) else []
            need_map={r[0]:r for r in (plan['need'] if plan else fallback_rows) if isinstance(r,list) and len(r)>=4 and all(isinstance(x,str) for x in r[:4])}
            for rid,refs in cover.items():
                if str(states.get(rid,'')).upper() in ('S','SUPPORTED') and id_list(refs) and all(v in memory for v in id_list(refs)) and rid in need_map:
                    row=need_map[rid];variables=[v for v in (row[1],row[3]) if v.startswith('?')]
                    if all(v in bindings for v in variables):known[rid]={'ids':id_list(refs),'bindings':{v:bindings[v]['entity'] for v in variables}}
            missing=report['missing'] if gate_active else []
            chosen_gap=(missing[0] if gate_veto and not report['pass'] and missing else gap_id)
            after={r['global_id'] for r in retained};relation_progress=json.dumps({'bindings':bindings,'known':known},sort_keys=True)!=before_relation_state;no_progress=0 if after-before or relation_progress else no_progress+1
            trace.append({'control_call':control,'relation_or_binding_progress':relation_progress,'retrieval_calls':len(queries),'query':query_log,'candidate_ids':[r['global_id'] for r in candidates],'candidates_trimmed':original_count-len(candidates),'trimmed_candidate_ids':ids[len(candidates):],'raw_input_tokens':self._raw_prompt_tokens(messages),'prompt':prompt,'raw_output':output,'parsed_output':raw,'frozen_plan':plan,'plan_uncertain':plan_uncertain,'planning_error':planning_error,'bindings':dict(bindings),'binding_errors':binding_errors,'selected_before_filter':raw.get('pick'),'selected_before_budget':selected_ids,'selected_after_budget':[r['global_id'] for r in retained],'dropped_groups':dropped,'base_guard_reasons':base_reasons,'relation_gate_enabled':self.gate_enabled,'gate_active':gate_active,'gate_veto':gate_veto,'gate_result':report,'deterministic_regroup_success':restored,'program_restored_relation_ids':repaired_relations,'enough_reported':enough,'enough_accepted':accepted,'evidence_tokens':self._evidence_tokens(item.question,retained),'evidence':[{k:v for k,v in r.items() if k!='hit'} for r in retained],'known_support_ids':dict(known)})
            if accepted:stop='SUFFICIENT';break
            if parse_failed:stop='PARSE_FAILURE';break
            if control>=4:stop='MAX_CONTROL_CALLS';break
            if no_progress>=2:stop='NO_NEW_EVIDENCE';break
            feedback=[chosen_gap] if chosen_gap else []
            where=gap[1] if isinstance(gap,list) and len(gap)>1 else 'search'
            if gate_veto and chosen_gap and known.get(chosen_gap):where='pool'
            if where=='pool' or restored:pending=None;continue
            if len(queries)>=4:stop='MAX_RETRIEVALS';break
            relation=need_map.get(chosen_gap)
            if relation:
                subject=relation[1];b=bindings.get(subject) if subject.startswith('?') else None;target=b['entity'] if b else subject if not subject.startswith('?') else '';slot=relation[2].replace('_',' ')
                grounded=target and has(item.question+' '+' '.join(r['title']+' '+r['sentence'] for r in retained),target)
                options=[f'{target} {slot}' if grounded else f'{item.question} {slot}',f'{item.question} {slot} evidence']
            else:options=[]
            pending=next((q for q in options if norm(q) not in {norm(x) for x in queries}),None)
            if pending is None:stop='NO_NEW_QUERY';break
        pool=make_evidence_pool(item.question,retained)
        item.update_output('Relation_Candidate_Registry',[{k:v for k,v in row.items() if k!='hit'} for row in memory.values()]);item.update_output('Relation_Trace',trace);item.update_output('Relation_Plan',plan);item.update_output('Relation_Plan_Uncertain',plan_uncertain);item.update_output('Relation_Stop_Reason',stop);item.update_output('Relation_Control_Calls',control);item.update_output('Relation_Retrieval_Calls',len(queries));item.update_output('Relation_Evidence',[{k:v for k,v in r.items() if k!='hit'} for r in retained]);item.update_output('Coverage_Evidence_Tokens',self._evidence_tokens(item.question,retained));item.update_output('Coverage_Token_Budget',900);item.update_output('Relation_Final_Sufficient',stop=='SUFFICIENT')
        return pool
