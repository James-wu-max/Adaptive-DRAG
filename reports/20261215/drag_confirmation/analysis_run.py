"""Evaluate only after generation and all fixed decisions."""
from run import D,ROOT,OUT,read,sha,save,files,policy,base
import json,re,sys
import numpy as np
from collections import Counter
sys.path.insert(0,str(D.parent/'drag_joint_validation'))
from score import cmp
from scripts.run_cached_response_ablation import answer_scores
def stream(f):return map(json.loads,(OUT/f).read_bytes().splitlines())
def decide():
    log=read(OUT/'receipt.json')
    assert files()==read(D/'seal.json')['files'] and log['seal']==sha(D/'seal.json')
    for name,record in log['stages'].items():assert sha(OUT/(name+'.jsonl'))==record['sha']
    assert log['prompts_sha']==sha(OUT/'prompts.jsonl.gz')
    expected={x['key']:x for x in map(json.loads,(D/'questions.jsonl').read_bytes().splitlines())}
    assert len(expected)==1000
    preds={};meta={}
    for v in stream('original.jsonl'):
        k=v['key'];ds=v['ds'];q=v['question']
        assert k not in preds and expected[k]['question']==q and v['method']=='DRAG'
        c=v['calls'];e=c[-9:];ret=sum(z['total_tokens'] for z in c[:-9]);nr=len(v['searches'])
        opts=v.get('opts');m=preds[k]={}
        docs=' '.join(t.partition('Retrieved Content:')[2] for t in re.split(r'\nQuery \d+:',v['moderator_context'].partition('Agents responses:')[0]) if 'Retrieved Content:' in t)
        assert docs
        a=policy.early(q,opts,ds,e[:3],docs)
        b=None if a['stop'] else policy.early(q,opts,ds,e[:6],docs)
        end=1 if a['stop'] else 2 if b['stop'] else 3
        meta[k]=dict(stage1=a,stage2=b,end=end,options=opts)
        j=[base.extract_answer(e[i]['output'],ds) for i in (2,5,8)]
        assert j[2]==base.extract_answer(v['answer'],ds)
        def arm(ans,cs,ctrl=ret,retr=nr):
            inp=sum(z['prompt_tokens'] for z in cs);out=sum(z['completion_tokens'] for z in cs)
            return [ans,inp+out+ctrl,inp+out,inp,out,len(cs),ctrl,retr]
        for i in range(1,4):m['R'+str(i)]=arm(j[i-1],e[:3*i])
        agree=bool(base.norm(j[0]) and base.norm(j[0])==base.norm(j[1]))
        m['Vote']=arm(j[0] if agree else j[2],e)
        m['Agree']=m['R2'] if agree else m['R3']
        m['G']=m['R'+str(end)]
        for name,typ in [('T','T0'),('Rev','T1'),('TL','M0'),('P','P0')]:
            if opts:
                z=v['choices'][typ];assert z['output'] in ('A','B')
                pick=v['orientation']^int(typ[-1])^int(z['output']=='B')
                m[name]=arm(opts[pick],e[:8]+[z])
            else:m[name]=m['R3']
            m[name+'G']=m['G'] if end<3 else m[name]
        m['AgreeT']=m['R2'] if agree else m['T']
        m['Type2']=m['T'] if opts else m['R2']
        m['RandomTail']=arm(None,e[:8]) if end==3 and opts else m['TG']
        if end<3:assert m['TG']==m['R'+str(end)]
        assert m['TG'][5]==3*end
    assert set(preds)==set(expected)
    count=Counter()
    for v in stream('baselines.jsonl'):
        k=v['key'];method=v['method'];assert k in preds and method not in preds[k]
        assert v['question']==expected[k]['question']
        preds[k][method]=arm(v['answer'],v['calls'],0,len(v['searches']))
        count[method]+=1
    assert count=={m:1000 for m in ('gen','rag','Iter-RetGen','IRCoT','MAD')}
    out=[{**expected[k],**meta[k],'actions':preds[k]} for k in sorted(preds)]
    save(D/'decisions.json',out)
    return out
