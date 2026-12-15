"""Prefix-only replay. No model instantiation, scoring, or reference access in prepare()."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,sys
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
SRC=ROOT/'reports/20261215/drag_target_factorial'
OLD=ROOT/'reports/20261105/llama_sampled_validation'
sys.path.insert(0,str(ROOT))
from model.response_control import extract_answer
from scripts.run_cached_response_ablation import normalize_hotpot_text as norm

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,h=None):
    raw=p.read_bytes()
    if h:assert hashlib.sha256(raw).hexdigest()==h,p
    return json.loads(raw)
def save(n,x):
    with (D/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False)
def freeze():
    return {str(p.relative_to(ROOT)):sha(p) for p in [D/'protocol.md',D/'replay.py',D/'score.py',SRC/'records.json',
        SRC/'formal.jsonl',SRC/'freeze.json',ROOT/'model/response_control.py',ROOT/'scripts/run_cached_response_ablation.py',
        OLD/'predictions_and_calls_sha256.json']}
def short(c,ds,speaker=False):
    if c['finish_reason']!='stop':return ''
    if speaker and not re.search(r'(?i)the answer is\s*:',c['output']):return ''
    a=norm(extract_answer(c['output'],ds))
    if len(a.split())>12 or re.search(r'\b(?:unknown|unclear|unsure|cannot|unable|insufficient|unavailable|ambiguous|possibly|uncertain|neither|sorry|maybe|probably|not mentioned|not provided|not specified|no information|not enough|can t|could not|don t know)\b',a):return ''
    return a
def early(q,opts,ds,prefix,docs):
    assert len(prefix) in (3,6)
    c=prefix[-3:]
    a,b=map(lambda z:short(z,ds,True),c[:2]);j=short(c[2],ds)
    valid=bool(j)
    if opts:valid=valid and j in [norm(z) for z in opts]
    elif re.match(r'(?i)^\s*(are|is|do|does|did|was|were|has|have|can|could|would|had)\b',q):
        valid=valid and j in ('yes','no')
    both=a==b==j
    if len(prefix)==3:
        anchored=j not in ('yes','no','') and ' '+j+' ' in ' '+norm(docs)+' '
        stop=valid and both and anchored
        reason='grounded_agreement' if stop else 'continue'
    else:
        stable=j==short(prefix[2],ds) and j in (a,b)
        stop=valid and (stable or both)
        reason=('three_agree' if both else 'stable_plus_speaker') if stop else 'continue'
    return dict(stop=stop,reason=reason,pro=a,opp=b,judge=j,valid=valid)
def split(v):
    cs=v.get('calls',v.get('generation_events',[]))
    e=[c for c in cs if c['phase']=='response']
    assert v['status']=='completed' and len(e)==9 and len(cs)==v['llm_calls']
    assert sum(c['total_tokens'] for c in cs)==v['total_tokens']
    assert all(c['prompt_tokens']+c['completion_tokens']==c['total_tokens'] for c in cs)
    ret=[c for c in cs if c['phase']!='response']
    assert all(c['phase']=='retrieval_debate' for c in ret)
    r=[sum(c['total_tokens'] for c in ret),len(ret),v.get('retrieval_calls',v.get('retriever_calls'))]
    return e,r
def proposal(answer,e,ret,call=None):
    io=[sum(z[w] for z in e) for w in ('prompt_tokens','completion_tokens')]
    if call:io=[v+t for v,t in zip(io,call['io'])]
    return [answer,*io,len(e)+int(bool(call)),*ret]
def prepare():
    assert sha(SRC/'freeze.json')=='61eb082866f770eeedf1b2b5234b2db23b313f371a60b2c791a87ed62e38ad0f'
    seal=read(SRC/'freeze.json')
    for p,h in seal.items():assert sha(ROOT/p)==h
    assert sha(SRC/'formal.jsonl')=='8babe5405d95648bfd68283f64252572d28a141f867281ce88c78166e3b203a1'
    raw={(z['key'],z['method']):z for z in map(json.loads,(SRC/'formal.jsonl').read_bytes().splitlines())}
    assert len(raw)==3750
    hashes=read(OLD/'predictions_and_calls_sha256.json')
    rows=read(SRC/'records.json')
    assert len(rows)==len(set(x['key'] for x in rows))==1936
    save('freeze.json',freeze())
    out=[];problems=Counter()
    for x in rows:
        key,ds,q,opts=x['key'],x['ds'],x['question'],x['options']
        rec=read(ROOT/x['archive'],x['sha'])
        assert (rec['dataset']+'/'+rec['id'],rec['question'])==(key,q)
        e,ret=split(rec)
        j=[extract_answer(e[i]['output'],ds) for i in (2,5,8)]
        assert j==x['judges'] and j[-1]==rec['prediction']
        text=e[2].get('actual_sent_prompt') or rec['output']['AnswerStage_Moderator_Round0_InputPrompt']
        assert not e[2]['input_truncated'] and 'Agents responses:' in text
        docs=' '.join(t.partition('Retrieved Content:')[2] for t in re.split(r'\nQuery \d+:',text.partition('Agents responses:')[0]) if 'Retrieved Content:' in t)
        assert docs
        a=early(q,opts,ds,e[:3],docs)
        b=None if a['stop'] else early(q,opts,ds,e[:6],docs)
        end=1 if a['stop'] else 2 if b['stop'] else 3
        pred={f'R{i}':proposal(j[i-1],e[:i*3],ret) for i in (1,2,3)}
        assert sum(pred['R3'][1:3])+ret[0]==x['total']
        win=j[0] if norm(j[0])==norm(j[1]) else j[2]
        pred['Vote']=proposal(win,e,ret)
        pred['FullSolo']=proposal(extract_answer(e[0]['output'],ds),e[:1],ret)
        problems[x['batch']+'|FullSolo_no_marker']+=int(not re.search('(?i)the answer is\\s*:',e[0]['output']))
        pred['G']=pred[f'R{end}']
        for name,arm in {'T':'T0','L':'F','TL':'M0','P':'P0','Q':'Q0','TR':'T1','TLR':'M1'}.items():
            if opts:
                z=raw[key,arm]
                if arm=='F':ans=extract_answer(z['raw'],ds)
                else:
                    assert z['raw'] in ('A','B')
                    ans=opts[x['orientation']^int(arm[-1])^int(z['raw']=='B')]
                r=proposal(ans,e[:8],ret,z)
            else:r=pred['R3']
            pred[name]=r
            pred[name+'G']=pred['G'] if end<3 else r
        pred['Legacy']=proposal(pred['TL'][0],e,ret,raw[key,'M0']) if x.get('drift') else pred['R3']
        pred['R2simple']=pred['R2'] if not opts else pred['T']
        pred['R2ledger']=pred['R2'] if not opts else pred['TL']
        for m in ('G','TG','LG','TLG','PG','QG','TRG','TLRG'):
            assert pred[m][3]==end*3
            if end<3:assert pred[m]==pred['R'+str(end)]
        other={}
        if x['batch']=='full1000':
            for n in ['DRAG-NoRetDebate','NoRelation']:
                rel='predictions_and_calls/formal1000/records/'+n+'/'+ds+'_'+rec['id']+'.json'
                v=read(OLD/rel,hashes[rel])
                assert v['question']==q and v['dataset']==ds and v['id']==rec['id']
                other[n]=hashes[rel]
                if n=='NoRelation':
                    cs=v['calls'];resp=[c for c in cs if c['phase']=='response']
                    assert len(resp)==9 and sum(c['total_tokens'] for c in cs)==v['total_tokens']
                    assert extract_answer(resp[-1]['output'],ds)==v['prediction']
                    pred['NoRelation']=proposal(v['prediction'],resp,[v['total_tokens']-sum(c['total_tokens'] for c in resp),len(cs)-9,v['retrieval_calls']])
                else:
                    ne,nr=split(v)
                    assert nr==[0,0,1] and extract_answer(ne[-1]['output'],ds)==v['prediction']
                    pred['DenseSolo']=proposal(extract_answer(ne[0]['output'],ds),ne[:1],nr)
                    problems['full1000|DenseSolo_no_marker']+=int(not re.search('(?i)the answer is\\s*:',ne[0]['output']))
                    pred['DenseR1']=proposal(extract_answer(ne[2]['output'],ds),ne[:3],nr)
                    pred['DenseR3']=proposal(v['prediction'],ne,nr)
        out.append({**{k:x[k] for k in ['key','batch','ds','question','archive','sha','options']},
            'others_sha':other,'stage1':a,'stage2':b,'end':end,'off3':bool(x.get('drift')),
            'tail_choices':opts if end==3 else None,'pred':pred})
    save('predictions.json',out)
    save('receipt.json',{'n':len(out),'freeze':sha(D/'freeze.json'),'predictions':sha(D/'predictions.json'),
         'solo_extract':dict(problems),'counts':dict(Counter(x['batch']+'|'+x['ds']+'|'+str(x['end']) for x in out))})
    print(read(D/'receipt.json'))
if __name__=='__main__':prepare()
