"""Score committed B1 evidence and the completed local reader runs offline."""
import argparse
import hashlib
import json
import sqlite3
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ECAD = HERE.parent
ROOT = ECAD.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from model.response_control import extract_answer
from scripts.analyze_relation_validation import paired_test
from scripts.run_cached_response_ablation import answer_scores

DATASETS = ("HotpotQA", "2wiki", "NQ", "MuSiQue")
ARMS = ("C", "R", "D", "T1", "B1")
CONTRASTS = (("R","C"), ("D","R"), ("B1","D"), ("B1","R"),
             ("R","B1"), ("D","B1"), ("C","B1"), ("T1","B1"))

def read(p):
    return json.loads(p.read_text())

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def summary(rows):
    return {arm:{k:statistics.mean(r[arm][k] for r in rows)
                 for k in ("em","f1","llm_calls","retriever_calls","total_tokens")} for arm in ARMS}

def diffs(rows):
    out={}
    for new,old in CONTRASTS:
        arms=lambda arm:{(r["dataset"],r["id"]):r[arm] for r in rows}
        t=paired_test(arms(old),arms(new),seed=2024,iterations=10000)
        out[f"{new}-{old}"]={k:t[k] for k in ("n_pairs","delta_macro_em","delta_macro_f1","total_token_ratio","ci95_unadjusted_stratified_bootstrap","datasets")}
    return out

