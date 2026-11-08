"""One new ordinary controller group on frozen DEV400; existing groups stay read-only."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import scripts.run_relation_validation as shared
import scripts.deepseek_relation_runtime as api
import scripts.deepseek_norelation_runtime as ordinary
from scripts.run_deepseek_relation_comparison import resources
BASE=ROOT/'research/20261104/norelation_validation'
OUT=ROOT/'experiments/norelation_dev400_20261104'
RUN=OUT/'norelation_records'
REFERENCE=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_freeze():
    freeze=json.loads((BASE/'launch_freeze.json').read_text())
    for name,value in {**freeze['source_sha256'],**freeze['reference_and_data_sha256']}.items():assert sha(ROOT/name)==value,'Frozen input changed: '+name
    return freeze


def check_records(records,question_path=None):
    questions=[json.loads(line) for line in Path(question_path or shared.BASE/'data/dev400_questions.jsonl').read_text().splitlines() if line.strip()]
    expected={(r['dataset'],r['id']):r['question'] for r in questions}
    assert len(records)==len(expected) and {(r['dataset'],r['id']) for r in records}==set(expected)
    for r in records:
        assert r['method']=='NoRelation' and r['status']=='completed' and not r['error'] and not r['unknown_usage_calls']
        assert r['question']==expected[r['dataset'],r['id']]
        answer=[c for c in r['calls'] if c['phase']=='response'];control=[c for c in r['calls'] if c['phase']=='norelation_controller']
        assert [(c['round'],c['role']) for c in answer]==[(i,role) for i in range(3) for role in ['proponent','opponent','judge']]
        assert len(control)<=4 and len(r['retrieval_events'])<=4 and r['output']['Coverage_Evidence_Tokens']<=900
        assert r['total_tokens']==sum(c['total_tokens'] for c in r['calls'])==r['prompt_tokens']+r['completion_tokens']
        for c in r['calls']:
            p=c['request_parameters'];is_control=c['phase']=='norelation_controller'
            assert p['model']=='deepseek-flash' and p['temperature']==0 and p['extra_body']=={'thinking':{'type':'disabled'}} and 'seed' not in p
            assert p['max_tokens']==(512 if is_control else 256) and p.get('response_format')==({'type':'json_object'} if is_control else None)
            assert c['usage_status']=='known' and c['prompt_tokens']<=c['input_limit'] and c['total_tokens']==c['prompt_tokens']+c['completion_tokens']
        for t in r['output']['NoRelation_Trace']:
            assert t['raw_input_tokens']<=3800 and t['evidence_tokens']<=900
            assert t['budget_mode']=='independent_sentence_units_no_group_protection'
            assert t['enough_accepted']==(t['enough_reported'] and not t['base_guard_reasons'])
            assert not {'frozen_plan','bindings','known_support_ids','gate_result'}&set(t)
        assert all(e['topk']==20 and len(e['selected'])<=3 for e in r['retrieval_events'])


def check_first_retrieval(records):
    for r in records:
        old=json.loads((REFERENCE/'records/Relation-D-NoGate'/(r['dataset']+'_'+r['id']+'.json')).read_text())
        a,b=r['retrieval_events'][0],old['retrieval_events'][0]
        assert a['query']==b['query']==r['question'] and a['key']==b['key'] and a['candidates']==b['candidates'] and a['selected']==b['selected']
        x=next(c for c in r['calls'] if c['phase']=='norelation_controller');y=next(c for c in old['calls'] if c['phase']=='relation_controller')
        assert x['key']!=y['key'] and x['sent_messages']!=y['sent_messages'],'New ordinary control must not reuse relation schema response'


def main():
    OUT.mkdir(parents=True,exist_ok=True);freeze=verify_freeze();probe=resources()
    if probe['gpu_free_mb']<4096 or probe['memory_available_gib']<90:
        shared.write(OUT/'resource_preflight_blocked.json',dict(probe,runtime_initialized=False));return 75
    assert not list(RUN.glob('records/*/*.json')),'Do not restart formal records automatically'
    shared.write(OUT/'workflow_state.json',{'stage':'initializing_runtime','runtime_initialized':False})
    runtime=api.Runtime(control_limit=512,cache_path=BASE/'requests.sqlite',controller_json_mode=True,run_namespace='deepseek_full_v1_20261102')
    previous_run,previous_sources=shared.run_question,shared.source_files
    try:
        expected=json.loads((REFERENCE/'comparison_contract.json').read_text())['inference_contract'];assert runtime.identity==expected
        runtime.backend_amendment_path=BASE/'protocol.md';shared.run_question=ordinary.run_question;shared.source_files=lambda:list(freeze['source_sha256'])
        shared.write(OUT/'workflow_state.json',{'stage':'running_NoRelation_DEV400','runtime_initialized':True})
        records,summary=shared.run_stage(runtime,'dev400',['NoRelation'],RUN,False,16)
        if summary['errors']:
            shared.write(OUT/'workflow_state.json',{'stage':'failed_needs_diagnosis','summary':summary,'no_automatic_retry':True});return 4
        assert summary['completed']==summary['target']==400
        check_records(records);check_first_retrieval(records);verify_freeze()
        shared.write(OUT/'engineering_checks.json',{'exact_DEV400_grid':True,'nine_original_answers':True,'same_frozen_backend':True,'same_initial_DenseTop20_RRFTop3':True,'ordinary_controller_schema_separate':True,'base_guards_and_budgets':True,'representation_and_dependency_processing_removed':True,'old_inputs_unchanged':True})
        shared.write(OUT/'workflow_state.json',{'stage':'all_400_outputs_complete_await_offline_analysis','summary':summary})
        return 0
    finally:runtime.close();shared.run_question=previous_run;shared.source_files=previous_sources


if __name__=='__main__':raise SystemExit(main())
