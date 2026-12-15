"""Reproduce DRAG's direct-generation and standard RAG prompts on matched archived inputs."""
import json,hashlib,sys,os,time,subprocess,sqlite3,re,collections,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[2];sys.path.insert(0,str(ROOT))
PREV=D.parent/'drag_joint_validation'
FACT=D.parent/'drag_target_factorial'
OLD=ROOT/'reports/20261105/llama_sampled_validation'
STR=next((ROOT/'experiment_archive/original_drag_500_20260720_200013/runs').glob('Strategy*/intermediate_data.json'))
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
base=load('priorbase',FACT/'run.py')
policy=load('priorpolicy',PREV/'replay.py')
read,sha,MODEL=base.read,base.sha,base.MODEL
def save(n,x):
    with (D/n).open('x',encoding='utf8') as h:json.dump(x,h,ensure_ascii=False)
def freeze():
    return {str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),D/'protocol.md',D/'launch.sh',PREV/'replay.py',FACT/'run.py',ROOT/'model/prompt.py',ROOT/'model/utils.py',ROOT/'model/response_control.py',ROOT/'scripts/run_cached_response_ablation.py',D/'jobs.json',D/'sample.json',D/'preflight.json',MODEL/'tokenizer.json',Path(base.old.__file__),Path(base.slot.__file__)]}
def source():
    reg=read(OLD/'predictions_and_calls_sha256.json')
    for x in read(FACT/'records.json'):
        if x['batch']!='full1000':continue
        rel='predictions_and_calls/formal1000/records/DRAG-NoRetDebate/'+x['key'].replace('/','_')+'.json'
        rec=policy.read(OLD/rel,reg[rel]);e,=rec['retrieval_events']
        assert e['query']==x['question'] and rec['question']==x['question']
        yield x['ds'],x['key'].split('/')[1],rec['question'],e['selected'],x['archive'],x['sha'],None,None
    for ds in ['NQ','MuSiQue','TriviaQA']:
        patt='ecad_'+ds+'_500_block*' if ds!='TriviaQA' else 's2g_drag_paper_benchmarks_100x2_20261018'
        for block in sorted((ROOT/'experiments').glob(patt)):
            c=read(block/'comparison_contract.json')['runtime']
            assert c['seed']==2024 and c['temperature']==0 and c['topk']==3 and c['max_new_tokens']==256 and 'Llama-3.1-8B-Instruct' in c['model']['path']
            db=sqlite3.connect('file:'+str(block/'requests.sqlite')+'?mode=ro',uri=True)
            for f in sorted((block/'records/Original_DRAG').glob(ds+'_*.json')):
                v=read(f);evt=v['search_events'][0];q=v['question']
                assert evt['query']==q and v['status']=='completed'
                docs=json.loads(db.execute('select value from requests where key=?',(evt['key'],)).fetchone()[0])
                if 'selected_indices' in evt:assert [int(x['id']) for x in docs]==evt['selected_indices']
                yield ds,v['id'],q,docs,f.relative_to(ROOT).as_posix(),sha(f),v,None
            db.close()
    h=sha(STR)
    for i,v in enumerate(read(STR)):
        prompt=v['output']['QueryStage_Proponent Agent 0_Round0_InputPrompt']
        txt=prompt.partition('Retrieved Content: ')[2].partition('<|eot_id|>')[0].strip()
        assert v['question'] in prompt
        yield 'StrategyQA',v['id'],v['question'],txt,STR.relative_to(ROOT).as_posix(),h,v,i
