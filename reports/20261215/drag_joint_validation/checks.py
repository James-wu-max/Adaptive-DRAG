"""Post hoc agreement controls and independent consistency checks; no change to frozen predictions."""
from score import cmp
from replay import *
import numpy as np
from scripts.run_cached_response_ablation import answer_scores
from scipy.stats import binomtest
rows=read(D/'paired.json','4864d807585610cbae938455d7236134f6ec291224bf75728eeab558c1061ad8')
stats=read(D/'stats.json')['batches']
reference=read(SRC/'paired.json')
base={r['key']:r for r in reference}
assert len(rows)==len(base)==1936
out={};audit=[]
for r in rows:
    prev=base[r['key']]
    for old,m in [('A','R3'),('M','TL'),('T','T'),('MG','Legacy')]:
        assert r['pred'][m][0]==prev['actions'][old][0]
        assert r['results'][m][:2]==prev['results'][old][:2]
        assert r['results'][m][3]==sum(prev['results'][old][2:4])
    for m in ('R3','TLG','TG','TL','LG','Vote','R2','R1','PG'):
        a=r['pred'][m]
        assert sum(a[1:3])+a[4]==r['results'][m][2]
        assert r['results'][m][6]==a[3]
        assert r['results'][m][7]==a[4]==r['pred']['R3'][4]
        z=answer_scores(a[0],r['refs'],'hotpotqa')
        assert [z['em'],z['f1']]==r['results'][m][:2]
    if r['end']<3:
        assert all(r['pred'][m]==r['pred']['R'+str(r['end'])] for m in ['TLG','TG','PG','LG','G','TLRG'])
    else:assert r['pred']['TLG']==r['pred']['TL']
    aj=[r['pred'][k][0] for k in ['R1','R2']]
    agree=bool(norm(aj[0]) and norm(aj[0])==norm(aj[1]))
    for m,last in [('agree','R3'),('agree_T','T'),('agree_TL','TL')]:
        r['results'][m]=r['results']['R2' if agree else last]
    audit.append(dict(key=r['key'],agree=agree,stop=r['end'],methods={k:r['results'][k] for k in ('agree','agree_T','agree_TL')}))
for b in ('full1000','ecad936'):
    part=[r for r in rows if r['batch']==b]
    groups=[np.array([i for i,r in enumerate(part) if r['ds']==ds]) for ds in ['HotpotQA','2wiki']]
    a={k:np.array([r['results'][k] for r in part]) for k in part[0]['results']}
    assert np.allclose(a['R3'].mean(0),stats[b]['summaries']['macro']['R3']['mean'])
    w={m:a[m].mean(0).tolist() for m in ('agree','agree_T','agree_TL')}
    w['comparisons']={}
    for x,y in [('TLG','agree'),('TLG','agree_T'),('TLG','agree_TL'),('TG','R3'),('TG','T'),('TG','G'),('TG','RandomTail'),('TG','agree_T'),('TG','R2simple')]:
        w['comparisons'][x+'-'+y]=cmp(a[x],a[y],groups)
    for x in ('TLG','TG'):
        w[x+'_details']={}
        for ds,ix in zip(['HotpotQA','2wiki'],groups):
            t=a[x][ix];u=a['R3'][ix];em=t[:,0]-u[:,0]
            w[x+'_details'][ds]={'win_loss':[int(sum(em>0)),int(sum(em<0))],'saving':1-t[:,2].sum()/u[:,2].sum()}
    print(b,'agreement',[(m,w[m][:3]) for m in ('agree','agree_T','agree_TL')])
    for k,z in w['comparisons'].items():
        print(k,np.round(np.array(z['delta'])*100,2),round(z['saving']*100,2),np.round(np.array(z['ci'])*100,2).tolist())
    print(w['TLG_details'])
    out[b]=w
save('posthoc.json',out)
save('agreement_actions.json',audit)