def score(rows):
    assert sha(D/'references.jsonl')==read(D/'seal.json')['refs_sha']
    gold={x['key']:x['refs'] for x in map(json.loads,(D/'references.jsonl').read_bytes().splitlines())}
    assert set(gold)=={x['key'] for x in rows}
    for x in rows:
        x['refs']=gold[x['key']];v=x['scores']={}
        for m,(ans,*cost) in x['actions'].items():
            marks=[answer_scores(a,x['refs'],'hotpotqa') for a in ([ans] if ans is not None else x['options'])]
            v[m]=[float(np.mean([y[t] for y in marks])) for t in ('em','f1')]+cost
    a={m:np.array([x['scores'][m] for x in rows]) for m in rows[0]['scores']}
    ix={ds:np.array([i for i,r in enumerate(rows) if r['ds']==ds]) for ds in ('HotpotQA','2wiki')}
    assert all(len(v)==500 for v in ix.values())
    a['Budget']=np.zeros_like(a['TG']);weights={}
    for ds,w in ix.items():
        cost=lambda k:a[k][w,2].sum()
        lo,hi=('R1','R2') if cost('TG')<cost('R2') else ('R2','T')
        p=(cost('TG')-cost(lo))/(cost(hi)-cost(lo));assert 0<=p<=1
        a['Budget'][w]=(1-p)*a[lo][w]+p*a[hi][w]
        weights[ds]=[lo,hi,p]
        assert abs(cost('Budget')-cost('TG'))<.01
    for i,r in enumerate(rows):r['scores']['Budget']=a['Budget'][i].tolist()
    save(D/'paired.json',rows)
    stats={'weights':weights,'decisions':sha(D/'decisions.json'),'results':{}}
    import score as scorer
    scorer.SEED=2026121507
    for ds,ii in list(ix.items())+[('macro',np.arange(1000))]:
        x={k:t[ii] for k,t in a.items()}
        groups=list(ix.values()) if ds=='macro' else [np.arange(500)]
        means={m:v.mean(0).tolist() for m,v in x.items()}
        tests={m:cmp(x['TG'],v,groups) for m,v in x.items() if m!='TG'}
        if ds=='macro':
            tests.update({'TLG_vs_TG':cmp(x['TLG'],x['TG'],groups),'TLG_vs_PG':cmp(x['TLG'],x['PG'],groups)})
            ps=sorted((tests[m]['p'][j],m,j) for m in ['R3','AgreeT','G','T','Budget'] for j in (0,1))
            last=0.
            for j,(p,m,i) in enumerate(ps):
                last=max(last,min(1.,p*(10-j)));tests[m]['holm'][i]=last
        stages={}
        for end in [1,2,3]:
            z=[j for j in ii if rows[j]['end']==end]
            diff=a['TG'][z,0]-a['R3'][z,0]
            stages[end]=dict(n=len(z),wins=int((diff>0).sum()),losses=int((diff<0).sum()),saved=int((a['R3'][z,2]-a['TG'][z,2]).sum()))
        targets=[i for i in ii if rows[i]['options']]
        tail=[i for i in targets if rows[i]['end']==3]
        stats['results'][ds]=dict(n=len(ii),means=means,tests=tests,stages=stages,targets=len(targets),tail=len(tail),
          flips=sum(rows[i]['actions']['TG'][0]!=rows[i]['actions']['RevG'][0] for i in tail),
          tail_hits={m:float(a[m][tail,0].sum()) for m in ['T','R3','PG','TLG','RevG','RandomTail']})
    good=lambda m:all(x>0 for x in tests[m]['delta']) and max(tests[m]['holm'])<.05
    stats['joint']=bool(good('R3') and tests['R3']['ci'][2][0]>.05 and all(min(stats['results'][d]['tests']['R3']['delta'])>=0 for d in ix))
    stats['beats_simple']=bool(good('AgreeT'))
    save(D/'statistics.json',stats)
    print('joint',stats['joint'],'simple',stats['beats_simple'])
if __name__=='__main__':score(decide())
