"""Frozen retrieval, new answer-stage interactions. See protocol.md."""
from pathlib import Path
import asyncio,sys,threading,json,hashlib,gzip,os,time,re,math,random,subprocess
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from importlib.metadata import version
D=Path(__file__).resolve().parent
ROOT=D.parents[2];OLD=ROOT/'reports/20261215/drag_order_stop_final'
SRC=ROOT/'experiments/drag_order_stop_final_20261215'
OUT=ROOT/'experiments/drag_competitive_20261216'
MODEL=ROOT/'models/Llama-3.1-8B-Instruct'
sys.path.insert(0,str(ROOT))
from scripts.matched_e2e_runtime import AsyncGeneration
from scripts.run_cached_response_ablation import normalize_hotpot_text as norm
from model.response_control import extract_answer
from transformers import AutoTokenizer
SEED=2026121601
DATA=['HotpotQA','2wiki']
METHODS=['FreeMAD','DRIFT','LASE']
EOT='<|eot_id|>'
SEP='\nAgents responses:\n'
def sha(x):return hashlib.sha256(x.read_bytes() if isinstance(x,Path) else x).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,v):
    tmp=p.with_suffix('.writing')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8');tmp.replace(p)
def signature():
    return {str(f):sha(f) for f in [Path(__file__),D/'launch.sh',D/'protocol.md',D/'score.py',D/'inputs.jsonl',
            SRC/'receipt.json',OLD/'questions.jsonl',ROOT/'scripts/run_cached_response_ablation.py',
            ROOT/'model/response_control.py',MODEL/'tokenizer.json']}
