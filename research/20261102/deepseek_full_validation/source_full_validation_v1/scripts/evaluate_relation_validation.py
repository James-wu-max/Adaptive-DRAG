"""Offline paired evaluation; online runner never reads the label table."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,json,math,random,statistics,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from run_cached_response_ablation import answer_scores
BASE=ROOT/'research/20261030/relation_validation'


def evaluate(run_dir,split):
    run_dir=Path(run_dir);contract=json.loads((run_dir/'comparison_contract.json').read_text());methods=contract['methods'];questions=[json.loads(x) for x in (BASE/'data'/(split+'_questions.jsonl')).read_text().splitlines()];labels={(r['dataset'],r['id']):r for line in (BASE/'data/offline_labels'/(split+'_labels.jsonl')).read_text().splitlines() for r in [json.loads(line)]}
    records={};stability=Counter();phase=defaultdict(Counter);mechanism=Counter();details=[]
    for path in (run_dir/'records').glob('*/*.json'):
        r=json.loads(path.read_text());assert all(r.get(k) is not None for k in ('prompt_tokens','completion_tokens','total_tokens')),'Unknown APIusage: cannot report complete method cost';key=(r['method'],r['dataset'],r['id']);assert key not in records;gold=labels[key[1:]]['golden_answers'];scores=answer_scores(r['prediction'] or 'Unknown',gold,'strategyqa' if r['dataset']=='StrategyQA' else 'hotpotqa');r.update(scores);records[key]=r
        for e in r['calls']:
            assert e['total_tokens']==e['prompt_tokens']+e['completion_tokens'];phase[r['method']+'|'+e['phase']]['prompt_tokens']+=e['prompt_tokens'];phase[r['method']+'|'+e['phase']]['completion_tokens']+=e['completion_tokens'];phase[r['method']+'|'+e['phase']]['calls']+=1
        stability[r['method']+'|errors']+=r['status']!='completed';stability[r['method']+'|answer_call_violations']+=sum(e['phase']=='response' for e in r['calls'])!=9
        for t in r['output'].get('Relation_Trace',[]):
            stability[r['method']+'|parse_failures']+=not bool(t['parsed_output']);stability[r['method']+'|plan_uncertain_controls']+=t['plan_uncertain'];stability[r['method']+'|input_over_cap']+=t['raw_input_tokens']>3800;stability[r['method']+'|evidence_over_budget']+=t['evidence_tokens']>900;stability[r['method']+'|length_outputs']+=next((e['finish_reason']=='length' for e in r['calls'] if e['phase']=='relation_controller' and e['output']==t['raw_output']),False)
            mechanism[r['method']+'|gate_veto_controls']+=t['gate_veto'];mechanism[r['method']+'|deterministic_regroup_success']+=t['deterministic_regroup_success'];mechanism[r['method']+'|reported_enough_but_structural_path_open']+=t['enough_reported'] and t.get('frozen_plan') is not None and not t.get('plan_uncertain') and not t['gate_result']['pass'];mechanism[r['method']+'|controller_calls']+=1
        stability[r['method']+'|stop_'+str(r['output'].get('Relation_Stop_Reason','baseline'))]+=1
        details.append({k:r[k] for k in ('method','dataset','id','prediction','em','f1','total_tokens','prompt_tokens','completion_tokens','llm_calls','retrieval_calls','status')})
    expected={(m,r['dataset'],r['id']) for m in methods for r in questions};assert set(records)==expected,(len(records),len(expected))
    datasets=list(dict.fromkeys(r['dataset'] for r in questions));groups={};macro={}
    for d in datasets:
        groups[d]={}
        for m in methods:
            rows=[r for (mm,dd,_),r in records.items() if mm==m and dd==d];groups[d][m]={'n':len(rows),'em':statistics.mean(r['em'] for r in rows),'f1':statistics.mean(r['f1'] for r in rows),'total_tokens':sum(r['total_tokens'] for r in rows),'mean_tokens':statistics.mean(r['total_tokens'] for r in rows),'mean_input_tokens':statistics.mean(r['prompt_tokens'] for r in rows),'mean_output_tokens':statistics.mean(r['completion_tokens'] for r in rows),'mean_retrieval_calls':statistics.mean(r['retrieval_calls'] for r in rows),'mean_llm_calls':statistics.mean(r['llm_calls'] for r in rows)}
    for m in methods:macro[m]={'em':statistics.mean(groups[d][m]['em'] for d in datasets),'f1':statistics.mean(groups[d][m]['f1'] for d in datasets),'total_tokens':sum(groups[d][m]['total_tokens'] for d in datasets),'n':sum(groups[d][m]['n'] for d in datasets)}
    paired={}
    for other in ('DRAG-Full','DRAG-NoRetDebate','Relation-D-NoGate'):
        if other not in methods or 'Relation-D' not in methods:continue
        losses=wins=0;deltas=[]
        for row in questions:
            a=records[(other,row['dataset'],row['id'])];b=records[('Relation-D',row['dataset'],row['id'])];losses+=a['em']==1 and b['em']==0;wins+=a['em']==0 and b['em']==1;deltas.append(b['f1']-a['f1'])
        paired[other]={'n':len(questions),'lost_correct':losses,'gained_correct':wins,'delta_em':macro['Relation-D']['em']-macro[other]['em'],'delta_f1':statistics.mean(deltas),'token_ratio':macro['Relation-D']['total_tokens']/macro[other]['total_tokens']}
    engineering_ok=not any(v for k,v in stability.items() if k.endswith(('errors','answer_call_violations','input_over_cap','evidence_over_budget')))
    goal=False
    if 'DRAG-Full' in paired:
        p=paired['DRAG-Full'];goal=p['delta_em']>0 and p['delta_f1']>0 and p['token_ratio']<=.80
    dominated=False
    if 'DRAG-NoRetDebate' in macro and 'Relation-D' in macro:
        a,b=macro['DRAG-NoRetDebate'],macro['Relation-D'];dominated=a['em']>=b['em'] and a['f1']>=b['f1'] and a['total_tokens']<=b['total_tokens'] and any(a[k]!=b[k] for k in ('em','f1','total_tokens'))
    result={'evaluation_counter_revision':'shadow-gate-count-v2; primaryEM/F1/token scoringunchanged','split':split,'groups':groups,'macro':macro,'paired':paired,'phase_costs':{k:dict(v) for k,v in phase.items()},'stability':dict(stability),'mechanism_proxies':dict(mechanism),'engineering_ok':engineering_ok,'joint_goal_point_estimate':goal,'dominated_by_NoRetDebate':dominated,'scope':'Paired pilot/development point estimates. Structural gate statistics are not semantic audit proof. Test inference requires preregistered paired intervals and corrected tests.'}
    out=run_dir/'analysis';out.mkdir(exist_ok=True);(out/'analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');(out/'scored_records.json').write_text(json.dumps(details,ensure_ascii=False,indent=2)+'\n')
    lines=['# '+split+' paired validation','','All costs include all logical prompt/completion tokens, including cache hits.','', '| Method | Macro EM | Macro F1 | Total tokens |','|---|---:|---:|---:|']
    for m,v in macro.items():lines.append(f"| {m} | {100*v['em']:.2f} | {100*v['f1']:.2f} | {v['total_tokens']} |")
    lines+=['',f'Engineering OK: {engineering_ok}; joint point target: {goal}; dominated by NoRetDebate: {dominated}.',''];(out/'report.md').write_text('\n'.join(lines))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-dir',type=Path,required=True);p.add_argument('--split',required=True);a=p.parse_args();print(json.dumps(evaluate(a.run_dir,a.split),ensure_ascii=False))
