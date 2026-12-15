"""Frozen paired evaluation. Historical references accessed only after model receipts."""
from run import *
import numpy as np
from scripts.run_cached_response_ablation import answer_scores
from scipy.stats import binomtest
METHODS='A H U L0 R0 T M QG TG FG PG MG TGr MGr'.split()
def choices(x,outputs):
    orig=x['judges'][2];opts=x['options'];drift=x.get('drift',False)
    a={m:(orig,None,False) for m in METHODS}
    if not opts:return a
    if drift:
        prior=next((s for s in x['judges'][1::-1] if norm(s) in [norm(z) for z in opts]),orig)
        a.update(H=(prior,None,False),U=(None,None,False),L0=(opts[0],None,False),R0=(opts[1],None,False))
    for m in 'T M QG TG FG PG MG TGr MGr'.split():
        gated='G' in m
        if gated and not drift:continue
        rev=int(m.endswith('r'))
        arm='F' if m=='FG' else m[0]+str(rev)
        c=outputs[x['key'],arm]
        if arm=='F':pred=extract_answer(c['raw'],x['ds']) if c['raw'].strip() else ''
        else:pred=opts[x['orientation']^rev^int(c['raw']=='B')]
        a[m]=(pred,arm,gated)
    return a
def summary():
    log=read(D/'receipt.json')
    assert log['freeze']==sha(D/'freeze.json') and read(D/'freeze.json')==seal()
    jobs=read(D/'jobs.json')
    use={}
    for stage in ['engineering','formal']:
        f=D/(stage+'.jsonl')
        assert sha(f)==log[stage]['sha']
        outputs={(c['key'],c['method']):c for c in map(json.loads,f.read_bytes().splitlines())}
        assert len(outputs)==log[stage]['n']==sum(len(x['prompts']) for x in jobs[stage])
        for x in jobs[stage]:
            for m,ids in x['prompts'].items():
                c=outputs[x['key'],m]
                assert c['prompt_sha']==sha(json.dumps(ids).encode()) and len(ids)==c['io'][0]
        use[stage]=dict(io=np.sum([z['io'] for z in outputs.values()],axis=0).tolist(),finish=dict(Counter(z['method'][0]+'|'+z['finish'] for z in outputs.values())))
    rows=read(D/'records.json')
    for x in rows:
        x['actions']=choices(x,outputs)
    save('actions.json',rows)
    labels=old.OLD/'sampled_labels.jsonl'
    assert sha(labels)=='7124364c7bfd416eb142b36e02fc11737b1b088f41d0b06612ebc8d7171045db'
    refs={x['dataset']+'/'+x['id']:x['golden_answers'] for x in map(json.loads,labels.read_bytes().splitlines())}
    for x in rows:
        g=refs[x['key']] if x['batch']=='full1000' else read(ROOT/x['archive'],x['sha'])['golden_answers']
        if x['options']:x['replay_A']=extract_answer(outputs[x['key'],'A']['raw'],x['ds'])
        x['refs']=g;x['results']={}
        for m,(p,arm,extra) in x['actions'].items():
            marks=[answer_scores(t,g,'hotpotqa') for t in ([p] if p is not None else x['options'])]
            io=np.array(x['answer_io'])
            if arm:io=io+np.array(outputs[x['key'],arm]['io'])-(0 if extra else np.array(x['last_io']))
            x['results'][m]=[float(np.mean([z[k] for z in marks])) for k in ['em','f1']]+io.tolist()+[9+int(extra)]
    save('paired.json',rows)
    stats={'usage':use,'receipt':log}
    for batch in ['full1000','ecad936']:
        part=[x for x in rows if x['batch']==batch]
        n=len(part)
        a={m:np.array([x['results'][m] for x in part]) for m in METHODS}
        ds={k:np.array([i for i,x in enumerate(part) if x['ds']==k]) for k in old.NAMES}
        ids=np.arange(n);assert all(len(i)==n//2 for i in ds.values())
        sub={}
        for k,i in list(ds.items())+[('macro',ids)]:
            t=[part[j] for j in i if part[j]['options']]
            trigger=[x for x in t if x['drift']]
            sub[k]=dict(n=len(i),target=len(t),drift=len(trigger),
                original_exact=sum(x['replay_A']==x['judges'][2] for x in t),
                changed_order={m:sum(x['actions'][m][0]!=x['actions'][m+'r'][0] for x in trigger) for m in ['MG','TG']},
                means={m:v[i].mean(0).tolist() for m,v in a.items()})
        pairs={};ps=[]
        for other in ['A','TG','FG','M','PG','U','H','QG','MGr','L0','R0']:
            delta=a['MG'][:,:2]-a[other][:,:2]
            rng=np.random.default_rng(2026121503);bs=np.zeros((10000,2))
            for ix in ds.values():
                for j in range(0,10000,500):
                    bs[j:j+500]+=delta[rng.choice(ix,(500,len(ix)))].sum(1)/n
            gain=int(sum(delta[:,0]>0));loss=int(sum(delta[:,0]<0))
            p=[]
            for j in [0,1]:
                w=delta[:,j];w=w[w!=0]
                if not len(w):v=1.
                elif j==0 and other!='U':v=binomtest(gain,gain+loss).pvalue
                else:
                    sim=rng.choice([-1,1],(10000,len(w)))@w
                    v=(1+int(sum(abs(sim)>=abs(w.sum())-1e-10)))/10001
                p.append(float(v))
                if batch=='full1000' and other in ['A','TG','FG','M','PG','U']:ps.append((v,other,j))
            pairs[other]=dict(delta=delta.mean(0).tolist(),ci=np.quantile(bs,[.025,.975],axis=0).T.tolist(),
                    gains_losses=[gain,loss] if other!='U' else None,p=p,holm=[None,None])
        prev=0
        for j,(v,other,k) in enumerate(sorted(ps)):
            prev=max(prev,min(1.,v*(len(ps)-j)));pairs[other]['holm'][k]=prev
        stats[batch]=dict(summary=sub,MG_vs=pairs)
    save('stats.json',stats)
    print(json.dumps(stats['full1000']['summary']['macro']))
if __name__=='__main__':summary()
