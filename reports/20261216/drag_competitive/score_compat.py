"""Verify calls and staged decisions, then read labels and compare on 1,000 matched examples."""
from compete import *
import numpy as np
sys.path.insert(0,str(OLD.parent/'drag_joint_validation'))
# Import the frozen paired comparator without importing this file under the same name.
import importlib.util
spec=importlib.util.spec_from_file_location('oldscore',OLD.parent/'drag_joint_validation/score.py')
sc=importlib.util.module_from_spec(spec);spec.loader.exec_module(sc);sc.SEED=SEED
from scripts.run_cached_response_ablation import answer_scores
def stream(p):return map(json.loads,p.read_bytes().splitlines())
def decide():
    receipt=read(OUT/'receipt.json')
    assert signature()==read(D/'freeze.json')['files'] and sha(D/'freeze.json')==receipt['freeze']
    assert sha(OUT/'prompts.jsonl.gz')==receipt['prompts_sha']
    idx={}
    with gzip.open(OUT/'prompts.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            k,ids,probe=json.loads(line)
            assert k==sha(json.dumps([ids,probe]).encode()) and k not in idx
            idx[k]=(len(ids),probe)
    selected={x['key']:x for x in stream(D/'inputs.jsonl') if x['stage']=='original'}
    seen={};raw={};checks=Counter()
    for stage in ('engineering','original'):
        f=OUT/(stage+'.jsonl')
        assert sha(f)==receipt['stages'][stage]['sha']
        for v in stream(f):
            for c in v['events']:
                length,probe=idx[c['key']]
                assert length==c['prompt_tokens'] and length+c['completion_tokens']==c['total_tokens']
                if probe:assert len(c['token_ids'])==len(c['logp_entropy'])==c['completion_tokens']
                seen[c['key']]=c['total_tokens']
                if stage=='original':checks[v['method']+'|'+c['finish_reason']]+=1
            if stage!='original':continue
            k=v['key'];m=v['method'];assert (k,m) not in raw
            assert selected[k]['context_sha']==v['context_sha']
            raw[k,m]=v
    assert set(seen)==set(idx) and sum(seen.values())==sum(z['tokens'] for z in receipt['stages'].values())
    assert len(raw)==3000 and len(selected)==1000
    decisions=[];freq=Counter()
    for k,x in sorted(selected.items()):
        methods={};r=x['retrieval_tokens']
        def pack(ans,events):
            i=sum(v['prompt_tokens'] for v in events);o=sum(v['completion_tokens'] for v in events)
            return dict(answer=ans,io=[i,o],calls=len(events),total=r+i+o)
        f=raw[k,'FreeMAD'];b=raw[k,'DRIFT'];l=raw[k,'LASE']
        assert len(f['events'])==8 and len(l['events'])==2*l['level']+1
        assert all(z['uncertain'] for z in l['signals'][:-1])
        assert l['level']==3 or not l['signals'][-1]['uncertain']
        assert all(f[a]==v for a,v in aggregate(f['ballots'],k).items())
        assert b['archive_calls']==[z['key'] for z in x['original'][:6 if b['trigger'] else 9]]
        assert len(b['events'])==(5 if b['trigger'] else 1)
        methods['FreeMAD']=pack(f['answer'],f['events'])
        methods['InitialVote']=pack(f['votes'][0],f['events'][:4])
        methods['FinalVote']=pack(f['votes'][1],f['events'])
        methods['LASE']=pack(l['answer'],l['events'])
        methods['Solo']=pack(l['solo'],l['events'][:1])
        methods['DRIFT']=pack(b['answer'],x['original'][:len(b['archive_calls'])]+b['events'])
        methods['R3']=pack(base_answer(x['original'][-1]['output'],x['ds']),x['original'])
        freq['DRIFT_trigger']+=b['trigger'];freq['DRIFT_invalid']+=b['verdict']=='?'
        freq['FreeMAD_tie']+=f['ties']>1
        freq['FreeMAD_invalid_ballots']+=sum(not valid(z) for group in f['ballots'] for z in group)
        freq['FreeMAD_initial_unanimous']+=len({norm(z) for z in f['ballots'][0]})==1
        freq['LASE_level_'+str(l['level'])]+=1
        freq['LASE_missing_span']+=sum(z['unusable'] for z in l['signals'])
        for m,w in methods.items():freq[m+'_empty']+=not w['answer'].strip()
        decisions.append(dict(key=k,ds=x['ds'],question=x['question'],context_sha=x['context_sha'],ctrl=r,
                     methods=methods,drift=b['trigger'],level=l['level'],tie=f['ties']))
    put(D/'decisions.json',decisions)
    put(D/'checks.json',dict(counts=freq,finish=checks,requests=len(idx),physical_tokens=sum(seen.values()),decisions_sha=sha(D/'decisions.json')))
def score():
    rows=read(D/'decisions.json');assert sha(D/'decisions.json')==read(D/'checks.json')['decisions_sha']
    assert sha(OLD/'paired.json')=='34050bba78c1597cf9c4fd5da19528e9b292800787e495eaee23006b4d95eba9'
    prev={r['key']:r for r in read(OLD/'paired.json') if r['ds'] in DATA}
    assert len(prev)==len(rows)==1000
    for x in rows:
        q=prev[x['key']];assert x['question']==q['question'] and x['ctrl']==q['actions']['R3'][6]
        assert x['methods']['R3']['total']==q['actions']['R3'][1] and x['methods']['R3']['answer']==q['actions']['R3'][0]
        x['refs']=q['refs']
        for m in ['Hcal','Hsym','TG','AgreeT','T','G','R1','R2','Vote','Hrand','H']:
            if m=='Hrand':continue
            if m=='Vote':
                z=q['actions']['R3'].copy()
                j1=q['actions']['R1'][0];j2=q['actions']['R2'][0]
                if norm(j1) and norm(j1)==norm(j2):z[0]=j1
            else:z=q['actions'][m]
            x['methods'][m]=dict(answer=z[0],io=z[3:5],calls=z[5],total=z[1])
        for m,v in x['methods'].items():
            a=answer_scores(v['answer'],x['refs'],'hotpotqa')
            v['scores']=[float(a['em']),float(a['f1'])]
            if m in q['scores']:assert v['scores']==q['scores'][m][:2]
    put(D/'paired.json',rows)
    meta={}
    for ds in DATA+['macro']:
        part=[r for r in rows if r['ds']==ds or ds=='macro']
        groups=[np.array([i for i,z in enumerate(part) if z['ds']==d]) for d in (DATA if ds=='macro' else [ds])]
        assert all(len(g)==500 for g in groups)
        def seq(v):return v['scores']+[v['total'],sum(v['io']),*v['io'],v['calls']]
        a={m:np.array([seq(x['methods'][m]) for x in part]) for m in part[0]['methods']}
        means={m:v.mean(0).tolist() for m,v in a.items()}
        tests={k:sc.cmp(a['Hcal'],v,groups) for k,v in a.items() if k!='Hcal'}
        if ds=='macro':
            ps=sorted((tests[m]['p'][j],m,j) for m in METHODS for j in range(2));last=0.
            for i,(p,m,j) in enumerate(ps):
                last=max(last,min(1.,(6-i)*p));tests[m]['holm'][j]=last
        inside={k+'-'+v:sc.cmp(a[k],a[v],groups) for k,v in [('FreeMAD','InitialVote'),('FreeMAD','FinalVote'),('LASE','Solo'),('DRIFT','R3')]}
        meta[ds]=dict(n=len(part),means=means,tests=tests,within=inside)
    put(D/'statistics.json',meta)
    for m in METHODS+['R3','Hcal','AgreeT']:print(m,meta['macro']['means'][m][:3])
if __name__=='__main__':score()
