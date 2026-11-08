"""One resource waiter for the authorized two-method official DeepSeek run."""
from pathlib import Path
import datetime,fcntl,json,os,signal,subprocess,time
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');BASE=ROOT/'research/20261101/deepseek_comparison';OUT=ROOT/'experiments/relation_deepseek_comparison_20261101'
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');tmp.replace(path)
OUT.mkdir(exist_ok=True);lock=(OUT/'queue.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);pid=os.getpid();(OUT/'queue.pid').write_text(str(pid)+'\n')
env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
while True:
 while True:
  free=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip());values={k:int(v.strip().split()[0]) for k,v in (s.split(':',1) for s in Path('/proc/meminfo').read_text().splitlines())};ram=values['MemAvailable']/1024**2
  state={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backend':'official DeepSeek-Flash API; local E5/FAISS only','gpu_free_mb':free,'memory_available_gib':round(ram,1),'required_gpu_free_mb':4096,'required_ram_gib':90,'queue_pid':pid,'status':'ready' if free>=4096 and ram>=90 else 'waiting_resources'};save(OUT/'preflight.json',state)
  if state['status']=='ready':break
  time.sleep(5)
 command=['/public/home/25wumingwei/anaconda3/envs/drag/bin/python','-u','scripts/run_deepseek_relation_comparison.py','--split','pilot80','--output-dir',str(OUT)]
 with (OUT/'run.log').open('ab',buffering=0) as log:
  child=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);(OUT/'run.pid').write_text(str(child.pid)+'\n')
  try:code=child.wait(timeout=24*3600)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGTERM);code=124
 if code!=75:break
 blocked=OUT/'resource_preflight_blocked.json'
 if not blocked.exists() or json.loads(blocked.read_text()).get('runtime_initialized') is not False or list(OUT.glob('deepseek_v1*/records')):raise RuntimeError('Resource wait cannot resume after runtime initialization/records')
 archive=OUT/'prelaunch_attempts'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');archive.mkdir(parents=True)
 for name in ['resource_preflight_blocked.json','preflight.json','run.pid']:
  if (OUT/name).exists():(archive/name).write_bytes((OUT/name).read_bytes())
 (OUT/'run.pid').unlink(missing_ok=True);blocked.unlink();time.sleep(5)
(OUT/'queue_exit_code').write_text(str(code)+'\n')
state=json.loads((BASE/'experiment_state.json').read_text());state.update({'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'queue_exit_code':code})
if code==0:
 workflow=json.loads((OUT/'workflow_state.json').read_text());directory=workflow['comparison_dir']
 result=subprocess.run(['/public/home/25wumingwei/anaconda3/envs/drag/bin/python','scripts/evaluate_relation_validation.py','--run-dir',directory,'--split','pilot80'],cwd=ROOT,env=env,capture_output=True,text=True);(OUT/'offline_analysis.log').write_text(result.stdout+'\n'+result.stderr)
 state.update({'stage':'comparison_complete_await_review' if result.returncode==0 else 'offline_analysis_failed','comparison_dir':directory,'analysis_exit_code':result.returncode})
else:state.update({'stage':'experiment_failed_needs_diagnosis','no_automatic_retry':True})
save(BASE/'experiment_state.json',state)
