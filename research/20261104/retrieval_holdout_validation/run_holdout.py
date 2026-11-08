"""Run new HOLDOUT1600 through four unchanged retrieval methods; no label access."""
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib, json, os, shutil, sys, time

ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');sys.path.insert(0,str(ROOT))
BASE=ROOT/'research/20261104/retrieval_holdout_validation'
OUT=ROOT/'experiments/retrieval_holdout_validation_20261104'
RUN=OUT/'predictions_and_calls'
METHODS=('Relation-D-NoGate','NoRelation','DRAG-NoRetDebate','DRAG-Full')
NAMESPACE='retrieval_holdout_v1_20261104'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');tmp.replace(p)
def load_online(path):
    rows=[json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    assert len(rows)==1600 and Counter(r['dataset'] for r in rows)==Counter({d:400 for d in ('StrategyQA','HotpotQA','TriviaQA','2wiki')})
    assert all(set(r)=={'dataset','id','question','split'} for r in rows),'Labels or metadata in online input'
    assert len({(r['dataset'],r['id']) for r in rows})==1600
    return rows
def verify_freeze():
    f=read(BASE/'launch_freeze.json')
    for group in ['source_sha256','data_and_contract_sha256']:
        for name,expected in f[group].items():assert sha(ROOT/name)==expected,'Frozen file changed: '+name
    return f
def dispatch(method,row,runtime,api_runner=None,ordinary_runner=None):
    if api_runner is None:
        from scripts.deepseek_relation_runtime import run_question as api_runner
        from scripts.deepseek_norelation_runtime import run_question as ordinary_runner
    assert method in METHODS
    return (ordinary_runner if method=='NoRelation' else api_runner)(method,row,runtime,False)
def check_record(r):
    assert r['method'] in METHODS
    # Failure records stay in the denominator and preserve partial/unknown usage.
    if r['status']!='completed':return False
    assert not r['error'] and not r['unknown_usage_calls']
    a=[c for c in r['calls'] if c['phase']=='response'];control=[c for c in r['calls'] if c['phase']!='response']
    assert [(c['round'],c['role']) for c in a]==[(i,role) for i in range(3) for role in ('proponent','opponent','judge')]
    if r['method']=='DRAG-NoRetDebate':assert not control and len(r['retrieval_events'])==1
    elif r['method']=='DRAG-Full':assert len(control)<=9 and len(r['retrieval_events'])<=4
    else:
        assert len(control)<=4 and len(r['retrieval_events'])<=4 and r['output']['Coverage_Evidence_Tokens']<=900
        prefix='NoRelation' if r['method']=='NoRelation' else 'Relation'
        assert len(r['output'][prefix+'_Evidence'])<=8
        if prefix=='Relation':assert all(not t['relation_gate_enabled'] and not t['gate_veto'] for t in r['output']['Relation_Trace'])
        else:assert all(t['budget_mode']=='independent_sentence_units_no_group_protection' for t in r['output']['NoRelation_Trace'])
    assert r['total_tokens']==sum(c['total_tokens'] for c in r['calls'])==r['prompt_tokens']+r['completion_tokens']
    for c in r['calls']:
        p=c['request_parameters'];relation_control=c['phase'] in ('relation_controller','norelation_controller')
        assert p['model']=='deepseek-flash' and p['temperature']==0 and p['extra_body']=={'thinking':{'type':'disabled'}}
        assert c['model_seed'] is None and not p.get('tools') and not p.get('functions')
        assert p['max_tokens']==(512 if relation_control else 256)
        assert p.get('response_format')==({'type':'json_object'} if relation_control else None)
        assert c['estimate_sent_with_margin']<=c['input_limit']==(3800 if relation_control else 4096)
    return True

def main():
    OUT.mkdir(parents=True,exist_ok=True);f=verify_freeze();rows=load_online(BASE/'data/holdout1600_questions.jsonl');manifest=read(BASE/'data/sample_manifest.json')
    assert not list(RUN.glob('records/*/*.json')),'Do not restart formal predictions automatically'
    from scripts.run_deepseek_relation_comparison import resources
    probe=resources()
    if probe['gpu_free_mb']<4096 or probe['memory_available_gib']<90:
        save(OUT/'resource_preflight_blocked.json',dict(probe,runtime_initialized=False));return 75
    from scripts.deepseek_relation_runtime import Runtime
    save(OUT/'workflow_state.json',{'stage':'initializing_runtime','runtime_initialized':False})
    runtime=None
    try:
        runtime=Runtime(control_limit=512,cache_path=BASE/'requests.sqlite',controller_json_mode=True,run_namespace=NAMESPACE)
        expected=read(ROOT/'experiments/norelation_dev400_20261104/norelation_records/comparison_contract.json')['inference_contract']
        assert {k:v for k,v in runtime.identity.items() if k!='run_namespace'}=={k:v for k,v in expected.items() if k!='run_namespace'}
        RUN.mkdir(parents=True,exist_ok=True)
        config=read(BASE/'configuration.json')
        save(RUN/'comparison_contract.json',{'methods':manifest['methods_order'],'split':'holdout1600','questions_sha256':manifest['questions_sha256'],'source_sha256':f['source_sha256'],'inference_contract':runtime.identity,'namespace':NAMESPACE,'configuration':config,'retry_policy':'one HTTP attempt; SDK retries0; no semantic or automatic transport retry','launch_freeze_sha256':sha(BASE/'launch_freeze.json')})
        for name,expected_sha in f['source_sha256'].items():
            dst=RUN/'source'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dst);assert sha(dst)==expected_sha
        save(OUT/'workflow_state.json',{'stage':'running_HOLDOUT1600','runtime_initialized':True,'target':6400,'quality_not_evaluated':True})
        started=time.monotonic();last=0;records=[]
        with ThreadPoolExecutor(max_workers=32) as pool:
            jobs={pool.submit(dispatch,m,row,runtime):RUN/'records'/m/(row['dataset']+'_'+row['id']+'.json') for row in rows for m in manifest['methods_order']}
            for future in as_completed(jobs):
                r=future.result();save(jobs[future],r);records.append(r)
                if time.monotonic()-last>5 or len(records)==6400:
                    v={'completed':len(records),'target':6400,'errors':sum(x['status']!='completed' for x in records),'physical_new_generation_calls':runtime.generation.physical_calls,'physical_new_generation_tokens':runtime.generation.physical_tokens,'physical_unknown_usage_calls':runtime.generation.physical_unknown_usage_calls,'physical_new_retrieval_queries':runtime.retrieval.physical_queries,'elapsed_seconds':time.monotonic()-started}
                    save(RUN/'progress.json',v);print(json.dumps(v),flush=True);last=time.monotonic()
        assert len(records)==6400 and {(r['method'],r['dataset'],r['id']) for r in records}=={(m,row['dataset'],row['id']) for row in rows for m in METHODS}
        errors=sum(r['status']!='completed' for r in records)
        summary=dict(v,status='completed' if not errors else 'completed_with_errors',no_automatic_retry=True)
        save(RUN/'summary.json',summary);verify_freeze()
        if errors:
            save(OUT/'workflow_state.json',{'stage':'failed_needs_diagnosis','summary':summary});return 4
        assert all(check_record(r) for r in records)
        save(OUT/'engineering_checks.json',{'exact_grid_6400':True,'same_frozen_method_sources':True,'same_backend_except_new_namespace':True,'nine_answers_all_records':True,'method_specific_budgets':True,'model_thinking_JSON_parameters':True,'logical_usage_sums':True,'no_quality_selection':True})
        save(OUT/'workflow_state.json',{'stage':'all_outputs_complete_await_offline_analysis','summary':summary});return 0
    except Exception as error:
        save(OUT/'engineering_failure.json',{'error_type':type(error).__name__,'runtime_initialized':runtime is not None,'raw_authentication_errors_not_exported':True,'no_automatic_retry':True})
        return 5
    finally:
        if runtime is not None:runtime.close()

if __name__=='__main__':raise SystemExit(main())
