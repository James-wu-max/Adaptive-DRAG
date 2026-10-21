"""Run a retrieval-only PCRR development probe on a decision-bridge manifest.

PCRR plans answer-neutral atomic premises, retrieves each premise independently,
then selects a small document set by premise coverage.  Gold support titles are
loaded only after every query and selection decision has completed.  A draft
manifest requires ``--allow-draft`` and is always labelled development-only.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

try:
    from .pcrr_core import rrf_fuse, select_minimal_proof_set, anchored_title_rrf
    from .run_decision_bridge_retrieval import materialize_titles, normalized
    from .run_evidence_gated_cached import HFRunner, parse_json_object
except ImportError:
    from pcrr_core import rrf_fuse, select_minimal_proof_set, anchored_title_rrf
    from run_decision_bridge_retrieval import materialize_titles, normalized
    from run_evidence_gated_cached import HFRunner, parse_json_object


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--ids", nargs="+", help="Optional manifest IDs; preserves manifest order.")
    parser.add_argument("--allow-draft", action="store_true", help="Required for non-frozen manifests.")
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--planner-model", type=Path, default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--candidate-k", type=int, default=50)
    parser.add_argument("--topk", type=int, default=10)
    parser.add_argument("--max-premises", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=192)
    parser.add_argument("--anchor-count", type=int, default=3)
    return parser.parse_args()


def plan_premises(runner: HFRunner, question: str, max_premises: int) -> tuple[dict, dict, list[dict]]:
    prompt = f"""Decompose this multi-hop question into the smallest answer-neutral
factual proof chain needed to answer it. Do not give or infer the answer. Each
premise must state one independently retrievable entity-relation fact and have
a concise index query that preserves names and constraints from the question.
Return only JSON: {{"premises":[{{"premise":"fact to establish","query":"search query"}}]}}.
Use one to {max_premises} premises.

