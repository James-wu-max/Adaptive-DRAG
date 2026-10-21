"""Evaluate conservative, per-premise coverage-gated retrieval repair.

Only a first-round `INSUFFICIENT` status routes an item here. Each natural
language missing premise gets one short query and one independent coverage
audit. A repaired answer may replace Fixed-1 only when every premise has an
exactly verified quotation in newly retrieved evidence. Gold is evaluation-only.
"""

import argparse
import json
import re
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
DOC_ID_ONLY = re.compile(r"Q\d+-D\d+", flags=re.IGNORECASE)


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
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def natural_premises(value):
    return [
        str(item).strip()
        for item in value or []
        if str(item).strip() and not DOC_ID_ONLY.fullmatch(str(item).strip())
    ]


def normalize_text(value):
    text = str(value or "")
    # Wiki extracts retain doubled quotation marks while generated JSON uses a
    # single quote character. Canonicalize punctuation before quote matching.
    text = (
        text.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace('""', '"')
    )
    return " ".join(text.split()).casefold()


def plan_query(runner, question, premise):
    prompt = f"""Write one short factual retrieval query for the missing premise.

Question: {question}
Missing premise: {premise}

Return only JSON: {{"query":"short factual query"}}
Use the named entity and relation required by this premise. Do not repeat the
whole question or add explanations.
"""
    response = runner.generate(
        "premise_query_plan",
        [
            {"role": "system", "content": "You write concise factual search queries."},
            {"role": "user", "content": prompt},
        ],
    )
    query = str(parse_json_object(response["output"]).get("query", "")).strip()
    return response, query or premise


def retrieve(retriever, faiss_index, corpus, query, topk, premise_index):
    embedding = retriever.encode(
        [f"query: {query}"], normalize_embeddings=True, convert_to_numpy=True
    ).astype(np.float32, copy=False)
    scores, indices = faiss_index.search(embedding, topk)
    return [
        {
            "doc_id": f"P{premise_index}-D{rank}",
            "rank": rank,
            "score": float(scores[0][rank - 1]),
            "contents": str(corpus[int(corpus_index)].get("contents", "")),
        }
        for rank, corpus_index in enumerate(indices[0], start=1)
    ]


def format_targeted_documents(documents):
    return "\n\n".join(f"[{item['doc_id']}] {item['contents']}" for item in documents)


def assess_premise_coverage(runner, question, premise, documents):
    prompt = f"""Decide whether the documents directly establish the missing premise.

Question: {question}
Missing premise: {premise}
Documents:
{format_targeted_documents(documents)}

Return exactly one line. If unsupported, return `NO`. If directly supported,
return `YES|P1-D1|exact copied quote`. Use the actual document ID. Copy a
contiguous quote of 3--12 words without surrounding quotation marks. Related
topics, partial facts, and inference do not count as coverage.
"""
    response = runner.generate(
        "premise_coverage_assessment",
        [
            {"role": "system", "content": "You are a strict evidence coverage auditor."},
            {"role": "user", "content": prompt},
        ],
    )
    output = str(response["output"] or "").strip()
    line = next((line.strip() for line in output.splitlines() if line.strip()), "")
    match = re.fullmatch(r"YES\s*\|\s*(P\d+-D\d+)\s*\|\s*(.+)", line, flags=re.IGNORECASE)
    parsed = {"covered": False}
    doc_id = None
    quote = ""
    if match:
        doc_id = match.group(1)
        quote = match.group(2).strip(" \t\"'")
        parsed = {"covered": True, "doc_id": doc_id, "quote": quote}
    by_id = {item["doc_id"]: normalize_text(item["contents"]) for item in documents}
    valid = (
        parsed["covered"] is True
        and isinstance(doc_id, str)
        and bool(quote)
        and normalize_text(quote) in by_id.get(doc_id, "")
    )
    return response, parsed, valid


def revised_answer(runner, question, original_documents, targeted_documents):
    prompt = f"""Answer the StrategyQA question using supplied evidence only.

Question: {question}
Original evidence:
{original_documents}
New evidence whose missing premises passed coverage checks:
{format_targeted_documents(targeted_documents)}

Return only JSON:
{{"answer":"Yes or No","supporting_doc_ids":["P1-D1"],"evidence_sufficient":true}}

When changing the answer, cite at least one new document ID.
"""
    return runner.generate(
        "coverage_gated_reanswer",
        [
            {"role": "system", "content": "You are a precise evidence-grounded question answering assistant."},
            {"role": "user", "content": prompt},
        ],
    )


