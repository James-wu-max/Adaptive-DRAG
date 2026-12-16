"""Exploratory check. Do not replace frozen predictions."""
from compete import *
from scripts.run_cached_response_ablation import answer_scores
def main():
    cases=read(D/'paired.json')
    logs={v['key']:v for v in map(json.loads,(OUT/'original.jsonl').read_bytes().splitlines()) if v['method']=='LASE'}
    details=[];aggregates={}
    for x in cases:
        z=logs[x['key']];a=x['methods']['LASE']['answer'];pred=a
        # Keep the last extractable answer if final empty, even if uncertainty was high.
        if not a:
            pred=next((s['answer'] for s in reversed(z['signals'][:-1]) if valid(s['answer'])),a)
        project=extract_answer(z['events'][-1]['output'],x['ds'])
        for name,p in [('as_run',a),('fallback',pred),('project_extractor',project)]:
            scores=answer_scores(p,x['refs'],'hotpotqa')
            row=aggregates.setdefault(name,dict(n=0,hits=0,sum_f1=0.,empty=0))
            row['n']+=1;row['hits']+=int(scores['em']);row['sum_f1']+=scores['f1'];row['empty']+=int(not p)
        if a!=pred:details.append(dict(key=x['key'],new=pred,reference=x['refs']))
    for r in aggregates.values():
        r['em']=r['hits']/r['n'];r['f1']=r['sum_f1']/r['n']
    print(aggregates)
    put(D/'sensitivity.json',dict(results=aggregates,recovered=details))
if __name__=='__main__':main()
