"""Evaluate question-only and entity-title-reranked retrieval on a bridge draft.

Gold support titles are read only after retrieval to calculate metrics. The
benchmark must be human-reviewed before reporting these metrics as a paper
result. This script is intentionally retrieval-only: it does not call an LLM
or modify an answer.
"""

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STOP_WORDS = {"a", "an", "and", "are", "as", "at", "by", "did", "do", "does", "for", "from", "how", "in", "is", "of", "on", "or", "the", "to", "was", "were", "what", "when", "where", "which", "who", "why", "with"}


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--candidate-k", type=int, default=50)
    parser.add_argument("--topk", type=int, default=10)
    parser.add_argument(
        "--baseline-keep",
        type=int,
        default=5,
        help="Number of original top-ranked candidates retained before entity-based backfill.",
    )
    return parser.parse_args()


def normalized(value):
    decomposed = unicodedata.normalize("NFKD", str(value).casefold())
    without_marks = "".join(character for character in decomposed if not unicodedata.combining(character))
    return " ".join(re.findall(r"[a-z0-9]+", without_marks))


def title_from_contents(contents):
    return str(contents).split("\n", 1)[0].strip().strip('"')


def extract_entities(question):
    sequences = re.findall(r"(?:[A-Z][\w'.-]*)(?:\s+[A-Z][\w'.-]*)*", question)
    return [value for value in sequences if normalized(value) not in STOP_WORDS]


def entity_title_score(question, title):
    title_normalized = normalized(title)
    return max((int(normalized(entity) in title_normalized) for entity in extract_entities(question)), default=0)


def materialize_titles(corpus_path, candidate_indices):
    needed = {int(index) for row in candidate_indices for index in row if index >= 0}
    found = {}
    with corpus_path.open(encoding="utf-8") as corpus:
        for corpus_index, line in enumerate(corpus):
            if corpus_index in needed:
                found[corpus_index] = title_from_contents(json.loads(line).get("contents", ""))
                if len(found) == len(needed):
                    break
    missing = needed - found.keys()
    if missing:
        raise ValueError(f"Unable to resolve {len(missing)} retrieved corpus rows")
    return found


def evaluate(records, key):
    recalls, any_hits, full_hits = [], 0, 0
    for row in records:
        gold = {normalized(title) for title in row["gold_support_titles"]}
        predicted = {normalized(hit["title"]) for hit in row[key]}
        hit_count = len(gold & predicted)
        recalls.append(hit_count / len(gold))
        any_hits += int(hit_count > 0)
        full_hits += int(hit_count == len(gold))
    total = len(records)
    return {
        "mean_title_recall": sum(recalls) / total,
        "any_support_title_recall": any_hits / total,
        "complete_bridge_title_recall": full_hits / total,
    }


def anchored_entity_rerank(candidates, reranked, baseline_keep, topk):
    """Preserve strong question-level matches, then backfill diverse entity matches.

    The original ranker owns the first ``baseline_keep`` positions.  The
    remaining slots are filled from the entity reranker, preferring titles not
    already represented.  A final pass permits duplicate titles only when
    there are too few unique candidates to fill ``topk``.
    """
    selected = list(candidates[:baseline_keep])
    selected_indices = {hit["corpus_index"] for hit in selected}
    selected_titles = {normalized(hit["title"]) for hit in selected}

    for hit in reranked:
        if len(selected) == topk:
            break
        if hit["corpus_index"] in selected_indices or normalized(hit["title"]) in selected_titles:
            continue
        selected.append(hit)
        selected_indices.add(hit["corpus_index"])
        selected_titles.add(normalized(hit["title"]))

    for hit in reranked:
        if len(selected) == topk:
            break
        if hit["corpus_index"] in selected_indices:
            continue
        selected.append(hit)
        selected_indices.add(hit["corpus_index"])

    return selected


def main():
    args = parse_args()
    if args.topk > args.candidate_k:
        raise ValueError("--topk must not exceed --candidate-k")
    if not 0 <= args.baseline_keep <= args.topk:
        raise ValueError("--baseline-keep must be between 0 and --topk")
    records = [json.loads(line) for line in args.benchmark.open(encoding="utf-8")]
    if not records:
        raise ValueError("Benchmark is empty")

    device = "cuda" if args.device == "auto" and torch.cuda.is_available() else args.device
    if device == "auto":
        device = "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("--device cuda was requested but CUDA is unavailable")
    index = faiss.read_index(str(args.index))
    encoder = SentenceTransformer(str(args.retriever_model), device=device)
    encoder.max_seq_length = 128
    embeddings = encoder.encode(
        [f"query: {record['question']}" for record in records],
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32, copy=False)
    scores, indices = index.search(embeddings, args.candidate_k)
    titles = materialize_titles(args.corpus, indices)

    result_rows = []
    for record, query_scores, query_indices in zip(records, scores, indices):
        candidates = [
            {"rank": rank, "corpus_index": int(corpus_index), "score": float(score), "title": titles[int(corpus_index)]}
            for rank, (score, corpus_index) in enumerate(zip(query_scores, query_indices), start=1)
            if corpus_index >= 0
        ]
        baseline = candidates[: args.topk]
        reranked = sorted(
            candidates,
            key=lambda hit: (entity_title_score(record["question"], hit["title"]), hit["score"]),
            reverse=True,
        )[: args.topk]
        anchored_reranked = anchored_entity_rerank(
            candidates,
            reranked,
            args.baseline_keep,
            args.topk,
        )
        result_rows.append(
            {
                "id": record["id"],
                "question": record["question"],
                "annotation_status": record["annotation_status"],
                "gold_support_titles": record["gold_support_titles"],
                "question_only_hits": baseline,
                "entity_title_rerank_hits": reranked,
                "anchored_entity_title_rerank_hits": anchored_reranked,
            }
        )

    annotation_counts = Counter(row["annotation_status"] for row in result_rows)
    summary = {
        "samples": len(result_rows),
        "index_vectors": int(index.ntotal),
        "candidate_k": args.candidate_k,
        "topk": args.topk,
        "baseline_keep": args.baseline_keep,
        "device": device,
        "annotation_status_counts": dict(annotation_counts),
        "question_only": evaluate(result_rows, "question_only_hits"),
        "entity_title_rerank": evaluate(result_rows, "entity_title_rerank_hits"),
        "anchored_entity_title_rerank": evaluate(result_rows, "anchored_entity_title_rerank_hits"),
        "protocol": "Question-only retrieval; dataset gold support titles used only after retrieval for scoring.",
        "reporting_limit": "Draft benchmark requires human review; development diagnostic only.",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(result_rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
