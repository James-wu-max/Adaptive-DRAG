"""Probe answer-neutral bridge-query fusion on selected HotpotQA diagnostics.

The planner sees only the question. Gold support titles are retained in the
manifest and used only after retrieval to calculate diagnostic coverage.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

try:
    from .run_evidence_gated_cached import HFRunner, parse_json_object
    from .run_decision_bridge_retrieval import materialize_titles, normalized
except ImportError:  # Direct ``python scripts/...`` execution.
    from run_evidence_gated_cached import HFRunner, parse_json_object
    from run_decision_bridge_retrieval import materialize_titles, normalized


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--ids", nargs="+", required=True, help="Manifest IDs to probe.")
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--planner-model", type=Path, default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--candidate-k", type=int, default=50)
    parser.add_argument("--topk", type=int, default=10)
    parser.add_argument("--max-tokens", type=int, default=192)
    return parser.parse_args()


def plan_queries(runner, question):
    prompt = f"""Create two or three answer-neutral retrieval queries for a multi-hop
question. Each query must describe one necessary entity/relation to verify.
Use only entities and constraints stated in the question; do not guess the
answer or introduce an unstated person, organization, date, or title. Keep
each query concise and independently searchable. Retain the original relation
and temporal constraints exactly when present.

Question: {question}

Return only JSON: {{"queries":["query 1","query 2"]}}"""
    response = runner.generate(
        "decision_bridge_query_plan",
        [
            {"role": "system", "content": "You create precise, answer-neutral evidence retrieval queries."},
            {"role": "user", "content": prompt},
        ],
    )
    parsed = parse_json_object(response["output"])
    queries = []
    for value in parsed.get("queries", []) if isinstance(parsed.get("queries"), list) else []:
        query = str(value).strip()
        if query and query not in queries:
            queries.append(query)
    return response, parsed, queries[:3]


def evaluate(rows, key):
    recalls, any_hits, full_hits = [], 0, 0
    for row in rows:
        gold = {normalized(title) for title in row["gold_support_titles"]}
        predicted = {normalized(hit["title"]) for hit in row[key]}
        hit_count = len(gold & predicted)
        recalls.append(hit_count / len(gold))
        any_hits += int(hit_count > 0)
        full_hits += int(hit_count == len(gold))
    total = len(rows)
    return {
        "mean_title_recall": sum(recalls) / total,
        "any_support_title_recall": any_hits / total,
        "complete_bridge_title_recall": full_hits / total,
    }


def fuse_rrf(hit_lists, topk, constant=60):
    scores = defaultdict(float)
    documents = {}
    for hits in hit_lists:
        for hit in hits:
            key = hit["corpus_index"]
            scores[key] += 1.0 / (constant + hit["rank"])
            documents[key] = hit
    ranked = sorted(
        documents.values(),
        key=lambda hit: (scores[hit["corpus_index"]], hit["score"]),
        reverse=True,
    )
    selected, titles = [], set()
    for hit in ranked:
        title = normalized(hit["title"])
        if title in titles:
            continue
        selected.append(hit | {"rrf_score": scores[hit["corpus_index"]]})
        titles.add(title)
        if len(selected) == topk:
            return selected
    return selected


def main():
    args = parse_args()
    if args.topk > args.candidate_k:
        raise ValueError("--topk must not exceed --candidate-k")
    manifest = [json.loads(line) for line in args.benchmark.open(encoding="utf-8")]
    wanted = set(args.ids)
    records = [record for record in manifest if record["id"] in wanted]
    missing = wanted - {record["id"] for record in records}
    if missing:
        raise ValueError(f"Unknown manifest IDs: {sorted(missing)}")

    planner = HFRunner(args.planner_model.resolve(), args.max_tokens)
    plans, requests = {}, []
    for record in records:
        output, parsed, queries = plan_queries(planner, record["question"])
        plans[record["id"]] = {"output": output, "parsed": parsed, "queries": queries}
        requests.append({"id": record["id"], "kind": "question", "query": record["question"]})
        requests.extend({"id": record["id"], "kind": "bridge", "query": query} for query in queries)
    del planner
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for the probe retriever")

    index = faiss.read_index(str(args.index))
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    embeddings = retriever.encode(
        [f"query: {request['query']}" for request in requests],
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32, copy=False)
    scores, indices = index.search(embeddings, args.candidate_k)
    titles = materialize_titles(args.corpus, indices)

    by_id = defaultdict(list)
    for request, request_scores, request_indices in zip(requests, scores, indices):
        hits = [
            {
                "rank": rank,
                "corpus_index": int(corpus_index),
                "score": float(score),
                "title": titles[int(corpus_index)],
            }
            for rank, (score, corpus_index) in enumerate(zip(request_scores, request_indices), start=1)
            if corpus_index >= 0
        ]
        by_id[request["id"]].append(request | {"hits": hits})

    rows = []
    for record in records:
        request_rows = by_id[record["id"]]
        question_hits = next(item["hits"] for item in request_rows if item["kind"] == "question")[: args.topk]
        fused_hits = fuse_rrf([item["hits"] for item in request_rows], args.topk)
        rows.append(
            {
                "id": record["id"],
                "question": record["question"],
                "annotation_status": record["annotation_status"],
                "gold_support_titles": record["gold_support_titles"],
                "plan": plans[record["id"]],
                "requests": request_rows,
                "question_only_hits": question_hits,
                "rrf_fused_hits": fused_hits,
            }
        )

    summary = {
        "samples": len(rows),
        "index_vectors": int(index.ntotal),
        "candidate_k": args.candidate_k,
        "topk": args.topk,
        "planner_model": str(args.planner_model.resolve()),
        "query_count": len(requests),
        "annotation_status_counts": dict(Counter(row["annotation_status"] for row in rows)),
        "question_only": evaluate(rows, "question_only_hits"),
        "rrf_fused_multihop": evaluate(rows, "rrf_fused_hits"),
        "protocol": "Llama plans answer-neutral queries from question text; gold titles are evaluation-only.",
        "reporting_limit": "Draft diagnostic subset; not a final benchmark result.",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
