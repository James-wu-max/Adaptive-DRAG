"""Small paired response probe on frozen retrieved contexts; no online answer gate."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import statistics
import time

try:
    from .run_cached_response_ablation import evidence_notes, format_documents, run_fixed_debate, usage_summary, answer_scores
except ImportError:
    from run_cached_response_ablation import evidence_notes, format_documents, run_fixed_debate, usage_summary, answer_scores

ROOT = Path(__file__).resolve().parents[1]



class ConciseJSONRunner:
    """Constrain output format uniformly; preserve questions and evidence."""
    def __init__(self, runner):
        self.runner = runner

    def generate(self, label, messages):
        messages = [dict(message) for message in messages]
        system = messages[0]["content"]
        if "_proponent_" in label or "_opponent_" in label:
            system = system.replace("End with exactly 'The answer is: <concise answer>.'", "")
            system += (
                '\nReturn ONLY strict JSON with "answer" first (one short answer span), '
                '"supporting_doc_ids" (list), and "missing_premises" (at most two short strings). '
                "Do not include reasoning or any prose outside JSON. Keep output under 120 tokens."
            )
        elif label == "evidence_notes":
            system += (
                "\nKeep at most two supporting facts and two missing items. "
                "Quotes must be at most twelve words each. Keep the whole JSON under 180 tokens."
            )
        elif "_moderator_" in label:
            system += "\nPut answer first; limit reason to twenty-four words. Output one JSON object only."
        messages[0]["content"] = system
        return self.runner.generate(label, messages)


def answer_variant(runner, question, hits, documents):
    context = format_documents({"cached": [documents[str(hit["corpus_index"])] for hit in hits]})
    notes = evidence_notes(runner, question, context, "hotpotqa")
    rounds = run_fixed_debate(runner, question, context, notes["output"], 1, "raw_notes", "hotpotqa")
    return {"pred": rounds[0]["moderator_answer"], "notes": notes, "rounds": rounds,
            "usage": usage_summary([notes, *rounds[0]["calls"]])}, context


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retrieval-run", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--case-id", action="append", default=[])
    parser.add_argument("--model-path", type=Path, default=ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--concise-json", action="store_true")
    args = parser.parse_args()
    rows = json.loads((args.retrieval_run / "results.json").read_text(encoding="utf-8"))
    if not 0 < args.samples <= len(rows):
        raise ValueError("Invalid predeclared sample count")
    selected = [(row, "primary") for row in rows[:args.samples]]
    primary_ids = {row["id"] for row, group in selected}
    selected.extend((row, "posthoc_case") for row in rows if row["id"] in args.case_id and row["id"] not in primary_ids)
    documents = json.loads((args.retrieval_run / "documents.json").read_text(encoding="utf-8"))
    labels = {row["id"]: row["answer"] for row in map(json.loads, args.benchmark.read_text(encoding="utf-8").splitlines())}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if (args.output_dir / "results.json").exists():
        raise ValueError("Existing results; use a fresh versioned directory")
    import torch
    from run_evidence_gated_cached import HFRunner
    torch.manual_seed(2024)
    torch.set_num_threads(8)
    runner = HFRunner(args.model_path.resolve(), args.max_tokens)
    if args.concise_json:
        runner = ConciseJSONRunner(runner)
    results, physical_calls, physical_tokens = [], 0, 0
    started = time.perf_counter()
    for position, (row, group) in enumerate(selected, 1):
        result = {"id": row["id"], "group": group, "question": row["question"], "variants": {}}
        baseline, first_context = answer_variant(runner, row["question"], row["variants"]["question_only"], documents)
        physical_calls += baseline["usage"]["calls"]
        physical_tokens += baseline["usage"]["total_tokens"]
        next_context = format_documents({"cached": [documents[str(h["corpus_index"])] for h in row["variants"]["source_bound_rrf"]]})
        if next_context == first_context:
            repaired = baseline | {"reused_identical_baseline_context": True}
        else:
            repaired, _ = answer_variant(runner, row["question"], row["variants"]["source_bound_rrf"], documents)
            repaired["reused_identical_baseline_context"] = False
            physical_calls += repaired["usage"]["calls"]
            physical_tokens += repaired["usage"]["total_tokens"]
        # Score only after both predictions have been fixed.
        for name, value in [("question_only", baseline), ("source_bound_rrf", repaired)]:
            result["variants"][name] = value | answer_scores(value["pred"], labels[row["id"]], "hotpotqa")
        results.append(result)
        write_json(args.output_dir / "results.json", results)
        progress = {"completed": position, "total": len(selected), "id": row["id"], "group": group,
                    "physical_calls": physical_calls, "elapsed_seconds": time.perf_counter() - started}
        write_json(args.output_dir / "progress.json", progress)
        print(json.dumps(progress), flush=True)
    primary = [row for row in results if row["group"] == "primary"]
    summary = {"primary_ids": [row["id"] for row in primary], "primary_samples": len(primary),
               "posthoc_case_ids": [row["id"] for row in results if row["group"] != "primary"],
               "metrics": {}, "physical_calls": physical_calls, "physical_tokens": physical_tokens,
               "elapsed_seconds": time.perf_counter() - started,
               "reporting_limit": "Development-only fixed-one-round policy on paired cached contexts. Posthoc cases excluded from primary metrics; no deployed answer gate or held-out claim."}
    for name in ["question_only", "source_bound_rrf"]:
        summary["metrics"][name] = {
            "em": statistics.mean(row["variants"][name]["em"] for row in primary),
            "f1": statistics.mean(row["variants"][name]["f1"] for row in primary),
            "mean_response_calls": statistics.mean(row["variants"][name]["usage"]["calls"] for row in primary),
            "mean_response_tokens": statistics.mean(row["variants"][name]["usage"]["total_tokens"] for row in primary)}
    summary["em_gains"] = [row["id"] for row in primary if row["variants"]["question_only"]["em"] == 0 and row["variants"]["source_bound_rrf"]["em"] == 1]
    summary["em_losses"] = [row["id"] for row in primary if row["variants"]["question_only"]["em"] == 1 and row["variants"]["source_bound_rrf"]["em"] == 0]
    physical_events = [call for row in results for value in row["variants"].values()
                       if not value.get("reused_identical_baseline_context")
                       for call in [value["notes"], *value["rounds"][0]["calls"]]]
    summary["concise_json"] = args.concise_json
    summary["calls_at_generation_cap"] = sum(call["completion_tokens"] >= args.max_tokens for call in physical_events)
    summary["identical_context_reuses"] = sum(row["variants"]["source_bound_rrf"]["reused_identical_baseline_context"] for row in results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