def prepare():
    base.slot.configure()
    from model.prompt import single_agent_prompt_template,standard_rag_prompt_template
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
    cfg={'framework':'vllm','generator_max_input_len':4096,'generator_model_path':str(MODEL)}
    templates={(s,k):tpl[s](cfg) for s in ['HotpotQA','StrategyQA'] for k,tpl in [('gen',single_agent_prompt_template),('rag',standard_rag_prompt_template)]}
    jobs=[];rows=[];aux=[];n=collections.Counter();choice=collections.Counter()
    for ds,idx,q,docs,file,h,v,num in source():
        key=ds+'/'+idx
        sample=dict(ds=ds,key=key,question=q,path=file,sha=h,num=num,options=None)
        kind='StrategyQA' if ds=='StrategyQA' else 'HotpotQA'
        if isinstance(docs,str):
            assert docs and all('Doc '+str(i)+'(Title:' in docs for i in range(1,4)),key
            ref=docs+'\n'
        else:
            assert len(docs)==3,key
            ref=templates[kind,'rag'].format_reference(docs)
        sample['reference_sha']=sha(ref.encode())
        for k in ['gen','rag']:
            t=templates[kind,k]
            raw=t.get_string(question=q,formatted_reference=ref if k=='rag' else '')
            ids=tok.encode(raw,add_special_tokens=True)
            assert len(ids)<=4096
            jobs.append([key,k,ids])
        if ds in ('NQ','MuSiQue','TriviaQA'):
            z=base.options(q)
            if z:
                e,_=policy.split(v)
                txt=v['output']['AnswerStage_Moderator_Round2_InputPrompt']
                tr,o,ps=base.package(tok,key,q,z,txt,e)
                sample.update(options=z['options'],orientation=o,track=tr)
                for m in ['T0','M0','T1','M1']:aux.append([key,m,ps[m]])
                choice[ds]+=1
        rows.append(sample);n[ds]+=1
    assert dict(n)==dict(HotpotQA=500,**{'2wiki':500},NQ=500,MuSiQue=500,TriviaQA=100,StrategyQA=500)
    assert len(set(x['key'] for x in rows))==len(rows)
    letters=[tok.encode(a,add_special_tokens=False)[0] for a in 'AB']
    jobs=aux+jobs
    pre=dict(counts=dict(n),choice=dict(choice),jobs=len(jobs),letters=letters,max_input=max(len(x[2]) for x in jobs))
    save('jobs.json',jobs);save('sample.json',rows);save('preflight.json',pre);save('freeze.json',freeze());print(pre)
def run():
    base.slot.configure()
    assert read(D/'freeze.json')==freeze()
    gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True))
    ram=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
    if gpu<36000 or ram<94371840:raise SystemExit(75)
    from vllm import LLM,SamplingParams
    jobs=read(D/'jobs.json');t0=time.monotonic()
    llm=LLM(model=str(MODEL),trust_remote_code=False,dtype='half',seed=2024,enforce_eager=True,max_model_len=4352,
            max_num_seqs=32,max_num_batched_tokens=8192,gpu_memory_utilization=.62,enable_prefix_caching=True)
    start=time.monotonic()
    free=SamplingParams(temperature=0,top_p=1,seed=2024,max_tokens=256)
    binary=SamplingParams(temperature=0,top_p=1,seed=2024,max_tokens=1,allowed_token_ids=read(D/'preflight.json')['letters'])
    with (D/'generations.jsonl').open('x',encoding='utf8') as f:
        for i in range(0,len(jobs),128):
            batch=jobs[i:i+128]
            out=llm.generate([{'prompt_token_ids':x[2]} for x in batch],[free if x[1] in ('gen','rag') else binary for x in batch],use_tqdm=False)
            for (key,k,ids),g in zip(batch,out,strict=True):
                assert list(g.prompt_token_ids)==ids
                z,=g.outputs
                if k not in ('gen','rag'):assert z.text in ('A','B')
                f.write(json.dumps(dict(key=key,method=k,prompt_sha=sha(json.dumps(ids).encode()),raw=z.text,finish=z.finish_reason,io=[len(ids),len(z.token_ids)]),ensure_ascii=False)+'\n')
            f.flush()
            print(min(i+128,len(jobs)),len(jobs),round(time.monotonic()-start,1),flush=True)
    save('generation_receipt.json',dict(n=len(jobs),freeze=sha(D/'freeze.json'),sha=sha(D/'generations.jsonl'),init=start-t0,seconds=time.monotonic()-start))
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
