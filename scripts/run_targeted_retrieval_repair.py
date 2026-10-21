"""Evaluate one-shot E5 retrieval repair for model-declared evidence gaps.

The script deliberately uses the first-round Llama outputs from a paired run to
decide whether retrieval is needed. Gold labels are read only after prediction
for evaluation and never participate in routing or query construction.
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


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Cached DRAG trajectories.")
    parser.add_argument("--first-round", type=Path, required=True, help="Concise first-round results.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_20w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_20w_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--model-path", type=Path, default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--topk", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=96)
    return parser.parse_args()


def load_corpus(path):
    documents = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            item = json.loads(line)
            documents.append(item)
    return documents


def target_query(question, moderator):
    missing = moderator.get("missing_premises") or []
    return " ".join([question, *[str(item) for item in missing]]).strip()


def format_targeted_documents(documents):
    sections = []
    for index, document in enumerate(documents, start=1):
        content = str(document.get("contents", "")).strip()
        sections.append(f"[T-D{index}] {content}")
    return "\n\n".join(sections)


def repair_answer(runner, question, original_documents, targeted_documents):
    prompt = f"""Answer the StrategyQA question using the supplied evidence.

Question: {question}

Existing evidence:
{original_documents}

Targeted evidence:
{targeted_documents}

Return only valid JSON with exactly these fields:
{{"answer":"Yes or No","supporting_doc_ids":["T-D1"],"evidence_sufficient":true}}

Choose the best Yes/No answer. Missing or unrelated evidence is not evidence for
No. Use the targeted evidence to resolve a missing premise when it is relevant.
"""
    return runner.generate(
        "targeted_repair",
        [
            {"role": "system", "content": "You are a precise evidence-grounded question answering assistant."},
            {"role": "user", "content": prompt},
        ],
    )


def main():
    args = parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    source_by_id = {item["id"]: item for item in source}
    first_round = json.loads(args.first_round.read_text(encoding="utf-8"))

    corpus = load_corpus(args.corpus)
    index = faiss.read_index(str(args.index))
    if index.ntotal != len(corpus):
        raise ValueError(f"Index/corpus mismatch: {index.ntotal} vectors for {len(corpus)} documents")
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    runner = HFRunner(args.model_path.resolve(), args.max_tokens)

    results = []
    for position, first in enumerate(first_round, start=1):
        item = source_by_id[first["id"]]
        moderator = parse_json_object(first["first_round"]["moderator"]["output"])
        status = str(moderator.get("status", "")).upper()
        trigger = status == "INSUFFICIENT"
        row = {
            "id": first["id"],
            "question": first["question"],
            "gold": first["gold"],
            "fixed1_pred": first["fixed1_pred"],
            "fixed1_correct": first["fixed1_correct"],
            "triggered": trigger,
            "missing_premises": moderator.get("missing_premises") or [],
        }
        if trigger:
            query = target_query(first["question"], moderator)
            embedding = retriever.encode(
                [f"query: {query}"], normalize_embeddings=True, convert_to_numpy=True
            ).astype(np.float32, copy=False)
            scores, indices = index.search(embedding, args.topk)
            targets = [corpus[int(index)] for index in indices[0]]
            original = format_documents(item["output"]["QueryStage_QueryPool"])
            targeted = format_targeted_documents(targets)
            response = repair_answer(runner, first["question"], original, targeted)
            parsed = parse_json_object(response["output"])
            prediction = extract_answer(response["output"])
            row.update(
                {
                    "target_query": query,
                    "targeted_documents": [
                        {
                            "rank": rank,
                            "score": float(scores[0][rank - 1]),
                            "contents": str(document.get("contents", "")),
                        }
                        for rank, document in enumerate(targets, start=1)
                    ],
                    "repair_output": response,
                    "repair_parsed": parsed,
                    "repair_pred": prediction,
                    "repair_correct": score(prediction, first["gold"]),
                }
            )
        else:
            row.update({"repair_pred": first["fixed1_pred"], "repair_correct": first["fixed1_correct"]})
        results.append(row)
        print(
            f"[{position}/{len(first_round)}] {row['id']} trigger={trigger} "
            f"fixed1={row['fixed1_correct']:.0f} repair={row['repair_correct']:.0f}",
            flush=True,
        )

    total = len(results)
    summary = {
        "samples": total,
        "fixed1_accuracy": sum(row["fixed1_correct"] for row in results) / total,
        "targeted_repair_accuracy": sum(row["repair_correct"] for row in results) / total,
        "retrieval_triggers": sum(row["triggered"] for row in results),
        "fixed1_wrong_repair_correct": sum(
            not row["fixed1_correct"] and row["repair_correct"] for row in results
        ),
        "fixed1_correct_repair_wrong": sum(
            row["fixed1_correct"] and not row["repair_correct"] for row in results
        ),
        "condition": "20w E5 development index; one retrieval round only",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "results.json", results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
