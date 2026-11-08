"""Matched DeepSeek Full/Relation-D comparison; Llama entrypoint stays Llama-only."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import scripts.run_relation_validation as shared
import scripts.deepseek_relation_runtime as api
BASE=ROOT/'research/20261101/deepseek_comparison'
METHODS=('DRAG-Full','Relation-D')


def resources():
    free=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip())
    values={k:int(v.strip().split()[0]) for k,v in (s.split(':',1) for s in Path('/proc/meminfo').read_text().splitlines())}
    return {'gpu_free_mb':free,'memory_available_gib':values['MemAvailable']/1024**2}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--split',choices=['pilot80','dev400'],default='pilot80');parser.add_argument('--output-dir',type=Path,default=ROOT/'experiments/relation_deepseek_comparison_20261101');args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    probe=resources()
    if probe['gpu_free_mb']<4096 or probe['memory_available_gib']<90:
        shared.write(args.output_dir/'resource_preflight_blocked.json',dict(probe,runtime_initialized=False));return 75
    print(json.dumps({'stage':'loading_DeepSeek_tokenizer_and_local_E5_FAISS','generation_backend':'deepseek-flash API'}),flush=True)
    runtime=api.Runtime(control_limit=512,cache_path=BASE/'requests.sqlite',controller_json_mode=True,run_namespace='deepseek_matched_v1_20261101')
    runtime.backend_amendment_path=BASE/'protocol_deepseek_comparison.md'
    old_run,old_sources=shared.run_question,shared.source_files
    extra=['scripts/deepseek_relation_runtime.py','scripts/run_deepseek_relation_comparison.py','research/20261101/deepseek_comparison/protocol_deepseek_comparison.md','research/20261101/deepseek_comparison/cost_plan.json']
    shared.run_question=api.run_question;shared.source_files=lambda:list(dict.fromkeys(old_sources()+extra))
    try:
        shared.write(args.output_dir/'backend_contract.json',{'backend':'DeepSeek official API','runtime_identity':runtime.identity,'cache_path':str(BASE/'requests.sqlite'),'controller_decoding':runtime.controller_decoding,'methods':list(METHODS),'split':args.split,'source_sha256':shared.hashes()})
        records,summary=shared.run_stage(runtime,'format20',['Relation-D'],args.output_dir/'deepseek_v1_format512',True,16)
        health=shared.format_health(records);shared.write(args.output_dir/'deepseek_v1_format512/format_health.json',health)
        failed=health['unhandled_errors'] or health['accepted_invalid_pointer_events'] or health['raw_input_over_cap'] or health['evidence_over_budget'] or health['systematic_length_issue'] or health['systematic_schema_issue']
        if len(records)!=20 or failed:
            shared.write(args.output_dir/'workflow_state.json',{'stage':'format_failed','health':health});return 2
        records,summary=shared.run_stage(runtime,'format8',METHODS,args.output_dir/'deepseek_v1_format8',False,16)
        if summary['errors']:
            shared.write(args.output_dir/'workflow_state.json',{'stage':'end_to_end_format_failed','summary':summary});return 3
        directory=args.output_dir/('deepseek_v1_'+args.split)
        records,summary=shared.run_stage(runtime,args.split,METHODS,directory,False,16)
        shared.write(args.output_dir/'workflow_state.json',{'stage':'comparison_complete_await_analysis','split':args.split,'comparison_dir':str(directory),'methods':list(METHODS),'summary':summary})
        return 0 if not summary['errors'] else 4
    finally:
        runtime.close();shared.run_question=old_run;shared.source_files=old_sources


if __name__=='__main__':raise SystemExit(main())
