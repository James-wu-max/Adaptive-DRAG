"""Freeze local 2Wiki and NQ development rows by a label-independent seed and ID ordering."""
import hashlib
import json
from pathlib import Path

BASE=Path(__file__).parent

def file_hash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def prepare(ds, n=32):
    source=Path("dataset",ds,"dev.jsonl")
    rows=list(map(json.loads,source.open()))
    ids=[r["id"] for r in rows]
    assert len(ids)==len(set(ids))
    def order(r):
        return hashlib.sha256(f"ECAD-dev:2024:{ds}:{r['id']}".encode()).hexdigest()
    rows=sorted(rows,key=order)[:n]
    samples=[]; labels=[]
    for r in rows:
        samples.append({"dataset":ds,"id":r["id"],"question":r["question"],"golden_answers":r["golden_answers"]})
        m=r.get("metadata",{})
        facts=[]
        if "supporting_facts" in m:
            titles=dict(zip(m["context"]["title"],m["context"]["content"],strict=True))
            for t,i in zip(m["supporting_facts"]["title"],m["supporting_facts"]["sent_id"],strict=True):
                if t not in titles or not 0<=i<len(titles[t]):
                    raise ValueError(f"Invalid annotated sentence for {ds}/{r['id']}")
                facts.append({"title":t,"sentence_id":i,"text":titles[t][i]})
        labels.append({"id":r["id"],"facts":facts,"type":m.get("type"),"distinct_support_titles":len({f["title"] for f in facts}) if facts else None})
    paths=[]
    for name,data in ((f"{ds}_dev{n}.jsonl",samples),(f"{ds}_offline{n}.jsonl",labels)):
        p=BASE/name
        with p.open("x") as f:
            for r in data:f.write(json.dumps(r,ensure_ascii=False)+"\n")
        paths.append(p)
    return {"dataset":ds,"source":str(source),"source_sha256":file_hash(source),"population":len(ids),
            "frozen_files":{p.name:file_hash(p) for p in paths},"n":n,"facts":sum(len(r["facts"]) for r in labels)}

if __name__=="__main__":
    config={"sampling":"Ascending SHA256 of ECAD-dev:2024:{dataset}:{id}, drawn from development; first four for smoke.",
            "methods":["Original_DRAG","ECAD_B2","ECAD_B3","ECAD_B4"],"workers":8,"seed":2024,
            "comparison":"Within-dataset paired greedy inference; logical token and call totals include shared requests. Do not compare batched wall latency with the HotpotQA single-worker runs.",
            "datasets":[prepare(ds) for ds in ("2wiki","NQ")]}
    with (BASE/"other_development.json").open("x") as f: json.dump(config,f,indent=2);f.write("\n")
    print([(d["dataset"],d["n"],d["facts"]) for d in config["datasets"]])
