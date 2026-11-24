"""Run an audited 100-question block or pool five blocks of the same frozen 500-question study."""
import argparse
from collections import Counter
import math
import hashlib
import io
from importlib.metadata import version
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tarfile
import tempfile

from finish_stage2 import HERE,audit,check_branch,paired,paired_test,record
from prepare_other_dev import file_hash
from results_table import get

ROOT=Path.cwd().resolve()
SPEC=HERE/"expansion500"
METHODS={"B1":"Original_DRAG","B2":"ECAD_B2","B3":"ECAD_B3","B4":"ECAD_B4"}

def snapshot(rev):
    path=ROOT/"tmp"/("ecad500_source_"+rev)
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=ROOT/"tmp") as temp:
            checkout=Path(temp)/"checkout";checkout.mkdir()
            tar=subprocess.check_output(["git","archive",rev,"model","scripts","research/20261016/matched_e2e/original_drag.py"])
            with tarfile.open(fileobj=io.BytesIO(tar)) as f:
                for entry in f:
                    if not entry.isfile():continue
                    target=(checkout/entry.name).resolve()
                    if not target.is_relative_to(checkout):raise ValueError(entry.name)
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_bytes(f.extractfile(entry).read())
            checkout.rename(path)
    # Recheck the pinned source against Git, including local imports outside the runner.
    for line in subprocess.check_output(["git","ls-tree","-r",rev,"model","scripts","research/20261016/matched_e2e/original_drag.py"],text=True).splitlines():
        meta,name=line.split("\t",1)
        data=(path/name).read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if blob!=meta.split()[-1]:raise ValueError("Pinned experiment source changed: "+name)
    return path

def summary(rows):
    keys={k for row in rows for k,v in row.items() if isinstance(v,(int,float))}
    values={k:[row[k] for row in rows if isinstance(row.get(k),(int,float))] for k in sorted(keys)}
    out={"n":len(rows),"averages":{k:statistics.mean(v) for k,v in values.items()},
         "metric_n":{k:len(v) for k,v in values.items()},
         "totals":{k:sum(values[k]) for k in ("llm_calls","retriever_calls","prompt_tokens","completion_tokens","total_tokens") if k in values}}
    if "question_seconds" in values:
        durations=sorted(values["question_seconds"])
        out["p95_question_seconds"]=durations[math.ceil(.95*len(durations))-1]
    for field in ("stop_reason","response_reason"):
        counts=Counter(row[field] for row in rows if field in row)
        if counts:out[field+"_counts"]=dict(counts)
    return out

def stratify(groups, labels):
    meta={r["id"]:r for r in map(json.loads,labels.open())}
    out={}
    for category in ("question_type","annotated_support_titles"):
        by={}
        for arm,rows in groups.items():
            for row in rows:
                lab=meta[row["id"]]
                value=lab.get("type") if category=="question_type" else (
                    len({f["title"] for f in lab["facts"]}) if lab.get("annotation_status","available" if lab.get("facts") else None)=="available" else None)
                if value is not None:
                    by.setdefault(str(value),{}).setdefault(arm,[]).append(row)
        if by:
            out[category]={k:{"n":len(next(iter(ms.values()))),"methods":{
                arm:{metric:statistics.mean(r[metric] for r in rs)
                     for metric in ("em","f1","total_tokens","query_rounds","answer_rounds")} for arm,rs in ms.items()}}
                for k,ms in sorted(by.items())}
    return out


def comparisons(ds,groups):
    ref=groups["B1"];out={}
    for arm,rows in groups.items():
        if arm=="B1":continue
        keyed=lambda a:{(ds,r["id"]):r for r in a}
        stats=paired_test(keyed(ref),keyed(rows),seed=2024)
        out[arm]={k:stats[k] for k in ("delta_macro_em","delta_macro_f1","total_token_ratio","ci95_unadjusted_stratified_bootstrap")}
    return out

