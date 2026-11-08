"""Own-process resource wait and one-shot launch for DeepSeek format+pilot."""
from pathlib import Path
import argparse,datetime,fcntl,json,os,signal,subprocess,time
ROOT=Path('.').resolve();BASE=ROOT/'research/20261030/relation_validation';OUT=ROOT/'experiments/relation_deepseek_validation_20261030'
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_suffix(path.suffix+'.tmp');temp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n');temp.replace(path)
def main():
 OUT.mkdir(exist_ok=True);lock=(OUT/'queue.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 pid=os.getpid();(OUT/'queue.pid').write_text(str(pid)+'\n')
 env=dict(os.environ,OMP_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',MKL_NUM_THREADS='8',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
 while True:
  gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip());mem={k:int(v.strip().split()[0]) for k,v in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())};ram=mem['MemAvailable']/1024**2
  ready=gpu>=4096 and ram>=90
  save(OUT/'preflight.json',{'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backend':'official DeepSeek API; only E5 encoder uses local CUDA','gpu_free_mb':gpu,'required_gpu_free_mb':4096,'available_ram_gib':ram,'required_ram_gib':90,'status':'ready' if ready else 'waiting_resources','queue_pid':pid})
  if ready:break
  time.sleep(5)
 command=['/public/home/25wumingwei/anaconda3/envs/drag/bin/python','-u','scripts/run_relation_validation.py','--backend','deepseek','--phase','format-pilot','--tag','v1','--workers','32','--output-dir',str(OUT)]
 save(BASE/'launch_state.json',{'started_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backend':'deepseek-flash non-thinking','stage':'format_then_pilot','command':command,'queue_pid':pid,'no_test_outputs_viewed':True})
 with (OUT/'run.log').open('ab',buffering=0) as log:
  p=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True);(OUT/'run.pid').write_text(str(p.pid)+'\n')
  try:code=p.wait(timeout=24*3600)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGTERM);code=124
 (OUT/'queue_exit_code').write_text(str(code)+'\n')
 if code==0:
  state=json.loads((OUT/'workflow_state.json').read_text());pilot=state['pilot_dir']
  analysis=subprocess.run(['/public/home/25wumingwei/anaconda3/envs/drag/bin/python','scripts/evaluate_relation_validation.py','--run-dir',pilot,'--split','pilot80'],cwd=ROOT,env=env,capture_output=True,text=True)
  (OUT/'pilot_analysis.log').write_text(analysis.stdout+'\n'+analysis.stderr)
  save(BASE/'experiment_state.json',{'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':'pilot_complete_needs_mechanism_review' if analysis.returncode==0 else 'pilot_analysis_failed','backend':'deepseek-flash','pilot_dir':pilot,'analysis_exit_code':analysis.returncode,'next':'Review complete pilot and mechanism; at most one attributed revision, then fullDEV only if appropriate. Do not launchTEST before DEV admission.'})
 else:save(BASE/'experiment_state.json',{'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':'format_or_pilot_failed','exit_code':code,'backend':'deepseek-flash','next':'Diagnose recorded failure; no automatic model-loop retries and no test launch.'})
 return code
if __name__=='__main__':raise SystemExit(main())