Question: {question}"""
    output = runner.generate(
        "pcrr_premise_plan",
        [
            {"role": "system", "content": "You write minimal, answer-neutral retrieval proof plans."},
            {"role": "user", "content": prompt},
        ],
    )
    parsed = parse_json_object(output["output"])
    parse_repaired = False
    # A decoder can finish after the final premise object but before the JSON
    # array/object terminators.  Recover only that unambiguous suffix and keep
    # the fact in the saved plan; never try to invent a partial premise.
    raw_output = str(output["output"]).rstrip()
    if not parsed and '"premises"' in raw_output and raw_output.endswith("}"):
        try:
            parsed = json.loads(raw_output + "]}")
            parse_repaired = True
        except json.JSONDecodeError:
            pass
    premises = []
    raw = parsed.get("premises", []) if isinstance(parsed.get("premises"), list) else []
    for item in raw:
        if not isinstance(item, dict):
            continue
        # Accept the documented key and the common singular/plural slip, but
        # retain the original model output in the audit record below.
        premise = str(item.get("premise", item.get("premises", ""))).strip()
        query = str(item.get("query", "")).strip()
        if premise and query and query not in {entry["query"] for entry in premises}:
            premises.append({"premise": premise, "query": query})
        if len(premises) == max_premises:
            break
    return output | {"parse_repaired": parse_repaired}, parsed, premises


def metric(rows: list[dict], key: str) -> dict[str, float]:
    recalls, any_hits, complete_hits = [], 0, 0
    for row in rows:
        gold = {normalized(title) for title in row["gold_support_titles"]}
        found = {normalized(hit["title"]) for hit in row[key]}
        overlap = len(gold & found)
        recalls.append(overlap / len(gold))
        any_hits += int(overlap > 0)
        complete_hits += int(overlap == len(gold))
    count = len(rows)
    return {
        "mean_title_recall": sum(recalls) / count,
        "any_support_title_recall": any_hits / count,
        "complete_bridge_title_recall": complete_hits / count,
    }


def main() -> None:
    args = parse_args()
    if args.topk > args.candidate_k:
        raise ValueError("--topk must not exceed --candidate-k")
    if not torch.cuda.is_available():
        raise RuntimeError("PCRR probe requires CUDA for local planning and E5 encoding")
    records = [json.loads(line) for line in args.benchmark.open(encoding="utf-8") if line.strip()]
    if args.ids:
        wanted = set(args.ids)
        records = [record for record in records if record["id"] in wanted]
        missing = wanted - {record["id"] for record in records}
        if missing:
            raise ValueError(f"Unknown manifest IDs: {sorted(missing)}")
    if not records:
        raise ValueError("No records selected")
    statuses = Counter(record.get("annotation_status", "missing") for record in records)
    frozen = set(statuses) <= {"frozen"}
    if not frozen and not args.allow_draft:
        raise ValueError("Manifest is not frozen; pass --allow-draft for a development-only probe")

    planner = HFRunner(args.planner_model.resolve(), args.max_tokens)
    plans, requests = {}, []
    for record in records:
        output, parsed, premises = plan_premises(planner, record["question"], args.max_premises)
        if not premises:
            raise RuntimeError(
                f"PCRR premise planner produced no valid atomic premise for {record['id']}; "
                "do not fall back to question-only retrieval."
            )
        plans[record["id"]] = {"generation": output, "parsed": parsed, "premises": premises}
        requests.append({"id": record["id"], "kind": "question", "premise_index": None, "query": record["question"]})
        requests.extend(
            {"id": record["id"], "kind": "premise", "premise_index": index, "query": premise["query"]}
            for index, premise in enumerate(premises)
        )
    del planner
    import gc
    gc.collect()
    torch.cuda.empty_cache()

    index = faiss.read_index(str(args.index))
    encoder = SentenceTransformer(str(args.retriever_model), device="cuda")
    encoder.max_seq_length = 128
    embeddings = encoder.encode(
        [f"query: {request['query']}" for request in requests],
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32, copy=False)
    scores, indices = index.search(embeddings, args.candidate_k)
    titles = materialize_titles(args.corpus, indices)

    request_hits: dict[str, list[dict]] = {record["id"]: [] for record in records}
    for request, row_scores, row_indices in zip(requests, scores, indices):
        hits = [
            {"rank": rank, "corpus_index": int(corpus_index), "score": float(score), "title": titles[int(corpus_index)]}
            for rank, (score, corpus_index) in enumerate(zip(row_scores, row_indices), start=1)
            if corpus_index >= 0
        ]
        request_hits[request["id"]].append(request | {"hits": hits})

    rows = []
    for record in records:
        per_request = request_hits[record["id"]]
        question_hits = next(item["hits"] for item in per_request if item["kind"] == "question")
        premise_requests = sorted((item for item in per_request if item["kind"] == "premise"), key=lambda item: item["premise_index"])
        premise_hit_lists = [item["hits"] for item in premise_requests]
        selected = select_minimal_proof_set(question_hits, premise_hit_lists, args.topk)
        rows.append(
            {
                "id": record["id"],
                "question": record["question"],
                "annotation_status": record.get("annotation_status"),
                "gold_support_titles": record["gold_support_titles"],
                "pcrr_plan": plans[record["id"]],
                "question_only_hits": question_hits[: args.topk],
                "question_unique_title_hits": anchored_title_rrf(question_hits, [], args.topk, args.topk),
                "title_rrf_hits": anchored_title_rrf(question_hits, premise_hit_lists, args.topk, 0),
                "anchored_title_rrf_hits": anchored_title_rrf(question_hits, premise_hit_lists, args.topk, args.anchor_count),
                "request_hits": per_request,
                "multihop_rrf_hits": rrf_fuse([question_hits, *premise_hit_lists], args.topk),
                "pcrr_proof_set": selected,
                "audit_chain": [
                    {
                        "premise_index": request["premise_index"],
                        "premise": plans[record["id"]]["premises"][request["premise_index"]]["premise"],
                        "query": request["query"],
                        "selected_documents": [
                            {"title": hit["title"], "corpus_index": hit["corpus_index"], "rank": hit["rank"]}
                            for hit in selected
                            if request["premise_index"] in hit["covered_premise_indices"]
                        ],
                    }
                    for request in premise_requests
                ],
            }
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "method": "PCRR retrieval-only development probe",
        "samples": len(rows),
        "index_vectors": int(index.ntotal),
        "candidate_k": args.candidate_k,
        "topk": args.topk,
        "max_premises": args.max_premises,
        "annotation_status_counts": dict(statuses),
        "question_only_e5": metric(rows, "question_only_hits"),
        "multihop_rrf": metric(rows, "multihop_rrf_hits"),
        "pcrr_minimal_proof_set": metric(rows, "pcrr_proof_set"),
        "question_unique_titles": metric(rows, "question_unique_title_hits"),
        "title_rrf": metric(rows, "title_rrf_hits"),
        "anchored_title_rrf": metric(rows, "anchored_title_rrf_hits"),
        "anchor_count": args.anchor_count,
        "coverage_semantics": "Query membership is not semantic evidence support; no proof verification or answer generation is performed.",
        "mean_planned_premises": sum(len(row["pcrr_plan"]["premises"]) for row in rows) / len(rows),
        "protocol": "Gold support titles are used only after planning, retrieval, fusion, and PCRR set selection for scoring.",
        "reporting_limit": "Development-only: this manifest is not human-frozen, and full-corpus BM25 is intentionally not included in this smoke probe.",
    }
    (args.output_dir / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
