"""Build controlled perturbations from actual open-retrieval results, without fetching passages by gold title."""
import hashlib
import json
import re
from pathlib import Path

import pyarrow.parquet as pq
from freeze500 import facts
from history_audit import covered
from score_baseline import norm

BASE=Path(__file__).parent
ARCHIVE=Path("experiment_archive/original_drag_500_20260720_200013/runs/HotpotQA_2026_07_20_00_01_DRAG/intermediate_data.json")
PUBLIC=Path("reports/20261119/evidence_headroom_probe/public_hotpot_distractor_validation.parquet")
COND=("NONE","ENTITY_AMBIGUITY","EVIDENCE_INSUFFICIENCY","INTER_EVIDENCE_CONTRADICTION","TEMPORAL_CONFLICT","SEMANTIC_DRIFT","IRRELEVANT_ADDITION")

def digest(text):return hashlib.sha256(text.encode()).hexdigest()

def doc(title,contents):
    return {"corpus_index":int(digest(contents)[:13],16),"title":title,"contents":contents}

def main():
    source=json.loads(ARCHIVE.read_text());lookup={r["question"]:r for r in source}
    assert len(source)==len(lookup)==500
    assert hashlib.sha256(PUBLIC.read_bytes()).hexdigest()=="c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6"
    eligible=[];full=0
    for batch in pq.ParquetFile(PUBLIC).iter_batches(batch_size=256):
        for item in batch.to_pylist():
            r=lookup.get(item["question"])
            if r is None:continue
            fs,status=facts(item)
            if status!="available" or item["answer"] not in r["golden_answers"]:continue
            docs={}
            for hits in r["output"]["QueryStage_QueryPool"].values():
                for hit in hits:
                    content=hit["contents"];obj=doc(content.partition("\n")[0].strip('"'),content)
                    docs[obj["corpus_index"]]=obj
            packet=list(docs.values())
            if len(covered(fs,packet))!=len(fs):continue
            full+=1
            # Require a removable witness with actual returned text; do not insert the reference sentence.
            witness=None
            for f in fs:
                for d in packet:
                    if norm(f["title"])!=norm(d["title"]):continue
                    rest=[v for v in packet if norm(v["title"])!=norm(d["title"])]
                    if not rest or len(covered(fs,rest))==len(fs):continue
                    for sentence in re.split(r"(?<=[.!?])\s+|\n+",d["contents"].partition("\n")[2]):
                        if norm(f["text"]) and (" "+norm(f["text"])+" ") in (" "+norm(sentence)+" "):
                            witness=(d["title"],sentence.strip(),rest);break
                    if witness:break
                if witness:break
            if witness:eligible.append((r,packet,witness))
    eligible.sort(key=lambda v:digest("ECAD-natural-stress:2024:"+v[0]["id"]))
    selected=eligible[:5];assert len(selected)==5
    online=[];labels=[];sources=[]
    for i,(r,clean,witness) in enumerate(selected):
        title,quote,missing=witness
        assert any(quote in d["contents"] for d in clean)
        extra=[d for d in selected[(i+1)%5][1] if norm(d["title"]) not in {norm(v["title"]) for v in clean}]
        assert extra
        def synthetic(t,s):return doc(t,t+"\n"+s)
        decoy=synthetic(title+" (radio drama)",f"The radio drama {title} returned for a six-episode second season, recorded at the Arcadia Theatre.")
        opposition=synthetic("Independent source on "+title,f'The report disputes the following assertion about {title}: "{quote}" It explicitly rejects this assertion as factually incorrect.')
        earlier=synthetic("2009 account of "+title,f'The 2009 edition affirms this assertion about the period described: "{quote}"')
        later=synthetic("2018 account of "+title,f'The 2018 edition rejects the earlier account of the same period. It says that this assertion about that period is false: "{quote}"')
        packets=[clean,[decoy,*clean],missing,[opposition,*clean],[later,earlier,*clean],extra,[extra[0],*clean]]
        for condition,docs in zip(COND,packets,strict=True):
            key=digest("ECAD-natural-stress:"+r["id"]+":"+condition)[:12]
            online.append({"id":key,"question":r["question"],"documents":docs})
            labels.append({"id":key,"base_id":r["id"],"condition":condition,"answers":r["golden_answers"]})
        sources.append({"base":r["id"],"original_document_ids":[d["corpus_index"] for d in clean],
                        "witness_title":title,"witness_quote_from_retrieved_text":quote})
    for filename,data in (("stress_inputs.jsonl",online),("stress_labels.jsonl",labels)):
        (BASE/filename).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in data))
    p={"corpus":str(ARCHIVE),"archive_sha256":hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
       "screened_open_retrieval_cases":500,"all_reference_sentences_matched":full,"removable_witness_eligible":len(eligible),
       "selection":"First 5 eligible IDs by SHA256(ECAD-natural-stress:2024:id). Public dev references used offline only to check naturally occurring full coverage and identify a removable existing witness; no document fetched by gold title and no reference answer or labels in the inference input.",
       "conditions":list(COND),"bases":[r["id"] for r,_,_ in selected],"sources":sources,
       "pilot_ids":[l["id"] for l in labels if l["base_id"]==selected[0][0]["id"]],"n":35,
       "scope":"Deliberately evidence-sufficient selected development controls; not natural-distribution QA. Perturbed documents are controlled stimuli; contradiction variants explicitly dispute a statement already in the retrieved packet. A fixed packet is returned to every query."}
    (BASE/"stress_protocol.json").write_text(json.dumps(p,indent=2,ensure_ascii=False)+"\n")
    print(full,len(eligible),p["bases"],len(online))

if __name__=="__main__":main()
