"""Offline DEV400 paired table, exact-prefix gate trace, and frozen audit selection."""
from pathlib import Path
from collections import Counter,defaultdict
import datetime,hashlib,json,random,sys
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from scripts.analyze_relation_validation import paired_test
from model.relation_mapped_drag import relation_gate
REF=ROOT/'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400'
COMBINED=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400'
DATA=ROOT/'research/20261030/relation_validation/data'
OUT=ROOT/'reports/20261103/dev400_gate_analysis'
METHODS={'full':'DRAG-Full','noret':'DRAG-NoRetDebate','d':'Relation-D','nogate':'Relation-D-NoGate'}
DATASETS=('StrategyQA','HotpotQA','TriviaQA','2wiki')
SEED=20261103


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canon(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def save(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')
def evidence_key(e):return (e['corpus_index'],e['sentence_id'],e['sentence_sha256'])
def evidence_projection(rows):return [evidence_key(e) for e in rows]


def state_from_call(call):
    for message in call['sent_messages']:
        text=message['content']
        if 'STATE:\n' in text:
            return json.JSONDecoder().raw_decode(text.split('STATE:\n',1)[1])[0]
    raise AssertionError('Missing logged controller STATE')


def next_action(record,i):
    traces=record['output']['Relation_Trace'];calls=[c for c in record['calls'] if c['phase']=='relation_controller']
    if i+1==len(traces):return {'next_control':False,'stop_reason':record['output']['Relation_Stop_Reason']}
    trace=traces[i+1];state=state_from_call(calls[i+1])
    return {'next_control':True,'query':trace['query']['query'] if trace['query'] else None,'feedback':state['feedback']}


def behavior(record,i):
    t=record['output']['Relation_Trace'][i]
    return {'selected':evidence_projection(t['evidence']),'accepted':t['enough_accepted'],'next':next_action(record,i)}


def pre_gate_report(record,i):
    t=record['output']['Relation_Trace'][i]
    if 'selected_evidence_removed_by_budget' in t['base_guard_reasons']:
        return {'available':False,'reason':'Pre-regroup retained IDs not fully logged after a hard-budget removal'}
    registry={e['global_id']:e for e in record['output']['Relation_Candidate_Registry']}
    retained=[registry[gid] for gid in t['selected_before_budget']]
    report=relation_gate(t['frozen_plan'],t['parsed_output'],t['bindings'],retained,record['question']) if t['frozen_plan'] and not t['plan_uncertain'] else {'pass':False,'paths':[],'missing':[]}
    if not t['deterministic_regroup_success']:assert report==t['gate_result'],'Frozen gate replay differs from recorded non-regroup result'
    return {'available':True,'source':'Exact frozen pure gate replay on logged pre-regroup retained sentences','report':report}


def find_divergence(d,n):
    dt,nt=d['output']['Relation_Trace'],n['output']['Relation_Trace']
    dc=[c for c in d['calls'] if c['phase']=='relation_controller'];nc=[c for c in n['calls'] if c['phase']=='relation_controller']
    assert len(dt)==len(dc) and len(nt)==len(nc)
    assert dc[0]['key']==nc[0]['key'] and dc[0]['output']==nc[0]['output']
    shared=0
    for i in range(min(len(dt),len(nt))):
        same_request=dc[i]['request_parameters']==nc[i]['request_parameters'] and dc[i]['input_limit']==nc[i]['input_limit']
        if not same_request:return {'kind':'input_difference_before_localized_gate','control':i+1,'shared_controls':shared,'gate_causal_confirmed':False}
        if dc[i]['output']!=nc[i]['output']:return {'kind':'same_input_different_model_output','control':i+1,'shared_controls':shared,'gate_causal_confirmed':False}
        shared+=1
        if behavior(d,i)!=behavior(n,i):
            cause=dt[i]['gate_active'] and (dt[i]['gate_veto'] or dt[i]['deterministic_regroup_success'])
            return {'kind':'gate_caused_behavior_difference' if cause else 'unexplained_same_response_behavior_difference','control':i+1,'shared_controls':shared,'gate_causal_confirmed':bool(cause),'D_behavior':behavior(d,i),'NoGate_behavior':behavior(n,i)}
    if len(dt)!=len(nt):return {'kind':'unexplained_control_count_difference','control':min(len(dt),len(nt))+1,'shared_controls':shared,'gate_causal_confirmed':False}
    da=[c for c in d['calls'] if c['phase']=='response'];na=[c for c in n['calls'] if c['phase']=='response']
    if any(a['request_parameters']!=b['request_parameters'] for a,b in zip(da,na)):return {'kind':'answer_input_difference_without_localized_gate','control':None,'shared_controls':shared,'gate_causal_confirmed':False}
    if any(a['output']!=b['output'] for a,b in zip(da,na)):return {'kind':'same_answer_input_different_output','control':None,'shared_controls':shared,'gate_causal_confirmed':False}
    return {'kind':'no_behavior_difference','control':None,'shared_controls':shared,'gate_causal_confirmed':False}


def stage_costs(record):
    costs=Counter()
    for c in record['calls']:
        stage='answer' if c['phase']=='response' else 'control'
        costs[stage+'_calls']+=1
        for name in ['prompt_tokens','completion_tokens','total_tokens']:costs[stage+'_'+name]+=c[name]
    assert sum(c['total_tokens'] for c in record['calls'])==record['total_tokens']
    return {stage+'_'+name:costs[stage+'_'+name] for stage in ['control','answer'] for name in ['calls','prompt_tokens','completion_tokens','total_tokens']}


def support(label):
    meta=label['metadata']
    if 'facts' in meta:return {'facts':meta['facts'],'decomposition':meta.get('decomposition',[])}
    context=meta.get('context',{});declared=meta.get('supporting_facts',{})
    by_title=dict(zip(context.get('title',[]),context.get('sentences',context.get('content',[]))))
    return {'declared':declared,'supporting_sentences':[{'title':title,'sentence_id':sid,'sentence':by_title[title][sid]} for title,sid in zip(declared.get('title',[]),declared.get('sent_id',[])) if title in by_title and 0<=sid<len(by_title[title])]}


def post_actions(record,start,baseline):
    trace=record['output']['Relation_Trace'];actions=[]
    for i,t in enumerate(trace):
        if i+1<start:continue
        previous=baseline if i+1==start else trace[i-1]['evidence'] if i else []
        before={e['sentence_sha256'] for e in previous}
        root=i+1==start
        actions.append({'control':i+1,'action':('gate_regroup' if t['deterministic_regroup_success'] else 'gate_decision') if root else 'retrieve_and_select' if t['query'] else 'reselect_existing_pool','query':t['query']['query'] if t['query'] and not root else None,'pre_gate_query':t['query']['query'] if t['query'] and root else None,'regroup':t['deterministic_regroup_success'],'restored_relations':t['program_restored_relation_ids'],'selected_ids':t['selected_after_budget'],'new_retained_sentences':[e for e in t['evidence'] if e['sentence_sha256'] not in before],'veto':t['gate_veto'],'accepted':t['enough_accepted'],'missing':t['gate_result']['missing'],'base_guard_reasons':t['base_guard_reasons']})
    return actions


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    previous_selection_sha=sha(OUT/'audit_selection.json') if (OUT/'audit_selection.json').exists() else None
    old_result=ROOT/'reports/20261103/DEEPSEEK_DEV400_ABLATIONS_RESULTS.json'
    source_hashes={str(p.relative_to(ROOT)):sha(p) for p in [old_result,REF/'analysis/scored_records.json',COMBINED/'analysis/scored_records.json',DATA/'dev400_questions.jsonl',DATA/'offline_labels/dev400_labels.jsonl']}
    old=json.loads(old_result.read_text());scores=defaultdict(dict)
    for p in [REF/'analysis/scored_records.json',COMBINED/'analysis/scored_records.json']:
        for r in json.loads(p.read_text()):scores[r['method']][r['dataset'],r['id']]=r
    rows=[json.loads(line) for line in (DATA/'dev400_questions.jsonl').read_text().splitlines() if line.strip()]
    questions={(r['dataset'],r['id']):r for r in rows};assert len(questions)==400
    labels={(r['dataset'],r['id']):r for line in (DATA/'offline_labels/dev400_labels.jsonl').read_text().splitlines() for r in [json.loads(line)]}
    assert all(set(rs)==set(questions) for rs in scores.values()) and set(scores)==set(METHODS.values())
    ordered={m:{key:scores[m][key] for d in DATASETS for key in sorted(questions) if key[0]==d} for m in scores}
    statistics=paired_test(ordered['DRAG-NoRetDebate'],ordered['Relation-D-NoGate'],seed=20261030,iterations=10000)
    statistics['scope']='NEW exploratory NoGate minus NoRet comparison. Separate family3 only; the prior six-test family remains unchanged. Intervals are unadjusted paired stratified bootstrap 95% intervals.'
    paired=[];divergences=[];details={};quality=[];frame=[];kinds=Counter()
    for key in [k for d in DATASETS for k in sorted(questions) if k[0]==d]:
        dataset,qid=key;records={};paths={};row={'dataset':dataset,'id':qid,'question':questions[key]['question'],'gold_answers_json':canon(labels[key]['golden_answers'])}
        for prefix,method in METHODS.items():
            directory=REF if prefix in ['full','d'] else COMBINED
            path=directory/'records'/method/(dataset+'_'+qid+'.json');r=json.loads(path.read_text());records[prefix]=r;paths[prefix]=path
            assert r['prediction']==scores[method][key]['prediction'] and r['question']==row['question'] and r['status']=='completed'
            assert len([c for c in r['calls'] if c['phase']=='response'])==9
            for name in ['prediction','em','f1','total_tokens','prompt_tokens','completion_tokens','llm_calls','retrieval_calls']:row[prefix+'_'+name]=scores[method][key][name]
            row.update({prefix+'_'+name:value for name,value in stage_costs(r).items()})
            row[prefix+'_run_id']=path.resolve().parents[2].name;row[prefix+'_log_path']=str(path);row[prefix+'_resolved_log_path']=str(path.resolve());row[prefix+'_record_sha256']=sha(path)
            source_hashes[str(path.relative_to(ROOT))]=row[prefix+'_record_sha256']
        for a,b in [('nogate','noret'),('d','nogate'),('d','noret')]:
            for metric in ['em','f1','total_tokens','control_total_tokens','answer_total_tokens']:row[a+'_minus_'+b+'_'+metric]=row[a+'_'+metric]-row[b+'_'+metric]
            row[a+'_over_'+b+'_token_ratio']=row[a+'_total_tokens']/row[b+'_total_tokens']
        paired.append(row)
        d,n=records['d'],records['nogate'];dt,nt=d['output']['Relation_Trace'],n['output']['Relation_Trace'];first=find_divergence(d,n);kinds[first['kind']]+=1
        d_final=d['output']['Relation_Evidence'];n_final=n['output']['Relation_Evidence'];di={evidence_key(e) for e in d_final};ni={evidence_key(e) for e in n_final};ns={e['sentence_sha256'] for e in n_final}
        em_changed=row['d_em']!=row['nogate_em'];f1_changed=abs(row['d_f1']-row['nogate_f1'])>1e-12
        if em_changed or f1_changed:quality.append(key)
        if not em_changed and not f1_changed and row['d_minus_nogate_total_tokens']>0:frame.append(key)
        t=dt[first['control']-1] if first['control'] and first['control']<=len(dt) else None
        common_fields={name:row[name] for name in ['dataset','id','question','d_prediction','nogate_prediction','d_em','nogate_em','d_f1','nogate_f1','d_total_tokens','nogate_total_tokens','d_minus_nogate_total_tokens','d_minus_nogate_control_total_tokens','d_minus_nogate_answer_total_tokens','d_run_id','nogate_run_id','d_log_path','nogate_log_path','d_resolved_log_path','nogate_resolved_log_path']}
        initial_gate=pre_gate_report(d,first['control']-1) if t else None
        baseline=nt[first['control']-1]['evidence'] if t and first['control']<=len(nt) else []
        div=dict(common_fields,gate_active_controls_D=sum(t['gate_active'] for t in dt),gate_veto_count_D=sum(t['gate_veto'] for t in dt),regroup_count_D=sum(t['deterministic_regroup_success'] for t in dt),first_veto_control_D=next((t['control_call'] for t in dt if t['gate_veto']),None),first_behavior_divergence=first['kind'],first_behavior_control=first['control'],gate_causal_confirmed=first['gate_causal_confirmed'],shared_identical_controller_prefix=first['shared_controls'],first_gate_reasons_json=canon(initial_gate) if t else '',first_gate_post_regroup_report_json=canon(t['gate_result']) if t else '',first_D_behavior_json=canon(first.get('D_behavior')),first_NoGate_behavior_json=canon(first.get('NoGate_behavior')),post_D_actions_json=canon(post_actions(d,first['control'],baseline)) if first['control'] else '[]',post_NoGate_actions_json=canon(post_actions(n,first['control'],baseline)) if first['control'] else '[]',D_control_calls=len(dt),NoGate_control_calls=len(nt),D_retrieval_calls=d['retrieval_calls'],NoGate_retrieval_calls=n['retrieval_calls'],D_stop=d['output']['Relation_Stop_Reason'],NoGate_stop=n['output']['Relation_Stop_Reason'],D_plan_uncertain=d['output']['Relation_Plan_Uncertain'],NoGate_plan_uncertain=n['output']['Relation_Plan_Uncertain'],final_evidence_pointer_set_equal=di==ni,final_evidence_order_equal=evidence_projection(d_final)==evidence_projection(n_final),final_D_added_pointer_count=len(di-ni),final_D_added_unique_text_count=len({e['sentence_sha256'] for e in d_final}-ns),final_D_added_evidence_json=canon([e for e in d_final if evidence_key(e) not in ni]),final_D_removed_evidence_json=canon([e for e in n_final if evidence_key(e) not in di]),final_D_evidence_json=canon(d_final),final_NoGate_evidence_json=canon(n_final),final_D_evidence_tokens=d['output']['Coverage_Evidence_Tokens'],final_NoGate_evidence_tokens=n['output']['Coverage_Evidence_Tokens'],EM_changed=em_changed,F1_changed=f1_changed)
        if t:
            visible={gid for step in dt[:first['control']] for gid in step['candidate_ids']}
            previous_docs={hit['corpus_index'] for event in d['retrieval_events'][:t['retrieval_calls']] for hit in event['candidates']}
            selected_docs={hit['corpus_index'] for event in d['retrieval_events'][:t['retrieval_calls']] for hit in event['selected']}
            div['D_added_evidence_origin_json']=canon([dict(e,visible_before_gate=e['global_id'] in visible,dense_retrieved_before_gate=e['corpus_index'] in previous_docs,selected_passage_before_gate=e['corpus_index'] in selected_docs) for e in d_final if evidence_key(e) not in ni])
        else:div['D_added_evidence_origin_json']='[]'
        d_answers=[c for c in d['calls'] if c['phase']=='response'];n_answers=[c for c in n['calls'] if c['phase']=='response']
        div['answer_same_input_different_output_count']=sum(a['request_parameters']==b['request_parameters'] and a['output']!=b['output'] for a,b in zip(d_answers,n_answers));div['answer_different_input_count']=sum(a['request_parameters']!=b['request_parameters'] for a,b in zip(d_answers,n_answers))
        divergences.append(div)
        details[key]={'dataset':dataset,'id':qid,'question':row['question'],'gold_answers':labels[key]['golden_answers'],'source_support':support(labels[key]),'paired':row,'divergence':div,'first_divergence':first,'D_plan':d['output']['Relation_Plan'],'NoGate_plan':n['output']['Relation_Plan'],'D_registry':d['output']['Relation_Candidate_Registry'],'NoGate_registry':n['output']['Relation_Candidate_Registry'],'D_traces':[{k:v for k,v in t.items() if k not in ['prompt','raw_output']} for t in dt],'NoGate_traces':[{k:v for k,v in t.items() if k not in ['prompt','raw_output']} for t in nt],'D_answers':[{k:c[k] for k in ['call_id','round','role','output','finish_reason','total_tokens']} for c in d_answers],'NoGate_answers':[{k:c[k] for k in ['call_id','round','role','output','finish_reason','total_tokens']} for c in n_answers],'D_retrievals':d['retrieval_events'],'NoGate_retrievals':n['retrieval_events']}
    frame=sorted(frame);sample=random.Random(SEED).sample(frame,25);selected=sorted(set(quality)|set(sample))
    assert len(quality)==5 and len(frame)==87 and len(selected)==30
    selection={'seed':SEED,'algorithm':'Python random.Random(seed).sample from lexicographically sorted (dataset,id)','frame_definition':'D and NoGate have identical EM and F1, D total logical tokens > NoGate','frame_n':len(frame),'sample_n':25,'all_quality_changed_n':len(quality),'quality_changed_keys':[list(k) for k in sorted(quality)],'random_sample_keys':[list(k) for k in sample],'frame_keys':[list(k) for k in frame],'sampling_order_frozen_before_case_evidence_review':True,'population_rate_estimation_allowed':False}
    save(OUT/'audit_selection.json',selection)
    if previous_selection_sha:assert sha(OUT/'audit_selection.json')==previous_selection_sha,'Frozen audit selection changed'
    selected_cases=[]
    for key in selected:
        case=details[key];case['sampling_method']='all_EM_or_F1_changed' if key in quality else 'fixed_random_unchanged_EM_F1_cost_increased';case['sampling_seed']=None if key in quality else SEED;selected_cases.append(case)
    save(OUT/'audit_dossier.json',{'scope':'30 directed diagnostic cases, single-assistant semantic review pending; not human annotation','cases':selected_cases})
    save(OUT/'table_data.json',{'paired_results':paired,'gate_divergence':divergences})
    summary={'pair_count':400,'new_exploratory_NoGate_vs_NoRet':statistics,'previous_family6_unchanged':old['p_holm_family6'],'previous_results_sha256':source_hashes[str(old_result.relative_to(ROOT))],'divergence_kind_counts':dict(kinds),'quality_changed':len(quality),'random_cost_audit_frame':len(frame),'audit_selection_sha256':sha(OUT/'audit_selection.json'),'source_hashes':source_hashes,'no_new_model_requests':True}
    save(OUT/'statistics_and_provenance.json',summary)
    assert sha(old_result)==summary['previous_results_sha256']
    print(json.dumps({'statistics':statistics,'divergence_kind_counts':dict(kinds),'quality_changed_n':len(quality),'sample_keys':sample,'selected_cases':len(selected_cases),'output_files':{p.name:p.stat().st_size for p in OUT.glob('*.json')}},ensure_ascii=False,default=lambda x:x.item()))


if __name__=='__main__':main()
