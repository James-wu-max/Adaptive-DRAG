"""Apply the frozen TG decision without exposing labels. StrategyQA quality-only replay."""
from run_transfer import *
import numpy as np
from scripts.run_cached_response_ablation import answer_scores
from scipy.stats import binomtest
from model.utils import single_agent_pred_parse
from flashrag.dataset.dataset import Item
def fmt(v):
    item=Item(dict(question=''));item.update_output('pred',v)
    single_agent_pred_parse([item])
    return item.pred
def action(a,answer,io,k,n):
    return dict(pred=answer,answer_io=io,ctrl=a,calls=k,search=n,total=None if io is None or a is None else sum(io)+a)
def replay(ds,q,e,ctx,ctr,n,opts=None,ori=None,raw=None,strategy=False):
    j=[base.extract_answer(e[i]['output'],ds) for i in [2,5,8]]
    docs=' '.join(z.partition('Retrieved Content:')[2] for z in re.split(r'\nQuery \d+:',ctx.partition('Agents responses:')[0]) if 'Retrieved Content:' in z)
    assert docs or strategy
    a=policy.early(q,opts,ds,e[:3],docs)
    b=None if a['stop'] else policy.early(q,opts,ds,e[:6],docs)
    end=1 if a['stop'] else 2 if b['stop'] else 3
    def cost(i):
        if strategy:return None
        return [sum(z[w] for z in e[:i]) for w in ['prompt_tokens','completion_tokens']]
    pred={'R'+str(r):action(ctr,j[r-1],cost(3*r),3*r,n) for r in (1,2,3)}
    pred['Vote']=action(ctr,j[0] if base.norm(j[0])==base.norm(j[1]) else j[2],cost(9),9,n)
    pred['Agree']=pred['R2'] if base.norm(j[0])==base.norm(j[1]) else pred['R3']
    pred['G']=pred['R'+str(end)]
    for arm,m in [('T0','TG'),('M0','TLG'),('T1','TG_flip'),('M1','TLG_flip')]:
        if opts and end==3:
            z=raw[arm]
            assert z['raw'] in ('A','B')
            ans=opts[ori^int(arm[-1])^int(z['raw']=='B')]
            pred[m]=action(ctr,ans,[i+o for i,o in zip(cost(8),z['io'])],9,n)
        else:pred[m]=pred['G']
    return dict(end=end,stage1=a,stage2=b,methods=pred)
def predict():
    assert read(D/'freeze.json')==freeze()
    jobs=read(D/'jobs.json');calls={}
    for r in map(json.loads,(D/'generations.jsonl').read_bytes().splitlines()):
        if r['method'] in ['gen','rag']:continue
        calls.setdefault(r['key'],{})[r['method']]=r
    assert sum(map(len,calls.values()))==8
    prev={x['key']:x for x in read(PREV/'predictions.json') if x['batch']=='full1000'}
    st=read(STR)
    assert sha(STR)==next(x['sha'] for x in read(D/'sample.json') if x['ds']=='StrategyQA')
    rows=[]
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True)
    for x in read(D/'sample.json'):
        ds=x['ds'];key=x['key'];q=x['question']
        if key in prev:
            old=prev[key]
            assert old['question']==q and x['sha']==old['sha']
            m={}
            for k in ['R1','R2','R3','Vote','G','TG','TLG','TLRG','TRG']:
                name={'TRG':'TG_flip','TLRG':'TLG_flip'}.get(k,k)
                ans,i,o,j,c,_,n=old['pred'][k]
                m[name]=action(c,ans,[i,o],j,n)
            m['Agree']=m['R2'] if base.norm(m['R1']['pred'])==base.norm(m['R2']['pred']) else m['R3']
            result=dict(end=old['end'],stage1=old['stage1'],stage2=old['stage2'],methods=m)
            x['options']=old['options']
        elif ds=='StrategyQA':
            v=st[x['num']];o=v['output']
            assert v['question']==q and key==ds+'/'+v['id']
            e=[]
            for j in range(3):
                for role in ['Proponent Agent 0','Opponent Agent 0','Moderator']:
                    t=o['AnswerStage_'+role+'_Round'+str(j)+'_Output']
                    count=len(tok.encode(t,add_special_tokens=False))
                    e.append(dict(output=t,finish_reason='stop' if count<256 else 'length',estimated_tokens=count))
            result=replay(ds,q,e,o['AnswerStage_Moderator_Round0_InputPrompt'],None,o['Retriever_Call_Count'],strategy=True)
            x['estimated_cap']=sum(z['finish_reason']=='length' for z in e)
            assert result['methods']['R3']['pred']==base.extract_answer(o['pred'],ds)
        else:
            v=policy.read(ROOT/x['path'],x['sha'])
            e,ret=policy.split(v)
            result=replay(ds,q,e,v['output']['AnswerStage_Moderator_Round0_InputPrompt'],ret[0],ret[2],x.get('options'),x.get('orientation'),calls.get(key))
            assert result['methods']['R3']['pred']==v['prediction'],key
            assert result['methods']['R3']['total']==v['total_tokens']
        rows.append({**x,**result})
    assert len(rows)==len({x['key'] for x in rows})==2600
    save('transfer_actions.json',rows)
    print(collections.Counter((x['ds'],x['end']) for x in rows))