def score(run):
    m=read(run/"manifest.json"); contract=read(run/"audit_contract.json")
    assert m["status"]=="completed" and m["return_code"]==0 and contract["n"]==2000
    assert contract["protocol_sha256"]==digest(HERE/"protocol.md")
    audit=read(HERE/"archive_audit.json"); rows=[];replays=[]
    block_hashes={};physical={}
    with sqlite3.connect((run/"requests.sqlite").resolve().as_uri()+"?mode=ro",uri=True) as cache:
        def check_event(e,raw):
            saved=json.loads(cache.execute("SELECT value FROM requests WHERE key=?",(e["key"],)).fetchone()[0])
            assert saved["key"]==e["key"]
            physical[e["key"]]=saved["total_tokens"]
            assert saved["output"]==raw and all(e[k]==saved[k] for k in ("prompt_tokens","completion_tokens"))
            assert saved["total_tokens"]==e["prompt_tokens"]+e["completion_tokens"]
        for ds in DATASETS:
            split=ECAD/"expansion500"/f"{ds}_samples.jsonl"
            assert digest(split)==read(ECAD/"expansion500/protocol.json")["datasets"][ds]["sample_sha256"]
            gold=[json.loads(v) for v in split.read_text().splitlines()]
            old=audit["datasets"][ds]["rows"]
            assert len(gold)==len(old)==500
            expected_check={g["id"] for g in sorted(gold[32:],key=lambda g:hashlib.sha256(f"audit-replay:{ds}:{g['id']}".encode()).hexdigest())[:16]}
            for i,(g,arch) in enumerate(zip(gold,old,strict=True)):
                qid=g["id"]; f=run/"predictions"/ds/(qid+".json"); v=read(f)
                assert v["id"]==arch["id"]==qid and v["dataset"]==ds and v["question"]==g["question"]
                assert v["original_sha256"]==arch["record_sha256"] and set(v["arms"])=={"C","R","D"}
                if i%100==0:
                    bp=ECAD/f"{ds}_500_block{i//100+1:02d}.json"; block=read(bp);block_hashes[bp.name]=digest(bp)
                orig=ROOT/"experiments"/block["run"]/"records/Original_DRAG"/f"{ds}_{qid}.json"
                assert digest(orig)==arch["record_sha256"]
                source=read(orig)
                query=[e for e in source["generation_events"] if e["phase"]!="response"]
                row={"dataset":ds,"id":qid,"position":i+1,"prediction_sha256":digest(f),
                     "T1":arch["first"],"B1":arch["third"]}
                for arm,e in v["arms"].items():
                    check_event(e,e["raw"]);pred=extract_answer(e["raw"],ds)
                    assert pred==e["prediction"] and e["reader_tokens"]==e["prompt_tokens"]+e["completion_tokens"]
                    assert e["total_tokens"]==e["reader_tokens"]+(sum(z["total_tokens"] for z in query) if arm=="D" else 0)
                    assert e["llm_calls"]==1+(len(query) if arm=="D" else 0)
                    assert e["retriever_calls"]==(len(source["search_events"]) if arm=="D" else int(arm=="R"))
                    row[arm]={"prediction":pred,**answer_scores(pred,g["golden_answers"],"hotpotqa"),
                              **{k:e[k] for k in ("llm_calls","retriever_calls","total_tokens")}}
                row["same_reader_prompt"]=v["arms"]["R"]["key"]==v["arms"]["D"]["key"]
                for arm in ("T1","B1"):
                    assert all(row[arm][k]==v0 for k,v0 in answer_scores(row[arm]["prediction"],g["golden_answers"],"hotpotqa").items())
                assert ("replay" in v)==(qid in expected_check)
                if "replay" in v:
                    z=v["replay"];events=z["response_events"];assert len(events)==9
                    for e in events:check_event(e,e["output"])
                    assert z["raw"]==events[-1]["output"] and z["prediction"]==extract_answer(z["raw"],ds)
                    replays.append({"dataset":ds,"id":qid,"original":row["B1"],"R":row["R"],"D":row["D"],
                                    "prediction":z["prediction"],**answer_scores(z["prediction"],g["golden_answers"],"hotpotqa")})
                rows.append(row)
    assert len(list((run/"predictions").glob("*/*.json")))==len({(r["dataset"],r["id"]) for r in rows})==2000
    assert len(replays)==64
    expected_hashes=[audit["datasets"][ds]["rows"][i]["record_sha256"] for i in range(500) for ds in DATASETS]
    assert contract["source_hashes"]==expected_hashes
    progress=read(run/"progress.json")
    assert (len(physical),sum(physical.values()))==(progress["physical_calls"],progress["physical_tokens"])
    core=[r for r in rows if r["position"]>32]
    scopes={"new468":core,"all500":rows,"prefix32":[r for r in rows if r["position"]<=32]}
    out={"run":run.name,"source_blocks":block_hashes,"protocol_sha256":contract["protocol_sha256"],"metrics":{}}
    for scope,group in scopes.items():
        out["metrics"][scope]={"macro":summary(group),"by_dataset":{d:summary([r for r in group if r["dataset"]==d]) for d in DATASETS}}
    out["paired_new468"]={"macro":diffs(core),**{d:diffs([r for r in core if r["dataset"]==d]) for d in DATASETS}}
    comparisons=out["paired_new468"]["macro"];t=comparisons["B1-R"]
    out["material_full_DRAG"]=bool(t["delta_macro_f1"]>=.02 and t["ci95_unadjusted_stratified_bootstrap"]["f1_delta"][0]>0 and t["delta_macro_em"]>=0)
    out["simplification_qualified"]={}
    for arm in ("C","R","D","T1"):
        t=comparisons[arm+"-B1"];ci=t["ci95_unadjusted_stratified_bootstrap"]
        out["simplification_qualified"][arm]=bool(ci["em_delta"][0]>-.02 and ci["f1_delta"][0]>-.02 and t["total_token_ratio"]<=.75)
    def replay_stats(z):
        return {"n":len(z),"same_prediction":sum(r["prediction"]==r["original"]["prediction"] for r in z),
                "same_em":sum(r["em"]==r["original"]["em"] for r in z),
                "old_f1":statistics.mean(r["original"]["f1"] for r in z),"fresh_f1":statistics.mean(r["f1"] for r in z),
                "old_em":statistics.mean(r["original"]["em"] for r in z),"fresh_em":statistics.mean(r["em"] for r in z),
                "R_f1":statistics.mean(r["R"]["f1"] for r in z),"D_f1":statistics.mean(r["D"]["f1"] for r in z)}
    out["replay64"]={"all":replay_stats(replays),**{d:replay_stats([r for r in replays if r["dataset"]==d]) for d in DATASETS},"rows":replays}
    out["identical_first_final_prompts"]=sum(r["same_reader_prompt"] for r in core)
    out["progress"]=read(run/"progress.json")
    (HERE/"reader_scores.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
    out["reader_scores_sha256"]=digest(HERE/"reader_scores.jsonl")
    (HERE/"reader_summary.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
    print("Verified",len(rows),"paired cases and",len(replays),"fresh debate controls")
    print(json.dumps(out["metrics"]["new468"]["macro"]))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("run",type=Path)
    score(parser.parse_args().run)
