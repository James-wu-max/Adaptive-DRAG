"""Diagnose whether BM25 can rescue support pages already in dense Top-K.

This is intentionally *not* a full-corpus sparse retrieval experiment. It
keeps the answer-neutral dense candidate pool fixed, then applies BM25 to the
candidate documents' title and body. Gold support titles are evaluation-only.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import faiss
import numpy as np
import torch
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

try:
    from .run_decision_bridge_retrieval import normalized, title_from_contents
except ImportError:  # Direct ``python scripts/...`` execution.
    from run_decision_bridge_retrieval import normalized, title_from_contents


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--ids", nargs="+", required=True)
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--candidate-k", type=int, default=50)
    parser.add_argument("--topk", type=int, default=10)
    return parser.parse_args()


def tokenize(value):
    return re.findall(r"[a-z0-9]+", str(value).casefold())


def materialize_documents(corpus_path, candidate_indices):
    needed = {int(index) for row in candidate_indices for index in row if index >= 0}
    found = {}
    with corpus_path.open(encoding="utf-8") as corpus:
        for corpus_index, line in enumerate(corpus):
            if corpus_index not in needed:
                continue
            contents = str(json.loads(line).get("contents", ""))
            found[corpus_index] = {"title": title_from_contents(contents), "contents": contents}
            if len(found) == len(needed):
                break
    missing = needed - found.keys()
    if missing:
        raise ValueError(f"Unable to resolve {len(missing)} retrieved corpus rows")
    return found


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
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for E5 encoding in this probe")

    index = faiss.read_index(str(args.index))
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    embeddings = retriever.encode(
        [f"query: {record['question']}" for record in records],
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32, copy=False)
    scores, indices = index.search(embeddings, args.candidate_k)
    documents = materialize_documents(args.corpus, indices)

    rows = []
    for record, query_scores, query_indices in zip(records, scores, indices):
        candidates = [
            {
                "rank": rank,
                "corpus_index": int(corpus_index),
                "dense_score": float(score),
                **documents[int(corpus_index)],
            }
            for rank, (score, corpus_index) in enumerate(zip(query_scores, query_indices), start=1)
            if corpus_index >= 0
        ]
        bm25 = BM25Okapi([tokenize(candidate["contents"]) for candidate in candidates])
        bm25_scores = bm25.get_scores(tokenize(record["question"]))
        reranked = sorted(
            (candidate | {"bm25_score": float(bm25_score)} for candidate, bm25_score in zip(candidates, bm25_scores)),
            key=lambda candidate: (candidate["bm25_score"], candidate["dense_score"]),
            reverse=True,
        )
        rows.append(
            {
                "id": record["id"],
                "question": record["question"],
                "annotation_status": record["annotation_status"],
                "gold_support_titles": record["gold_support_titles"],
                "dense_hits": candidates[: args.topk],
                "bm25_on_dense_candidates_hits": reranked[: args.topk],
                "candidate_pool_gold_titles": sorted(
                    set(record["gold_support_titles"]) & {candidate["title"] for candidate in candidates}
                ),
            }
        )

    summary = {
        "samples": len(rows),
        "index_vectors": int(index.ntotal),
        "candidate_k": args.candidate_k,
        "topk": args.topk,
        "annotation_status_counts": dict(Counter(row["annotation_status"] for row in rows)),
        "dense_question_only": evaluate(rows, "dense_hits"),
        "bm25_rerank_within_dense_candidates": evaluate(rows, "bm25_on_dense_candidates_hits"),
        "candidate_pool_gold_title_recall": sum(
            len(row["candidate_pool_gold_titles"]) / len(row["gold_support_titles"]) for row in rows
        ) / len(rows),
        "protocol": "Dense Top-K candidates are fixed; BM25 scores candidate title+body only; gold titles are evaluation-only.",
        "reporting_limit": "Candidate-reranking diagnostic, not full-corpus BM25 retrieval or a final benchmark result.",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
