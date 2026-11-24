"""Freeze seven controlled evidence conditions; keep reference answers and condition labels offline."""
import hashlib
import json
from pathlib import Path

base=Path(__file__).parent
source=Path("dataset/retrieval_issue_stress/wiki18_hotpot_dev30.json")
raw=json.loads(source.read_text());items=list(raw["items"])
clean=[r for r in items if r["primary_type"]=="NONE"]
for i,r in enumerate(clean):
    other=clean[(i+1)%len(clean)]
    items.append(dict(r,primary_type="IRRELEVANT_ADDITION",documents=[other["documents"][0],*r["documents"]]))
online=[];labels=[]
for i,r in enumerate(items):
    key=hashlib.sha256(("ECAD-stress:"+r["base_id"]+":"+r["primary_type"]).encode()).hexdigest()[:12]
    docs=[]
    for h in r["documents"]:
        text=h["contents"]
        title=h["title"].strip('"')
        if text.partition("\n")[0].strip('"')!=title:text=title+"\n"+text
        index=int(hashlib.sha256(text.encode()).hexdigest()[:13],16)
        docs.append({"corpus_index":index,"title":title,"contents":text})
    online.append({"id":key,"question":r["question"],"documents":docs})
    labels.append({"id":key,"base_id":r["base_id"],"condition":r["primary_type"],"answers":[r["gold_answer"]]})
assert len({r["id"] for r in online})==35 and len(clean)==5
for filename,data in (("stress_inputs.jsonl",online),("stress_labels.jsonl",labels)):
    with (base/filename).open("x") as f:
        for row in data:f.write(json.dumps(row,ensure_ascii=False)+"\n")
p={"corpus":str(source),"sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"bases":[r["base_id"] for r in clean],
   "conditions":["NONE","ENTITY_AMBIGUITY","EVIDENCE_INSUFFICIENCY","INTER_EVIDENCE_CONTRADICTION","TEMPORAL_CONFLICT","SEMANTIC_DRIFT","IRRELEVANT_ADDITION"],
   "pilot_ids":[r["id"] for r in labels if r["base_id"]==clean[0]["base_id"]],"n":35,
   "scope":"Controlled evidence packets, identical for both methods and returned on each search. Pre-existing enriched development cases, synthetic counterevidence, and an added unrelated passage. Condition names and answer keys excluded from inference."}
with (base/"stress_protocol.json").open("x") as f:json.dump(p,f,indent=2);f.write("\n")
print(len(online),sum(len(r["documents"]) for r in online))
