"""Independent cost and order audit on the scored run. No further inference."""
from pathlib import Path
import gzip,json,hashlib,math
from collections import Counter
import numpy as np
d=Path(__file__).resolve().parent
o=d.parents[2]/'experiments/drag_order_stop_final_20261215'
def read(f):return json.loads(f.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
    with (d/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=1)
seal=read(d/'seal.json')
assert all(sha(Path(k))==v for k,v in seal['files'].items())
receipt=read(o/'receipt.json');stats=read(d/'statistics.json')
assert sha(o/'prompts.jsonl.gz')==receipt['prompts_sha'] and sha(d/'decisions.json')==stats['decisions_sha']
rows=read(d/'paired.json');by={x['key']:x for x in rows}
assert len(by)==len(rows)==3500
prompts={}
with gzip.open(o/'prompts.jsonl.gz','rt') as f:
    for line in f:
        key,ids,stop,lim,restricted=json.loads(line)
        assert key not in prompts and hashlib.sha256(json.dumps([ids,stop,lim,restricted]).encode()).hexdigest()==key
        prompts[key]=len(ids),lim,restricted
phys={};counts=Counter();bad=[];diag=[];new=set()
for stage in ('engineering','archive','original','baselines'):
    src=o/(stage+'.jsonl')
    assert sha(src)==receipt['stages'][stage]['sha']
    for line in src.open(encoding='utf8'):
        v=json.loads(line);k=v['key'];name=v['method'];counts[stage+'/'+name]+=1
        for z in v.get('calls',[])+list(v.get('choices',{}).values()):
            q=z['key'];n,lim,restricted=prompts[q]
            assert z['prompt_tokens']==n and z['completion_tokens']<=lim and z['total_tokens']==n+z['completion_tokens']
            if restricted:
                assert z['output'] in ('A','B') and z['completion_tokens']==1
                assert abs(sum(math.exp(t) for t in z['logp'])-1)<1e-4
            if q in phys:assert phys[q]==z['total_tokens']
            phys[q]=z['total_tokens']
        if stage=='engineering':continue
        r=by[k];a=r['actions']
        if stage=='baselines':
            assert a[name][0]==v['answer'] and a[name][1]==sum(z['total_tokens'] for z in v['calls'])
            if not v['answer'].strip():bad.append([k,name])
            continue
        if stage=='original':
            new.add(k)
            assert a['R3'][1]==sum(z['total_tokens'] for z in v['calls'])
            if r['h']:
                assert a['Hcal']==a['R'+str(r['h'])]
            if not v['answer'].strip():bad.append([k,name])
        if not r['options']:continue
        c=v['choices'];t=r['round2'];assert r['options']==v['opts']
        # Change which list is visited first and re-align by answer identity, independently of the policy routine.
        def duplex(order):
            val=Counter();winners=[]
            for rev in order:
                idx=rev^v['orientation']
                winners.append(idx^int(c['2T'+str(rev)]['output']=='B'))
                for branch in ['T','D','Q']:
                    p=c['2'+branch+str(rev)]['logp']
                    val[branch]+=(p[idx]-p[1-idx])/2
            for b in val:assert abs(t['avg'][b]-val[b])<1e-9
            if len(set(winners))==1:return winners[0]
            z=val['T']+val['D']-val['Q']
            if z==0:return None
            return int(z<0)
        chosen=duplex([0,1]);assert chosen==duplex([1,0])
        if chosen is not None:assert chosen==t['calibrated']
        if r['h']==0:
            assert a['Hcal'][0]==r['options'][t['calibrated']]
            if stage=='original':
                seq=v['calls'][:-3]+[c['2'+u] for u in (['T0','T1','Q0','Q1','D0','D1'] if t['conflict'] else ['T0','T1'])]
                assert a['Hcal'][1]==sum(z['total_tokens'] for z in seq)
                assert a['Hcal'][5]==(12 if t['conflict'] else 8)
            diag.append(dict(key=k,question=r['question'],opts=r['options'],reference=r['refs'],round2=t,
                    variants={m:[a[m][0],r['scores'][m][0]] for m in ('H','Hflip','Hsym','Hcal','Hdoc','Hblind','TG','AgreeT','R3')}))
assert len(new)==2000 and len(phys)==len(prompts)==sum(v['physical'] for v in receipt['stages'].values())
assert sum(phys.values())==sum(v['tokens'] for v in receipt['stages'].values())
for ds in ('HotpotQA','2wiki','TriviaQA','PopQA'):
    assert len([r for r in rows if r['ds']==ds and r['key'] in new])==500
primary=[r for r in rows if r['ds'] in ('HotpotQA','2wiki')]
stages={};diffs=[]
for typ in [1,2,0,3]:
    part=[r for r in primary if r['h']==typ];z={}
    for m in ['AgreeT','TG','R3','H','Hsym']:
        delta=[r['scores']['Hcal'][0]-r['scores'][m][0] for r in part]
        z[m]=[sum(x>0 for x in delta),sum(x<0 for x in delta),sum(r['scores'][m][2]-r['scores']['Hcal'][2] for r in part)]
    stages[typ]=dict(n=len(part),diff=z)
for r in primary:
    methods=['R1','R2','R3','TG','AgreeT','H','Hflip','Hsym','Hcal','Latecal']
    if len({r['scores'][m][0] for m in ['R3','TG','AgreeT','H','Hsym','Hcal']})>1:
        diffs.append(dict(key=r['key'],question=r['question'],refs=r['refs'],stage=r['h'],g=r['g'],first=r['first'],second=r['second'],round2=r.get('round2'),
          decisions={m:[r['actions'][m][0],r['scores'][m][0]] for m in methods}))
report=dict(counts=counts,physical=len(phys),tokens=sum(phys.values()),empty=bad,stages=stages,changed=len(diffs),checked_pairs=len(diag),
     total_ties=sum(r['round2']['conflict'] and abs(r['round2']['avg']['T']+r['round2']['avg']['D']-r['round2']['avg']['Q'])<1e-12 for r in diag))
save('audit.json',report);save('order_cases.json',diag);save('differences.json',diffs)
print('Audit OK',len(rows),len(phys),len(diag),len(diffs),len(bad))
