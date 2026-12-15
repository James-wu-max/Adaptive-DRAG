"""DRAG paired candidate and drift audit, same frozen trajectories."""
from pathlib import Path
import os, sys, re, json, time, hashlib, importlib.util, subprocess
from collections import Counter
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
sys.path.insert(0,str(ROOT))
MODEL=ROOT/'models/Llama-3.1-8B-Instruct'
from scripts.run_cached_response_ablation import normalize_hotpot_text as norm
from model.response_control import extract_answer
def load(rel):
    spec=importlib.util.spec_from_file_location('helper',ROOT/rel)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m
old=load('reports/20261205/drag_answer_projection_replay/replay.py')
slot=load('reports/20261205/drag_answer_slot_pilot/run.py')
sha,read=old.sha,old.read
def save(n,x):
    with (D/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False)
def seal():
    return {str(f.relative_to(ROOT)):sha(f) for f in [Path(__file__),Path(old.__file__),Path(slot.__file__),
       ROOT/'model/response_control.py',ROOT/'scripts/run_cached_response_ablation.py',MODEL/'tokenizer.json',
       *[D/x for x in ['launch.sh','protocol.md','score.py','records.json','jobs.json','preflight.json']]]}
def contained(name,text):
    return bool(name) and ' '+old.norm(name)+' ' in ' '+old.norm(text)+' '
def options(q):
    z=slot.contract(q)
    if not z or re.match(r'(?i)^(what is the year|which date|what year|what date)',q):return
    a,b=z['options']
    if re.match(r'(?i)^species ',a) or not norm(a) or not norm(b) or norm(a)==norm(b):return
    return z
