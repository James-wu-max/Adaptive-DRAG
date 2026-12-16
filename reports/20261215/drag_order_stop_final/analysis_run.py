"""Decide on prefix information only, then score against sealed references."""
import json,re,sys
import numpy as np
from run import D,ROOT,P,OUT,base,policy,save,read,sha,files
sys.path.insert(0,str(D.parent/'drag_joint_validation'))
import score as scoring
from scripts.run_cached_response_ablation import answer_scores
scoring.SEED=2026121511
def stream(k):return map(json.loads,(OUT/(k+'.jsonl')).read_bytes().splitlines())
def decide_one(v,old=None):
    key=v['key'];ds=v['ds'];q=v['question'];st=ds=='StrategyQA'
    e=v['calls'][-9:];opts=v.get('opts')
    ret=sum(z['total_tokens'] for z in v['calls'][:-9]) if not st else 0
    searches=len(v['searches'])
    docs=' '.join(t.partition('Retrieved Content:')[2] for t in re.split(r'\nQuery \d+:',v['moderator_context'].partition('Agents responses:')[0]) if 'Retrieved Content:' in t)
    j=[base.extract_answer(e[i]['output'],ds) for i in (2,5,8)]
    assert j[2]==base.extract_answer(v['answer'],ds)
    first=policy.early(q,opts,ds,e[:3],docs)
    second=None if first['stop'] else policy.early(q,opts,ds,e[:6],docs)
    g=1 if first['stop'] else 2 if second['stop'] else 3
    stable=bool(base.norm(j[0]) and base.norm(j[0])==base.norm(j[1]))
    legal=not opts or base.norm(j[1]) in [base.norm(o) for o in opts]
    yes=first['valid'] and first['pro']==first['opp']==first['judge'] and first['judge'] in ('yes','no')
    h=1 if first['stop'] or yes else 2 if stable and legal else 0 if opts else 3
    state=dict(key=key,ds=ds,question=q,options=opts,first=first,second=second,stable=stable,legal=legal,g=g,h=h)
    def make(x,cs):
        if st:return [x,None,None,None,None,len(cs),None,searches]
        a=sum(z['prompt_tokens'] for z in cs);b=sum(z['completion_tokens'] for z in cs)
        return [x,a+b+ret,a+b,a,b,len(cs),ret,searches]
    m={'R'+str(n):make(j[n-1],e[:n*3]) for n in (1,2,3)}
    m['G']=m['R'+str(g)]
    m['Agree']=m['R2'] if stable else m['R3']
    def alternative(n):
        actions={}
        if not opts:return {k:m['R3'] for k in ('one','flip','sym','cal','null','doc','blind')}
        pre=e[:6] if n==2 else e[:8]
        raw={k[1:]:z for k,z in v['choices'].items() if k.startswith(str(n))}
        assert len(raw)==6
        def pick(score):
            if score==0:return min(range(2),key=lambda i:(base.norm(opts[i]),opts[i]))
            return int(score<0)
        orient=v['orientation']
        def margin(k):
            p=raw[k]['logp']
            return (p[0]-p[1])*(-1 if orient^int(k[1]) else 1)
        def entity(k):return orient^int(k[1])^int(raw[k]['output']=='B')
        first,rev=entity('T0'),entity('T1')
        averages={k:(margin(k+'0')+margin(k+'1'))*.5 for k in 'TDQ'}
        cal=averages['T']+averages['D']-averages['Q']
        ans=first if first==rev else pick(cal)
        assert ans==(rev if rev==first else pick(cal))
        state['round'+str(n)]=dict(one=first,flip=rev,avg=averages,calibrated=ans,symmetric=pick(averages['T']),conflict=first!=rev)
        def result(choice,keys):return make(opts[choice],pre+[raw[k] for k in keys.split()])
        actions['one']=result(first,'T0');actions['flip']=result(rev,'T1')
        actions['sym']=result(pick(averages['T']),'T0 T1')
        actions['cal']=result(ans,'T0 T1 D0 D1 Q0 Q1' if first!=rev else 'T0 T1')
        actions['doc']=result(pick(averages['D']),'D0 D1')
        actions['blind']=result(pick(averages['Q']),'Q0 Q1')
        actions['null']=make(None,pre)
        return actions
    a2=alternative(2);a3=alternative(3)
    m['T']=a3['one']
    for suffix,arm in [('','one'),('flip','flip'),('sym','sym'),('cal','cal'),('rand','null'),('doc','doc'),('blind','blind')]:
        m['TG'+suffix]=m['G'] if g<3 else a3[arm]
        m['AgreeT'+suffix]=m['R2'] if stable else a3[arm]
        m['H'+suffix]=a2[arm] if not h else m['R'+str(h)]
        m['Late'+suffix]=a3[arm] if not h else m['R'+str(h)]
    if old:
        for k in ['R3','G','TG','R1','R2']:
            u=old['methods'][k]
            if k!='TG' or not opts:assert u['pred']==m[k][0] and u['total']==m[k][1],(key,k)
        for k in ['gen','rag']:
            u=old['methods'][k];i,o=u['answer_io'];m[k]=[u['pred'],u['total'],i+o,i,o,1,0,u['search']]
    state['actions']=m
    return state
