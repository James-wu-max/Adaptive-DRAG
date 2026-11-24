"""Run one checked comparison and commit its per-question results before continuing."""
import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path
from finish_stage2 import HERE, LABELS, audit, check_branch, paired, paired_test, record
from model.response_control import parse_json_object

def load(name):
    return json.loads((HERE/f"{name}.json").read_text())["result"]


def run(stage, size, seed_report, baseline_report):
    check_branch()
    key=f"{stage.lower()}_{'smoke4' if size==4 else 'dev'+str(size)}"
    if (HERE/f"{key}.json").exists():
        raise FileExistsError(key)
    seed=Path("experiments")/load(seed_report)["run"]/"requests.sqlite"
    baseline=load(baseline_report)
    receipt=subprocess.check_output(["bash",str(HERE/"baseline.sh"),str(size),stage,str(seed)],text=True)
    folder=Path(json.loads(receipt.strip().splitlines()[-1])["run_dir"])
    result=audit(folder,LABELS)
    assert [r["id"] for r in result["rows"]]==[r["id"] for r in baseline["rows"][:size]]
    b3=load("b3_dev32")
    same_retrieval = stage in {"B4","A3","A4","A5"}
    if stage=="A2":
        counts=Counter()
        refpath=Path("experiments")/baseline["run"]/"records"/baseline["variant"]
        for row in result["rows"]:
            name="HotpotQA_"+row["id"]+".json"
            for label,path in (("candidate",folder/"records/ECAD_A2"/name),("B4",refpath/name)):
                trace=json.loads(path.read_text())["output"]["ECAD_Ledger_Rounds"]
                for t in trace:
                    counts[label+"_rounds"]+=1
                    action=parse_json_object(t["challenger"]);op=action.get("op")
                    syntax=(op=="KEEP" or (op in ("ADD","REWRITE","DELETE") and isinstance(action.get("why"),str)
                            and (op not in ("ADD","REWRITE") or isinstance(action.get("query"),str))
                            and (op not in ("REWRITE","DELETE") or isinstance(action.get("old"),str))))
                    counts[label+"_parseable_proposals"]+=int(syntax)
                    counts[label+"_unknown_operation"]+=t["error"]=="unknown_operation"
                    counts[label+"_actual_changes"]+=t["before"]!=t["after"]
        result["proposal_format_audit"]=dict(counts)
    prefix_only = stage=="A7"
    for r in result["rows"] if (same_retrieval or prefix_only) else []:
        name="HotpotQA_"+r["id"]+".json"
        orig=json.loads((Path("experiments")/b3["run"]/"records/ECAD_B3"/name).read_text())
        cand=json.loads((folder/"records"/result["variant"]/name).read_text())
        if same_retrieval:
            assert cand["output"]["ECAD_Final_Ledger"]==orig["output"]["ECAD_Final_Ledger"]
            assert cand["output"]["ECAD_Response_Context"]==orig["output"]["ECAD_Response_Context"]
        def retrieval_keys(x):
            return [e["key"] for e in x["generation_events"] if not e["phase"].startswith("response")]
        orig_gen,new_gen=retrieval_keys(orig),retrieval_keys(cand)
        orig_ret=[e["key"] for e in orig["search_events"]];new_ret=[e["key"] for e in cand["search_events"]]
        if prefix_only:
            assert orig_gen[:len(new_gen)]==new_gen and orig_ret[:len(new_ret)]==new_ret
        else:
            assert orig_gen==new_gen and orig_ret==new_ret
    comparison=paired(baseline,result)
    if size>4:
        scored=lambda rows:{("HotpotQA",r["id"]):r for r in rows}
        stats=paired_test(scored(baseline["rows"][:size]),scored(result["rows"]),seed=2024)
        comparison["bootstrap_95"]=stats["ci95_unadjusted_stratified_bootstrap"]
    rows=result["rows"]
    detail={"stops":dict(Counter(r["response_reason"] for r in rows)),"final_claims":sum(r["final_claims"] for r in rows),
            "linked_claims":sum(r["citation_linked_claims"] for r in rows),
            "judges_with_answer_and_claims":sum(r["judge_format_valid"] for r in rows),
            "agreed_but_wrong":sum(r["agreed_but_wrong"] for r in rows),
            "retrieval_verified_against":b3["run"] if same_retrieval or prefix_only else None,
            "verified_prefix_only":prefix_only,"seed_run":seed.parent.name,
            "scope":"Development data; links to a supported ledger claim are a citation proxy. Seeded wall latency excludes reused work."}
    record(key,{"result":result,"paired":comparison,"response":detail})
    if stage=="A2" and not result["proposal_format_audit"].get("candidate_parseable_proposals"):
        raise RuntimeError("No parseable challenger proposal in A2; inspect "+key)
    if not detail["judges_with_answer_and_claims"] or not any(r["parsed_response_rounds"] for r in rows):
        raise RuntimeError("Check response formatting before scaling "+key)
    return key

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("arm",choices=["B4",*(f"A{i}" for i in range(1,8))]);ap.add_argument("size",type=int,choices=[4,32])
    ap.add_argument("seed");ap.add_argument("baseline")
    args=ap.parse_args(); run(args.arm,args.size,args.seed,args.baseline)
