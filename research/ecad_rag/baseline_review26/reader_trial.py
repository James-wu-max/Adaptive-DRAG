"""Fresh reader counterfactuals on the exact passages returned in each committed B1 record."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import time
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ECAD = HERE.parent
ROOT = ECAD.parents[1]
sys.path[:0] = [str(ECAD), str(ROOT), str(ROOT/"scripts")]
from run_expansion500 import check_assets
from scripts.matched_e2e_runtime import AsyncGeneration, RequestCache
from scripts.run_matched_end_to_end import Item, PromptTemplate, make_pipeline, write_json
from model.response_control import extract_answer

DATASETS = ("HotpotQA", "2wiki", "NQ", "MuSiQue")
MODEL = ROOT/"models/Llama-3.1-8B-Instruct"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def original_class():
    path = ROOT/"research/20261016/matched_e2e/original_drag.py"
    frozen = json.loads((ECAD/"baseline.json").read_text())["source_sha256"]
    assert sha(path.read_bytes()) == frozen[str(path.relative_to(ROOT))]
    spec = importlib.util.spec_from_file_location("model._reader_review_original", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.DebateAugmentedRAG


def inputs(ds, n):
    cases = []
    for i in range(1,6):
        b = json.loads((ECAD/f"{ds}_500_block{i:02d}.json").read_text())
        folder = ROOT/"experiments"/b["run"]
        assert json.loads((folder/"manifest.json").read_text())["status"]=="completed"
        with sqlite3.connect((folder/"requests.sqlite").as_uri()+"?mode=ro",uri=True) as db:
            for source in b["methods"]["B1"]["rows"]:
                key = source["id"]
                path = folder/"records/Original_DRAG"/f"{ds}_{key}.json"
                data = path.read_bytes()
                assert sha(data)==source["record_sha256"]
                raw = json.loads(data)
                first = raw["search_events"][0]
                hits = json.loads(db.execute("SELECT value FROM requests WHERE key=?",(first["key"],)).fetchone()[0])
                assert raw["status"]=="completed" and first["query"]==raw["question"] and len(hits)==3
                assert [h["corpus_index"] for h in hits]==first["selected_indices"]
                events = [e for e in raw["generation_events"] if e["phase"]!="response"]
                cases.append({"dataset":ds,"id":key,"question":raw["question"],"first":{raw["question"].strip():hits},
                              "final":raw["output"]["QueryStage_QueryPool"],"original_sha256":source["record_sha256"],
                              "query_tokens":sum(e["total_tokens"] for e in events),"query_calls":len(events),
                              "retrieval_calls":len(raw["search_events"])})
    assert len(cases)==len({c["id"] for c in cases})==500
    check = sorted(cases[32:], key=lambda c:sha(f"audit-replay:{ds}:{c['id']}".encode()))[:16]
    ids = {c["id"] for c in check}
    for c in cases:c["replay"] = c["id"] in ids
    return cases[:n]


def one(case, runtime, original):
    ds=case["dataset"]
    row={k:case[k] for k in ("id","dataset","question")}
    pipe=make_pipeline(original,row,runtime)
    result = {**row,"original_sha256":case["original_sha256"],"arms":{}}
    for arm in ("C","R","D"):
        if arm=="C":
            system={"role":"system","content":"Answer the question based on your own knowledge. Output only the final answer with no explanations or additional text."}
        else:
            system=pipe._answer_only_message(case["first"] if arm=="R" else case["final"])
        messages=[system,{"role":"user","content":f"Question: {case['question']}\n"}]
        _,raw=pipe._generate_messages(messages)
        e=pipe.events[-1]
        assert e["total_tokens"]==e["prompt_tokens"]+e["completion_tokens"]
        result["arms"][arm]={"raw":raw,"prediction":extract_answer(raw,ds),"key":e["key"],
            "prompt_tokens":e["prompt_tokens"],"completion_tokens":e["completion_tokens"],"reader_tokens":e["total_tokens"],
            "total_tokens":e["total_tokens"]+(case["query_tokens"] if arm=="D" else 0),
            "llm_calls":1+(case["query_calls"] if arm=="D" else 0),
            "retriever_calls":case["retrieval_calls"] if arm=="D" else int(arm=="R"),
            "finish_reason":e["finish_reason"],"input_truncated":e["input_truncated"],"cache_hit":e["reused_physical_request"]}
    if case["first"]==case["final"]:
        assert result["arms"]["R"]["key"]==result["arms"]["D"]["key"] and result["arms"]["R"]["raw"]==result["arms"]["D"]["raw"]
    if case["replay"]:
        item=Item(row);pipe.phase="response"
        original.answer_stage_debate(pipe,item,case["final"])
        assert len(pipe.events)==12
        result["replay"]={"raw":item.output["pred"],"prediction":extract_answer(item.output["pred"],ds),
                          "response_events":pipe.events[3:]}
    return result


def main(out,n):
    check_assets()
    original=original_class()
    cfg={"framework":"hf","generator_max_input_len":4096,"generator_model_path":str(MODEL),"generator_model":"llama3-8B-instruct"}
    spec=json.loads((ECAD/"baseline.json").read_text())
    contract=sha((sha((HERE/"protocol.md").read_bytes())+sha(Path(__file__).read_bytes())+json.dumps(spec,sort_keys=True)).encode())
    lists=[inputs(ds,n) for ds in DATASETS]
    cases=[c for group in zip(*lists,strict=True) for c in group]
    write_json(out/"audit_contract.json",{"protocol_sha256":sha((HERE/"protocol.md").read_bytes()),"request_contract":contract,
               "model":str(MODEL),"source_hashes":[c["original_sha256"] for c in cases],"n":len(cases),"workers":8})
    template=PromptTemplate(cfg);cache=RequestCache(out/"requests.sqlite")
    print("Loading local Llama for",len(cases),"cases",flush=True)
    gen=AsyncGeneration(MODEL,cache,contract)
    start=time.monotonic()
    try:
        rt=SimpleNamespace(template=template,generation=gen)
        with ThreadPoolExecutor(max_workers=8) as ex:
            jobs=[ex.submit(one,c,rt,original) for c in cases]
            for i,f in enumerate(as_completed(jobs),1):
                row=f.result();write_json(out/"predictions"/row["dataset"]/(row["id"]+".json"),row)
                if i==1 or i%50==0 or i==len(cases):
                    print(i,len(cases),round(time.monotonic()-start,1),flush=True)
                    write_json(out/"progress.json",{"completed":i,"expected":len(cases),"physical_calls":gen.physical_calls,"physical_tokens":gen.physical_tokens})
    finally:gen.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--per-dataset",type=int,choices=[2,500],default=500)
    args=parser.parse_args();main(args.out,args.per_dataset)