def valid_reanswer(parsed, targeted_ids):
    citations = parsed.get("supporting_doc_ids")
    return (
        parsed.get("evidence_sufficient") is True
        and isinstance(citations, list)
        and bool(citations)
        and all(isinstance(doc_id, str) and doc_id in targeted_ids for doc_id in citations)
    )


def main():
    args = parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    source_by_id = {item["id"]: item for item in source}
    first_round = json.loads(args.first_round.read_text(encoding="utf-8"))
    corpus = load_corpus(args.corpus)
    faiss_index = faiss.read_index(str(args.index))
    if faiss_index.ntotal != len(corpus):
        raise ValueError(f"Index/corpus mismatch: {faiss_index.ntotal} vectors for {len(corpus)} documents")
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    runner = HFRunner(args.model_path.resolve(), args.max_tokens)

    results = []
    for position, first in enumerate(first_round, start=1):
        moderator = parse_json_object(first["first_round"]["moderator"]["output"])
        premises = natural_premises(moderator.get("missing_premises"))
        trigger = str(moderator.get("status", "")).upper() == "INSUFFICIENT" and bool(premises)
        row = {
            "id": first["id"],
            "question": first["question"],
            "gold": first["gold"],
            "fixed1_pred": first["fixed1_pred"],
            "fixed1_correct": first["fixed1_correct"],
            "triggered": trigger,
            "missing_premises": premises,
        }
        prediction = first["fixed1_pred"]
        if trigger:
            audits = []
            new_documents = []
            for premise_index, premise in enumerate(premises, start=1):
                query_output, query = plan_query(runner, first["question"], premise)
                documents = retrieve(retriever, faiss_index, corpus, query, args.topk, premise_index)
                coverage_output, coverage, covered = assess_premise_coverage(
                    runner, first["question"], premise, documents
                )
                audits.append(
                    {
                        "premise_index": premise_index,
                        "premise": premise,
                        "query_output": query_output,
                        "query": query,
                        "documents": documents,
                        "coverage_output": coverage_output,
                        "coverage": coverage,
                        "covered_with_verified_quote": covered,
                    }
                )
                new_documents.extend(documents)
            fully_covered = bool(audits) and all(
                audit["covered_with_verified_quote"] for audit in audits
            )
            row.update({"premise_audits": audits, "fully_covered": fully_covered})
            if fully_covered:
                original = format_documents(source_by_id[first["id"]]["output"]["QueryStage_QueryPool"])
                reanswer_output = revised_answer(runner, first["question"], original, new_documents)
                parsed = parse_json_object(reanswer_output["output"])
                candidate = extract_answer(reanswer_output["output"])
                acceptable = candidate != "Unknown" and valid_reanswer(
                    parsed, {item["doc_id"] for item in new_documents}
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
            else:
                row["update_allowed"] = False
        row["coverage_gated_pred"] = prediction
        row["coverage_gated_correct"] = score(prediction, first["gold"])
        results.append(row)
        print(
            f"[{position}/{len(first_round)}] {row['id']} trigger={trigger} "
            f"covered={row.get('fully_covered', False)} update={row.get('update_allowed', False)} "
            f"fixed1={row['fixed1_correct']:.0f} gated={row['coverage_gated_correct']:.0f}",
            flush=True,
        )

    total = len(results)
    triggered = [row for row in results if row["triggered"]]
    premise_total = sum(len(row["missing_premises"]) for row in triggered)
    premise_covered = sum(
        audit["covered_with_verified_quote"]
        for row in triggered
        for audit in row.get("premise_audits", [])
    )
    summary = {
        "samples": total,
        "fixed1_accuracy": sum(row["fixed1_correct"] for row in results) / total,
        "coverage_gated_accuracy": sum(row["coverage_gated_correct"] for row in results) / total,
        "retrieval_triggers": len(triggered),
        "fully_covered_triggers": sum(row.get("fully_covered", False) for row in triggered),
        "updates_allowed": sum(row.get("update_allowed", False) for row in triggered),
        "premise_coverage_rate": premise_covered / premise_total if premise_total else 0.0,
        "fixed1_wrong_gated_correct": sum(
            not row["fixed1_correct"] and row["coverage_gated_correct"] for row in results
        ),
        "fixed1_correct_gated_wrong": sum(
            row["fixed1_correct"] and not row["coverage_gated_correct"] for row in results
        ),
        "condition": "20w E5 development index; per-premise retrieval with exact-quote coverage gate",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "results.json", results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