def archive():
    raw={x['key']:x for x in stream('archive')}
    old=read(P/'transfer_actions.json')
    strat=[v for v in old if v['ds']=='StrategyQA']
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(base.MODEL),local_files_only=True)
    src=policy.read(ROOT/strat[0]['path'],strat[0]['sha'])
    # Only use stored baseline predictions and costs, not the reference or score fields.
    external={x['key']:x for x in read(P/'transfer_scored.json') if x['ds'] in ('StrategyQA','NQ','MuSiQue')}
    for x in old:
        ds=x['ds'];key=x['key']
        if ds not in ('StrategyQA','NQ','MuSiQue'):continue
        if ds=='StrategyQA':
            it=src[x['num']];o=it['output'];ev=[]
            assert it['question']==x['question']
            for i in range(3):
                for role in ['Proponent Agent 0','Opponent Agent 0','Moderator']:
                    t=o[f'AnswerStage_{role}_Round{i}_Output']
                    ev.append(dict(output=t,finish_reason='stop' if len(tok.encode(t,add_special_tokens=False))<256 else 'length'))
            n=o['Retriever_Call_Count'];ans=o['pred']
        else:
            v=policy.read(ROOT/x['path'],x['sha'])
            ev=v['generation_events'];n=v['retriever_calls'];ans=v['prediction'];o=v['output']
        a=dict(ds=ds,key=key,question=x['question'],moderator_context=o['AnswerStage_Moderator_Round0_InputPrompt'],
             calls=ev,searches=[None]*n,answer=ans)
        a.update(raw.get(key,{}))
        yield decide_one(a,external[key])
def decide():
    receipt=read(OUT/'receipt.json')
    assert files()==read(D/'seal.json')['files'] and receipt['seal']==sha(D/'seal.json')
    for k,w in receipt['stages'].items():assert sha(OUT/(k+'.jsonl'))==w['sha']
    assert receipt['prompts_sha']==sha(OUT/'prompts.jsonl.gz')
    rows={v['key']:decide_one(v) for v in stream('original')}
    assert len(rows)==2000
    for x in stream('baselines'):
        k,m=x['key'],x['method'];c,=x['calls']
        assert rows[k]['question']==x['question'] and m not in rows[k]['actions']
        rows[k]['actions'][m]=[x['answer'],c['total_tokens'],c['total_tokens'],c['prompt_tokens'],c['completion_tokens'],1,0,len(x['searches'])]
    assert all('gen' in v['actions'] and 'rag' in v['actions'] for v in rows.values())
    for v in archive():
        assert v['key'] not in rows
        rows[v['key']]=v
    assert len(rows)==3500
    out=[rows[k] for k in sorted(rows)]
    save(D/'decisions.json',out)
    return out
