"""One local-model resource waiter; model/format errors are never auto-retried."""
from pathlib import Path
import datetime,fcntl,json,os,signal,subprocess,time
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');BASE=ROOT/'research/20261105/llama_sampled_validation';OUT=ROOT/'experiments/retrieval_llama_sampled_validation_20261105'
PYTHON='/public/home/25wumingwei/anaconda3/envs/drag/bin/python'
def save(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');tmp.replace(p)
def main():
    OUT.mkdir(parents=True,exist_ok=True);lock=(OUT/'queue.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'queue_exit_code').exists(),'Completed/failed attempt exists; do not repeat'
    (OUT/'queue.pid').write_text(str(os.getpid())+'\n')
    env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0',TRANSFORMERS_OFFLINE='1',HF_HUB_OFFLINE='1',HF_DATASETS_OFFLINE='1',VLLM_NO_USAGE_STATS='1',DO_NOT_TRACK='1')
    while True:
        while True:
            gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip());mem={k:int(v.strip().split()[0]) for k,v in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())};ram=mem['MemAvailable']/1024**2
            v={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'queue_pid':os.getpid(),'GPU_free_MiB':gpu,'RAM_available_GiB':round(ram,2),'required_GPU_MiB':36000,'required_RAM_GiB':90,'status':'ready' if gpu>=36000 and ram>=90 else 'waiting_resources','backend':'local-Llama','DeepSeek_API_calls':0};save(OUT/'preflight.json',v);save(BASE/'experiment_state.json',dict(v,stage=v['status'],formal_target=3000))
            if v['status']=='ready':break
            time.sleep(5)
        with (OUT/'run.log').open('ab',buffering=0) as log:
            child=subprocess.Popen([PYTHON,'-u',str(BASE/'run_sampled.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);(OUT/'run.pid').write_text(str(child.pid)+'\n');save(BASE/'experiment_state.json',{'stage':'running_local_Llama_child','queue_pid':os.getpid(),'run_pid':child.pid,'formal_target':3000,'DeepSeek_API_calls':0})
            try:code=child.wait(timeout=24*3600)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGTERM);code=124
        if code!=75:break
        blocked=OUT/'resource_preflight_blocked.json';assert blocked.exists() and json.loads(blocked.read_text()).get('runtime_initialized') is False
        assert not list((OUT/'predictions_and_calls').glob('*/records/*/*.json'))
        save(OUT/'resource_wait_resume_receipt.json',{'last_child_pid':child.pid,'exit_code':75,'runtime_initialized':False,'new_model_records':0,'action':'same waiter resumes resource checks'});time.sleep(5)
    (OUT/'queue_exit_code').write_text(str(code)+'\n')
    if code:
        state=json.loads((BASE/'experiment_state.json').read_text());state.update(stage='failed_needs_diagnosis',exit_code=code,no_automatic_model_retry=True);save(BASE/'experiment_state.json',state);return code
    save(BASE/'experiment_state.json',{'stage':'all3000_formal_outputs_complete_await_offline','queue_exit_code':0,'DeepSeek_API_calls':0})
    with (OUT/'offline.log').open('ab',buffering=0) as log:result=subprocess.run([PYTHON,str(BASE/'analyze_sampled.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    state=json.loads((BASE/'experiment_state.json').read_text());state['offline_exit_code']=result.returncode
    if result.returncode:state['stage']='outputs_complete_offline_failed'
    save(BASE/'experiment_state.json',state);return 0
if __name__=='__main__':raise SystemExit(main())
