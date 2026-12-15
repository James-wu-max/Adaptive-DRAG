from replay import *
from scripts.run_cached_response_ablation import answer_scores
from scipy.stats import binomtest
import numpy as np
SEED=2026121504
FAMILY=['R3','LG','TG','TL','R2','PG','BudgetTL','RandomTail']
def cmp(a,b,groups):
    dif=a[:,:2]-b[:,:2]
    rng=np.random.default_rng(SEED)
    stats=np.zeros((10000,4))
    matrix=np.column_stack((dif,a[:,2],b[:,2]))
    for ix in groups:
        for start in range(0,10000,250):
            stats[start:start+250]+=matrix[rng.choice(ix,(250,len(ix)))].sum(1)
    n=len(dif)
    sim=np.column_stack((stats[:,:2]/n,1-stats[:,2]/stats[:,3]))
    p=[]
    for j in [0,1]:
        w=dif[:,j];w=w[w!=0]
        if not len(w):p.append(1.);continue
        if j==0 and np.all(abs(w)==1):p.append(float(binomtest(int(sum(w>0)),len(w)).pvalue));continue
        flips=rng.choice([-1,1],(10000,len(w)))@w
        p.append(float(1+np.count_nonzero(abs(flips)>=abs(w.sum())-1e-10))/10001)
    return dict(delta=dif.mean(0).tolist(),saving=float(1-a[:,2].sum()/b[:,2].sum()),
        ci=np.quantile(sim,[.025,.975],axis=0).T.tolist(),p=p,holm=[None,None],
        win_loss=[int(sum(dif[:,0]>0)),int(sum(dif[:,0]<0))] if np.all(np.isin(dif[:,0],[-1,0,1])) else None)