def evaluate(rows):
    from scripts.run_cached_response_ablation import answer_scores
    assert sha(D/'references.jsonl')==read(D/'seal.json')['refs_sha']
    refs={v['key']:v['refs'] for v in map(json.loads,(D/'references.jsonl').read_bytes().splitlines())}
    for x in read(P/'transfer_scored.json'):
        if x['ds'] in ('StrategyQA','NQ','MuSiQue'):refs[x['key']]=x['refs']
    for x in rows:
        gold=refs[x['key']];x['refs']=gold;x['scores']={}
        for k,(a,*cost) in x['actions'].items():
            results=[answer_scores(v,gold,'strategyqa' if x['ds']=='StrategyQA' else 'hotpotqa') for v in (x['options'] if a is None else [a])]
            quality=[float(np.mean([z[t] for z in results])) for t in ['em','f1']]
            if x['ds']=='StrategyQA':quality[1]=None
            x['scores'][k]=quality+cost
    save(D/'paired.json',rows)
    stats={'decisions_sha':sha(D/'decisions.json'),'groups':{}}
    primary=('HotpotQA','2wiki')
    for ds in ['HotpotQA','2wiki','TriviaQA','PopQA','NQ','MuSiQue','StrategyQA','macro']:
        part=[x for x in rows if x['ds'] in primary] if ds=='macro' else [x for x in rows if x['ds']==ds]
        n=len(part);assert n==(1000 if ds=='macro' else 500)
        a={k:np.array([x['scores'][k] for x in part],float) for k in part[0]['scores']}
        groups=[np.array([i for i,r in enumerate(part) if r['ds']==d]) for d in (primary if ds=='macro' else [ds])]
        if ds!='StrategyQA':
            a['Budget']=np.zeros_like(a['R3'])
            for g in groups:
                c=lambda m:a[m][g,2].sum()
                lo,hi=('R1','R2') if c('Hcal')<=c('R2') else ('R2','T')
                w=(c('Hcal')-c(lo))/(c(hi)-c(lo))
                if not 0<=w<=1:
                    del a['Budget'];break
                a['Budget'][g]=(1-w)*a[lo][g]+w*a[hi][g]
        averages={k:[float(z) if np.isfinite(z) else None for z in v.mean(0)] for k,v in a.items()}
        tests={}
        family=['R3','TG','AgreeT','H','Hsym','Hrand']
        for k in family+['AgreeTcal','TGcal','Latecal','G','T','Hflip','Hdoc','Hblind','rag','gen','Budget','Agree','R2']:
            if k not in a:continue
            if ds=='StrategyQA':
                from scipy.stats import binomtest
                diff=a['Hcal'][:,0]-a[k][:,0];cnt=int(sum(diff!=0));wins=int(sum(diff>0))
                test=np.random.default_rng(2026121511).choice(diff,(10000,n)).mean(1)
                tests[k]=dict(delta=[float(diff.mean())],ci=[np.quantile(test,[.025,.975]).tolist()],saving=None,win_loss=[wins,cnt-wins],
                   p=[float(binomtest(wins,cnt).pvalue) if cnt else 1],holm=[None])
            else:tests[k]=scoring.cmp(a['Hcal'],a[k],groups)
        if ds=='macro':
            ps=sorted((tests[m]['p'][j],m,j) for m in family for j in range(2));prev=0
            for j,(p,m,i) in enumerate(ps):
                prev=max(prev,min(1.,p*(len(ps)-j)));tests[m]['holm'][i]=prev
        ids=[i for i,x in enumerate(part) if x['h']==0];flip=[i for i in ids if part[i]['round2']['conflict']]
        stages={k:sum(x['h']==k for x in part) for k in range(4)}
        stats['groups'][ds]=dict(n=n,targets=sum(bool(x['options']) for x in part),stages=stages,means=averages,tests=tests,
          flip=len(flip),tail={k:[float(a[k][ids,0].sum()),float(a[k][flip,0].sum())] for k in ['H','Hflip','Hcal','Hsym','Hdoc','Hblind','Hrand','R3','TG','AgreeT']})
        print(ds,stages,averages['Hcal'][:3],flush=True)
    def better(m):return min(tests[m]['delta'])>0 and max(tests[m]['holm'])<.05
    stats['joint']=bool(better('R3') and tests['R3']['ci'][2][0]>.05 and all(min(stats['groups'][k]['tests']['R3']['delta'])>=0 for k in primary))
    stats['beat_tg']=bool(better('TG'));stats['beat_simple']=bool(better('AgreeT'))
    save(D/'statistics.json',stats)
if __name__=='__main__':evaluate(decide())
