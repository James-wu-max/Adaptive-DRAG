"""Fixed additional baseline panel. Project MAD and DRAG, installed FlashRAG pipelines."""
from run_transfer import *
from concurrent.futures import Future, ThreadPoolExecutor,as_completed
from threading import Lock
import queue,math,copy,inspect
base.slot.configure()
from flashrag.pipeline import FLAREPipeline,IRCOTPipeline,IterativePipeline,SuRePipeline
from flashrag.prompt import PromptTemplate
from flashrag.dataset.dataset import Item
from model.mad import MultiAgentDebate
from model.drag import DebateAugmentedRAG
from model.prompt import single_agent_prompt_template,standard_rag_prompt_template
from model.utils import single_agent_pred_parse
from scripts.matched_e2e_runtime import RequestCache,CorpusReader,BatchedRetriever
from transformers import AutoTokenizer
METHODS=['MAD','IRCoT','Iter-RetGen','FLARE','SuRe']
N=32
def files():
    return {str(f):sha(f) for f in [Path(__file__),D/'panel.md',D/'panel.sh',D/'panel_inputs.json',D/'freeze.json',ROOT/'model/mad.py',ROOT/'model/drag.py',ROOT/'scripts/matched_e2e_runtime.py',Path(inspect.getfile(FLAREPipeline)),Path(inspect.getfile(SuRePipeline)),Path(inspect.getfile(PromptTemplate))]}
def select():
    rows=read(D/'sample.json')
    pop=[json.loads(a) for a in (ROOT/'dataset/PopQA/dev.jsonl').read_bytes().splitlines()]
    rows.extend(dict(ds='PopQA',key='PopQA/'+r['id'],question=r['question']) for r in pop)
    keep=[]
    for ds in ['HotpotQA','2wiki','PopQA']:
        group=sorted([x for x in rows if x['ds']==ds],key=lambda x:sha(('2026121506|'+x['key']).encode()))
        keep += [{k:x[k] for k in ['key','ds','question']} for x in group[:N]]
    assert len(keep)==len(set(x['key'] for x in keep))==3*N
    save('panel_inputs.json',keep)
    save('panel_freeze.json',files())

class One(list):
    @property
    def question(self):return [self[0].question]
    @property
    def retrieval_result(self):return [self[0].retrieval_result]
    def update_output(self,k,vs):
        assert len(vs)==1
        self[0].update_output(k,vs[0])
class Adapter:
    def __init__(self,runtime):
        self.rt=runtime;self.tokenizer=runtime.tok
        self.calls=[];self.searches=[]
    def search(self,q):
        docs=self.rt.search(q)
        self.searches.append([q,[str(x['id']) for x in docs]])
        return [dict(z) for z in docs]
    def batch_search(self,qs,return_score=False):
        hits=[self.search(q) for q in qs]
        return (hits,[[z['score'] for z in docs] for docs in hits]) if return_score else hits
    def generate(self,prompts,return_scores=False,stop=None,max_new_tokens=256,**extra):
        if isinstance(prompts,str):prompts=[prompts]
        assert not extra,extra
        futures=[self.rt.request(s,return_scores,stop,max_new_tokens) for s in prompts]
        out=[v.result() for v in futures];self.calls.extend(out)
        text=[x['output'] for x in out]
        return (text,[x['scores'] for x in out]) if return_scores else text

