"""Preserve each dev32 prefix and freeze 468 additional questions without consulting outcomes."""
import collections
import hashlib
import json
import re
import subprocess
import unicodedata
from pathlib import Path
import pyarrow.parquet as pq
from prepare_other_dev import BASE,file_hash

OUT=BASE/"expansion500"
DATA={"HotpotQA":("hotpot_dev32.jsonl","dataset/HotpotQA/dev.jsonl"),"2wiki":("2wiki_dev32.jsonl","dataset/2wiki/dev.jsonl"),
      "NQ":("NQ_dev32.jsonl","dataset/NQ/dev.jsonl"),"MuSiQue":("MuSiQue_dev32.jsonl","tmp/ecad_datasets/musique_dev.jsonl")}

def normal(q):
    return " ".join(re.findall(r"[^\W_]+",unicodedata.normalize("NFKC",q).casefold()))

def lines(p):return list(map(json.loads,p.open()))

def emit(p,rows):
    with p.open("x") as out:
        for r in rows:out.write(json.dumps(r,ensure_ascii=False)+"\n")

def facts(meta):
    ctx=meta.get("context",{});sf=meta.get("supporting_facts",{})
    if not sf:return [],"no_sentence_annotations"
    texts=ctx.get("sentences",ctx.get("content",[]))
    docs=collections.defaultdict(list)
    for t,body in zip(ctx["title"],texts,strict=True):docs[t].append(body)
    result=[]
    for t,i in zip(sf["title"],sf["sent_id"],strict=True):
        candidates={body[i] for body in docs[t] if 0<=i<len(body)}
        if not candidates:return [],"unresolved_reference_pointer"
        if len(candidates)>1:return [],"nonunique_support_text"
        result.append({"title":t,"sentence_id":i,"text":candidates.pop()})
    return result,"available" if result else "no_sentence_annotations"

def main():
    OUT.mkdir(exist_ok=False)
    previous=subprocess.check_output(["git","ls-files","research/*/*/data/*questions.jsonl","research/*/*/samples*.jsonl"],text=True).splitlines()
    previous=[Path(p) for p in previous if "/source" not in p and "/ecad_rag/" not in p]
    used=collections.defaultdict(set); known_q=collections.defaultdict(set)
    for p in previous:
        for r in lines(p):
            ds=r.get("dataset");qid=r.get("id");q=r.get("question")
            if ds in DATA and qid is not None:used[ds].add(str(qid))
            if ds in DATA and isinstance(q,str):known_q[ds].add(normal(q))
    support=Path("reports/20261119/evidence_headroom_probe/public_hotpot_distractor_validation.parquet")
    assert file_hash(support)=="c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6"
    selected={}; manifest={}
    for ds,(prefix_name,source) in DATA.items():
        pool=lines(Path(source));prefix=lines(BASE/prefix_name);byid={r["id"]:r for r in pool}
        assert len(pool)==len(byid) and len(prefix)==32
        entries=[byid[r["id"]] for r in prefix]
        assert all(r["question"]==u["question"] and r["golden_answers"]==u["golden_answers"] for r,u in zip(prefix,entries,strict=True))
        blocked=used[ds]|{r["id"] for r in entries}
        qseen=known_q[ds]|{normal(r["question"]) for r in entries}
        ranked=sorted(pool,key=lambda r:hashlib.sha256(f"ECAD-expand500:2024:{ds}:{r['id']}".encode()).digest())
        for r in ranked:
            n=normal(r["question"])
            if r["id"] in blocked or n in qseen:continue
            entries.append(r);qseen.add(n)
            if len(entries)==500:break
        assert len(entries)==500 and len({r["id"] for r in entries})==500
        selected[ds]=entries
        coords=[{"dataset":ds,"id":r["id"],"question":r["question"],"golden_answers":r["golden_answers"]} for r in entries]
        emit(OUT/f"{ds}_samples.jsonl",coords)
        manifest[ds]={"source":source,"source_sha256":file_hash(Path(source)),"n":500,"prefix":32,"additional":468,
                      "historical_ids_in_exclusion_set":len(used[ds]),"historical_questions_in_exclusion_set":len(known_q[ds]),
                      "sample_sha256":file_hash(OUT/f"{ds}_samples.jsonl")}
    # Look up offline evidence only after all IDs have been fixed in every dataset.
    wanted={r["question"] for r in selected["HotpotQA"]}; public=collections.defaultdict(list)
    for batch in pq.ParquetFile(support).iter_batches(batch_size=256):
        for r in batch.to_pylist():
            if r["question"] in wanted:public[r["question"]].append(r)
    for ds,entries in selected.items():
        labels=[]
        for r in entries:
            m=r.get("metadata",{});context=m;status=None
            if ds=="HotpotQA":
                matches=[x for x in public[r["question"]] if x["answer"] in r["golden_answers"]]
                if len(matches)==1:context=matches[0]
                else:status="no_unique_aligned_public_question"
            f,why=facts(context) if status is None else ([],status)
            labels.append({"id":r["id"],"question":r["question"],"facts":f,"annotation_status":why,
                           "type":f'hops_{len(m["question_decomposition"])}' if ds=="MuSiQue" else m.get("type")})
        emit(OUT/f"{ds}_offline.jsonl",labels)
        manifest[ds].update(offline_sha256=file_hash(OUT/f"{ds}_offline.jsonl"),
                            annotation_status=dict(collections.Counter(r["annotation_status"] for r in labels)))
    doc={"datasets":manifest,"excluded_known_manifests":{str(p):file_hash(p) for p in previous},
         "selection":"Development prefix 32 plus 468 by SHA256(ECAD-expand500:2024:dataset:id). Exclude IDs and normalized duplicate question text in the listed historical manifests and in the prefix/additions. No outcome, difficulty or support label filtering.",
         "scope":"Converted public development sets. Report full 500 and the reserved additional 468 separately. Previous unrecorded exposure or model pretraining exposure cannot be excluded.",
         "generation":"Shared local Llama, E5, full Wiki18, frozen decoding. Evaluate each method under the same worker setting for the 500-pair study, including the prefix; do not splice latency or predictions from differently batched older runs."}
    doc.update(inference_revision="594d3e6c1308d8810f566259149b8892e379aac0",workers=8,block_size=100)
    (OUT/"protocol.json").write_text(json.dumps(doc,indent=2,ensure_ascii=False)+"\n")
    print({ds:(d["n"],d["prefix"],d["additional"],d["annotation_status"]) for ds,d in manifest.items()})

if __name__=="__main__":main()
