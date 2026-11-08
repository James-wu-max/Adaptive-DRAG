"""Wait for approved idle-GPU resources, then launch one isolated frozen-Llama FORMAT/pilot run."""
from pathlib import Path
import datetime,json,os,subprocess,sys,time,fcntl,shutil
root=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');out=root/'experiments/relation_llama_guided_validation_20261101';out.mkdir(parents=True,exist_ok=True)
lock=(out/'launch.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
pid=os.getpid();(out/'queue.pid').write_text(str(pid)+'\n');env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
while True:
    while True:
     free=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip())
     mem={k:int(v.strip().split()[0]) for k,v in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())};available=mem['MemAvailable']/1024**2
     state={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backend':'Llama-3.1-8B-Instruct via local vLLM; no DeepSeek API calls','gpu_free_mb':free,'required_gpu_free_mb':36000,'memory_available_gib':round(available,1),'required_memory_available_gib':90,'status':'ready' if free>=36000 and available>=90 else 'waiting_resources','queue_pid':pid}
     t=out/'preflight.json.tmp';t.write_text(json.dumps(state,indent=2)+'\n');t.replace(out/'preflight.json')
     if state['status']=='ready':break
     time.sleep(5)
    command=['/public/home/25wumingwei/anaconda3/envs/drag/bin/python','scripts/run_relation_validation.py','--backend','llama','--phase','format-pilot','--control-limit','512','--fixed-control-limit','--guided-controller','--tag','llama_guided_v1','--workers','32','--output-dir',str(out)]
    rootctx=root
    state.update({'launched_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':command,'source_sha256':{name:__import__('hashlib').sha256((root/name).read_bytes()).hexdigest() for name in ['scripts/run_relation_validation.py','scripts/relation_llama_runtime.py','model/relation_mapped_drag.py']},'DeepSeekpilot_preserved_separate':True,'TEST800_started':False})
    (root/'research/20261101/relation_guided_resume/llama_launch.json').write_text(json.dumps(state,indent=2)+'\n')
    with (out/'run.log').open('ab',buffering=0) as log:
     p=subprocess.Popen(command,cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);(out/'run.pid').write_text(str(p.pid)+'\n')
     try:code=p.wait(timeout=24*3600)
     except subprocess.TimeoutExpired:os.killpg(p.pid,15);code=124
    (out/'queue_exit_code').write_text(str(code)+'\n')
    if code!=75:break
    blocked=out/'resource_preflight_blocked.json'
    tag=command[command.index('--tag')+1]
    if not blocked.exists() or json.loads(blocked.read_text()).get('model_initialized') is not False or list(out.glob(tag+'*/records')):
        raise RuntimeError('Resource exit75 cannot be resumed without proof that model initialization and formal records are absent')
    archive=out/'prelaunch_attempts'/('resource_blocked_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    archive.mkdir(parents=True)
    for name in ['queue.pid','run.pid','queue_exit_code','preflight.json','resource_preflight_blocked.json','run.log']:
        if (out/name).exists():shutil.copy2(out/name,archive/name)
    (archive/'recovery.json').write_text(json.dumps({'queue_pid':pid,'run_pid':p.pid,'exit_code':75,'tag':tag,'model_initialized':False,'action':'Same waiter returns to the five-second resource loop; no model retry.'},indent=2)+'\n')
    for name in ['run.pid','queue_exit_code','resource_preflight_blocked.json']:(out/name).unlink(missing_ok=True)
    time.sleep(5)
(out/'queue_exit_code').write_text(str(code)+'\n')
phase=out/'workflow_state.json'
if code==0 and phase.exists():
 result=json.loads(phase.read_text());stage=result.get('stage','unknown')
 destination=root/'research/20261101/relation_guided_resume';previous=json.loads((destination/'experiment_state.json').read_text())
 previous.update({'stage':stage,'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backend':'llama','pilot_tag':'llama_guided_v1','run_directory':str(out),'launcher_exit_code':code,'pilot_workflow_state':result,'DeepSeek_pilot_status':'archived separately; excluded from Llama results','TEST800_started':False})
 (destination/'experiment_state.json').write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
else:
 (root/'research/20261101/relation_guided_resume/experiment_state.json').write_text(json.dumps({'stage':'llama_format_or_pilot_failed','backend':'llama','run_directory':str(out),'launcher_exit_code':code,'TEST800_started':False},indent=2)+'\n')
