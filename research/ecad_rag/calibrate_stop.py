"""Prefix replay on fixed A3 traces. Split development IDs before reading their reference answers."""
from pathlib import Path
import hashlib
import json
import statistics
from finish_stage2 import HERE,record
from model.ecad_response import structured
from model.response_control import parse_json_object,extract_answer
from scripts.run_cached_response_ablation import answer_scores

POLICIES=("fixed1","fixed3","guarded2","guarded3","supported_only")

def prefix(turns,stop,policy):
    if policy.startswith("fixed"):return int(policy[-1])
    for i,t in enumerate(turns,1):
        if i<2:continue
        if t["stable"] and t["state"]["grounded"] and stop=="SUFFICIENT":return i
        if policy=="guarded2" and t["stable"] and not t["new_citations"]:return i
        if policy=="guarded3" and i>=3 and t["stable"] and turns[i-2]["stable"] and not t["new_citations"]:return i
    return len(turns)

def main():
    report=json.loads((HERE/"a3_dev32.json").read_text())["result"]
    actual=json.loads((HERE/"b4_dev32.json").read_text())["result"]
    b4={r["id"]:r for r in actual["rows"]}
    ids=sorted(b4,key=lambda q:hashlib.sha256(("ECAD-stop-split:"+q).encode()).digest())
    splits={"calibration":ids[:16],"verification":ids[16:]}
    rows=[]
    for q in ids:
        p=Path("experiments")/report["run"]/"records/ECAD_A3"/f"HotpotQA_{q}.json"
        r=json.loads(p.read_text());o=r["output"];ts=o["ECAD_Response_Rounds"]
        assert len(ts)==3
        ret=[e for e in r["generation_events"] if not e["phase"].startswith("response")]
        ans=[e for e in r["generation_events"] if e["phase"].startswith("response")]
        assert len(ans)==9
        for policy in POLICIES:
            n=prefix(ts,o["ECAD_Retrieval_Stop"]["status"],policy)
            text="Unknown"
            for t in ts[:n]:
                x=structured(t["judge_raw"]) or parse_json_object(t["judge_raw"])
                if isinstance(x.get("answer"),str) and x["answer"].strip():text=x["answer"].strip()
            prediction=extract_answer(text,"HotpotQA"); events=ret+ans[:3*n]
            score=answer_scores(prediction,r["golden_answers"],"hotpotqa")
            cost=sum(e["total_tokens"] for e in events)
            if policy=="fixed3":assert prediction==r["prediction"] and cost==r["total_tokens"]
            if policy=="guarded2":assert prediction==b4[q]["prediction"] and cost==b4[q]["total_tokens"]
            rows.append({"id":q,"policy":policy,"rounds":n,"prediction":prediction,"tokens":cost,**score})
    stats={}
    for name,members in splits.items():
        groups={}
        for policy in POLICIES:
            cohort=[r for r in rows if r["policy"]==policy and r["id"] in members]
            groups[policy]={k:statistics.mean(r[k] for r in cohort) for k in ("em","f1","rounds","tokens")}
        stats[name]=groups
    # Select only among guarded variants; fixed controls are reference points.
    eligible=("guarded2","guarded3","supported_only")
    best=max(eligible,key=lambda k:(stats["calibration"][k]["f1"],stats["calibration"][k]["em"],-stats["calibration"][k]["tokens"]))
    record("dev_stop_prefix32",{"fixed_run":report["run"],"b4_run":actual["run"],"split":splits,"metrics":stats,
            "selected_on_calibration":best,"selected_verification":stats["verification"][best],"rows":rows,
            "scope":"Exploratory development replay. All 32 fixed3 and guarded2 predictions and token totals must reproduce their saved arms exactly. The 16 verification rows are from the same development cohort and are not an independent benchmark. No policy change to B4 or test-set tuning."})

if __name__=="__main__":main()
