"""Frozen first-round intervention: run the challenger's already-proposed action on double-winner stops."""
import argparse
import hashlib
import importlib.util
import json
import sqlite3
import struct
import sys
from pathlib import Path

import faiss
import numpy as np

from history_audit import covered
from score_baseline import read
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts.matched_e2e_runtime import CorpusReader


def exact_topk(path, vectors, k, chunk=32768):
    # The deployed CPU IndexFlatIP stores one contiguous float32 matrix after its header.
    with path.open("rb") as fh:
        header=fh.read(45)
        dim, count=struct.unpack_from("<iq",header,4)
        assert header[:4]==b"IxFI" and dim==vectors.shape[1] and path.stat().st_size==45+4*dim*count
        best_scores=np.empty((len(vectors),0),dtype="float32")
        best_ids=np.empty((len(vectors),0),dtype="int64")
        for start in range(0,count,chunk):
            size=min(chunk,count-start)
            block=np.fromfile(fh,dtype="<f4",count=size*dim).reshape(size,dim)
            scores,ids=faiss.knn(vectors,block,min(k,size),faiss.METRIC_INNER_PRODUCT)
            scores=np.concatenate([best_scores,scores],axis=1)
            ids=np.concatenate([best_ids,ids+start],axis=1)
            keep=np.argsort(-scores,axis=1,kind="stable")[:,:k]
            best_scores=np.take_along_axis(scores,keep,axis=1)
            best_ids=np.take_along_axis(ids,keep,axis=1)
    return best_ids


def make_plan(archive):
    source=ROOT/"research/20261016/matched_e2e/original_drag.py"
    spec=importlib.util.spec_from_file_location("model._frozen_judge_probe",source)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    drag=mod.DebateAugmentedRAG.__new__(mod.DebateAugmentedRAG)
    ids=[row["id"] for row in map(json.loads,(Path(__file__).with_name("hotpot_dev32.jsonl")).open())]
    plans=[]
    with sqlite3.connect((archive/"requests.sqlite").resolve().as_uri()+"?mode=ro",uri=True) as db:
        for qid in ids:
            r=read(archive/"records/Original_DRAG"/f"HotpotQA_{qid}.json")
            assert r["status"]=="completed"
            o=r["output"]; judge=o["QueryStage_Moderator_Round0_Output"]
            if not ("Proponent" in judge and "Opponent" in judge):
                continue
            assert len(r["search_events"])==1
            event=r["search_events"][0]
            first=json.loads(db.execute("select value from requests where key=?",(event["key"],)).fetchone()[0])
            q=r["question"]; pool={q.strip():first}
            requested=[]
            def capture(query):
                requested.append(query)
                return []
            drag._search=capture
            changed=drag.maintain_query_pool(pool,o["QueryStage_Opponent Agent 0_Round0_Output"])
            assert changed is not None and len(requested)==1 and requested[0]
            plans.append({"id":qid,"question":q,"judge":judge,"challenger_query":requested[0],
                          "pool_after":list(changed),"archived_top3":[d["corpus_index"] for d in first]})
    return plans


def run(archive,dest):
    import torch
    from sentence_transformers import SentenceTransformer
    inputs=make_plan(archive)
    plan=dest/"query_plan.json"
    plan.write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+"\n")
    queries=list(dict.fromkeys(q for row in inputs for q in [row["question"],row["challenger_query"]]))
    torch.set_num_threads(4);faiss.omp_set_num_threads(4)
    faiss.cvar.distance_compute_blas_threshold=1
    encoder=SentenceTransformer(str(ROOT/"models/e5-base-v2"),device="cpu",local_files_only=True)
    encoder.max_seq_length=128
    vec=encoder.encode(["query: "+q for q in queries],normalize_embeddings=True,show_progress_bar=False)
    small=ROOT/"wiki_corpus/e5_2w_flat_inner.index"
    direct=faiss.read_index(str(small)).search(vec[:4],6)[1]
    assert np.array_equal(exact_topk(small,vec[:4],6,chunk=9000),direct)
    print(f"Full Wiki18 scan for {len(queries)} queries, {len(inputs)} ambiguous first-round stops",flush=True)
    neighbors=dict(zip(queries,exact_topk(ROOT/"wiki_corpus/e5_flat_inner.index",vec,6).tolist()))
    (dest/"neighbors.json").write_text(json.dumps(neighbors,ensure_ascii=False)+"\n")
    # Online choices and neighbor lists are now frozen. Open reference facts only for scoring.
    labels={r["id"]:r for r in map(json.loads,Path(__file__).with_name("offline_support_dev32.jsonl").open())}
    corpus=CorpusReader(ROOT/"wiki_corpus/wiki18_100w.jsonl",ROOT/"tmp/matched_e2e/wiki18_offsets.npy")
    rows=[]
    try:
        for row in inputs:
            q=row["question"];alt=row["challenger_query"];facts=labels[row["id"]]["facts"]
            assert labels[row["id"]]["question"]==q
            sets={"keep3":neighbors[q][:3],"challenger_action":[idx for k in row["pool_after"] for idx in neighbors[k][:3]],
                  "deeper6":neighbors[q][:6],"keep3_plus_challenge3":neighbors[q][:3]+neighbors[alt][:3]}
            scores={}
            for arm,indices in sets.items():
                docs=[corpus.get(i) for i in indices]
                hits=[dict(d,title=d["contents"].partition("\n")[0].strip('"')) for d in docs]
                scores[arm]=sorted(covered(facts,hits))
            rows.append({"id":row["id"],"n_facts":len(facts),"matches_archived_top3":neighbors[q][:3]==row["archived_top3"],"facts":scores})
    finally:
        corpus.close()
    result={"n":len(rows),"n_facts":sum(r["n_facts"] for r in rows),"archived_top3_agreement":sum(r["matches_archived_top3"] for r in rows),
            "plan_sha256":hashlib.sha256(plan.read_bytes()).hexdigest(),"arms":{},"rows":rows}
    for key in rows[0]["facts"]:
        result["arms"][key]={"matched_facts":sum(len(r["facts"][key]) for r in rows),
            "complete_chains":sum(len(r["facts"][key])==r["n_facts"] for r in rows),
            "gained_vs_keep3":sum(len(set(r["facts"][key])-set(r["facts"]["keep3"])) for r in rows),
            "lost_vs_keep3":sum(len(set(r["facts"]["keep3"])-set(r["facts"][key])) for r in rows)}
    (dest/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="rows"}),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path);parser.add_argument("output_dir",type=Path)
    args=parser.parse_args()
    run(args.archive,args.output_dir)