def score():
    receipt=read(D/'receipt.json')
    assert sha(D/'freeze.json')==receipt['freeze'] and freeze()==read(D/'freeze.json')
    rows=read(D/'predictions.json',receipt['predictions'])
    f=OLD/'sampled_labels.jsonl'
    assert sha(f)=='7124364c7bfd416eb142b36e02fc11737b1b088f41d0b06612ebc8d7171045db'
    labels={r['dataset']+'/'+r['id']:r['golden_answers'] for r in map(json.loads,f.read_bytes().splitlines())}
    for r in rows:
        if r['batch']=='full1000':g=labels[r['key']]
        else:
            v=read(ROOT/r['archive'],r['sha']);g=v['golden_answers']
        r['refs']=g
        def evaluate(p):
            z=answer_scores(p,g,'hotpotqa')
            return [float(z['em']),float(z['f1'])]
        results={}
        for k,(p,i,o,a,ret,ctrl,nr) in r['pred'].items():
            results[k]=evaluate(p)+[i+o+ret,i+o,i,o,a,ret,ctrl,nr]
        if r['batch']=='ecad936':
            assert results['R3'][0]==v['em'] and abs(results['R3'][1]-v['f1'])<1e-9
        for name,cond,base in [('RandomTail',r['tail_choices'],'TLG'),('RandomOff',r['off3'],'R3')]:
            q=np.mean([evaluate(o) for o in r['options']],axis=0).tolist() if cond else results[base][:2]
            costs=results[base][2:]
            if name=='RandomTail' and cond:
                # This is a quality control conditional on the same continuation. Charge only eight calls.
                x=read(ROOT/r['archive'],r['sha']);e,ret=split(x)
                _,i,o,a,t,c,nr=proposal('',e[:8],ret)
                costs=[i+o+t,i+o,i,o,a,t,c,nr]
            results[name]=q+costs
        r['results']=results
    allstats={}
    for batch in ['full1000','ecad936']:
        part=[r for r in rows if r['batch']==batch]
        groups={ds:np.array([i for i,r in enumerate(part) if r['ds']==ds]) for ds in ['HotpotQA','2wiki']}
        assert list(map(len,groups.values()))==[500,500] if batch=='full1000' else list(map(len,groups.values()))==[468,468]
        ar={m:np.array([x['results'][m] for x in part]) for m in part[0]['results']}
        weights={}
        for label,high in [('Budget','R3'),('BudgetTL','TL')]:
            ar[label]=np.zeros_like(ar['TLG']);weights[label]={}
            for ds,ix in groups.items():
                cost=lambda m:ar[m][ix,2].sum()
                target=cost('TLG')
                lo,hi=('R1','R2') if target<=cost('R2') else ('R2',high)
                w=(target-cost(lo))/(cost(hi)-cost(lo))
                assert 0<=w<=1
                weights[label][ds]=[lo,hi,float(w)]
                ar[label][ix]=ar[lo][ix]*(1-w)+ar[hi][ix]*w
                assert abs(cost(label)-target)<1e-6
            for r,a in zip(part,ar[label],strict=True):r['results'][label]=a.tolist()
        summary={}
        for ds,ix in {**groups,'macro':np.arange(len(part))}.items():
            tab={}
            for m,z in ar.items():
                dif=z[ix,0]-ar['R3'][ix,0]
                tab[m]=dict(mean=z[ix].mean(0).tolist(),sum=z[ix].sum(0).tolist(),
                    win_loss=[int(sum(dif>0)),int(sum(dif<0))] if m not in ['Budget','BudgetTL','RandomOff','RandomTail'] else None)
            summary[ds]=tab
        pairs={m:cmp(ar['TLG'],ar[m],list(groups.values())) for m in ar if m!='TLG'}
        ps=sorted((pairs[m]['p'][j],m,j) for m in FAMILY for j in range(2))
        if batch=='full1000':
            prev=0
            for i,(p,m,j) in enumerate(ps):
                prev=max(prev,min(1,p*(len(ps)-i)));pairs[m]['holm'][j]=prev
        ablations={}
        for k,l in [('T','R3'),('TL','T'),('G','R3'),('TG','G'),('TLG','TG'),('TLG','TL'),('TLRG','TRG'),('TLG','LG'),('TLG','PG')]:
            ablations[k+'-'+l]=cmp(ar[k],ar[l],list(groups.values()))
        stages={}
        for j in [1,2,3]:
            ix=np.array([i for i,x in enumerate(part) if x['end']==j],dtype=int)
            dif=ar['TLG'][ix,0]-ar['R3'][ix,0]
            stages[j]=dict(n=len(ix),options=sum(bool(part[i]['options']) for i in ix),saved=int(sum(ar['R3'][ix,2]-ar['TLG'][ix,2])),
                 win_loss=[int(sum(dif>0)),int(sum(dif<0))],em_hits=int(sum(ar['TLG'][ix,0])))
        remain=[x for x in part if x['tail_choices']]
        diagnostic=dict(n_tail=len(remain),reversal_flips=sum(x['pred']['TLG'][0]!=x['pred']['TLRG'][0] for x in remain),
            stable_hits=sum(x['results']['TLG'][0]*x['results']['TLRG'][0] for x in remain),
            tail_hits={k:sum(x['results'][k][0] for x in remain) for k in ['TLG','TG','R3','PG','QG','RandomTail','TLRG','TRG']})
        allstats[batch]=dict(summaries=summary,comparisons=pairs,effects=ablations,stages=stages,weights=weights,tail=diagnostic)
        print(batch,stages,diagnostic)
        for m in ['R3','R2','TLG','TG','LG','TL','PG','BudgetTL','RandomTail','R2simple']:
            print(m,ar[m].mean(0)[:4].round(5))
    save('paired.json',rows)
    save('stats.json',dict(receipt=receipt,fields=['EM','F1','total_tokens','answer_tokens','answer_input','answer_output','answer_calls','control_tokens','control_calls','retrievals'],batches=allstats))
if __name__=='__main__':score()
