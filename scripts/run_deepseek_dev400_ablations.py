"""Add only two frozen DEV400 ablations; original Full/D records are read-only."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import scripts.run_relation_validation as shared
import scripts.deepseek_relation_runtime as api
from scripts.run_deepseek_relation_comparison import resources
BASE=ROOT/'research/20261103/dev400_ablations'
OUT=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103'
REFERENCE=ROOT/'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400'
METHODS=('DRAG-NoRetDebate','Relation-D-NoGate')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_freeze():
    freeze=json.loads((BASE/'launch_freeze.json').read_text())
    for name,value in freeze['source_sha256'].items():assert sha(ROOT/name)==value,'Frozen source changed: '+name
    for name,value in freeze['reference_and_data_sha256'].items():assert sha(ROOT/name)==value,'Reference/data changed: '+name
    return freeze


def check_records(records,question_path=None):
    rows=[json.loads(line) for line in Path(question_path or shared.BASE/'data/dev400_questions.jsonl').read_text().splitlines() if line.strip()]
    expected={(m,r['dataset'],r['id']):r['question'] for m in METHODS for r in rows}
    assert len(records)==len(expected) and {(r['method'],r['dataset'],r['id']) for r in records}==set(expected)
    for r in records:
        assert r['status']=='completed' and not r['error'] and not r['unknown_usage_calls']
        assert r['question']==expected[r['method'],r['dataset'],r['id']]
        answers=[c for c in r['calls'] if c['phase']=='response']
        assert [(c['round'],c['role']) for c in answers]==[(i,role) for i in range(3) for role in ('proponent','opponent','judge')]
        assert r['total_tokens']==sum(c['total_tokens'] for c in r['calls'])==r['prompt_tokens']+r['completion_tokens']
        for c in r['calls']:
            p=c['request_parameters'];control=c['phase']=='relation_controller'
            assert p['model']=='deepseek-flash' and p['extra_body']=={'thinking':{'type':'disabled'}} and p['temperature']==0 and 'seed' not in p
            assert p.get('response_format')==({'type':'json_object'} if control else None)
            assert p['max_tokens']==(512 if control else 256)
            assert c['usage_status']=='known' and c['prompt_tokens']<=c['input_limit'] and c['total_tokens']==c['prompt_tokens']+c['completion_tokens']
        if r['method']=='DRAG-NoRetDebate':
            assert len(r['calls'])==9 and len(r['retrieval_events'])==1
            e=r['retrieval_events'][0];assert e['query']==r['question'] and e['topk']==3
        else:
            assert len(r['retrieval_events'])<=4 and len(r['calls'])<=13 and r['output']['Coverage_Evidence_Tokens']<=900
            for t in r['output']['Relation_Trace']:
                assert not t['relation_gate_enabled'] and not t['gate_active'] and not t['gate_veto'] and not t['deterministic_regroup_success']
                assert t['raw_input_tokens']<=3800 and t['evidence_tokens']<=900
                assert t['enough_accepted']==(t['enough_reported'] and not t['base_guard_reasons'])


def check_reference_prefixes(records):
    for r in records:
        method='DRAG-Full' if r['method']=='DRAG-NoRetDebate' else 'Relation-D'
        old=json.loads((REFERENCE/'records'/method/(r['dataset']+'_'+r['id']+'.json')).read_text())
        a,b=r['retrieval_events'][0],old['retrieval_events'][0]
        assert a['query']==b['query']==r['question'] and a['key']==b['key']
        assert a['candidates']==b['candidates'] and a['selected']==b['selected']
        if r['method']=='Relation-D-NoGate':
            x=next(c for c in r['calls'] if c['phase']=='relation_controller')
            y=next(c for c in old['calls'] if c['phase']=='relation_controller')
            assert x['key']==y['key'] and x['output']==y['output'] and x['sent_messages']==y['sent_messages']
            assert x['local_cache_hit']


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    freeze=verify_freeze();probe=resources()
    if probe['gpu_free_mb']<4096 or probe['memory_available_gib']<90:
        shared.write(OUT/'resource_preflight_blocked.json',dict(probe,runtime_initialized=False));return 75
    directory=OUT/'deepseek_dev400_ablations_v1'
    assert not list(directory.glob('records/*/*.json')),'Formal records exist; do not automatically restart'
    shared.write(OUT/'workflow_state.json',{'stage':'initializing_runtime','runtime_initialized':False})
    runtime=api.Runtime(control_limit=512,cache_path=BASE/'requests.sqlite',controller_json_mode=True,run_namespace='deepseek_full_v1_20261102')
    old_run,old_sources=shared.run_question,shared.source_files
    try:
        original=json.loads((REFERENCE/'comparison_contract.json').read_text())
        assert runtime.identity==original['inference_contract'],'Frozen backend identity changed'
        runtime.backend_amendment_path=BASE/'contract.md'
        shared.run_question=api.run_question;shared.source_files=lambda:list(freeze['source_sha256'])
        shared.write(OUT/'workflow_state.json',{'stage':'running_dev400','runtime_initialized':True,'methods':list(METHODS)})
        records,summary=shared.run_stage(runtime,'dev400',METHODS,directory,False,16)
        if summary['errors']:
            shared.write(OUT/'workflow_state.json',{'stage':'engineering_failure','summary':summary,'no_automatic_retry':True});return 4
        assert summary['completed']==summary['target']==800
        check_records(records);check_reference_prefixes(records);verify_freeze()
        shared.write(OUT/'engineering_checks.json',{'records':800,'methods':list(METHODS),'nine_answers_per_question':True,'exact_grid_and_frozen_sources':True,'NoRet_original_query_DenseTop3_no_controls':True,'NoGate_only_new_gate_disabled':True,'initial_candidates_and_NoGate_control_identical_to_frozen_reference':True,'all_tokens_and_budgets_valid':True})
        shared.write(OUT/'workflow_state.json',{'stage':'all_outputs_complete_await_offline_analysis','summary':summary})
        return 0
    finally:
        runtime.close();shared.run_question=old_run;shared.source_files=old_sources


if __name__=='__main__':raise SystemExit(main())
