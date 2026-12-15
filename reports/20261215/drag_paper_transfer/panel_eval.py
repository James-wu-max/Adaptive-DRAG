"""Score the frozen matched panel with the same native text metrics."""
from evaluate import *
def paneval():
    a=read(D/'panel_receipt.json')
    assert a['sha']==sha(D/'panel_raw.jsonl') and read(D/'panel_freeze.json')=={k:sha(Path(k)) for k in read(D/'panel_freeze.json')}
    data=[json.loads(z) for z in (D/'panel_raw.jsonl').read_bytes().splitlines()]
    lookup={(r['key'],r['method']):r for r in data}
    assert len(data)==len(lookup)==a['n']==416
    group=read(D/'panel_inputs.json')
    prev={x['key']:x for x in read(D/'transfer_scored.json')}
    methods=['MAD','IRCoT','Iter-RetGen','FLARE','SuRe']
    panel=[];errors=[];pi=[]
    for x in group:
        key=x['key'];ds=x['ds']
        if ds=='PopQA':
            r=lookup[key,'DRAG']
            assert 'error' not in r and not base.options(x['question'])
            e=r['calls'][-9:];assert len(e)==9 and e[-1]['output']==r['answer']
            ctrl=sum(c['total_tokens'] for c in r['calls'][:-9])
            v=dict(**x,**replay(ds,x['question'],e,r['moderator_context'],ctrl,len(r['searches'])))
            for k in ('gen','rag'):
                z=lookup[key,k];c,=z['calls']
                v['methods'][k]=action(0,z['answer'],[c['prompt_tokens'],c['completion_tokens']],1,len(z['searches']))
            pi.append(v)
        else:
            v=prev[key]
            for k in methods:
                z=lookup[key,k]
                if 'error' in z:
                    errors.append(z)
                    v['methods'][k]=dict(pred='',answer_io=None,ctrl=None,calls=0,search=0,total=None,scores=[0.,0.],failed=True)
                    continue
                ev=z['calls']
                m=action(0,z['answer'],[sum(c[t] for c in ev) for t in ('prompt_tokens','completion_tokens')],len(ev),len(z['searches']))
                m.update(scores=evaluate(ds,m['pred'],v['refs']),cap=sum(c['finish_reason']=='length' for c in ev))
                v['methods'][k]=m
            panel.append(v)
    save('pop_actions.json',pi)
    gold={'PopQA/'+v['id']:v['golden_answers'] for v in map(json.loads,(ROOT/'dataset/PopQA/dev.jsonl').read_bytes().splitlines())}
    for r in pi:
        r['refs']=gold[r['key']]
        for z in r['methods'].values():z.update(scores=evaluate(r['ds'],z['pred'],r['refs']))
    panel+=pi
    print('panel failures',len(errors))
    save('panel_failures.json',errors)
    save('panel_scored.json',panel)
    results=summary(panel)
    both=[dict(x,ds='balanced64') for x in panel if x['ds']!='PopQA']
    # Aggregate equal dataset sizes and retain per-dataset statistics separately.
    results.update(summary(both))
    save('panel_statistics.json',results)
if __name__=='__main__':paneval()
