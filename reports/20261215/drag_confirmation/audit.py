"""Post-run integrity check. Read-only on frozen data. No generation."""
from run import *
from scripts.run_cached_response_ablation import answer_scores
import re
def audit():
    receipt=read(OUT/'receipt.json')
    assert files()==read(D/'seal.json')['files']
    assert read(D/'statistics.json')['decisions']==sha(D/'decisions.json')
    rows=read(D/'paired.json');by={v['key']:v for v in rows}
    assert len(by)==len(rows)==1000
    prompts={}
    with gzip.open(OUT/'prompts.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            k,ids,stop,limit,ab=json.loads(line)
            assert k==sha(json.dumps([ids,stop,limit,ab]).encode()) and k not in prompts
            assert 0<len(ids)<=4096
            prompts[k]=(len(ids),limit,ab)
    assert len(prompts)==sum(s['physical'] for s in receipt['stages'].values())
    unique={};counts=Counter();gaps=Counter();coverage=Counter()
    changed=[];issues=[]
    for group in ('engineering','original','baselines'):
        path=OUT/(group+'.jsonl')
        assert sha(path)==receipt['stages'][group]['sha']
        for line in path.open(encoding='utf8'):
            v=json.loads(line);key=v['key'];m=v['method']
            counts[group+'/'+m]+=1
            for event in v['calls']+list(v.get('choices',{}).values()):
                k=event['key'];cnt,limit,ab=prompts[k]
                assert event['prompt_tokens']==cnt and event['completion_tokens']<=limit
                assert event['total_tokens']==event['prompt_tokens']+event['completion_tokens']
                if ab:assert event['output'] in ('A','B') and event['completion_tokens']==1
                if k in unique:assert unique[k]==event['total_tokens']
                unique[k]=event['total_tokens']
            if group=='engineering':continue
            r=by[key];assert r['question']==v['question'] and r['ds']==v['ds']
            if not v['answer'].strip():issues.append([key,m,'empty'])
            if m!='DRAG':
                z=r['actions'][m]
                assert z[0]==v['answer'] and z[1]==sum(c['total_tokens'] for c in v['calls'])
                continue
            e=v['calls'][-9:];opts=v.get('opts')
            docs=' '.join(t.partition('Retrieved Content:')[2] for t in re.split(r'\nQuery \d+:',v['moderator_context'].partition('Agents responses:')[0]) if 'Retrieved Content:' in t)
            first=policy.early(v['question'],opts,v['ds'],e[:3],docs)
            second=None if first['stop'] else policy.early(v['question'],opts,v['ds'],e[:6],docs)
            end=1 if first['stop'] else 2 if second['stop'] else 3
            assert end==r['end'] and first==r['stage1'] and second==r['stage2']
            acts=r['actions'];marks=r['scores']
            assert acts['R3'][1]==sum(z['total_tokens'] for z in v['calls'])
            final=v['calls'][:-9]+e[:end*3]
            if end==3 and opts:
                final[-1]=v['choices']['T0']
                expected=opts[v['orientation']^int(final[-1]['output']=='B')]
            else:expected=base.extract_answer(e[end*3-1]['output'],v['ds'])
            assert acts['TG'][0]==expected and acts['TG'][1]==sum(z['total_tokens'] for z in final)
            assert acts['TG'][5]==end*3
            assert acts['TG'][6:]==acts['R3'][6:]
            for arm,aa in acts.items():
                if aa[0] is None:continue
                z=answer_scores(aa[0],r['refs'],'hotpotqa')
                assert marks[arm][:2]==[z['em'],z['f1']]
            subsection=('option' if opts else 'open')+'/'+str(end)
            diff=marks['TG'][0]-marks['R3'][0]
            sub=v['ds']+'/'+subsection
            coverage[sub+'/n']+=1;coverage[sub+'/delta']+=int(diff)
            reason=first['reason'] if end==1 else second['reason'] if end==2 else ('choice' if opts else 'plain')
            gaps[reason+'/n']+=1;gaps[reason+'/gain']+=int(diff>0);gaps[reason+'/loss']+=int(diff<0)
            if diff or marks['TG'][0]!=marks['AgreeT'][0] or marks['TG'][0]!=marks['RevG'][0]:
                changed.append(dict(key=key,question=v['question'],reference=r['refs'],reason=reason,
                    against_original=diff,against_simple=marks['TG'][0]-marks['AgreeT'][0],
                    options=opts,answers={k:acts[k][0] for k in ['R1','R2','R3','T','G','AgreeT','TG','RevG']},
                    original_trace_keys=[z['key'] for z in e],prefix_sha256=sha(docs.encode())))
    assert set(prompts)==set(unique)
    assert sum(unique.values())==sum(s['tokens'] for s in receipt['stages'].values())
    assert counts['original/DRAG']==1000 and all(counts['baselines/'+m]==1000 for m in METHODS[1:])
    record=dict(logical_records=counts,prompt_checks=len(unique),physical_tokens=sum(unique.values()),issues=issues,
        stop_breakdown=gaps,by_subset=coverage,changed=len(changed))
    save(D/'audit.json',record);save(D/'changed.json',changed)
    print('verified',len(unique),'physical requests',len(changed),'cases',len(issues),'empty')
if __name__=='__main__':audit()
