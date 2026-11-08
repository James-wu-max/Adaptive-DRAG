"""Engineering-only FORMAT4, then fixed500x2 through all three methods, no quality gate."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
from collections import Counter
import datetime,hashlib,json,shutil,sys,time
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');BASE=ROOT/'research/20261105/llama_sampled_validation';OUT=ROOT/'experiments/retrieval_llama_sampled_validation_20261105'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE))
METHODS=('NoRelation','DRAG-Full','DRAG-NoRetDebate')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');tmp.replace(p)
def verify():
    f=read(BASE/'launch_freeze.json')
    for group in ('source_sha256','data_sha256'):
        for name,expected in f[group].items():assert sha(ROOT/name)==expected,name
    return f
def load_online(path,n):
    rows=[json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    assert len(rows)==n and all(set(r)=={'dataset','id','question','split'} for r in rows)
    assert Counter(r['dataset'] for r in rows)==Counter({'HotpotQA':n//2,'2wiki':n//2})
    assert len({(r['dataset'],r['id']) for r in rows})==n
    return rows
def engineering(r,strict_format=False):
    assert r['status']=='completed' and not r['unknown_usage_calls'] and r['external_API_calls']==0
    calls=r['calls'];a=[c for c in calls if c['phase']=='response'];control=[c for c in calls if c['phase']!='response']
    assert [(c['round'],c['role']) for c in a]==[(i,role) for i in range(3) for role in ('proponent','opponent','judge')]
    assert r['total_tokens']==sum(c['total_tokens'] for c in calls)==r['prompt_tokens']+r['completion_tokens']
    for c in calls:
        ordinary=c['phase']=='norelation_controller';assert c['max_new_tokens']==(512 if ordinary else 256)
        assert bool(c.get('guided_decoding'))==ordinary
        assert c['prompt_tokens']==len(c['actual_prompt_token_ids'])<=c['input_limit'] and c['completion_tokens']<=c['max_new_tokens']
        assert c['prompt_tokens']+c['max_new_tokens']<=4352 and c['API_request_sent'] is False and c['attempt']==1
        assert not c.get('source_legacy_key'),'Fresh Llama run cannot import legacy generations'
    if r['method']=='DRAG-NoRetDebate':assert not control and len(r['retrieval_events'])==1
    elif r['method']=='DRAG-Full':assert len(control)<=9 and len(r['retrieval_events'])<=4
    else:
        o=r['output'];assert len(control)<=4 and len(r['retrieval_events'])<=4 and o['Coverage_Evidence_Tokens']<=900 and len(o['NoRelation_Evidence'])<=8
        for t in o['NoRelation_Trace']:
            assert t['raw_input_tokens']<=3800 and t['evidence_tokens']<=900 and not(t['enough_accepted'] and t['base_guard_reasons'])
            if strict_format:assert t['parsed_output'] and 'invalid_controller_schema' not in t['base_guard_reasons']
    return True
def stage(rt,rows,name,strict_format):
    from llama_runtime import run_question
    directory=OUT/'predictions_and_calls'/name;directory.mkdir(parents=True,exist_ok=True);assert not list(directory.glob('records/*/*.json'))
    started=time.monotonic();p0=rt.generation.physical_calls;t0=rt.generation.physical_tokens;r0=rt.retrieval.physical_queries;u0=len(rt.unknown_keys);done_count=0;errors=0;checks=0;last=0;halt=False
    jobs=iter((m,row) for row in rows for m in METHODS);pending={}
    with ThreadPoolExecutor(max_workers=16) as pool:
        def submit():
            try:m,row=next(jobs)
            except StopIteration:return False
            pending[pool.submit(run_question,m,row,rt)]=(m,row);return True
        for _ in range(16):
            if not submit():break
        while pending:
            complete,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in complete:
                m,row=pending.pop(future);r=future.result();save(directory/'records'/m/(row['dataset']+'_'+row['id']+'.json'),r);done_count+=1;errors+=r['status']!='completed'
                if r['status']=='completed':
                    try:engineering(r,strict_format);checks+=1
                    except AssertionError:halt=True;save(directory/'engineering_check_failure.json',{'method':m,'dataset':row['dataset'],'id':row['id'],'strict_format':strict_format,'no_model_retry':True})
                else:halt=True
                if rt.fatal:halt=True
                if not halt:submit()
            if time.monotonic()-last>5 or not pending:
                progress={'completed':done_count,'target':len(rows)*3,'errors':errors,'engineering_passed_records':checks,'physical_new_completed_generation_calls':rt.generation.physical_calls-p0,'physical_new_known_generation_tokens':rt.generation.physical_tokens-t0,'physical_unknown_generation_keys':len(rt.unknown_keys)-u0,'physical_new_retrieval_queries':rt.retrieval.physical_queries-r0,'elapsed_seconds':time.monotonic()-started,'external_API_calls':0,'quality_not_evaluated':True}
                save(directory/'progress.json',progress);print(json.dumps({'stage':name,**progress}),flush=True);last=time.monotonic()
    progress.update(status='completed' if done_count==len(rows)*3 and errors==0 and checks==done_count else 'failed_or_incomplete');save(directory/'summary.json',progress)
    return progress
def main():
    OUT.mkdir(parents=True,exist_ok=True);f=verify();assert not list((OUT/'predictions_and_calls').glob('*/records/*/*.json')),'Do not duplicate a formal attempt'
    import importlib.metadata
    cfg=read(BASE/'configuration.json')
    for package,version in cfg['package_versions'].items():
        if version is not None:assert importlib.metadata.version(package)==version,'Runtime package changed: '+package
    from scripts.relation_llama_runtime import require_resources,ResourcesUnavailable
    try:probe=require_resources()
    except ResourcesUnavailable:save(OUT/'resource_preflight_blocked.json',{'runtime_initialized':False,'records':0});return 75
    fmt=load_online(BASE/'data/format4_questions.jsonl',4);formal=load_online(BASE/'data/sampled_questions.jsonl',1000)
    assert {(r['dataset'],r['id']) for r in fmt}.isdisjoint({(r['dataset'],r['id']) for r in formal})
    from llama_runtime import Runtime
    rt=None;started=time.monotonic();save(OUT/'workflow_state.json',{'stage':'initializing_local_runtime','model_initialization_attempted':True,'external_API_calls':0})
    try:
        rt=Runtime();load_seconds=time.monotonic()-started
        contract={'methods':METHODS,'backend':rt.identity,'configuration':read(BASE/'configuration.json'),'source_sha256':f['source_sha256'],'sample_manifest_sha256':sha(BASE/'data/sample_manifest.json'),'initialization_seconds':load_seconds,'API_calls':0,'same_original_answer_helpers':True}
        save(OUT/'predictions_and_calls/comparison_contract.json',contract)
        for name,expected in f['source_sha256'].items():
            dst=OUT/'predictions_and_calls/source'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dst);assert sha(dst)==expected
        save(OUT/'workflow_state.json',{'stage':'running_format4_engineering_only','runtime_initialized':True})
        summary=stage(rt,fmt,'format4',True)
        if summary['status']!='completed':save(BASE/'experiment_state.json',{'stage':'format_engineering_failed','summary':summary,'formal_started':False,'model_load_seconds':load_seconds});return 3
        verify();save(OUT/'workflow_state.json',{'stage':'running_formal500x2','runtime_initialized':True,'target':3000,'no_quality_gate':True})
        summary=stage(rt,formal,'formal1000',False)
        if summary['status']!='completed':save(BASE/'experiment_state.json',{'stage':'formal_failed_or_incomplete','summary':summary,'no_automatic_retry':True});return 4
        verify();save(OUT/'workflow_state.json',{'stage':'all3000_formal_outputs_complete','summary':summary,'format_excluded_from_main_metrics':True});return 0
    except ResourcesUnavailable:
        assert rt is None
        save(OUT/'resource_preflight_blocked.json',{'runtime_initialized':False,'records':0});return 75
    except Exception as error:
        save(OUT/'engineering_failure.json',{'error_type':type(error).__name__,'model_initialization_attempted':True,'runtime_constructor_completed':rt is not None,'elapsed_since_initialization_start':time.monotonic()-started,'external_API_calls':0,'model_load_GPU_cost_not_separately_priced':True});return 5
    finally:
        if rt is not None:rt.close()
if __name__=='__main__':raise SystemExit(main())
