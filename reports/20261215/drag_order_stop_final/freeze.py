"""Exclusion-only access to archive IDs. No model sees the reference file."""
import json,hashlib,sys,os,re,subprocess
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent;ROOT=D.parents[2];R=ROOT/'reports'
sys.path.insert(0,str(R/'20261201/drag_complexity_fresh_replication'))
import importlib.util
spec=importlib.util.spec_from_file_location('historical_freeze',sys.path[0]+'/freeze.py');historical=importlib.util.module_from_spec(spec);spec.loader.exec_module(historical)
from preflight import canon,DATA,lines,git,bytes_ok,benchmark_refs,sha
Near=historical.Near
def write(n,x):
    with (D/n).open('x',encoding='utf8',newline='\n') as f:
        if n.endswith('.jsonl'):
            for z in x:f.write(json.dumps(z,ensure_ascii=False)+'\n')
        else:json.dump(x,f,ensure_ascii=False,indent=2)
def main():
    m=json.loads(git('3548d03','research/20261104/retrieval_holdout_validation/data/sample_manifest.json'))
    pools={d:lines(bytes_ok(ROOT/f'dataset/{d}/dev.jsonl',m['source_pools'][d]['sha256'])) for d in DATA}
    prior={d:set(m['exposure_excluded_ids'][d]) for d in DATA}
    txt=set();sources=[];scanned=Counter()
    for name in ['TriviaQA','PopQA']:
        pools[name]=lines((ROOT/'dataset'/name/'dev.jsonl').read_bytes())
        prior[name]=set()
    for parent in ('drag_confirmation','drag_paper_transfer'):
        file=D.parent/parent/('questions.jsonl' if parent=='drag_confirmation' else 'panel_inputs.json')
        records=lines(file.read_bytes()) if parent=='drag_confirmation' else json.loads(file.read_bytes())
        for r in records:
            if r['ds'] in prior:
                prior[r['ds']].add(r['key'].split('/')[1]);txt.add(canon(r['question']))
        sources.append([str(file.relative_to(ROOT)),sha(file.read_bytes())])
    for ds,ids in json.loads((D.parent/'drag_confirmation/excluded_ids.json').read_bytes()).items():prior[ds].update(ids)
    reg=re.compile(r'(?i)(TriviaQA|PopQA)[_/-]((?:dev|test)_\d+)')
    def add(r):
        d=historical.FOLD.get(str(r.get('dataset',r.get('ds',''))).lower())
        if d and r.get('id'):prior[d].add(r['id'])
        if r.get('question'):txt.add(canon(r['question']))
    for batch in benchmark_refs():
        for v in batch:add(v)
    for path,rev in [('research/20261104/retrieval_holdout_validation/data/holdout1600_questions.jsonl','3548d03'),
                     ('research/20261105/llama_sampled_validation/data/sampled_questions.jsonl','3548d03'),
                     *[(f'research/ecad_rag/expansion500/{d}_samples.jsonl','81db20a') for d in DATA]]:
        raw=git(rev,path);sources.append([path,sha(raw)])
        for v in lines(raw):add(v)
    for p in [R/'20261201'/('drag_complexity_fresh_'+k)/'formal.jsonl' for k in ['pilot','replication']]:
        b=p.read_bytes();sources.append([str(p.relative_to(ROOT)),sha(b)])
        for v in lines(b):add(v)
    for p in [R/'20261215/drag_paper_transfer/sample.json',R/'20261215/drag_target_factorial/records.json']:
        raw=p.read_bytes();sources.append([str(p.relative_to(ROOT)),sha(raw)])
        for v in json.loads(raw):
            if v['ds'] in prior:prior[v['ds']].add(v['key'].split('/')[1]);add(v)
    for top in ('experiments','reports','research','output','experiment_archive'):
        for folder,dirs,files in os.walk(ROOT/top,followlinks=False):
            folder=Path(folder)
            dirs[:]=[a for a in dirs if a not in historical.EXCLUDE and not a.startswith('source_') and folder/a!=D]
            recent=any(re.fullmatch(r'2026\d{4}',a) and a>='20261105' for a in folder.relative_to(ROOT).parts)
            for fn in files:
                p=folder/fn
                hit=reg.match(fn)
                if hit:prior['PopQA' if hit[1].lower()=='popqa' else 'TriviaQA'].add(hit[2]);continue
                ma=historical.RE.match(fn)
                if ma:
                    prior[historical.FOLD[ma[1].lower()]].add(ma[2].lower());scanned['filenames']+=1;continue
                if p.is_symlink() or any(w in fn.lower() for w in ('.env','secret','credential','key','job')):continue
                if fn=='intermediate_data.json':
                    for r in json.loads(p.read_bytes()):
                        if isinstance(r,dict):add(r)
                    scanned['intermediate']+=1
                elif recent and top in ('reports','research') and p.suffix in ('.md','.json','.jsonl','.txt') and p.stat().st_size<=8000000:
                    t=p.read_text(encoding='utf8',errors='replace')
                    for hit in reg.finditer(t):prior['PopQA' if hit[1].lower()=='popqa' else 'TriviaQA'].add(hit[2])
                    ids={v.group().lower() for v in historical.IDS.finditer(t)}
                    for d in DATA:prior[d].update(ids)
                    scanned['metadata']+=1
    txt.update(canon(r['question']) for d in pools for r in pools[d] if r['id'] in prior[d])
    near=Near()
    for q in sorted(txt):
        if q:near.add(q)
    chosen=[];gold=[];counts={}
    for d in pools:
        reject=Counter();n=0
        for r in sorted(pools[d],key=lambda r:sha(f"order-stop-20261215-v2|{d}|{r['id']}".encode())):
            q=canon(r['question'])
            if r['id'] in prior[d] or q in txt:reject['prior']+=1;continue
            if near.matches(q):reject['near']+=1;continue
            near.add(q);txt.add(q)
            chosen.append(dict(key=d+'/'+r['id'],ds=d,question=r['question']))
            gold.append(dict(key=d+'/'+r['id'],refs=r['golden_answers']))
            n+=1
            if n==500:break
        counts[d]=dict(n=n,pool=len(pools[d]),blocked=sum(v['id'] in prior[d] for v in pools[d]),rejections=dict(reject))
        assert n==500,counts
    chosen.sort(key=lambda r:sha(('order-stop|2026121511|'+r['key']).encode()))
    assert len(set(canon(x['question']) for x in chosen))==2000
    fmt=[dict(key=r['dataset']+'/'+r['id'],ds=r['dataset'],question=r['question']) for r in lines((R/'20261201/drag_complexity_fresh_replication/format4.jsonl').read_bytes())]
    assert not {x['key'] for x in fmt}&{x['key'] for x in chosen}
    write('questions.jsonl',chosen);write('references.jsonl',gold);write('engineering.jsonl',fmt)
    write('excluded_ids.json',{d:sorted(prior[d]) for d in pools})
    info=dict(counts=counts,scanned=dict(scanned),sources=sources,canon_exposure_plus_selected=len(txt),source_sha={d:sha((ROOT/'dataset'/d/'dev.jsonl').read_bytes()) for d in pools})
    write('selection.json',info);print(counts,scanned)
if __name__=='__main__':main()