def load_protocol(ds):
    protocol=json.loads((SPEC/"protocol.json").read_text())
    d=protocol["datasets"][ds]
    q=SPEC/f"{ds}_samples.jsonl";labels=SPEC/f"{ds}_offline.jsonl"
    assert file_hash(q)==d["sample_sha256"] and file_hash(labels)==d["offline_sha256"]
    return protocol,list(map(json.loads,q.open())),labels

def check_assets():
    import faiss
    baseline=json.loads((HERE/"baseline.json").read_text())
    manifest=Path("research/20261030/relation_validation/assets_sha256.json")
    assert file_hash(manifest)==baseline["source_sha256"][str(manifest)]
    for name,info in json.loads(manifest.read_text())["files"].items():
        if "/.cache/" in name:continue
        st=Path(name).stat()
        if (st.st_size,st.st_mtime_ns)!=(info["bytes"],info["mtime_ns"]):raise ValueError("Asset changed: "+name)
    for name,expected in baseline["packages"].items():
        actual=faiss.__version__ if name=="faiss" else version(name)
        if actual!=expected:raise ValueError(f"Package changed: {name} {actual} != {expected}")


def block(ds,number,arms,resume_cache=None):
    check_branch()
    protocol,all_rows,labels=load_protocol(ds)
    selected=get(ds+"_gate500")
    if selected is None:raise ValueError("A committed 32-question performance selection is required")
    gate_path=HERE/(ds+"_gate500.json")
    committed=subprocess.check_output(["git","show","HEAD:"+str(gate_path)])
    if committed!=gate_path.read_bytes():raise ValueError("Development selection differs from its committed result")
    for file,digest in selected["development_inputs"].items():
        if file_hash(Path(file))!=digest:raise ValueError("Development data behind selection changed: "+file)
    selection_commit=subprocess.check_output(["git","log","-1","--format=%H","--",str(gate_path)],text=True).strip()
    if arms is None:arms=selected["selected"]
    if list(arms)!=selected["selected"]:raise ValueError("Requested arms differ from the scored performance gate")
    if "B1" not in arms or len(set(arms))!=len(arms):raise ValueError("Unique arms including the paper reference B1 are required")
    key=f"{ds}_500_block{number:02d}"
    if get(key):raise FileExistsError(key)
    if ds=="HotpotQA":
        if any(not get(a.lower()+"_dev32") for a in arms):raise ValueError("Complete paired development arms first")
    else:
        dev=get(ds+"_comparison32")
        if not dev or dev["n"]!=32 or not all(METHODS[a] in dev["methods"] for a in arms):raise ValueError("Missing 32-pair gate")
    check_assets()
    checkout=snapshot(protocol["inference_revision"])
    sample=all_rows[(number-1)*100:number*100];assert len(sample)==100
    work=ROOT/"tmp"/"ecad500_samples";work.mkdir(exist_ok=True)
    chunk=work/(key+".jsonl")
    text="".join(json.dumps(r,ensure_ascii=False)+"\n" for r in sample)
    if not chunk.exists():chunk.write_text(text)
    assert chunk.read_text()==text
    env=dict(os.environ,CUDA_VISIBLE_DEVICES="0",HF_HUB_OFFLINE="1",HF_DATASETS_OFFLINE="1",TOKENIZERS_PARALLELISM="false",
             VLLM_NO_USAGE_STATS="1",PYTHONHASHSEED="0",OMP_NUM_THREADS="8",OPENBLAS_NUM_THREADS="8",MKL_NUM_THREADS="8")
    cmd=[sys.executable,"scripts/run_versioned_experiment.py","--name","ecad_"+key,"--config",str(SPEC/"protocol.json"),
         "--data",str(chunk),"--data",str(labels),"--seed","2024","--",sys.executable,"-u",str(checkout/"scripts/run_matched_end_to_end.py"),
         "--model",str(ROOT/"models/Llama-3.1-8B-Instruct"),"--encoder",str(ROOT/"models/e5-base-v2"),"--index",str(ROOT/"wiki_corpus/e5_flat_inner.index"),
         "--corpus",str(ROOT/"wiki_corpus/wiki18_100w.jsonl"),"--offsets",str(ROOT/"tmp/matched_e2e/wiki18_offsets.npy"),
         "--samples",str(chunk),"--per-dataset","100","--variants",*(METHODS[a] for a in arms),"--workers","8","--output-dir","{run_dir}"]
    if resume_cache:cmd.extend(["--seed-cache-from",str(resume_cache)])
    receipt=subprocess.check_output(cmd,env=env,text=True)
    folder=Path(json.loads(receipt.strip().splitlines()[-1])["run_dir"]);questions={r["id"]:r["question"] for r in sample}
    methods={a:audit(folder,labels,METHODS[a],ds,questions) for a in arms}
    for rep in methods.values():assert list(questions)==[r["id"] for r in rep["rows"]] and rep["n"]==100
    contract=json.loads((folder/"comparison_contract.json").read_text())
    runtime={k:v for k,v in contract["runtime"].items() if k!="samples"}
    controls={"runtime":runtime,"sources":contract["source_sha256"],"workers":protocol["workers"],"threads":contract["execution_environment"]}
    controls_hash=hashlib.sha256(json.dumps(controls,sort_keys=True).encode()).hexdigest()
    for i in range(1,number):
        prior=get(f"{ds}_500_block{i:02d}")
        if not prior or prior["common_runtime_sha256"]!=controls_hash or prior["selection_sha256"]!=file_hash(gate_path):
            raise ValueError("Expansion blocks do not share the same committed arm selection and inference controls")
    record(key,{"selection_commit":selection_commit,"selection_sha256":file_hash(gate_path),"common_runtime_sha256":controls_hash,"dataset":ds,"block":number,"n":100,"run":folder.name,"inference_revision":protocol["inference_revision"],
                "methods":methods,"paired_to_B1":comparisons(ds,{a:r["rows"] for a,r in methods.items()}),
                "scope":"One predetermined 100-question block from the 500 study. Logical tokens include shared requests."})

