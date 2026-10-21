"""Measure answer-neutral lexical title recall on selected bridge questions.

This is a recall-only companion to dense retrieval. It scans title lines from
the corpus and ranks them only by normalized question/title token overlap;
gold support titles are used solely for metrics after ranking.
"""

import argparse
import heapq
import json
import re
from collections import Counter
from pathlib import Path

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
    parser.add_argument("--topk", type=int, default=10)
    return parser.parse_args()


def tokens(value):
    return set(normalized(value).split())


def title_score(question_normalized, question_tokens, title):
    title_normalized = normalized(title)
    if not title_normalized:
        return 0.0
    title_tokens = set(title_normalized.split())
    overlap = len(question_tokens & title_tokens)
    if not overlap:
        return 0.0
    # Exact title mentions are a high-confidence recall route. Otherwise use
    # a symmetric lexical score so generic one-token titles cannot dominate.
    exact_phrase = int(title_normalized in question_normalized)
    precision = overlap / len(title_tokens)
    recall = overlap / len(question_tokens)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return 10.0 * exact_phrase + f1


def evaluate(rows):
    recalls, any_hits, full_hits = [], 0, 0
    for row in rows:
        gold = {normalized(title) for title in row["gold_support_titles"]}
        predicted = {normalized(hit["title"]) for hit in row["title_lexical_hits"]}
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
    manifest = [json.loads(line) for line in args.benchmark.open(encoding="utf-8")]
    wanted = set(args.ids)
    records = [record for record in manifest if record["id"] in wanted]
    missing = wanted - {record["id"] for record in records}
    if missing:
        raise ValueError(f"Unknown manifest IDs: {sorted(missing)}")

    states = {
        record["id"]: {
            "question_normalized": normalized(record["question"]),
            "question_tokens": tokens(record["question"]),
            "heap": [],
        }
        for record in records
    }
    with args.corpus.open(encoding="utf-8") as corpus:
        for corpus_index, line in enumerate(corpus):
            title = title_from_contents(json.loads(line).get("contents", ""))
            for state in states.values():
                score = title_score(state["question_normalized"], state["question_tokens"], title)
                if score <= 0:
                    continue
                item = (score, -corpus_index, title)
                if len(state["heap"]) < args.topk:
                    heapq.heappush(state["heap"], item)
                elif item > state["heap"][0]:
                    heapq.heapreplace(state["heap"], item)

    rows = []
    for record in records:
        ranked = sorted(states[record["id"]]["heap"], reverse=True)
        hits = [
            {"rank": rank, "corpus_index": -index, "score": score, "title": title}
            for rank, (score, index, title) in enumerate(ranked, start=1)
        ]
        rows.append(
            {
                "id": record["id"],
                "question": record["question"],
                "annotation_status": record["annotation_status"],
                "gold_support_titles": record["gold_support_titles"],
                "title_lexical_hits": hits,
            }
        )
    summary = {
        "samples": len(rows),
        "topk": args.topk,
        "annotation_status_counts": dict(Counter(row["annotation_status"] for row in rows)),
        "title_lexical": evaluate(rows),
        "protocol": "Question/title lexical overlap only; gold titles are evaluation-only.",
        "reporting_limit": "Draft diagnostic subset; not a final benchmark result.",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
