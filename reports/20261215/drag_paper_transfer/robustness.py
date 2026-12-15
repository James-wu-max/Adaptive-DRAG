"""Additional baseline/transfer diagnostics. Run after the primary tables."""
from pathlib import Path
from collections import Counter
import numpy as np,json
from scipy.stats import binomtest
d=Path(__file__).resolve().parent
def read(n):return json.loads((d/n).read_bytes())
rows=read('transfer_scored.json')+[x for x in read('panel_scored.json') if x['ds']=='PopQA']
book={};cases=[]
for ds in ['HotpotQA','2wiki','NQ','TriviaQA','StrategyQA','MuSiQue','PopQA']:
    group=[x for x in rows if x['ds']==ds]
    n=len(group)
    klist=['R1','R2','R3','G','TG','TLG','Agree','gen','rag']
    vals={k:np.array([x['methods'][k]['scores'][:1 if ds=='StrategyQA' else 2] for x in group]) for k in klist}
    costs={k:np.array([x['methods'][k]['total'] for x in group]) for k in klist}
    stage={}
    for j in range(1,4):
        ii=[i for i,x in enumerate(group) if x['end']==j]
        dd=(vals['TG']-vals['R3'])[ii,0]
        stage[j]=dict(n=len(ii),gains=int(sum(dd>0)),losses=int(sum(dd<0)))
    assert sum(t['n'] for t in stage.values())==n
    z=book[ds]={'stage':stage,'n':n,'budget':None,'TG_vs_G':(vals['TG']-vals['G']).mean(0).tolist(),
       'TG_vs_Agree':(vals['TG']-vals['Agree']).mean(0).tolist()}
    if ds!='StrategyQA':
        u='R2' if costs['TG'].sum()>=costs['R2'].sum() else 'R1'
        v='R3' if u=='R2' else 'R2'
        w=(costs['TG'].sum()-costs[u].sum())/(costs[v].sum()-costs[u].sum())
        if 0<=w<=1:
            mix=(1-w)*vals[u]+w*vals[v]
            diff=vals['TG']-mix
            rng=np.random.default_rng(2026121505)
            sim=diff[rng.integers(0,n,(10000,n))].mean(1)
            z['budget']=dict(mix=[u,v,w],mean=mix.mean(0).tolist(),delta=diff.mean(0).tolist(),ci=np.quantile(sim,[.025,.975],axis=0).T.tolist())
    for x in group:
        mm=x['methods']
        if mm['TG']['scores'][0]!=mm['R3']['scores'][0]:
            cases.append(dict(ds=ds,key=x['key'],question=x['question'],ref=x['refs'],end=x['end'],stage1=x['stage1'],stage2=x['stage2'],
             verdict='gain' if mm['TG']['scores'][0] else 'loss',
             answers={k:mm[k]['pred'] for k in klist},source=x.get('path','panel_raw.jsonl')))
    print(ds,n,stage,'budget delta',None if z['budget'] is None else np.round(np.array(z['budget']['delta'])*100,2).tolist())
for n,a in [('robustness.json',book),('changed.json',cases)]:
    with (d/n).open('x',encoding='utf8') as f:json.dump(a,f,ensure_ascii=False,indent=1)