def trace(z,body,e):
    opts=z['options']
    task=z['criterion_text'].lower()
    pat=next((s for k,s in [('died|death',r'died|death|passed away'),('born|younger|older',r'born|birth'),
        ('released|came out|published|created|made',r'release|came out|published|created|made')] if re.search(k,task)),r'\d')
    texts=old.docs(body)
    chunks=[('Doc'+str(i+1),title,t) for i,(title,t) in enumerate(texts)]
    chunks += [('R'+str(i//3+1)+('-pro' if i%3==0 else '-opp'),'',c['output']) for i,c in enumerate(e) if i%3<2]
    out=[]
    for j,name in enumerate(opts):
        other=opts[1-j]
        bridge=old.edges(texts,name) if 'director' in task else {}
        director=bridge['directors'][0] if bridge.get('status')=='single_director' else ''
        candidates=[]
        for source,title,t in chunks:
            for line in re.split(r'(?<=[.!?])\s+(?=[A-Z"])|\n+',t):
                s=line.strip()
                if not 12<=len(s)<=325 or contained(other,s):continue
                subject=name if contained(name,s) or old.norm(name)==old.norm(title) else director if director and (contained(director,s) or old.norm(director)==old.norm(title)) else ''
                if not subject:continue
                attr=bool(re.search(pat,s,re.I));num=bool(re.search(r'\b\d{3,4}\b',s))
                if not (attr or num or 'direct' in s.lower()):continue
                weight=4*attr+2*num+int(contained(subject,s))+int('direct' in s.lower())
                candidates.append((weight,source,title,s,subject))
        rec=[]
        for prefix in ['Doc','R','R']:
            seen={old.norm(x['sentence']) for x in rec}
            pool=[x for x in candidates if x[1].startswith(prefix) and old.norm(x[3]) not in seen]
            if not pool:continue
            _,src,title,s,sub=max(pool,key=lambda x:(x[0],-len(x[3])))
            rec.append(dict(source=src,title=title,sentence=s,linked_to=sub))
        out.append(dict(option=name,director=director,quotes=rec))
    return out
def package(t,key,q,z,original,e):
    opts=z['options']
    prefix=original.partition('<|start_header_id|>user<|end_header_id|>')[2]
    material=prefix.rpartition('<|eot_id|>')[0].strip()
    assert 'Agents responses:' in material and 'Retrieved Content:' in material
    tr=trace(z,material,e)
    grouped=[];flat=[]
    for x in tr:
        lines=['['+r['source']+(' '+r['title'] if r['title'] else '')+'] '+r['sentence'] for r in x['quotes']]
        flat.extend(lines)
        grouped.append(x['option']+(' -> director: '+x['director'] if x['director'] else '')+'\n'+('\n'.join(lines) or '(no matching snippet)'))
    notice='\n\nPrior statements are fallible. Doc = retrieved text. R = debate round. Verify the requested relation and direction. '
    led=notice+'Snippets by entity:\n'+'\n'.join(grouped)
    bag=notice+'Unassigned snippets:\n'+'\n'.join(sorted(flat,key=lambda s:sha(s.encode())))
    orientation=int(sha(('order|2026121503|'+key).encode()),16)%2
    prompts={}
    def encode(system,user):
        return t.apply_chat_template([{'role':'system','content':system},{'role':'user','content':user}],tokenize=True,add_generation_prompt=True,date_string='26 Jul 2024')
    system='Answer the original question. Return only the final answer, without explanation.'
    prompts['F']=encode(system,material+led)
    for branch,body in [('Q','Question: '+q),('T',material),('M',material+led),('P',material+bag)]:
        for rev in (0,1):
            i=orientation^rev
            prompts[branch+str(rev)]=encode(system+' Select one listed option. Return only its letter A or B.',body+'\n\nA. '+opts[i]+'\nB. '+opts[1-i]+'\nAnswer:')
    assert max(map(len,prompts.values()))<=4096
    return tr,orientation,prompts
def prepare():
    slot.configure()
    from transformers import AutoTokenizer
    t=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
    letters=[t.encode(s,add_special_tokens=False) for s in 'AB']
    assert all(len(v)==1 for v in letters)
    rows=[];jobs=[];eng=[];seen=set();qs=set()
    for batch,f,h in old.archive_items():
        v=read(f,h);q=v['question'];ds=v['dataset'];key=ds+'/'+v['id']
        assert key not in seen and old.norm(q) not in qs
        seen.add(key);qs.add(old.norm(q))
        e=[c for c in v.get('calls',v.get('generation_events',[])) if c['phase']=='response']
        assert len(e)==9 and v['status']=='completed'
        preds=[extract_answer(e[i]['output'],ds) for i in [2,5,8]]
        assert preds[-1]==v['prediction']
        cost=[sum(c[k] for c in e) for k in ('prompt_tokens','completion_tokens')]
        j=e[-1]
        z=options(q)
        x=dict(batch=batch,key=key,ds=ds,question=q,archive=f.relative_to(ROOT).as_posix(),sha=h,
               judges=preds,answer_io=cost,last_io=[j['prompt_tokens'],j['completion_tokens']],total=v['total_tokens'],options=None)
        if z:
            assert not(j['input_truncated'] or j.get('template_truncated'))
            if batch=='full1000':
                ids=j['actual_prompt_token_ids']
                assert t.decode(ids,skip_special_tokens=False)==j['actual_sent_prompt']
                txt=t.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            else:
                txt=v['output']['AnswerStage_Moderator_Round2_InputPrompt']
                ids=t.encode(txt,add_special_tokens=True)
                if len(ids)!=j['prompt_tokens']:ids=t.encode(txt,add_special_tokens=False)
                assert len(ids)==j['prompt_tokens'],(key,len(ids),j['prompt_tokens'])
            tr,orientation,prompts=package(t,key,q,z,txt,e)
            opts=z['options']
            x.update(options=opts,orientation=orientation,track=tr,drift=norm(preds[-1]) not in list(map(norm,opts)))
            prompts['A']=ids
            jobs.append(dict(key=key,prompts=prompts))
        rows.append(x)
    assert Counter((r['batch'],r['ds']) for r in rows)=={(b,ds):n for b,n in [('full1000',500),('ecad936',468)] for ds in old.NAMES}
    for i in range(4):
        q='Which came first, Alpha or Beta?'
        txt='<|start_header_id|>user<|end_header_id|>\n\nQuestion: '+q+'\nRetrieved Content: Doc 1(Title: Alpha) Alpha started in '+str(1920+i)+'. Beta started in 1930.\nAgents responses:\nProponent Agent 0: Alpha.\nOpponent Agent 0: Beta.<|eot_id|>'
        _,_,prompts=package(t,'toy/'+str(i),q,options(q),txt,[{'output':'Alpha in 1920. Beta in 1930.'}]*9)
        eng.append(dict(key='toy/'+str(i),prompts=prompts))
    pre=dict(letters=[a[0] for a in letters],max_input=max(len(u) for x in jobs for u in x['prompts'].values()),
        counts=dict(Counter(r['batch']+'|'+r['ds']+'|'+('off' if r.get('drift') else 'valid' if r['options'] else 'other') for r in rows)))
    save('records.json',rows);save('jobs.json',dict(engineering=eng,formal=jobs));save('preflight.json',pre);save('freeze.json',seal());print(pre)

def run():
    slot.configure()
    assert read(D/'freeze.json')==seal()
    assert not (D/'engineering.jsonl').exists()
    gpu=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True))
    ram=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
    if gpu<36000 or ram<94371840:raise SystemExit(75)
    from importlib.metadata import version
    assert version('vllm')=='0.6.6.post1'
    from vllm import LLM,SamplingParams
    t0=time.monotonic()
    model=LLM(model=str(MODEL),dtype='half',seed=2024,enforce_eager=True,enable_prefix_caching=True,
        max_model_len=4352,max_num_batched_tokens=8192,max_num_seqs=16,gpu_memory_utilization=.70)
    log={'init_s':time.monotonic()-t0,'freeze':sha(D/'freeze.json'),'api_calls':0,'retrieval_calls':0}
    letters=read(D/'preflight.json')['letters']
    free=SamplingParams(temperature=0,top_p=1,seed=2024,max_tokens=256)
    binary=SamplingParams(temperature=0,top_p=1,seed=2024,max_tokens=1,allowed_token_ids=letters)
    jobs=read(D/'jobs.json')
    for stage in ('engineering','formal'):
        t=time.monotonic();tasks=[]
        for r in jobs[stage]:
            for method,ids in sorted(r['prompts'].items(),key=lambda k:sha((r['key']+k[0]).encode())):
                tasks.append((r['key'],method,ids))
        path=D/(stage+'.jsonl')
        with path.open('x',encoding='utf8') as f:
            for i in range(0,len(tasks),32):
                batch=tasks[i:i+32]
                ret=model.generate([dict(prompt_token_ids=x[2]) for x in batch],
                      [free if x[1] in ('F','A') else binary for x in batch],use_tqdm=False)
                for (k,m,ids),g in zip(batch,ret,strict=True):
                    z,=g.outputs
                    assert list(g.prompt_token_ids)==ids
                    if m not in ('F','A'):assert z.text in ('A','B') and len(z.token_ids)==1
                    elif stage=='engineering':assert z.text.strip() and z.finish_reason=='stop'
                    f.write(json.dumps(dict(key=k,method=m,prompt_sha=sha(json.dumps(ids).encode()),
                        raw=z.text,finish=z.finish_reason,io=[len(ids),len(z.token_ids)]),ensure_ascii=False)+'\n')
                f.flush()
                print(stage,min(i+32,len(tasks)),len(tasks),flush=True)
        log[stage]=dict(n=len(tasks),seconds=time.monotonic()-t,sha=sha(path))
        save(stage+'_receipt.json',log[stage])
    save('receipt.json',log)
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
