"""Run four matched methods with online questions only; evaluate in a separate command."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,sys,time
from concurrent.futures import ThreadPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from scripts.relation_validation_runtime import BASE,METHODS,Runtime,run_question


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');tmp.replace(path)


def source_files():
    return ['model/relation_mapped_drag.py','model/merged_coverage_drag.py','model/coverage_budget_drag.py','model/gap_controlled_drag.py','model/retrieval_reranking.py','model/s2g_drag.py','model/drag.py','model/response_control.py','scripts/relation_validation_runtime.py','scripts/relation_llama_runtime.py','scripts/run_relation_validation.py','scripts/run_matched_end_to_end.py','scripts/matched_e2e_runtime.py','scripts/evaluate_relation_validation.py','scripts/analyze_relation_validation.py','scripts/run_cached_response_ablation.py','research/20261026/retrieval_stages/source_stage_D_schema_fixed/research/20261016/matched_e2e/original_drag.py','research/20261101/relation_guided_resume/controller_schema.json','research/20261101/relation_guided_resume/protocol_guided_resume_amendment.md']


def hashes():return {n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in source_files()}


def run_stage(runtime,split,methods,directory,controller_only=False,workers=64):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True);qpath=BASE/'data'/(split+'_questions.jsonl');rows=[json.loads(x) for x in qpath.read_text().splitlines() if x.strip()]
    assert all(set(x)=={'dataset','id','question','split'} for x in rows)
    contract={'protocol_sha256':hashlib.sha256((BASE/'protocol_source.md').read_bytes()).hexdigest(),'source_sha256':hashes(),'questions_sha256':hashlib.sha256(qpath.read_bytes()).hexdigest(),'sample_manifest_sha256':hashlib.sha256((BASE/'data/sample_manifest.json').read_bytes()).hexdigest(),'inference_contract':runtime.identity,'inference_cache_sha256':runtime.digest,'legacy_seed_digest':runtime.legacy,'split':split,'methods':list(methods),'control_output_limit':runtime.control_limit,'answer_output_limit':256,'backend':runtime.identity.get('backend'),'model_seed':runtime.identity.get('model_seed',runtime.identity.get('seed')),'backend_amendment_sha256':hashlib.sha256(Path(getattr(runtime,'backend_amendment_path',BASE/'protocol_llama_restore_amendment.md')).read_bytes()).hexdigest(),'controller_decoding':getattr(runtime,'controller_decoding',None),'controller_only':controller_only,'max_controls':4,'max_retrievals':4,'evidence_budget':900,'control_input_cap':3800,'answer_calls':0 if controller_only else 9,'retry_policy':'SDK retries disabled; one explicit request. Unknown usage/terminal provider errors stop the affected run and are never charged as zero or retried for answer quality.','environment':{k:os.environ.get(k) for k in ('PYTHONHASHSEED','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS')}}
    cp=directory/'comparison_contract.json'
    if cp.exists():assert json.loads(cp.read_text())==contract,'Existing run contract differs'
    else:write(cp,contract)
    snapshot=directory/'source';snapshot.mkdir(exist_ok=True)
    for name in source_files():
        target=snapshot/name
        if not target.exists():target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
        assert hashlib.sha256(target.read_bytes()).hexdigest()==contract['source_sha256'][name]
    records=[];started=time.monotonic();p0=runtime.generation.physical_calls;t0=runtime.generation.physical_tokens;r0=runtime.retrieval.physical_queries;last=0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs={}
        for row in rows:
            for method in methods:
                path=directory/'records'/method/(row['dataset']+'_'+row['id']+'.json')
                if path.exists():records.append(json.loads(path.read_text()))
                else:jobs[pool.submit(run_question,method,row,runtime,controller_only)]=path
        for future in as_completed(jobs):
            record=future.result();write(jobs[future],record);records.append(record)
            if time.monotonic()-last>5 or len(records)==len(rows)*len(methods):
                write(directory/'progress.json',{'completed':len(records),'target':len(rows)*len(methods),'errors':sum(r['status']!='completed' for r in records),'physical_new_generation_calls':runtime.generation.physical_calls-p0,'physical_new_generation_tokens':runtime.generation.physical_tokens-t0,'physical_new_retrieval_queries':runtime.retrieval.physical_queries-r0,'physical_unknown_usage_calls':getattr(runtime.generation,'physical_unknown_usage_calls',0),'elapsed_seconds':time.monotonic()-started});last=time.monotonic()
                print(json.dumps({'stage':directory.name,'completed':len(records),'target':len(rows)*len(methods)}),flush=True)
    assert hashes()==contract['source_sha256'],'Source changed during run'
    result={'status':'completed' if all(r['status']=='completed' for r in records) else 'completed_with_errors','completed':len(records),'target':len(rows)*len(methods),'errors':sum(r['status']!='completed' for r in records),'physical_new_generation_calls':runtime.generation.physical_calls-p0,'physical_new_generation_tokens':runtime.generation.physical_tokens-t0,'physical_new_retrieval_queries':runtime.retrieval.physical_queries-r0,'physical_unknown_usage_calls':getattr(runtime.generation,'physical_unknown_usage_calls',0),'elapsed_seconds':time.monotonic()-started,'shared_time_limit':'Batch/cache wall time is not per-method deployment latency.'}
    write(directory/'summary.json',result);return records,result


def format_health(records):
    traces=[t for r in records for t in r['output'].get('Relation_Trace',[])];length_questions=sum(any(e['phase']=='relation_controller' and e['finish_reason']=='length' for e in r['calls']) for r in records);parse_questions=sum(r['output'].get('Relation_Stop_Reason')=='PARSE_FAILURE' for r in records)
    result={'questions':len(records),'controller_calls':len(traces),'length_questions':length_questions,'parse_failure_questions':parse_questions,'plan_uncertain_questions':sum(r['output'].get('Relation_Plan_Uncertain',False) for r in records),'unhandled_errors':sum(r['status']!='completed' for r in records),'accepted_invalid_pointer_events':sum(t['enough_accepted'] and bool(t['base_guard_reasons']) for t in traces),'raw_input_over_cap':sum(t['raw_input_tokens']>3800 for t in traces),'evidence_over_budget':sum(t['evidence_tokens']>900 for t in traces)}
    result['systematic_length_issue']=length_questions>=2
    result['systematic_schema_issue']=parse_questions>=2
    return result


def main():
    global Runtime,run_question
    parser=argparse.ArgumentParser();parser.add_argument('--backend',choices=['llama'],default='llama');parser.add_argument('--phase',choices=['format-pilot','stage'],default='format-pilot');parser.add_argument('--split',default='pilot80');parser.add_argument('--methods',nargs='+',choices=METHODS,default=METHODS);parser.add_argument('--fixed-control-limit',action='store_true');parser.add_argument('--guided-controller',action='store_true');parser.add_argument('--control-limit',type=int,choices=[256,512],default=256);parser.add_argument('--tag',default='v1');parser.add_argument('--workers',type=int,default=64);parser.add_argument('--output-dir',type=Path,default=ROOT/'experiments/relation_llama_validation_20261030')
    args=parser.parse_args()
    from scripts.relation_llama_runtime import make_runtime as make_llama_runtime,ResourcesUnavailable
    Runtime=lambda control_limit:(make_llama_runtime(args.output_dir/'llama_runtime',control_limit,guided_controller=True) if args.guided_controller else make_llama_runtime(args.output_dir/'llama_runtime',control_limit))
    try:runtime=Runtime(args.control_limit)
    except ResourcesUnavailable:
        write(args.output_dir/'resource_preflight_blocked.json',{'status':'not_started_resources_unavailable','model_initialized':False})
        return 75
    try:
        if args.phase=='format-pilot':
            records,summary=run_stage(runtime,'format20',['Relation-D'],args.output_dir/(args.tag+'_format'+str(runtime.control_limit)),True,args.workers);health=format_health(records);write(args.output_dir/(args.tag+'_format'+str(runtime.control_limit))/'format_health.json',health)
            if health['systematic_length_issue'] and not args.fixed_control_limit and runtime.control_limit==256:
                runtime.control_limit=512;records,summary=run_stage(runtime,'format20',['Relation-D'],args.output_dir/(args.tag+'_format512'),True,args.workers);health=format_health(records);write(args.output_dir/(args.tag+'_format512')/'format_health.json',health)
            failures=health['unhandled_errors']+health['accepted_invalid_pointer_events']+health['raw_input_over_cap']+health['evidence_over_budget']
            if failures or health['systematic_length_issue'] or health['systematic_schema_issue']:write(args.output_dir/'workflow_state.json',{'stage':'format_failed','health':health});return 2
            write(args.output_dir/(args.tag+'_capacity_freeze.json'),{'control_limit':runtime.control_limit,'criterion':'Increase256to512 only if >=2/20 format questions have length output, before pilot or test scores. Compact schema has no repeated group or copied sentence fields.','format_health':health,'source_sha256':hashes()})
            records,summary=run_stage(runtime,'format8',METHODS,args.output_dir/(args.tag+'_format8'),False,args.workers)
            if summary['errors']:write(args.output_dir/'workflow_state.json',{'stage':'end_to_end_format_failed','summary':summary});return 3
            records,summary=run_stage(runtime,'pilot80',METHODS,args.output_dir/(args.tag+'_pilot80'),False,args.workers)
            write(args.output_dir/'workflow_state.json',{'stage':'pilot_complete_await_analysis','tag':args.tag,'pilot_dir':str(args.output_dir/(args.tag+'_pilot80')),'control_limit':runtime.control_limit,'summary':summary});return 0 if not summary['errors'] else 4
        _,summary=run_stage(runtime,args.split,args.methods,args.output_dir/(args.tag+'_'+args.split),False,args.workers);return 0 if not summary['errors'] else 4
    finally:runtime.close()


if __name__=='__main__':raise SystemExit(main())
