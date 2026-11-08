"""One resource waiter for the user-authorized ordinary-controller DEV400 group."""
from pathlib import Path
import datetime,fcntl,json,os,signal,subprocess,time
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG')
BASE=ROOT/'research/20261104/norelation_validation'
OUT=ROOT/'experiments/norelation_dev400_20261104'
PYTHON='/public/home/25wumingwei/anaconda3/envs/drag/bin/python'


def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');tmp.replace(path)


def main():
    OUT.mkdir(parents=True,exist_ok=True);lock=(OUT/'queue.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'queue_exit_code').exists(),'An attempt already ended; do not automatically retry'
    (OUT/'queue.pid').write_text(str(os.getpid())+'\n');env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
    save(BASE/'experiment_state.json',{'stage':'waiting_resources','queue_pid':os.getpid(),'new_group':'NoRelation','target':400,'human_review_confirmed_count':0})
    while True:
        while True:
            free=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip());mem={k:int(v.strip().split()[0]) for k,v in (s.split(':',1) for s in Path('/proc/meminfo').read_text().splitlines())};ram=mem['MemAvailable']/1024**2
            state={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'queue_pid':os.getpid(),'gpu_free_mb':free,'memory_available_gib':round(ram,2),'required_gpu_free_mb':4096,'required_ram_gib':90,'status':'ready' if free>=4096 and ram>=90 else 'waiting_resources'};save(OUT/'preflight.json',state)
            if state['status']=='ready':break
            time.sleep(5)
        save(BASE/'experiment_state.json',{'stage':'running_NoRelation_child','queue_pid':os.getpid(),'target':400})
        with (OUT/'run.log').open('ab',buffering=0) as log:
            child=subprocess.Popen([PYTHON,'-u','scripts/run_norelation_dev400.py'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);(OUT/'run.pid').write_text(str(child.pid)+'\n')
            try:code=child.wait(timeout=24*3600)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGTERM);code=124
        if code!=75:break
        p=OUT/'resource_preflight_blocked.json';assert p.exists() and json.loads(p.read_text()).get('runtime_initialized') is False
        assert not list((OUT/'norelation_records').glob('records/*/*.json'));p.unlink();time.sleep(5)
    (OUT/'queue_exit_code').write_text(str(code)+'\n');save(BASE/'experiment_state.json',{'stage':'outputs_complete_wait_offline_analysis' if code==0 else 'failed_needs_diagnosis','queue_exit_code':code,'no_automatic_retry':True})
    if code==0 and (BASE/'complete_norelation.py').exists():
        with (OUT/'offline.log').open('ab',buffering=0) as log:
            result=subprocess.run([PYTHON,str(BASE/'complete_norelation.py')],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
        state=json.loads((BASE/'experiment_state.json').read_text());state.update(offline_exit_code=result.returncode)
        if result.returncode:state['stage']='outputs_complete_offline_analysis_failed'
        save(BASE/'experiment_state.json',state)
    return code


if __name__=='__main__':raise SystemExit(main())
