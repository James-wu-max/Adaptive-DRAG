"""Exploratory offline replay of the existing, unmodified answer-update gate."""
import json
from pathlib import Path
import sys
import statistics

sys.path.insert(0, str(Path.cwd()))
from model.evidence_controlled_drag import EvidenceControlledDRAG
from scripts.run_cached_response_ablation import answer_scores, format_documents


class ExistingGateOnly(EvidenceControlledDRAG):
    def __init__(self):
        self.config = {"dataset_name": "HotpotQA"}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", type=Path, required=True)
    parser.add_argument("--retrieval", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    answers = json.loads((args.answers/"results.json").read_text())
    retrieved = {r["id"]:r for r in json.loads((args.retrieval/"results.json").read_text())}
    docs = json.loads((args.retrieval/"documents.json").read_text())
    labels = {r["id"]:r["answer"] for r in map(json.loads,args.benchmark.read_text().splitlines())}
    gate, results = ExistingGateOnly(), []
    for row in answers:
        initial, candidate = row["variants"]["question_only"], row["variants"]["source_bound_rrf"]
        hits = retrieved[row["id"]]["variants"]["source_bound_rrf"]
        context = format_documents({"cached":[docs[str(h["corpus_index"])] for h in hits]})
        accepted, reason = gate._accept_evidence_gated_update(initial["pred"], candidate["rounds"][0], context)
        pred = candidate["pred"] if accepted else initial["pred"]
        results.append({"id":row["id"],"group":row["group"],"baseline_pred":initial["pred"],
                        "candidate_pred":candidate["pred"],"pred":pred,"accepted":accepted,"reason":reason,
                        "baseline_em":initial["em"],**answer_scores(pred,labels[row["id"]],"hotpotqa")})
    primary = [r for r in results if r["group"]=="primary"]
    summary = {"analysis_type":"posthoc replay of pre-existing gate; no new LLM calls",
        "primary_samples":len(primary), "em":statistics.mean(r["em"] for r in primary),
        "f1":statistics.mean(r["f1"] for r in primary),
        "accepted_ids":[r["id"] for r in primary if r["accepted"]],
        "gains":[r["id"] for r in primary if r["baseline_em"]==0 and r["em"]==1],
        "losses":[r["id"] for r in primary if r["baseline_em"]==1 and r["em"]==0],
        "reporting_limit":"Exploratory replay after observing primary outputs; not an independent test or semantic proof. Deployment still incurs initial and candidate generation costs."}
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for name,data in [("results.json",results),("summary.json",summary)]:
        path=args.output_dir/name
        if path.exists():raise ValueError("Use a fresh versioned run")
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary),flush=True)


if __name__=="__main__":
    main()
