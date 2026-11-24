"""Paired full-pipeline B1-B4 comparisons on each frozen dataset, with shared physical requests."""
import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from finish_stage2 import HERE, audit, check_branch, paired, paired_test, record
from prepare_other_dev import file_hash
from select500 import gate

def run(ds,n):
    key=f"{ds}_comparison{n}"
    if (HERE/f"{key}.json").exists():raise FileExistsError(key)
    check_branch()
    contract=json.loads((HERE/"other_development.json").read_text())
    info=next(d for d in contract["datasets"] if d["dataset"]==ds)
    for name,digest in info["frozen_files"].items():
        assert file_hash(HERE/name)==digest
    assert file_hash(Path(info["source"]))==info["source_sha256"]
    samples=HERE/f"{ds}_dev32.jsonl";labels=HERE/f"{ds}_offline32.jsonl"
    methods=contract["methods"]
    cmd=[sys.executable,"scripts/run_versioned_experiment.py","--name",f"ecad_{ds}_paired{n}",
         "--config",str(HERE/"other_development.json"),"--data",str(samples),"--data",str(labels),"--seed","2024","--",
         sys.executable,"-u","scripts/run_matched_end_to_end.py","--samples",str(samples),"--per-dataset",str(n),
         "--variants",*methods,"--workers",str(contract["workers"]),"--output-dir","{run_dir}"]
    if n==32:
        pilot=json.loads((HERE/f"{ds}_comparison4.json").read_text())
        cmd.extend(["--seed-cache-from",str(Path("experiments")/pilot["run"]/"requests.sqlite")])
    env=dict(os.environ,CUDA_VISIBLE_DEVICES="0",OMP_NUM_THREADS="8",OPENBLAS_NUM_THREADS="8",MKL_NUM_THREADS="8",
             HF_HUB_OFFLINE="1",HF_DATASETS_OFFLINE="1",VLLM_NO_USAGE_STATS="1",PYTHONHASHSEED="0",TOKENIZERS_PARALLELISM="false")
    receipt=subprocess.check_output(cmd,env=env,text=True)
    folder=Path(json.loads(receipt.strip().splitlines()[-1])["run_dir"])
    questions={r["id"]:r["question"] for r in map(json.loads,samples.open())}
    reports={m:audit(folder,labels,m,ds,questions) for m in methods}
    comparisons={}
    for prev,now in zip(methods,methods[1:]):
        a,b=reports[prev],reports[now]
        assert [r["id"] for r in a["rows"]]==[r["id"] for r in b["rows"]]==list(questions)[:n]
        c=paired(a,b);c["baseline_method"]=prev
        if n==32:
            scored=lambda rows:{(ds,r["id"]):r for r in rows}
            c["bootstrap_95"]=paired_test(scored(a["rows"]),scored(b["rows"]),seed=2024)["ci95_unadjusted_stratified_bootstrap"]
        comparisons[now]=c
    metadata={r["id"]:r for r in map(json.loads,labels.open())}
    strata=defaultdict(list)
    for r in reports["ECAD_B4"]["rows"]:
        l=metadata[r["id"]];strata[l["type"] or "unlabelled"].append(r)
    record(key,{"run":folder.name,"dataset":ds,"n":n,"methods":reports,"paired":comparisons,
           "B4_difficulty":{k:{"n":len(v),"em":sum(r["em"] for r in v)/len(v),"f1":sum(r["f1"] for r in v)/len(v),
                               "answer_rounds":sum(r["answer_rounds"] for r in v)/len(v)} for k,v in strata.items()},
           "support_annotations_available":any(r["facts"] for r in metadata.values())})
    if n==4 and not any(r["parsed_response_rounds"] for r in reports["ECAD_B4"]["rows"]):raise RuntimeError("No valid structured debates in the four-question preflight")
    if n==32:gate(ds)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("dataset",choices=["2wiki","NQ","MuSiQue"]);p.add_argument("size",type=int,choices=[4,32])
    a=p.parse_args();run(a.dataset,a.size)
