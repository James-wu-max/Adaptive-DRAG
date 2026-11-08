"""One resource waiter; never restart a formal model/API run."""
from pathlib import Path
import datetime,fcntl,json,os,signal,subprocess,time
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG')
BASE=ROOT/'research/20261103/dev400_ablations'
OUT=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103'
PYTHON='/public/home/25wumingwei/anaconda3/envs/drag/bin/python'


def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');tmp.replace(path)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    lock=(OUT/'queue.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'queue_exit_code').exists(),'Queue already finished; inspect before another run'
    (OUT/'queue.pid').write_text(str(os.getpid())+'\n')
    save(BASE/'experiment_state.json',{'stage':'waiting_resources','queue_pid':os.getpid(),'methods':['DRAG-NoRetDebate','Relation-D-NoGate'],'formal_model_requests_started':False})
    env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
    while True:
        while True:
            free=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip())
            mem={k:int(v.strip().split()[0]) for k,v in (s.split(':',1) for s in Path('/proc/meminfo').read_text().splitlines())};ram=mem['MemAvailable']/1024**2
            state={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'queue_pid':os.getpid(),'gpu_free_mb':free,'memory_available_gib':round(ram,2),'required_gpu_free_mb':4096,'required_ram_gib':90,'backend':'DeepSeek API; local E5/FAISS only','status':'ready' if free>=4096 and ram>=90 else 'waiting_resources'}
            save(OUT/'preflight.json',state)
            if state['status']=='ready':break
            time.sleep(5)
        with (OUT/'run.log').open('ab',buffering=0) as log:
            child=subprocess.Popen([PYTHON,'-u','scripts/run_deepseek_dev400_ablations.py'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            (OUT/'run.pid').write_text(str(child.pid)+'\n')
            try:code=child.wait(timeout=24*3600)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid,signal.SIGTERM);code=124
        if code!=75:break
        blocked=OUT/'resource_preflight_blocked.json'
        assert blocked.exists() and json.loads(blocked.read_text()).get('runtime_initialized') is False
        assert not list(OUT.glob('*/records/*/*.json')),'No resource retry after formal records'
        blocked.unlink();time.sleep(5)
    (OUT/'queue_exit_code').write_text(str(code)+'\n')
    save(BASE/'experiment_state.json',{'stage':'offline_analysis' if code==0 else 'failed_needs_diagnosis','queue_exit_code':code,'no_automatic_retry':True,'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    if code==0:
        with (OUT/'offline.log').open('ab',buffering=0) as log:
            result=subprocess.run([PYTHON,str(BASE/'complete_ablations.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
        state=json.loads((BASE/'experiment_state.json').read_text())
        state.update({'stage':'complete_await_review_and_local_copy' if result.returncode==0 else 'outputs_complete_offline_analysis_failed','queue_exit_code':code,'offline_exit_code':result.returncode,'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
        save(BASE/'experiment_state.json',state)
    return code


if __name__=='__main__':raise SystemExit(main())