def pool(ds):
    check_branch();protocol,samples,labels=load_protocol(ds)
    batches=[get(f"{ds}_500_block{i:02d}") for i in range(1,6)]
    if any(b is None for b in batches):raise ValueError("All five committed blocks are required")
    assert len({(b["common_runtime_sha256"],b["selection_sha256"]) for b in batches})==1
    arms=batches[0]["methods"].keys()
    assert all(b["methods"].keys()==arms and b["inference_revision"]==protocol["inference_revision"] for b in batches)
    rows={m:[r for b in batches for r in b["methods"][m]["rows"]] for m in arms}
    assert all([r['id'] for r in v]==[s['id'] for s in samples] for v in rows.values())
    result={"dataset":ds,"inference_revision":protocol["inference_revision"],"blocks":[b["run"] for b in batches]}
    for name,sl in (("all500",slice(None)),("new468",slice(32,None)),("prefix32",slice(0,32))):
        part={m:v[sl] for m,v in rows.items()}
        result[name]={"methods":{m:summary(v) for m,v in part.items()},"paired_to_B1":comparisons(ds,part),
                      "strata":stratify(part,labels) if name!="prefix32" else {}}
    record(ds+"_500_result",result)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset",choices=["HotpotQA","2wiki","NQ","MuSiQue"])
    parser.add_argument("step",choices=["1","2","3","4","5","pool"])
    parser.add_argument("--arms",nargs="+",choices=list(METHODS),default=None)
    parser.add_argument("--resume-cache",type=Path)
    a=parser.parse_args();pool(a.dataset) if a.step=="pool" else block(a.dataset,int(a.step),a.arms,a.resume_cache)
