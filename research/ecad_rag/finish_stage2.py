"""After B1 finishes, archive the paired baseline and run B2 smoke then development."""
import argparse
import json
import subprocess
from pathlib import Path
from compare_repeats import compare
from score_baseline import audit
from extraction_audit import diagnose

HERE = Path("research/ecad_rag")
LABELS = HERE / "offline_support_dev32.jsonl"


def check_branch():
    branch = subprocess.check_output(["git","branch","--show-current"], text=True).strip()
    if branch != "codex/ecad-rag":
        raise RuntimeError(f"Expected ECAD research checkout, found {branch}")


def record(name, data):
    check_branch()
    path = HERE / f"{name}.json"
    with path.open("x") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")
    subprocess.run(["git","add","--",str(path)], check=True)
    subprocess.run(["git","commit","--only","-m",f"Record checked ECAD {name} experiment","--",str(path)], check=True)


def paired(baseline, candidate):
    index = {row["id"]: row for row in baseline["rows"]}
    changes = []
    for r in candidate["rows"]:
        b = index[r["id"]]
        changes.append({"id":r["id"],"em_delta":r["em"]-b["em"],"f1_delta":r["f1"]-b["f1"],
                        "token_delta":r["total_tokens"]-b["total_tokens"],
                        "baseline_answer":b["prediction"], "candidate_answer":r["prediction"]})
    return {"baseline":baseline["run"], "n":len(changes),
            "mean_delta":{k:sum(r[k] for r in changes)/len(changes) for k in ("em_delta","f1_delta","token_delta")},
            "changes":changes}


def main(b0, b1):
    baseline = audit(b1, LABELS)
    repeat = compare(b0,b1)
    record("b1_dev32", {"result":baseline, "independent_repeat":repeat})
    for metric in ("same_prediction","same_queries","same_final_passages"):
        if repeat["equal_counts"][metric] != repeat["n"]:
            raise RuntimeError(f"Inspect baseline reproducibility: {metric}; see b1_dev32.json")
    for size in (4,32):
        check_branch()
        receipt = subprocess.check_output(["bash",str(HERE/"baseline.sh"),str(size),"B2"], text=True)
        run = Path(json.loads(receipt.strip().splitlines()[-1])["run_dir"])
        result = audit(run, LABELS)
        if result["n"] != size or [r["id"] for r in result["rows"]] != [r["id"] for r in baseline["rows"][:size]]:
            raise ValueError(f"Unmatched B2 samples: {run}")
        comparison = paired(baseline,result)
        evidence_losses = diagnose(run, "ECAD_B2", [r["id"] for r in result["rows"]])
        record(f"b2_{'smoke4' if size == 4 else 'dev32'}", {"result":result, "paired":comparison, "evidence_losses":evidence_losses})
        for metric in ("parsed_selectors","parsed_judges","selected_unique_sentences"):
            if not any(r[metric] for r in result["rows"]):
                raise RuntimeError(f"B2 component check failed: {metric}; see {run}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("b0", type=Path)
    parser.add_argument("b1", type=Path)
    args = parser.parse_args()
    main(args.b0,args.b1)
