"""Run only the 274 explicitly authorized unfinished method/question pairs."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib,json,sys,time
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT))
import scripts.run_deepseek_dev400_ablations as original
import scripts.deepseek_relation_runtime as api
from scripts.run_deepseek_relation_comparison import resources
from scripts.run_relation_validation import write
BASE=Path(__file__).resolve().parent
OUT=original.OUT/'resume2'
RUN=OUT/'dev400_resume2'
COMBINED=OUT/'combined_dev400'
MANIFEST=ROOT/'reports/20261103/DEEPSEEK_DEV400_ABLATIONS_UNFINISHED_MANIFEST.json'
QUESTIONS=original.shared.BASE/'data/dev400_questions.jsonl'
MANIFEST_SHA='bc54d2efa7845643b65628a64e43fc3f44f7550dc50dcec8bbfbf7159a2d129a'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def selected_pairs(manifest,questions):
    rows={(r['dataset'],r['id']):r for r in questions}
    completed={(r['method'],r['dataset'],r['id']) for r in manifest['complete_records_to_retain_by_reference']}
    unfinished=manifest['unfinished_pairs'];keys=[(r['method'],r['dataset'],r['id']) for r in unfinished]
    assert len(keys)==len(set(keys)) and not set(keys)&completed
    jobs=[]
    for item in unfinished:
        method=item['method'];assert method in original.METHODS
        row=rows[item['dataset'],item['id']]
        assert set(row)=={'dataset','id','question','split'} and hashlib.sha256(row['question'].encode()).hexdigest()==item['question_sha256']
        jobs.append((method,row,item))
    return jobs


def verify_inputs():
    original.verify_freeze()
    freeze=json.loads((BASE/'resume_freeze.json').read_text())
    for name,value in freeze['source_sha256'].items():assert sha(ROOT/name)==value,'Resume source changed: '+name
    for name,value in freeze['prior_attempt_files_sha256'].items():assert sha(ROOT/name)==value,'Prior attempt changed: '+name
    assert sha(MANIFEST)==MANIFEST_SHA
    manifest=json.loads(MANIFEST.read_text())
    assert len(manifest['complete_records_to_retain_by_reference'])==526 and len(manifest['unfinished_pairs'])==274
    for row in manifest['complete_records_to_retain_by_reference']+manifest['unfinished_pairs']:
        assert sha(ROOT/row['record_path'])==row['record_sha256'],'Original attempt record changed'
    rows=[json.loads(line) for line in QUESTIONS.read_text().splitlines() if line.strip()]
    jobs=selected_pairs(manifest,rows)
    assert sum(m=='DRAG-NoRetDebate' for m,_,_ in jobs)==259 and sum(m=='Relation-D-NoGate' for m,_,_ in jobs)==15
    return manifest,jobs


def run_pairs(runtime,jobs,directory):
    directory=Path(directory);assert not list(directory.glob('records/*/*.json'))
    records=[];started=time.monotonic();last=0
    def status():
        return {'completed':len(records),'target':len(jobs),'errors':sum(r['status']!='completed' for r in records),'physical_new_generation_calls':runtime.generation.physical_calls,'physical_new_generation_tokens':runtime.generation.physical_tokens,'physical_unknown_usage_calls':runtime.generation.physical_unknown_usage_calls,'physical_new_retrieval_queries':runtime.retrieval.physical_queries,'elapsed_seconds':time.monotonic()-started}
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures={pool.submit(api.run_question,method,row,runtime):(method,row,prior) for method,row,prior in jobs}
        for future in as_completed(futures):
            method,row,prior=futures[future];record=future.result()
            record.update(resume_attempt='resume2',previous_failed_record_path=prior['record_path'],previous_failed_record_sha256=prior['record_sha256'])
            write(directory/'records'/method/(row['dataset']+'_'+row['id']+'.json'),record);records.append(record)
            if time.monotonic()-last>5 or len(records)==len(jobs):
                write(directory/'progress.json',status());print(json.dumps(status()),flush=True);last=time.monotonic()
    summary=status();summary['status']='completed' if summary['errors']==0 else 'completed_with_errors'
    write(directory/'summary.json',summary)
    return records,summary


def make_combined(manifest,records):
    complete={(r['method'],r['dataset'],r['id']):r for r in records}
    assert len(complete)==274 and all(r['status']=='completed' for r in records)
    locations=[]
    for item in manifest['complete_records_to_retain_by_reference']:
        locations.append((item['method'],item['dataset'],item['id'],ROOT/item['record_path'],'initial_completed'))
    for key in sorted(complete):
        locations.append((*key,RUN/'records'/key[0]/(key[1]+'_'+key[2]+'.json'),'resume2_completed'))
    merged=[json.loads(path.read_text()) for _,_,_,path,_ in locations]
    original.check_records(merged);original.check_reference_prefixes(merged)
    assert len(locations)==800
    for method,dataset,qid,path,origin in locations:
        target=COMBINED/'records'/method/(dataset+'_'+qid+'.json');target.parent.mkdir(parents=True,exist_ok=True)
        assert not target.exists() and not target.is_symlink();target.symlink_to(path.resolve())
    contract=json.loads((original.OUT/'deepseek_dev400_ablations_v1/comparison_contract.json').read_text())
    contract['resume_provenance']={'initial_completed':526,'resume2_completed':274,'selection':'Only previously unfinished pairs selected; no answer-quality selection','old_failed_records_retained':True}
    write(COMBINED/'comparison_contract.json',contract)
    write(COMBINED/'record_provenance.json',[{'method':m,'dataset':d,'id':qid,'source':str(p),'source_sha256':sha(p),'origin':origin} for m,d,qid,p,origin in locations])
    write(OUT/'engineering_checks.json',{'complete_records':800,'retained_original_complete_records':526,'newly_completed_pairs':274,'original_attempt_files_unchanged':True,'exact_grid_nine_answers_budgets_and_gate_contract_valid':True,'same_initial_retrieval_and_NoGate_control':True,'combined_view':'Read-only file references; original records not overwritten'})


def main():
    manifest,jobs=verify_inputs();OUT.mkdir(parents=True,exist_ok=True)
    probe=resources()
    if probe['gpu_free_mb']<4096 or probe['memory_available_gib']<90:
        write(OUT/'resource_preflight_blocked.json',dict(probe,runtime_initialized=False));return 75
    assert not list(RUN.glob('records/*/*.json')),'No automatic replay of a formal resume attempt'
    write(OUT/'workflow_state.json',{'stage':'initializing_runtime','runtime_initialized':False,'target':274})
    runtime=api.Runtime(control_limit=512,cache_path=original.BASE/'requests.sqlite',controller_json_mode=True,run_namespace='deepseek_full_v1_20261102')
    try:
        expected=json.loads((original.REFERENCE/'comparison_contract.json').read_text())['inference_contract']
        assert runtime.identity==expected,'Frozen backend identity changed'
        write(OUT/'workflow_state.json',{'stage':'running_only_unfinished_274','runtime_initialized':True,'retained_complete_records':526})
        records,summary=run_pairs(runtime,jobs,RUN)
        if summary['errors']:
            write(OUT/'workflow_state.json',{'stage':'resume2_failed_needs_diagnosis','summary':summary,'no_automatic_retry':True});return 4
        verify_inputs();make_combined(manifest,records)
        write(OUT/'workflow_state.json',{'stage':'complete_800_outputs_await_offline_analysis','summary':summary,'combined_directory':str(COMBINED)})
        return 0
    finally:runtime.close()


if __name__=='__main__':raise SystemExit(main())
