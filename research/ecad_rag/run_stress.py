"""Pair B1 and B4 on immutable evidence packets; open the gold file only after predictions exist."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import statistics
import subprocess
import sys
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT),str(ROOT/"scripts")]
from scripts.run_matched_end_to_end import PromptTemplate, run_variant, write_json
from scripts.matched_e2e_runtime import AsyncGeneration, RequestCache
from scripts.run_cached_response_ablation import answer_scores
from finish_stage2 import check_branch, record


class Packet:
    fixed_packet=True
    def __init__(self,row):
        self.docs=row["documents"]
        self.key=hashlib.sha256(json.dumps(self.docs,sort_keys=True).encode()).hexdigest()
    def search(self,query):
        return [dict(d,rank=i,score=0.) for i,d in enumerate(self.docs,1)],False,self.key


def conflict_scores(details):
    counts=Counter()
    for r in details:
        if r["method"]!="ECAD_B4":continue
        truth=r["condition"] in {"INTER_EVIDENCE_CONTRADICTION","TEMPORAL_CONFLICT"}
        pred=r["cited_conflict"]
        key=("tp" if truth else "fp") if pred else ("fn" if truth else "tn")
        counts[key]+=1
    tp,fp,fn=(counts[k] for k in ("tp","fp","fn"))
    return {**{k:counts[k] for k in ("tp","fp","fn","tn")},
            "f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}


def infer(n,out):
    online=list(map(json.loads,(HERE/"stress_inputs.jsonl").open()))
    protocol=json.loads((HERE/"stress_protocol.json").read_text())
    if n==7:online=[r for r in online if r["id"] in protocol["pilot_ids"]]
    assert len(online)==n
    model=ROOT/"models/Llama-3.1-8B-Instruct"
    contract={"input_sha256":hashlib.sha256((HERE/"stress_inputs.jsonl").read_bytes()).hexdigest(),
              "model_config_sha256":hashlib.sha256((model/"config.json").read_bytes()).hexdigest(),
              "asset_manifest_sha256":json.loads((HERE/"baseline.json").read_text())["source_sha256"]["research/20261030/relation_validation/assets_sha256.json"],
              "model_path":str(model),"temperature":0,"top_p":1,"seed":2024,"max_input":4096,"max_output":256}
    digest=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest()
    if n==35:
        prior=json.loads((HERE/"stress7_result.json").read_text());src=ROOT/"experiments"/prior["run"]
        assert json.loads((src/"contract.json").read_text())==contract
        with sqlite3.connect((src/"requests.sqlite").as_uri()+"?mode=ro",uri=True) as old, sqlite3.connect(out/"requests.sqlite") as new:old.backup(new)
    write_json(out/"contract.json",contract)
    cfg={"framework":"hf","generator_max_input_len":4096,"generator_model_path":str(model),"generator_model":"llama3-8B-instruct"}
    template=PromptTemplate(cfg); generation=AsyncGeneration(model,RequestCache(out/"requests.sqlite"),digest)
    spec=importlib.util.spec_from_file_location("model._stress_original",ROOT/"research/20261016/matched_e2e/original_drag.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    try:
        with ThreadPoolExecutor(max_workers=8) as ex:
            futures={}
            for row in online:
                env=SimpleNamespace(template=template,generation=generation,retrieval=Packet(row))
                for m in ("Original_DRAG","ECAD_B4"):
                    inp={"dataset":"HotpotQA","question":row["question"],"id":row["id"],"golden_answers":["__offline_only__"]}
                    future=ex.submit(run_variant,m,inp,env,module.DebateAugmentedRAG)
                    futures[future]=out/"records"/m/(row["id"]+".json")
            for f in as_completed(futures):
                r=f.result()
                for k in ("em","f1","golden_answers"):r.pop(k,None)
                write_json(futures[f],r)
        print("Completed blind inference",len(futures),flush=True)
    finally:generation.close()
    labels={r["id"]:r for r in map(json.loads,(HERE/"stress_labels.jsonl").open())}
    details=[]
    for row in online:
        for m in ("Original_DRAG","ECAD_B4"):
            path=out/"records"/m/(row["id"]+".json");r=json.loads(path.read_text());o=r["output"]
            if r["status"]!="completed":raise RuntimeError(r["error"])
            label=labels[row["id"]];scores=answer_scores(r["prediction"],label["answers"],"hotpotqa")
            if m=="ECAD_B4":
                passed=o["ECAD_Retrieval_Stop"]["status"]=="SUFFICIENT"
                conflict=any(set(c["for"]) and set(c["against"]) and len(set(c["for"]+c["against"]))>=2
                             for c in o["ECAD_Final_Ledger"]["claims"].values())
            else:
                judges=[v for k,v in o.items() if k.startswith("QueryStage_Moderator_Round") and k.endswith("_Output")]
                passed="Proponent" in judges[-1];conflict=None
            details.append({"id":r["id"],"base_id":label["base_id"],"condition":label["condition"],"method":m,
                "prediction":r["prediction"],**scores,"retrieval_pass":passed,"cited_conflict":conflict,"calls":r["llm_calls"],
                "tokens":r["total_tokens"],"response_rounds":sum(k.startswith("AnswerStage_Moderator_Round") and k.endswith("_Output") for k in o),
                "record_sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    groups=defaultdict(list)
    for row in details:groups[row["method"],row["condition"]].append(row)
    summary={m:{c:{"n":len(rows),**{k:statistics.mean(r[k] for r in rows) for k in ("em","f1","retrieval_pass","calls","tokens","response_rounds")},
                     "conflicts_with_two_sources":sum(r["cited_conflict"] is True for r in rows) if m=="ECAD_B4" else None}
                for (method,c),rows in groups.items() if method==m} for m in ("Original_DRAG","ECAD_B4")}
    sufficiency={}
    for m in ("Original_DRAG","ECAD_B4"):
        clean=groups[m,"NONE"];missing=groups[m,"EVIDENCE_INSUFFICIENCY"]
        tp=sum(r["retrieval_pass"] for r in clean);fp=sum(r["retrieval_pass"] for r in missing)
        sufficiency[m]={"clean_n":len(clean),"missing_n":len(missing),"clean_pass":tp,"missing_pass":fp,
                        "clean_pass_rate":tp/len(clean),"false_pass_on_missing":fp/len(missing),
                        "controlled_accuracy":(tp+len(missing)-fp)/(len(clean)+len(missing)),
                        "false_discovery_among_clean_or_missing_pass":fp/(tp+fp) if tp+fp else None}
    write_json(out/"results.json",{"run":out.name,"n_cases":n,"condition_metrics":summary,"rows":details,
        "controlled_sufficiency":sufficiency,
        "controlled_conflict":conflict_scores(details),
        "scope":"Coverage-screened, naturally returned clean development packets plus controlled perturbations; no retrieval by gold titles. Not natural-distribution QA accuracy. Gate pass on missing/conflict conditions is a stress proxy. Original_DRAG reports its published judge-stop event."})

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("size",type=int,choices=[7,35]);ap.add_argument("--out",type=Path);a=ap.parse_args()
    if a.out:infer(a.size,a.out)
    else:
        check_branch();name=f"stress{a.size}_result"
        if (HERE/(name+".json")).exists():raise FileExistsError(name)
        cmd=[sys.executable,"scripts/run_versioned_experiment.py","--name","ecad_"+name,"--config",str(HERE/"stress_protocol.json"),
             "--data",str(HERE/"stress_inputs.jsonl"),"--data",str(HERE/"stress_labels.jsonl"),"--seed","2024","--",sys.executable,"-u",__file__,str(a.size),"--out","{run_dir}"]
        env=dict(os.environ,CUDA_VISIBLE_DEVICES="0",HF_HUB_OFFLINE="1",VLLM_NO_USAGE_STATS="1",PYTHONHASHSEED="0",TOKENIZERS_PARALLELISM="false",OMP_NUM_THREADS="8")
        receipt=subprocess.check_output(cmd,text=True,env=env)
        run=Path(json.loads(receipt.strip().splitlines()[-1])["run_dir"])
        record(name,json.loads((run/"results.json").read_text()))
