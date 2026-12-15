"""New trajectories. Inputs are question-only. All labels stay out of this process."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import asyncio,threading,gzip,subprocess,os,json,sys,hashlib,time,inspect
from collections import Counter
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
OUT=ROOT/'experiments/drag_confirmation_20261215'
P=D.parent/'drag_paper_transfer'
sys.path.insert(0,str(P))
import panel as p
from run_transfer import base,policy,MODEL,sha,read
from scripts.matched_e2e_runtime import AsyncGeneration,BatchedRetriever,CorpusReader,RequestCache
from importlib.metadata import version
from transformers import AutoTokenizer
METHODS=['DRAG','rag','gen','Iter-RetGen','IRCoT','MAD']
def save(f,x):
    temp=f.with_suffix('.tmp')
    temp.write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    temp.replace(f)
def files():
    tracked=[P/'panel.py',P/'run_transfer.py',Path(policy.__file__),Path(base.__file__),Path(base.old.__file__),Path(base.slot.__file__),
             ROOT/'scripts/matched_e2e_runtime.py',ROOT/'scripts/run_cached_response_ablation.py',MODEL/'tokenizer.json',
             *[ROOT/'model'/n for n in ['prompt.py','utils.py','drag.py','response_control.py','mad.py']],
             Path(inspect.getfile(p.IRCOTPipeline)),Path(inspect.getfile(p.PromptTemplate)),
             *[D/n for n in ('run.py','protocol.md','freeze.py','selection.json','excluded_ids.json','questions.jsonl','engineering.jsonl','launch.sh','analysis_run.py')]]
    return {str(v):sha(v) for v in tracked}
def check():
    assert sha(Path(policy.__file__))=='eb44c74fb1d0184b3d17c34e3fecf999bcee258012a00ed89999ddb65d091811'
    assert sha(Path(base.__file__))=='de07959f806d2c6073984fd0713b4c78211c60144fba64df1785af5aa989304f'
    assert sha(P/'panel.py')=='89d1afe2d91fc3c7fa8be477e0ab79fd12eadedd55059974e84f1887b8f9f8a3'
    assert version('vllm')=='0.6.6.post1'
    q=list(map(json.loads,(D/'questions.jsonl').read_bytes().splitlines()))
    assert len(q)==1000 and all(set(r)=={'key','ds','question'} for r in q)
    assert not OUT.exists() and not (D/'seal.json').exists()
    info={'files':files(),'refs_sha':sha(D/'references.jsonl'),'targets':dict(Counter(r['ds'] for r in q if base.options(r['question']))),
       'estimated_jobs':len(q)*len(METHODS),'seed':2026121507}
    rt=p.Runtime(True)
    for m in METHODS:
        r=p.one(rt,q[0],m)
        assert r['calls'] and r['answer']
    print(info['targets']);save(D/'seal.json',info)
class Engine(AsyncGeneration):
    async def _initialize(self,model_path):
        from vllm import AsyncLLMEngine,AsyncEngineArgs,SamplingParams
        self.make=SamplingParams
        self.engine=AsyncLLMEngine.from_engine_args(AsyncEngineArgs(model=str(model_path),dtype='half',
            tensor_parallel_size=1,seed=2024,gpu_memory_utilization=.70,max_model_len=4352,max_num_seqs=48,
            max_num_batched_tokens=8192,enable_prefix_caching=True,enforce_eager=True,disable_log_requests=True,
            disable_custom_all_reduce=True,disable_log_stats=True))
    async def single(self,k,ids,stop,n,ab):
        params=self.make(temperature=0,top_p=1,seed=2024,max_tokens=n,
            allowed_token_ids=[32,33] if ab else None,
            stop=(list(stop)+['<|eot_id|>']) if stop else ['<|eot_id|>'],include_stop_str_in_output=bool(stop))
        async for x in self.engine.generate({'prompt_token_ids':ids},params,k):last=x
        z,=last.outputs
        assert list(last.prompt_token_ids)==ids
        if ab:assert z.text in ('A','B') and len(z.token_ids)==1
        v=dict(key=k,output=z.text,prompt_tokens=len(ids),completion_tokens=len(z.token_ids),
            total_tokens=len(ids)+len(z.token_ids),finish_reason=z.finish_reason)
        self.physical_calls+=1;self.physical_tokens+=v['total_tokens']
        return v
    def submit(self,ids,stop,n,ab):
        assert len(ids)<=4096 and n<=256
        k=sha(json.dumps([ids,stop,n,ab]).encode())
        with self.lock:
            if k not in self.pending:self.pending[k]=asyncio.run_coroutine_threadsafe(self.single(k,ids,stop,n,ab),self.loop)
            return self.pending[k]
class Runtime(p.Runtime):
    def __init__(self):
        super().__init__(True)
        assert [self.tok.encode(s,add_special_tokens=False) for s in 'AB']==[[32],[33]]
        self.g=Engine(MODEL,None,'confirm')
        self.reader=CorpusReader(ROOT/'wiki_corpus/wiki18_100w.jsonl',ROOT/'tmp/matched_e2e/wiki18_offsets.npy')
        self.ret=BatchedRetriever(ROOT/'models/e5-base-v2',ROOT/'wiki_corpus/e5_flat_inner.index',self.reader,
            RequestCache(OUT/'retrieval.sqlite'),'tg-confirm-20261215-v1')
        self.prompts={};self.promptlock=threading.Lock();self.local=threading.local()
    def request(self,s,confidence,stop,limit):
        assert not confidence
        ids=self.tok.encode(s)
        if len(ids)>4096:ids=ids[:2048]+ids[-2048:]
        self.local.last=s
        return self.ask(ids,stop,limit,False)
    def ask(self,ids,stop,n,ab):
        f=self.g.submit(ids,stop,n,ab)
        with self.promptlock:
            if f not in self.prompts:
                self.prompts[f]=True
                self.sink.write(json.dumps([sha(json.dumps([ids,stop,n,ab]).encode()),ids,stop,n,ab],separators=(',',':'))+'\n')
        return f
    def search(self,q):return self.ret.search(q)[0]
def work(rt,r,m):
    z=p.one(rt,r,m)
    if m=='DRAG':
        calls=z['calls'];e=calls[-9:]
        assert len(calls) in (12,15,18) and z['answer']==e[-1]['output']
        q=r['question'];contract=base.options(q)
        if contract:
            final=rt.local.last
            ids=rt.tok.encode(final)
            assert sha(json.dumps([ids,None,256,False]).encode())==e[-1]['key'],r['key']
            tr,o,ps=base.package(rt.tok,r['key'],q,contract,final,e)
            fs={k:rt.ask(ps[k],None,1,True) for k in ['T0','T1','M0','P0']}
            z.update(track=tr,orientation=o,opts=contract['options'],choices={k:f.result() for k,f in fs.items()})
    return z
def run():
    assert files()==read(D/'seal.json')['files']
    assert version('vllm')=='0.6.6.post1'
    assert not OUT.exists()
    gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True))
    ram=int(next(v.split()[1] for v in Path('/proc/meminfo').read_text().splitlines() if v.startswith('MemAvailable:')))
    if gpu<36000 or ram<94371840:raise SystemExit(75)
    OUT.mkdir();start=time.monotonic()
    rt=Runtime();receipt={'init_s':time.monotonic()-start,'api':0,'seal':sha(D/'seal.json'),'stages':{}}
    def stage(label,rows,methods):
        now=time.monotonic();p0=rt.g.physical_calls;t0=rt.g.physical_tokens;r0=rt.ret.physical_queries
        done=Counter();target=OUT/(label+'.jsonl')
        with target.open('x',encoding='utf8') as fp,ThreadPoolExecutor(max_workers=64) as pool:
            futures={pool.submit(work,rt,r,m):(r['key'],m) for r in rows for m in methods}
            for i,f in enumerate(as_completed(futures),1):
                key,m=futures[f]
                try:v=f.result()
                except Exception as exc:
                    save(OUT/'failure.json',dict(key=key,method=m,error=str(exc)[:420],kind=type(exc).__name__))
                    for task in futures:task.cancel()
                    raise
                fp.write(json.dumps(v,ensure_ascii=False)+'\n');fp.flush();done[m]+=1
                if i%10==0 or i==len(futures) or label=='engineering':
                    status=dict(stage=label,completed=i,total=len(futures),by_method=dict(done),physical=rt.g.physical_calls,
                             elapsed=round(time.monotonic()-now,2))
                    save(OUT/'progress.json',status);print(json.dumps(status),flush=True)
        receipt['stages'][label]=dict(counts=dict(done),sha=sha(target),seconds=time.monotonic()-now,
              physical=rt.g.physical_calls-p0,tokens=rt.g.physical_tokens-t0,retrieval=rt.ret.physical_queries-r0)
        save(OUT/'stage_receipt.json',receipt)
    try:
        with gzip.open(OUT/'prompts.jsonl.gz','xt',encoding='utf8',compresslevel=2) as sink:
            rt.sink=sink
            fmt=list(map(json.loads,(D/'engineering.jsonl').read_bytes().splitlines()))
            rows=list(map(json.loads,(D/'questions.jsonl').read_bytes().splitlines()))
            stage('engineering',fmt,METHODS)
            stage('original',rows,['DRAG'])
            stage('baselines',rows,METHODS[1:])
        receipt.update(seconds=time.monotonic()-start,prompts_sha=sha(OUT/'prompts.jsonl.gz'))
        save(OUT/'receipt.json',receipt)
    finally:
        rt.ret.close();rt.reader.close();rt.g.close()
if __name__=='__main__':{'check':check,'run':run}[sys.argv[1]]()