def evaluate(ds,a,g):
    if ds=='StrategyQA':
        # Same exact-match normalization as the archived evaluation. No "Yes" extraction from long sentences.
        return [float(base.norm(a) in [base.norm(z) for z in g]),None]
    z=answer_scores(a,g,'hotpotqa')
    return [z['em'],z['f1']]
def score():
    assert read(D/'freeze.json')==freeze()
    receipt=read(D/'generation_receipt.json')
    assert receipt['freeze']==sha(D/'freeze.json') and receipt['sha']==sha(D/'generations.jsonl')
    logs=[json.loads(s) for s in (D/'generations.jsonl').read_bytes().splitlines()]
    jobs=read(D/'jobs.json')
    assert len(logs)==len(jobs)==receipt['n']==5208
    calls={}
    for (key,k,ids),c in zip(jobs,logs,strict=True):
        assert (c['key'],c['method'])==(key,k) and c['prompt_sha']==sha(json.dumps(ids).encode()) and c['io'][0]==len(ids)
        calls[key,k]=c
    assert len(calls)==len(logs)
    prev={x['key']:x for x in read(PREV/'paired.json') if x['batch']=='full1000'}
    rows=read(D/'transfer_actions.json')
    st=read(STR)
    discrepancies=[]
    for x in rows:
        key=x['key'];ds=x['ds']
        if key in prev:g=prev[key]['refs']
        else:
            v=st[x['num']] if ds=='StrategyQA' else policy.read(ROOT/x['path'],x['sha'])
            g=v['golden_answers']
        x['refs']=g
        for k in ['gen','rag']:
            z=calls[key,k];x['methods'][k]=action(0,fmt(z['raw']),z['io'],1,int(k=='rag'))
            x['methods'][k]['finish']=z['finish']
        for m,z in x['methods'].items():z['scores']=evaluate(ds,z['pred'],g)
        base_score=x['methods']['R3']['scores']
        if key in prev:
            for m in ['R3','TG','TLG']:assert x['methods'][m]['scores']==prev[key]['results'][m][:2]
        else:
            archived=v['output']['metric_score'] if ds=='StrategyQA' else v
            if archived['em']!=base_score[0] or (ds!='StrategyQA' and abs(archived['f1']-base_score[1])>1e-8):
                discrepancies.append([ds,key,base_score,[archived['em'],archived['f1']]])
    save('transfer_scored.json',rows);save('archive_check.json',discrepancies)
    print('differences',len(discrepancies),discrepancies[:2])
    save('transfer_statistics.json',summary(rows))
def summary(rows):
    out={}
    for ds in sorted(set(x['ds'] for x in rows)):
        group=[x for x in rows if x['ds']==ds];n=len(group)
        runs=set.intersection(*[set(x['methods']) for x in group])
        z=dict(n=n,arms={},paired={},targets=sum(bool(x.get('options')) for x in group),
               stops=dict(collections.Counter(x['end'] for x in group)),cap_proxy=sum(x.get('estimated_cap',0) for x in group))
        rng=np.random.default_rng(2026121505)
        boot=rng.integers(0,n,size=(10000,n),dtype=np.int32)
        A={}
        for k in sorted(runs):
            gen=[x['methods'][k] for x in group]
            vals=np.array([v['scores'][:1 if ds=='StrategyQA' else 2] for v in gen])
            cost=np.array([v['total'] for v in gen]) if all(v['total'] is not None for v in gen) else None
            A[k]=(vals,cost)
            z['arms'][k]=dict(mean=vals.mean(0).tolist(),total=int(cost.sum()) if cost is not None else None,
                calls=sum(v['calls'] for v in gen)/n,search=sum(v['search'] for v in gen)/n,
                cap=sum(v.get('finish')=='length' for v in gen))
        for m in ['TG','TLG']:
            if m not in A:continue
            for other in sorted(A):
                if other==m:continue
                v,c=A[m];w,h=A[other];dd=v-w
                gain=int(sum(dd[:,0]>0));loss=int(sum(dd[:,0]<0))
                result=dict(delta=dd.mean(0).tolist(),ci=np.quantile(dd[boot].mean(1),[.025,.975],axis=0).T.tolist(),
                    win_loss=[gain,loss],p_EM=float(binomtest(gain,gain+loss).pvalue) if gain+loss else 1.,saving=None)
                if c is not None and h is not None:
                    result.update(saving=float(1-c.sum()/h.sum()),saving_ci=np.quantile(1-c[boot].sum(1)/h[boot].sum(1),[.025,.975]).tolist())
                z['paired'][m+'-'+other]=result
        out[ds]=z
        print(ds,n,z['stops'],{k:[round(y*100,2) for y in t['mean']] for k,t in z['arms'].items() if k in ['R3','TG','TLG','gen','rag']})
    return out
if __name__=='__main__':{'predict':predict,'score':score}[sys.argv[1]]()
