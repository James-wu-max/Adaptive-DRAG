"""Supplementary MuSiQue paragraph-title/span evaluation; references are never passed to inference."""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sqlite3
import statistics
from finish_stage2 import HERE,record
from score_baseline import norm

PUBLIC=Path("tmp/ecad_datasets/musique_ans_v1.0_dev.jsonl")
HASH="15fa63794d18a94ce12411aca6e2327e65b6e83b0b1490efab3f1962e48abf3b"
URL="https://huggingface.co/datasets/bdsaglam/musique/resolve/22873a405dd809893b22ada0b499299fb612d2df/musique_ans_v1.0_dev.jsonl"

def annotations():
    assert hashlib.sha256(PUBLIC.read_bytes()).hexdigest()==HASH
    converted=Path("tmp/ecad_datasets/musique_dev.jsonl")
    assert hashlib.sha256(converted.read_bytes()).hexdigest()=="d1cc08bcc91b060ba67c1e12881789e1315fb9f85d46f03a3413dd5e0f2ed02c"
    signature=lambda rows: [(s["id"],s["paragraph_support_idx"]) for s in rows]
    decompositions={r["id"]:signature(r["metadata"]["question_decomposition"]) for r in map(json.loads,converted.open())}
    byq=defaultdict(list)
    for r in map(json.loads,PUBLIC.open()):byq[r["question"]].append(r)
    targets=list(map(json.loads,(HERE/"expansion500/MuSiQue_samples.jsonl").open()))
    aligned={}
    for q in targets:
        matched=[r for r in byq[q["question"]] if r["answerable"] and
                 set([r["answer"],*r["answer_aliases"]])&set(q["golden_answers"]) and
                 signature(r["question_decomposition"])==decompositions[q["id"]]]
        if len(matched)!=1:continue
        r=matched[0]
        ids={s["paragraph_support_idx"] for s in r["question_decomposition"]}
        pars={p["idx"]:p for p in r["paragraphs"] if p["is_supporting"]}
        if not ids or ids!=set(pars):continue
        aligned[q["id"]]={"public_id":r["id"],"paragraphs":list(pars.values())}
    return aligned

def reference_payload():
    aligned=annotations()
    ref={"source":URL,"sha256":HASH,"scope":"Supplementary official-format answerable development paragraphs. Match by exact question, compatible reference answer, ordered subquestion IDs/paragraph indices, and equality between supporting flags and decomposition paragraph indices. No resampling. Labels opened only offline. These are paragraph references, not sentence annotations.",
         "n":len(aligned),"paragraphs":sum(len(r["paragraphs"]) for r in aligned.values()),
         "items":{q:{"public_id":r["public_id"],"refs":[{"index":p["idx"],"title":p["title"],"text_sha256":hashlib.sha256(p["paragraph_text"].encode()).hexdigest()} for p in r["paragraphs"]]} for q,r in aligned.items()}}
    return ref

def reference():
    ref=reference_payload()
    record("MuSiQue_public_paragraph_alignment",ref)
    print(ref["n"],ref["paragraphs"])

def coverage(refs,docs):
    titles={norm(p["title"]) for p in refs}
    text=[(norm(d["title"])," "+norm(d["contents"].partition("\n")[2])+" ") for d in docs]
    seen={t for t,_ in text}
    strict=sum(any(t==norm(p["title"]) and " "+norm(p["paragraph_text"])+" " in body for t,body in text) for p in refs)
    return {"title_recall":len(titles&seen)/len(titles),"title_chain_complete":int(titles<=seen),"whole_paragraph_span_recall":strict/len(refs)}

def evaluate(n):
    ref=annotations()
    reports=[]
    if n in (4,32):
        x=json.loads((HERE/f"MuSiQue_comparison{n}.json").read_text())
        reports.append([(v["variant"],v) for v in x["methods"].values()])
    else:
        assert (HERE/"MuSiQue_500_result.json").exists()
        for i in range(1,6):
            x=json.loads((HERE/f"MuSiQue_500_block{i:02d}.json").read_text())
            reports.append([(v["variant"],v) for v in x["methods"].values()])
    groups=defaultdict(list);runs=[]
    for bundle in reports:
        for method,report in bundle:
            d=Path("experiments")/report["run"];runs.append(report["run"])
            with sqlite3.connect((d/"requests.sqlite").resolve().as_uri()+"?mode=ro",uri=True) as db:
                for row in report["rows"]:
                    if row["id"] not in ref:continue
                    path=d/"records"/method/f"MuSiQue_{row['id']}.json"
                    assert hashlib.sha256(path.read_bytes()).hexdigest()==row["record_sha256"]
                    r=json.loads(path.read_text());o=r["output"];pars=ref[row["id"]]["paragraphs"]
                    first=json.loads(db.execute("SELECT value FROM requests WHERE key=?",(r["search_events"][0]["key"],)).fetchone()[0])
                    final=[h for hits in o["QueryStage_QueryPool"].values() for h in hits]
                    response=[h for hits in o.get("ECAD_Response_Context",o["QueryStage_QueryPool"]).values() for h in hits]
                    groups[method].append({"id":row["id"],"first":coverage(pars,first),"final":coverage(pars,final),"response":coverage(pars,response)})
    result={m:{"n_aligned":len(rows),"metrics":{pos:{k:statistics.mean(r[pos][k] for r in rows) for k in rows[0][pos]} for pos in ("first","final","response")},"rows":rows} for m,rows in groups.items()}
    record("MuSiQue_paragraph_metrics"+str(n),{"n_questions":n,"runs":sorted(set(runs)),"source_sha256":HASH,
           "scope":"Gold title recall and full-title-chain rate are article-level proxies. Exact whole-paragraph span is a conservative coverage check against the Wiki18 passage corpus. Neither is a sentence-level Supporting Facts score; missing alignments do not remove questions from QA.","methods":result})
    print({m:round(v["metrics"]["response"]["title_recall"],4) for m,v in result.items()})

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=["align","4","32","500"])
    stage=p.parse_args().stage;reference() if stage=="align" else evaluate(int(stage))