class Runtime:
    def __init__(self,dry):
        self.dry=dry;self.pending={};self.lock=Lock();self.q=queue.Queue();self.phys=0
        self.tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
        self.cfg=dict(framework='vllm',generator_max_input_len=4096,generator_model_path=str(MODEL),device='cuda',
             save_dir=str(D),save_metric_score=False,save_intermediate_data=False,metrics=[],save_retrieval_cache=False,llm_retry_limit=1)
        self.tmpl=PromptTemplate(self.cfg)
        self.gen=single_agent_prompt_template['PopQA'](self.cfg)
        self.rag=standard_rag_prompt_template['PopQA'](self.cfg)
        self.proto={}
        dummy=Adapter(self)
        for k,cls in [('FLARE',FLAREPipeline),('SuRe',SuRePipeline),('IRCoT',IRCOTPipeline),('Iter-RetGen',IterativePipeline)]:
            kwargs=dict(generator=dummy,retriever=dummy)
            if k=='IRCoT':kwargs.update(max_iter=3)
            if k=='Iter-RetGen':kwargs.update(prompt_template=self.rag,iter_num=3)
            self.proto[k]=cls(dict(self.cfg,dataset_name='2wiki'),**kwargs)
        if dry:return
        from vllm import LLM,SamplingParams
        self.params=SamplingParams
        self.llm=LLM(model=str(MODEL),trust_remote_code=False,dtype='half',seed=2024,enforce_eager=True,max_model_len=4352,
          max_num_seqs=32,max_num_batched_tokens=8192,gpu_memory_utilization=.60,enable_prefix_caching=True)
        reader=CorpusReader(ROOT/'wiki_corpus/wiki18_100w.jsonl',ROOT/'tmp/matched_e2e/wiki18_offsets.npy')
        self.ret=BatchedRetriever(ROOT/'models/e5-base-v2',ROOT/'wiki_corpus/e5_flat_inner.index',reader,RequestCache(D/'panel_retrieval.sqlite'),'panel2026121506')
        self.initial={}
        for x in read(D/'panel_inputs.json'):
            if x['ds']=='PopQA':continue
            path=OLD/'predictions_and_calls/formal1000/records/DRAG-NoRetDebate'/(x['key'].replace('/','_')+'.json')
            event=read(path)['retrieval_events'][0]
            assert event['query']==x['question'] and len(event['selected'])==3
            self.initial[x['question']]=event['selected']
    def search(self,q):
        if self.dry:return [dict(id=str(i),score=1.,contents='A\nExample text about A.') for i in range(3)]
        if q in self.initial:return self.initial[q]
        return self.ret.search(q)[0]
    def request(self,s,confidence,stop,limit):
        ids=self.tok.encode(s)
        assert len(ids)<=4096,len(ids)
        key=sha(json.dumps([ids,confidence,stop,limit]).encode())
        with self.lock:
            if key in self.pending:return self.pending[key]
            f=Future();self.pending[key]=f
            if self.dry:
                text='(a) Fox, (b) Owl' if 'provide two correct' in s else 'So the answer is: Fox.'
                f.set_result(dict(output=text,scores=[.1]*50,finish_reason='stop',prompt_tokens=len(ids),completion_tokens=6,total_tokens=len(ids)+6,key=key))
            else:self.q.put((f,key,ids,confidence,stop,limit))
            return f
    def generate_batch(self):
        try:batch=[self.q.get(timeout=.15)]
        except queue.Empty:return
        deadline=time.monotonic()+.08
        while len(batch)<128:
            try:batch.append(self.q.get(timeout=max(.0001,deadline-time.monotonic())))
            except queue.Empty:break
        try:
            params=[self.params(temperature=0,top_p=1,seed=2024,max_tokens=n,logprobs=1 if c else None,
                stop=list(stop)+['<|eot_id|>'] if stop else ['<|eot_id|>'],include_stop_str_in_output=bool(stop)) for _,_,_,c,stop,n in batch]
            raw=self.llm.generate([{'prompt_token_ids':x[2]} for x in batch],params,use_tqdm=False)
            for (f,key,ids,c,stop,n),g in zip(batch,raw,strict=True):
                assert list(g.prompt_token_ids)==ids
                z,=g.outputs
                scores=[math.exp(t[ix].logprob) for t,ix in zip(z.logprobs,z.token_ids)] if c else []
                f.set_result(dict(key=key,output=z.text,finish_reason=z.finish_reason,prompt_tokens=len(ids),completion_tokens=len(z.token_ids),
                   total_tokens=len(ids)+len(z.token_ids),scores=scores))
            self.phys+=len(batch)
        except BaseException as exc:
            for f,*_ in batch:
                if not f.done():f.set_exception(exc)
            raise

def one(rt,row,k):
    ds=row['ds'];q=row['question'];adapter=Adapter(rt)
    dataset=One([Item(dict(id=row['key'],question=q))]);it=dataset[0]
    cfg=dict(rt.cfg,dataset_name=ds)
    data={}
    if k in ('MAD','DRAG'):
        cls=MultiAgentDebate if k=='MAD' else DebateAugmentedRAG
        pipeline=cls(cfg,prompt_template=rt.tmpl,generator=adapter,retriever=adapter)
        pipeline.run(dataset,do_eval=False)
        if k=='DRAG':
            data['moderator_context']=it.output['AnswerStage_Moderator_Round0_InputPrompt']
            assert it.output['LLM_Call_Count']==len(adapter.calls)
    elif k in ('gen','rag'):
        query=rt.gen.get_string(question=q) if k=='gen' else rt.rag.get_string(question=q,retrieval_result=adapter.search(q))
        it.update_output('pred',adapter.generate(query)[0])
        single_agent_pred_parse(dataset)
    else:
        pipeline=copy.copy(rt.proto[k]);pipeline.config=cfg;pipeline.generator=adapter;pipeline.retriever=adapter
        if k=='Iter-RetGen':pipeline.run(dataset,do_eval=False,pred_process_fun=single_agent_pred_parse)
        else:pipeline.run(dataset,do_eval=False)
    return {**row,'method':k,'answer':it.pred,'calls':adapter.calls,'searches':adapter.searches,**data}

def main(test=False):
    assert read(D/'panel_freeze.json')==files()
    rows=read(D/'panel_inputs.json')
    if test:
        rt=Runtime(True)
        for k in METHODS+['gen','rag','DRAG']:
            r=one(rt,rows[0],k)
            print(k,len(r['calls']),len(r['searches']),repr(r['answer'])[:80])
        return
    assert not (D/'panel_raw.jsonl').exists()
    started=time.monotonic();rt=Runtime(False)
    tasks=[(r,k) for r in rows for k in (METHODS if r['ds']!='PopQA' else ['gen','rag','DRAG'])]
    pool=ThreadPoolExecutor(max_workers=96)
    fut={pool.submit(one,rt,r,k):(r,k) for r,k in tasks}
    count=0
    with (D/'panel_raw.jsonl').open('x',encoding='utf8') as out:
        while fut:
            rt.generate_batch()
            done=[x for x in fut if x.done()]
            for f in done:
                row,k=fut.pop(f)
                try:v=f.result()
                except Exception as e:
                    v=dict(**row,method=k,error=type(e).__name__+': '+str(e)[:240])
                    print('FAILED',row['key'],k,v['error'],flush=True)
                out.write(json.dumps(v,ensure_ascii=False)+'\n');count+=1
            if done:out.flush();print('complete',count,len(tasks),'physical',rt.phys,'time',round(time.monotonic()-started,1),flush=True)
    pool.shutdown();rt.ret.close();rt.ret.reader.close()
    save('panel_receipt.json',dict(n=count,sha=sha(D/'panel_raw.jsonl'),seconds=time.monotonic()-started,model_calls=rt.phys,live_queries=rt.ret.physical_queries))
if __name__=='__main__':
    if sys.argv[1]=='prepare':select();main(True)
    else:main()
