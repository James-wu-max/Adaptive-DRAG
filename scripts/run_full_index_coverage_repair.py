"""Run the coverage-gated repair on a few cached items with the full Wiki18 index.

The script reuses precomputed per-premise queries from a 20w development run,
then searches the 21M-vector full E5 index. It streams the corpus once to load
only retrieved rows, avoiding an in-memory 14 GB JSON corpus. This is a small
retrieval diagnostic, not a full answer-generation experiment.
"""

import argparse
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from run_evidence_gated_cached import (
    HFRunner,
    extract_answer,
    format_documents,
    parse_json_object,
    score,
    write_json,
)
from run_coverage_gated_retrieval import (
    assess_premise_coverage,
    format_targeted_documents,
    revised_answer,
    valid_reanswer,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Cached DRAG trajectories.")
    parser.add_argument("--coverage-run", type=Path, required=True, help="Per-premise 20w coverage run.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--model-path", type=Path, default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--topk", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=96)
    return parser.parse_args()


def collect_requests(previous_run):
    requests = []
    for item in previous_run:
        for audit in item.get("premise_audits", []):
            requests.append(
                {
                    "id": item["id"],
                    "premise_index": audit["premise_index"],
                    "premise": audit["premise"],
                    "query": audit["query"],
                }
            )
    return requests


def retrieve_all(retriever, index, requests, topk):
    embeddings = retriever.encode(
        [f"query: {request['query']}" for request in requests],
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32, copy=False)
    scores, indices = index.search(embeddings, topk)
    hits = []
    for request_index, request in enumerate(requests):
        per_premise = []
        for rank, corpus_index in enumerate(indices[request_index], start=1):
            per_premise.append(
                {
                    "doc_id": f"P{request['premise_index']}-D{rank}",
                    "rank": rank,
                    "score": float(scores[request_index][rank - 1]),
                    "corpus_index": int(corpus_index),
                }
            )
        hits.append(per_premise)
    return hits


def load_retrieved_documents(corpus_path, hits):
    requested = {hit["corpus_index"] for per_premise in hits for hit in per_premise}
    found = {}
    with corpus_path.open(encoding="utf-8") as corpus:
        for line_number, line in enumerate(corpus):
            if line_number in requested:
                found[line_number] = json.loads(line)
                if len(found) == len(requested):
                    break
    missing = requested - set(found)
    if missing:
        raise ValueError(f"Could not resolve {len(missing)} FAISS row(s) from corpus")
    materialized = []
    for per_premise in hits:
        materialized.append(
            [
                hit | {"contents": str(found[hit["corpus_index"]].get("contents", ""))}
                for hit in per_premise
            ]
        )
    return materialized


def main():
    args = parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    source_by_id = {item["id"]: item for item in source}
    previous_run = json.loads(args.coverage_run.read_text(encoding="utf-8"))
    requests = collect_requests(previous_run)
    if not requests:
        raise ValueError("The previous run has no premise retrieval requests")

    index = faiss.read_index(str(args.index))
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    raw_hits = retrieve_all(retriever, index, requests, args.topk)
    hit_documents = load_retrieved_documents(args.corpus, raw_hits)
    runner = HFRunner(args.model_path.resolve(), args.max_tokens)

    requests_by_id = {}
    for request, documents in zip(requests, hit_documents):
        requests_by_id.setdefault(request["id"], []).append((request, documents))

    results = []
    for position, previous in enumerate(previous_run, start=1):
        row = {
            "id": previous["id"],
            "question": previous["question"],
            "gold": previous["gold"],
            "fixed1_pred": previous["fixed1_pred"],
            "fixed1_correct": previous["fixed1_correct"],
            "triggered": previous["id"] in requests_by_id,
        }
        prediction = previous["fixed1_pred"]
        audits = []
        for request, documents in requests_by_id.get(previous["id"], []):
            coverage_output, coverage, covered = assess_premise_coverage(
                runner, previous["question"], request["premise"], documents
            )
            audits.append(
                {
                    "premise_index": request["premise_index"],
                    "premise": request["premise"],
                    "query": request["query"],
                    "documents": documents,
                    "coverage_output": coverage_output,
                    "coverage": coverage,
                    "covered_with_verified_quote": covered,
                }
            )
        fully_covered = bool(audits) and all(audit["covered_with_verified_quote"] for audit in audits)
        row.update({"premise_audits": audits, "fully_covered": fully_covered, "update_allowed": False})
        if fully_covered:
            new_documents = [document for audit in audits for document in audit["documents"]]
            original = format_documents(source_by_id[previous["id"]]["output"]["QueryStage_QueryPool"])
            reanswer_output = revised_answer(runner, previous["question"], original, new_documents)
            parsed = parse_json_object(reanswer_output["output"])
            candidate = extract_answer(reanswer_output["output"])
            acceptable = candidate != "Unknown" and valid_reanswer(
                parsed, {document["doc_id"] for document in new_documents}
            )
            row.update(
                {
                    "reanswer_output": reanswer_output,
                    "reanswer_parsed": parsed,
                    "candidate_pred": candidate,
                    "update_allowed": acceptable,
                }
            )
            if acceptable:
                prediction = candidate
        row["coverage_gated_pred"] = prediction
        row["coverage_gated_correct"] = score(prediction, previous["gold"])
        results.append(row)
        print(
            f"[{position}/{len(previous_run)}] {row['id']} trigger={row['triggered']} "
            f"covered={fully_covered} update={row['update_allowed']} "
            f"fixed1={row['fixed1_correct']:.0f} gated={row['coverage_gated_correct']:.0f}",
            flush=True,
        )

    triggered = [row for row in results if row["triggered"]]
    premise_total = sum(len(row["premise_audits"]) for row in triggered)
    premise_covered = sum(
        audit["covered_with_verified_quote"]
        for row in triggered
        for audit in row["premise_audits"]
    )
    total = len(results)
    summary = {
        "samples": total,
        "fixed1_accuracy": sum(row["fixed1_correct"] for row in results) / total,
        "coverage_gated_accuracy": sum(row["coverage_gated_correct"] for row in results) / total,
        "retrieval_triggers": len(triggered),
        "full_index_vectors": int(index.ntotal),
        "fully_covered_triggers": sum(row["fully_covered"] for row in triggered),
        "updates_allowed": sum(row["update_allowed"] for row in triggered),
        "premise_coverage_rate": premise_covered / premise_total if premise_total else 0.0,
        "fixed1_wrong_gated_correct": sum(
            not row["fixed1_correct"] and row["coverage_gated_correct"] for row in results
        ),
        "fixed1_correct_gated_wrong": sum(
            row["fixed1_correct"] and not row["coverage_gated_correct"] for row in results
        ),
        "condition": "full Wiki18 E5 index; frozen 10-item development probe",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "results.json", results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
