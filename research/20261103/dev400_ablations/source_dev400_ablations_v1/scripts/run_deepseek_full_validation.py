"""Frozen two-method DEV400 then TEST800; labels are evaluated only after both finish."""
from pathlib import Path
import hashlib,json,argparse,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import scripts.run_relation_validation as shared
import scripts.deepseek_relation_runtime as api
from scripts.run_deepseek_relation_comparison import resources
BASE=ROOT/'research/20261102/deepseek_full_validation'
METHODS=('DRAG-Full','Relation-D')
PLAN=(('dev400',800),('test800',1600))


def check_records(records,split):
    questions=[json.loads(s) for s in (shared.BASE/'data'/(split+'_questions.jsonl')).read_text().splitlines() if s.strip()]
    expected={(m,q['dataset'],q['id']):q['question'] for m in METHODS for q in questions}
    assert len(records)==len(expected) and {(r['method'],r['dataset'],r['id']) for r in records}==set(expected)
    for r in records:
        assert r['status']=='completed' and not r['error'] and not r['unknown_usage_calls']
        assert r['question']==expected[r['method'],r['dataset'],r['id']]
        assert len([c for c in r['calls'] if c['phase']=='response'])==9
        assert r['total_tokens']==sum(c['total_tokens'] for c in r['calls'])==r['prompt_tokens']+r['completion_tokens']
        for c in r['calls']:
            parameters=c['request_parameters'];control=c['phase']=='relation_controller'
            assert parameters['model']=='deepseek-flash' and parameters['extra_body']=={'thinking':{'type':'disabled'}} and 'seed' not in parameters
            assert parameters.get('response_format')==({'type':'json_object'} if control else None)
            assert parameters['max_tokens']==(512 if control else 256)
            assert c['usage_status']=='known' and c['prompt_tokens']<=c['input_limit'] and c['total_tokens']==c['prompt_tokens']+c['completion_tokens']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',type=Path,default=ROOT/'experiments/relation_deepseek_full_validation_20261102');args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    frozen=json.loads((BASE/'data_preflight.json').read_text())
    for split,_ in PLAN:assert hashlib.sha256((shared.BASE/'data'/(split+'_questions.jsonl')).read_bytes()).hexdigest()==frozen[split]['questions_sha256']
    probe=resources()
    if probe['gpu_free_mb']<4096 or probe['memory_available_gib']<90:
        shared.write(args.output_dir/'resource_preflight_blocked.json',dict(probe,runtime_initialized=False));return 75
    print(json.dumps({'stage':'loading_local_E5_FAISS','generation':'DeepSeek-Flash API; no Llama weights'}),flush=True)
    runtime=api.Runtime(control_limit=512,cache_path=BASE/'requests.sqlite',controller_json_mode=True,run_namespace='deepseek_full_v1_20261102')
    runtime.backend_amendment_path=BASE/'full_validation_contract.md'
    old_run,old_sources=shared.run_question,shared.source_files
    extra=['scripts/deepseek_relation_runtime.py','scripts/run_deepseek_relation_comparison.py','scripts/run_deepseek_full_validation.py','research/20261102/deepseek_full_validation/full_validation_contract.md','research/20261102/deepseek_full_validation/cost_plan.json','research/20261102/deepseek_full_validation/complete_paired_statistics.py']
    shared.run_question=api.run_question;shared.source_files=lambda:list(dict.fromkeys(old_sources()+extra));completed=[]
    try:
        shared.write(args.output_dir/'backend_contract.json',{'backend':'DeepSeek official API','identity':runtime.identity,'controller_decoding':runtime.controller_decoding,'methods':list(METHODS),'plan':PLAN,'source_sha256':shared.hashes(),'quality_gate_overridden_by_user_request':True,'labels_before_all_outputs_complete':False})
        for split,target in PLAN:
            directory=args.output_dir/('deepseek_full_v1_'+split)
            records,summary=shared.run_stage(runtime,split,METHODS,directory,False,16)
            if summary['errors']:
                shared.write(args.output_dir/'workflow_state.json',{'stage':'failed_'+split,'completed_stages':completed,'summary':summary});return 4
            assert summary['completed']==summary['target']==target
            check_records(records,split)
            completed.append({'split':split,'directory':str(directory),'summary':summary})
            shared.write(args.output_dir/'workflow_state.json',{'stage':split+'_complete','completed_stages':completed,'quality_scores_used_for_decisions':False})
        shared.write(args.output_dir/'workflow_state.json',{'stage':'all_outputs_complete_await_offline_evaluation','completed_stages':completed,'quality_scores_used_for_decisions':False})
        return 0
    finally:runtime.close();shared.run_question=old_run;shared.source_files=old_sources


if __name__=='__main__':raise SystemExit(main())