def prepare():
    assert not OUT.exists() and not (D/'freeze.json').exists()
    assert version('vllm')=='0.6.6.post1'
    assert sha(SRC/'original.jsonl')=='333cc2311e4c0a1c7161419ebf7d822619d8154f19981ccdafae25fa6cb1ee30'
    assert sha(SRC/'prompts.jsonl.gz')=='1268310130186e1704dd4075805985dd0dbacc025fb30a207d1e0e13be3078fe'
    rr=read(SRC/'receipt.json')
    assert sha(SRC/'engineering.jsonl')==rr['stages']['engineering']['sha']
    qs={x['key']:x['question'] for x in map(json.loads,(OLD/'questions.jsonl').read_bytes().splitlines()) if x['ds'] in DATA}
    tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
    rows=[];wanted=set()
    for stage in ['engineering','original']:
        for v in map(json.loads,(SRC/(stage+'.jsonl')).read_bytes().splitlines()):
            if v['method']!='DRAG' or v['ds'] not in DATA:continue
            key=v['key'];e=v['calls'][-9:];rt=v['calls'][:-9]
            if stage=='original':assert qs[key]==v['question']
            assert len(e)==9 and v['answer']==e[-1]['output']
            ctx=v['moderator_context'].partition('<|start_header_id|>user<|end_header_id|>')[2].partition(SEP)[0].strip()
            assert 'Retrieved Content:' in ctx and v['question'].strip() in ctx
            wanted.update(x['key'] for x in e[-3:])
            rows.append(dict(stage=stage,key=key,ds=v['ds'],question=v['question'],context=ctx,original=e,
                             retrieval_tokens=sum(r['total_tokens'] for r in rt),retrieval_calls=len(rt)))
    prompts={}
    with gzip.open(SRC/'prompts.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            k,ids,stop,limit,ab=json.loads(line)
            if k not in wanted:continue
            assert sha(json.dumps([ids,stop,limit,ab]).encode())==k
            txt=tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            prompts[k]=txt
    assert wanted==set(prompts)
    assert len(rows)==len({v['key'] for v in rows})==1004
    assert set(x['key'] for x in rows if x['stage']=='original')==set(qs)
    with (D/'inputs.jsonl').open('x',encoding='utf8') as f:
        for x in rows:
            x['r3_prompts']=[prompts[e['key']] for e in x['original'][-3:]]
            for z in x['r3_prompts']:assert EOT in z and z.rpartition(EOT)[2].startswith('<|start_header_id|>assistant')
            assert SEP in x['r3_prompts'][2]
            x['context_sha']=sha(x['context'].encode())
            f.write(json.dumps(x,ensure_ascii=False)+'\n')
    meta=dict(files=signature(),n=len(qs),seed=SEED,by_ds=dict(Counter(x['ds'] for x in rows if x['stage']=='original')))
    put(D/'freeze.json',meta);print(meta['by_ds'])
class Probe:
    """Collect full distribution entropy before greedy selection, without changing logits."""
    def __init__(self):self.steps=[]
    def __call__(self,past,logits):
        import torch
        v=torch.log_softmax(logits.float(),dim=-1)
        self.steps.append(torch.stack([v.max(),-torch.nansum(v.exp()*v)]))
        return logits
class Generator(AsyncGeneration):
    async def _initialize(self,model_path):
        from vllm import AsyncLLMEngine,AsyncEngineArgs,SamplingParams
        self.params=SamplingParams
        self.engine=AsyncLLMEngine.from_engine_args(AsyncEngineArgs(model=str(model_path),dtype='half',
            tensor_parallel_size=1,seed=2024,gpu_memory_utilization=.70,max_model_len=4352,max_num_seqs=48,
            max_num_batched_tokens=8192,enable_prefix_caching=True,enforce_eager=True,disable_log_stats=True,
            disable_custom_all_reduce=True,disable_log_requests=True))
    async def generate(self,k,ids,probe):
        obj=Probe() if probe else None
        params=self.params(temperature=0,top_p=1,seed=2024,max_tokens=256,stop=[EOT],
              logits_processors=[obj] if probe else None)
        async for v in self.engine.generate({'prompt_token_ids':ids},params,k):last=v
        z,=last.outputs;assert list(last.prompt_token_ids)==ids
        a=dict(key=k,output=z.text,prompt_tokens=len(ids),completion_tokens=len(z.token_ids),finish_reason=z.finish_reason)
        a['total_tokens']=a['prompt_tokens']+a['completion_tokens']
        if probe:
            import torch
            assert len(obj.steps)==len(z.token_ids) and len(obj.steps)>0,(len(obj.steps),len(z.token_ids))
            measures=torch.stack(obj.steps).detach().cpu().tolist()
            assert all(math.isfinite(p) and math.isfinite(h) for p,h in measures)
            a['token_ids']=list(z.token_ids);a['logp_entropy']=measures
        self.physical_calls+=1;self.physical_tokens+=a['total_tokens']
        return a
    def ask(self,ids,probe=False):
        if len(ids)>4096:raise ValueError(('overlong input',len(ids)))
        key=sha(json.dumps([ids,probe]).encode())
        with self.lock:
            if key not in self.pending:
                self.sink.write(json.dumps([key,ids,probe],separators=(',',':'))+'\n')
                self.pending[key]=asyncio.run_coroutine_threadsafe(self.generate(key,ids,probe),self.loop)
        return self.pending[key].result()
def normalized_answer(raw):
    matches=list(re.finditer(r'(?i)(?:the\s+)?answer\s+is\s*:\s*([^\n]+)',raw))
    if matches:
        m=matches[-1];s=m[1].strip()[:500];begin=m.start(1)
    else:
        s=raw.strip();begin=raw.find(s)
        if len(s.split())>15 or '\n' in s:return '',None
    s=s.rstrip('.').strip()
    if not s:return '',None
    return s,(begin,begin+len(s))
def valid(a):
    return bool(norm(a)) and norm(a) not in ('unknown','unable to determine','not enough information','insufficient information','not provided','not specified','cannot determine')
def winner(scores,surface,key):
    viable=[n for n in scores if n in surface and valid(surface[n])]
    if not viable:return '',0
    best=max(scores[n] for n in viable)
    ties=sorted(n for n in viable if scores[n]==best)
    return surface[random.Random(str(SEED)+'|'+key).choice(ties)],len(ties)
def aggregate(rounds,key):
    scores=defaultdict(float);last={};surface={};votes=[]
    for j,aa in enumerate(rounds):
        count=Counter()
        for i,a in enumerate(aa):
            n=norm(a) if valid(a) else ''
            if n:
                count[n]+=1;surface.setdefault(n,a)
            if j==0:scores[n]+=20
            elif n==last[i]:scores[n]+=20/(j+1)
            else:
                if last[i] in scores:scores[last[i]]-=25/(j+1)
                scores[n]+=30/(j+1)
            last[i]=n
        votes.append(winner(count,surface,key)[0])
    pred,ties=winner(scores,surface,key)
    return dict(answer=pred,ties=ties,votes=votes,ballots=rounds,scores=dict(scores))
ROLE=['Read as a fact checker.','Read as an entity and relation analyst.','Read as a careful question-answering specialist.','Read as a skeptical reviewer.']
FORMAT=" State a brief rationale and finish on a separate line with 'The answer is: ' followed by the shortest exact answer. Keep your entire response under 130 words."
ANTI="""Do not adopt the majority merely because it agrees. Restate your reasoning and initial conclusion, identify specific errors in peers' steps, check your own reasoning for the same mistakes and decide whether a revision is justified. The correct answer may be absent from all proposals. If the others cannot be verified, retain your own conclusion. Reason independently, do not copy their analysis."""
JUDGE="""Please act as an impartial judge and evaluate the quality of the responses provided by two AI assistants to the user question displayed below. You should choose the assistant that follows the user's instructions and answers the user's question better. Your evaluation should consider factors such as helpfulness, relevance, accuracy, depth, creativity, and level of detail. Avoid any position biases. Do not allow the length of responses to influence your evaluation. Do not favor certain names. Please directly output your final verdict by strictly following this format: "[[A]]" if assistant A is better, "[[B]]" if assistant B is better."""
FEED="""The current discussion is going badly. Based on the others' contributions, give constructive feedback about how to improve the discussion habits. Be concise so that the other discussion participants can find a better solution. Consider task compliance, lack of progress or redundancy, poor collaboration, excessive criticism or agreement, overanalysis, knowledge gaps, hallucinated facts, improper citations, logical or linguistic errors. Give actionable feedback, not a new final answer."""
def run_one(g,r,method):
    t=g.tokenizer;ev=[]
    def submit(ids,tag,probe=False):
        z=dict(g.ask(ids,probe),tag=tag);ev.append(z);return z
    def ask(system,user,tag,probe=False):
        ids=t.apply_chat_template([dict(role='system',content=system),dict(role='user',content=user)],
             tokenize=True,add_generation_prompt=True,date_string='26 Jul 2024')
        return submit(ids,tag,probe)
    key=r['key'];ctx=r['context'];q=r['question']
    result=dict(key=key,method=method,events=ev,archive_calls=[],context_sha=r['context_sha'])
    if method=='FreeMAD':
        first=[ask(role+' Solve the question using the supplied documents. Treat irrelevant passages cautiously.'+FORMAT,ctx,'initial'+str(i))['output'] for i,role in enumerate(ROLE)]
        revisions=[]
        for i,role in enumerate(ROLE):
            peers='\n'.join('Agent '+str(j+1)+': '+v for j,v in enumerate(first) if j!=i)
            msg=ctx+'\nYour prior response:\n'+first[i]+'\nOther agents:\n'+peers+'\n'+ANTI
            revisions.append(ask(role+FORMAT,msg,'review'+str(i))['output'])
        votes=[[normalized_answer(a)[0] for a in group] for group in (first,revisions)]
        result.update(aggregate(votes,key));return result
    if method=='DRIFT':
        e=r['original'];a=e[2]['output'];b=e[5]['output']
        pair='[User Question]\n'+q+"\n[The Start of Assistant A's Answer]\n"+a+"\n[The End of Assistant A's Answer]\n[The Start of Assistant B's Answer]\n"+b+"\n[The End of Assistant B's Answer]"
        j=ask(JUDGE,pair,'judge')['output'];m=re.search(r'\[\[\s*([AB])\s*\]\]',j)
        verdict=m[1] if m else '?'
        trigger=verdict=='A' and norm(a)!=norm(b)
        result.update(verdict=verdict,trigger=trigger,archive_calls=[x['key'] for x in e[:6 if trigger else 9]])
        if not trigger:result['answer']=base_answer(e[-1]['output'],r['ds']);return result
        fb=ask(FEED,pair,'feedback')['output']
        speeches=[]
        for i,tag in enumerate(['pro','opp']):
            prefix,sep,tail=r['r3_prompts'][i].rpartition(EOT)
            st=prefix+'\nDiscussion feedback for the next response:\n'+fb+sep+tail
            speeches.append(submit(t.encode(st,add_special_tokens=False),tag)['output'])
        prefix=r['r3_prompts'][2].partition(SEP)[0]
        tail=r['r3_prompts'][2].rpartition(EOT)[2]
        st=prefix+SEP+'Proponent Agent 0: '+speeches[0]+'\nOpponent Agent 0: '+speeches[1]+'\n'+EOT+tail
        result['answer']=base_answer(submit(t.encode(st,add_special_tokens=False),'moderator')['output'],r['ds']);return result
    assert method=='LASE'
    lead='You are the lead problem solver. Solve the question step by step using the supplied documents. Check that each key fact is about the right entity.'+FORMAT
    replies=[];signals=[];messages=[]
    for i in range(4):
        if i:
            sysmsg=['You are a critical reviewer. Challenge unsupported assumptions and weak steps. Do not invent errors or give the final answer.',
                'You are a helpful collaborator. Provide hints and alternative perspectives. Do not solve the problem directly or give the final answer.',
                'You are a senior expert consultant. Explain the critical insight the solver may be missing. Do not provide the final answer.'][i-1]
            peer=ask(sysmsg+' Keep feedback concise.',ctx+'\nCurrent attempt:\n'+replies[-1]['output']+'\n'+'\n'.join(messages),'peer'+str(i))['output']
            messages.append(['Critique: ','Hint: ','Expert guidance: '][i-1]+peer)
        user=ctx if not i else ctx+'\nPrevious attempt:\n'+replies[-1]['output']+'\n'+'\n'.join(messages)+'\nReconsider and give your own final answer.'
        z=ask(lead,user,'leader'+str(i),True);replies.append(z)
        answer,span=normalized_answer(z['output'])
        sig=confidence(t,z,answer,span);signals.append(sig)
        if not sig['uncertain']:break
    result.update(answer=answer,solo=normalized_answer(replies[0]['output'])[0],signals=signals,level=len(signals)-1)
    return result
def base_answer(raw,ds):
    return extract_answer(raw,ds) if raw.strip() else ''
def confidence(t,z,a,span):
    uncertain=dict(uncertain=True,unusable=True,answer=a)
    if not span or not valid(a) or z['finish_reason']!='stop':return uncertain
    ids=z['token_ids']
    dec=t.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
    if z['output'] not in dec:return uncertain
    off=dec.index(z['output'])
    def boundary(pos):
        lo,hi=0,len(ids)
        while lo<hi:
            mid=(lo+hi)//2
            if len(t.decode(ids[:mid],skip_special_tokens=True,clean_up_tokenization_spaces=False))<pos:lo=mid+1
            else:hi=mid
        return lo
    lo=boundary(off+span[0]+1)-1;hi=boundary(off+span[1])
    sel=z['logp_entropy'][lo:hi]
    if not sel or lo<0:return uncertain
    p=math.exp(min(v[0] for v in sel));h=max(v[1] for v in sel)
    return dict(uncertain=p<.8 or h>.5,unusable=False,answer=a,start=lo,end=hi,p_min=p,h_max=h)
def main():
    assert version('vllm')=='0.6.6.post1'
    assert signature()==read(D/'freeze.json')['files']
    assert not OUT.exists()
    gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True))
    ram=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
    if gpu<36000 or ram<94371840:raise SystemExit(75)
    OUT.mkdir()
    t=time.monotonic();g=Generator(MODEL,None,'competitive-v1')
    receipt=dict(freeze=sha(D/'freeze.json'),init=time.monotonic()-t,api=0,new_retrieval=0,stages={})
    rows=list(map(json.loads,(D/'inputs.jsonl').read_bytes().splitlines()))
    try:
        with gzip.open(OUT/'prompts.jsonl.gz','xt',encoding='utf8',compresslevel=2) as sink:
            g.sink=sink
            for stage,n in [('engineering',4),('original',1000)]:
                cases=[x for x in rows if x['stage']==stage];assert len(cases)==n
                cases.sort(key=lambda r:sha(('schedule|'+str(SEED)+r['key']).encode()))
                start=time.monotonic()
                done=Counter();p=g.physical_calls;tokens=g.physical_tokens
                path=OUT/(stage+'.jsonl')
                with path.open('x',encoding='utf8') as fp,ThreadPoolExecutor(max_workers=72) as pool:
                    jobs={pool.submit(run_one,g,x,m):(x['key'],m) for x in cases for m in METHODS}
                    for i,f in enumerate(as_completed(jobs),1):
                        k,m=jobs[f]
                        try:v=f.result()
                        except Exception as exc:
                            put(OUT/'failure.json',dict(key=k,method=m,kind=type(exc).__name__,error=str(exc)[:360]))
                            for other in jobs:other.cancel()
                            raise
                        assert v['key']==k and v['method']==m
                        fp.write(json.dumps(v,ensure_ascii=False)+'\n');fp.flush()
                        done[m]+=1
                        if i%20==0 or i==len(jobs) or stage=='engineering':
                            st=dict(stage=stage,done=i,target=len(jobs),by_method=dict(done),physical=g.physical_calls,
                                    tokens=g.physical_tokens,seconds=round(time.monotonic()-start,1))
                            put(OUT/'progress.json',st);print(st,flush=True)
                assert done=={k:n for k in METHODS}
                if stage=='engineering':
                    # Verify interfaces only. No quality scores.
                    vv=list(map(json.loads,path.read_bytes().splitlines()))
                    assert all(len(x['events'])==8 for x in vv if x['method']=='FreeMAD')
                    assert any(not z['unusable'] for x in vv if x['method']=='LASE' for z in x['signals'])
                    assert any(x['verdict']!='?' for x in vv if x['method']=='DRIFT')
                receipt['stages'][stage]=dict(n=len(jobs),sha=sha(path),physical=g.physical_calls-p,tokens=g.physical_tokens-tokens,seconds=time.monotonic()-start)
                put(OUT/'stage_receipt.json',receipt)
        receipt.update(seconds=time.monotonic()-t,prompts_sha=sha(OUT/'prompts.jsonl.gz'))
        put(OUT/'receipt.json',receipt)
    finally:g.close()
if __name__=='__main__':{'prepare':prepare,'run':main}[sys.argv[1]]()
