"""One resource waiter, a single formal attempt, then separate offline scoring."""
from pathlib import Path
import datetime,fcntl,json,os,signal,subprocess,time
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');BASE=ROOT/'research/20261104/retrieval_holdout_validation';OUT=ROOT/'experiments/retrieval_holdout_validation_20261104'
PYTHON='/public/home/25wumingwei/anaconda3/envs/drag/bin/python'
def save(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');tmp.replace(p)
def main():
    OUT.mkdir(parents=True,exist_ok=True);lock=(OUT/'queue.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'queue_exit_code').exists(),'Attempt already ended; do not retry automatically'
    (OUT/'queue.pid').write_text(str(os.getpid())+'\n');env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
    save(BASE/'experiment_state.json',{'stage':'waiting_resources','queue_pid':os.getpid(),'target':6400,'quality_not_evaluated':True})
    while True:
        while True:
            gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip());mem={k:int(v.strip().split()[0]) for k,v in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())};ram=mem['MemAvailable']/1024**2
            v={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'queue_pid':os.getpid(),'gpu_free_mb':gpu,'memory_available_gib':round(ram,2),'required_gpu_free_mb':4096,'required_ram_gib':90,'status':'ready' if gpu>=4096 and ram>=90 else 'waiting_resources'};save(OUT/'preflight.json',v)
            if v['status']=='ready':break
            time.sleep(5)
        with (OUT/'run.log').open('ab',buffering=0) as log:
            child=subprocess.Popen([PYTHON,'-u',str(BASE/'run_holdout.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);(OUT/'run.pid').write_text(str(child.pid)+'\n');save(BASE/'experiment_state.json',{'stage':'running_formal_holdout','queue_pid':os.getpid(),'run_pid':child.pid,'target':6400})
            try:code=child.wait(timeout=24*3600)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGTERM);code=124
        if code!=75:break
        blocked=OUT/'resource_preflight_blocked.json';assert blocked.exists() and json.loads(blocked.read_text()).get('runtime_initialized') is False
        assert not list((OUT/'predictions_and_calls').glob('records/*/*.json'));blocked.unlink();time.sleep(5)
    (OUT/'queue_exit_code').write_text(str(code)+'\n');save(BASE/'experiment_state.json',{'stage':'outputs_complete_await_offline_analysis' if code==0 else 'failed_needs_diagnosis','queue_exit_code':code,'no_automatic_retry':True})
    if code==0:
        with (OUT/'offline.log').open('ab',buffering=0) as log:
            result=subprocess.run([PYTHON,str(BASE/'complete_holdout.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
        state=json.loads((BASE/'experiment_state.json').read_text());state['offline_exit_code']=result.returncode
        if result.returncode:state['stage']='outputs_complete_offline_failed'
        save(BASE/'experiment_state.json',state)
    return code
if __name__=='__main__':raise SystemExit(main())
