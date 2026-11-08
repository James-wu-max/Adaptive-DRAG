"""One offline analysis after all3000 formal records; never call a model or change scores."""
from pathlib import Path
from collections import Counter,defaultdict
from zoneinfo import ZoneInfo
import datetime,hashlib,json,sys,zipfile
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');BASE=ROOT/'research/20261105/llama_sampled_validation';OUT=ROOT/'experiments/retrieval_llama_sampled_validation_20261105';RUN=OUT/'predictions_and_calls/formal1000'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from scripts.analyze_relation_validation import paired_test,holm
from scripts.run_cached_response_ablation import answer_scores
DS=('HotpotQA','2wiki');METHODS=('NoRelation','DRAG-Full','DRAG-NoRetDebate')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')
def two_sided(a,b):
    f=paired_test(a,b,seed=20261030,iterations=10000);r=paired_test(b,a,seed=20261030,iterations=10000)
    result={k:f[k] for k in ['n_pairs','datasets','delta_macro_em','delta_macro_f1','total_token_ratio','ci95_unadjusted_stratified_bootstrap']}
    result['p_two_sided']={k:min(1,2*min(f['p_one_sided_unadjusted'][k],r['p_one_sided_unadjusted'][k])) for k in ('em','f1','tokens')}
    return result
def main():
    assert (OUT/'queue_exit_code').read_text().strip()=='0';summary=read(RUN/'summary.json');assert summary['completed']==summary['target']==3000 and summary['errors']==0 and summary['status']=='completed'
    freeze=read(BASE/'launch_freeze.json')
    for group in ('source_sha256','data_sha256'):
        for name,expected in freeze[group].items():assert sha(ROOT/name)==expected,name
    manifest=read(BASE/'data/sample_manifest.json');assert sha(BASE/'data/offline_labels/sampled_labels.jsonl')==manifest['offline_labels_sha256']
    labels={(r['dataset'],r['id']):r for line in (BASE/'data/offline_labels/sampled_labels.jsonl').read_text().splitlines() for r in [json.loads(line)]}
    questions=[json.loads(line) for line in (BASE/'data/sampled_questions.jsonl').read_text().splitlines()]
    records={};scores={m:{} for m in METHODS};phases={m:defaultdict(Counter) for m in METHODS};diagnostics={m:Counter() for m in METHODS}
    for p in RUN.glob('records/*/*.json'):
        r=read(p);key=r['dataset'],r['id'];m=r['method'];assert r['status']=='completed' and not r['unknown_usage_calls'] and r['external_API_calls']==0
        assert (m,*key) not in records;records[(m,*key)]=(r,p)
        s={k:r[k] for k in ('method','dataset','id','prediction','total_tokens','prompt_tokens','completion_tokens','llm_calls','retrieval_calls')};s.update(answer_scores(r['prediction'] or 'Unknown',labels[key]['golden_answers'],'hotpotqa'));scores[m][key]=s
        for c in r['calls']:
            phases[m][c['phase']].update({'calls':1,**{k:c[k] for k in ('prompt_tokens','completion_tokens','total_tokens')}})
            diagnostics[m]['length:'+c['phase']]+=c['finish_reason']=='length';diagnostics[m]['input_truncated:'+c['phase']]+=bool(c['input_truncated'])
        for t in r['output'].get('NoRelation_Trace',[]):
            diagnostics[m]['controller_parse_failures']+=not bool(t['parsed_output']);diagnostics[m]['candidate_trim_calls']+=bool(t['candidates_trimmed']);diagnostics[m]['base_guard_calls']+=bool(t['base_guard_reasons'])
        if m=='NoRelation':diagnostics[m]['stop:'+r['output']['NoRelation_Stop_Reason']]+=1;diagnostics[m]['empty_final_packages']+=not bool(r['output']['NoRelation_Evidence'])
    assert set(records)=={(m,q['dataset'],q['id']) for q in questions for m in METHODS}
    for m in METHODS:scores[m]={k:scores[m][k] for d in DS for k in sorted(scores[m]) if k[0]==d}
    groups={m:{} for m in METHODS};macro={}
    for m in METHODS:
        for d in DS:
            block=[v for k,v in scores[m].items() if k[0]==d];assert len(block)==500
            groups[m][d]={'n':500,**{k:sum(r[k] for r in block)/500 for k in ('em','f1')},**{k:sum(r[k] for r in block) for k in ('total_tokens','prompt_tokens','completion_tokens','llm_calls','retrieval_calls')}}
        macro[m]={'em':sum(v['em'] for v in groups[m].values())/2,'f1':sum(v['f1'] for v in groups[m].values())/2,'total_tokens':sum(v['total_tokens'] for v in groups[m].values()),'n':1000}
    paired={};pvalues={};dataset_intervals={}
    for a in ('DRAG-Full','DRAG-NoRetDebate'):
        name='NoRelation__minus__'+a;r=two_sided(scores[a],scores['NoRelation']);paired[name]=r;pvalues.update({name+'|'+k:v for k,v in r['p_two_sided'].items()});dataset_intervals[name]={}
        for d in DS:
            aa={k:v for k,v in scores[a].items() if k[0]==d};bb={k:scores['NoRelation'][k] for k in aa};v=two_sided(aa,bb)
            dataset_intervals[name][d]={k:v[k] for k in ('delta_macro_em','delta_macro_f1','total_token_ratio','ci95_unadjusted_stratified_bootstrap')}
    adjusted=holm(pvalues);assert len(adjusted)==6
    for name,r in paired.items():r['p_Holm6']={k:adjusted[name+'|'+k] for k in ('em','f1','tokens')}
    report=ROOT/'reports'/datetime.datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d')/'llama_sampled_validation';report.mkdir(parents=True,exist_ok=True)
    head=['dataset','id','question','exposure_status'];table=[]
    for m in METHODS:head += [m+'|'+k for k in ('prediction','em','f1','total_tokens','input_tokens','output_tokens','control_calls','control_input','control_output','answer_calls','answer_input','answer_output','retrieval_calls','log_path','log_sha256')]
    for a in ('DRAG-Full','DRAG-NoRetDebate'):head += ['NoRelation__minus__'+a+'|'+k for k in ('em','f1','total_tokens')]
    for q in questions:
        key=q['dataset'],q['id'];row=[*key,q['question'],'unseen_recorded_at_freeze']
        for m in METHODS:
            r,p=records[(m,*key)];s=scores[m][key];ctrl=[c for c in r['calls'] if c['phase']!='response'];ans=[c for c in r['calls'] if c['phase']=='response'];assert len(ans)==9
            row += [s['prediction'],s['em'],s['f1'],s['total_tokens'],s['prompt_tokens'],s['completion_tokens'],len(ctrl),sum(c['prompt_tokens'] for c in ctrl),sum(c['completion_tokens'] for c in ctrl),9,sum(c['prompt_tokens'] for c in ans),sum(c['completion_tokens'] for c in ans),r['retrieval_calls'],str(p),sha(p)]
        for a in ('DRAG-Full','DRAG-NoRetDebate'):row += [scores['NoRelation'][key][k]-scores[a][key][k] for k in ('em','f1','total_tokens')]
        assert len(row)==len(head);table.append(row)
    dump(report/'paired_matrix.json',{'paired_results':{'headers':head,'rows':table}})
    dump(report/'statistics.json',{'scope':'Llama500 each HotpotQA/2wiki;1000 questions,3000 formal method records; not a full dataset evaluation','macro':macro,'groups':groups,'paired':paired,'p_Holm6':adjusted,'dataset_intervals_descriptive':dataset_intervals,'phase_costs':phases,'diagnostics':diagnostics,'formal_runtime_summary':summary,'format4_excluded':read(OUT/'predictions_and_calls/format4/summary.json'),'API_calls':0,'API_fee_CNY':0,'local_GPU_compute_not_priced':True,'model_identity':read(OUT/'predictions_and_calls/comparison_contract.json')['backend'],'source_freeze_sha256':sha(BASE/'launch_freeze.json')})
    files={'sampled_validation_protocol.md':BASE/'protocol_source.md','sample_manifest.json':BASE/'data/sample_manifest.json','sampled_questions.jsonl':BASE/'data/sampled_questions.jsonl','launch_freeze.json':BASE/'launch_freeze.json','configuration.json':BASE/'configuration.json'}
    for name,p in files.items():(report/name).write_bytes(p.read_bytes())
    archive=report/'predictions_and_calls.zip';hashes={}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted((OUT/'predictions_and_calls').rglob('*')):
            if p.is_file():name=str(Path('predictions_and_calls')/p.relative_to(OUT/'predictions_and_calls'));z.write(p,name);hashes[name]=sha(p)
        z.writestr('predictions_and_calls/SHA256.json',json.dumps(hashes,indent=2)+'\n')
    dump(report/'predictions_and_calls_sha256.json',hashes)
    save_state={'stage':'numerical_complete_wait_delivery','report_directory':str(report),'formal_records':3000,'questions':1000,'datasets':DS,'new_DeepSeek_requests':0,'format_excluded_from_main':True,'no_extra_datasets_or_all_source_run':True};dump(BASE/'experiment_state.json',save_state)
    print(json.dumps(save_state))
if __name__=='__main__':main()
