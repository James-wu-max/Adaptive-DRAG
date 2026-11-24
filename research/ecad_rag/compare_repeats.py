"""Compare completed independent Original_DRAG runs on their common prefix."""
import argparse
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def compare(left, right):
    if left.resolve() == right.resolve():
        raise ValueError("Two independent run directories are required")
    contracts = [read(d / "comparison_contract.json") for d in (left, right)]
    ids = [c["ordered_ids"]["HotpotQA"] for c in contracts]
    if not ids[0] or ids[0] != ids[1][:len(ids[0])]:
        raise ValueError("The left run must be the matching prefix of the right run")
    for run, contract in zip((left, right), contracts):
        if read(run / "manifest.json")["status"] != "completed" or contract.get("seed_cache"):
            raise ValueError(f"Expected a completed run with independent cache: {run}")
        if "Original_DRAG" not in contract["variants"]:
            raise ValueError(f"Missing original DRAG arm: {run}")
    runtime = [{k: v for k, v in c["runtime"].items() if k != "samples"} for c in contracts]
    if runtime[0] != runtime[1]:
        raise ValueError("Inference or retrieval assets/settings differ")
    checks = []
    for qid in ids[0]:
        path = Path("records", "Original_DRAG", f"HotpotQA_{qid}.json")
        a,b = [read(run / path) for run in (left,right)]
        if (a["status"], b["status"]) != ("completed","completed") or a["question"] != b["question"]:
            raise ValueError(f"Invalid pair: {qid}")
        def queries(row):
            return [event["query"] for event in row["search_events"]]
        def passages(row):
            return {q:[h["corpus_index"] for h in hits] for q,hits in row["output"]["QueryStage_QueryPool"].items()}
        checks.append({"id":qid, "same_prediction":a["prediction"]==b["prediction"],
                       "same_scores":(a["em"],a["f1"])==(b["em"],b["f1"]),
                       "same_queries":queries(a)==queries(b), "same_final_passages":passages(a)==passages(b),
                       "same_cost":(a["llm_calls"],a["prompt_tokens"],a["completion_tokens"])==
                                   (b["llm_calls"],b["prompt_tokens"],b["completion_tokens"])})
    return {"runs":[left.name,right.name],"n":len(checks),
            "equal_counts":{k:sum(c[k] for c in checks) for k in checks[0] if k!="id"},
            "pairs":checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left",type=Path)
    parser.add_argument("right",type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.left,args.right),indent=2))
