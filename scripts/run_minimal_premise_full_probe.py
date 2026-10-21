"""Probe question-conditioned minimal premise decomposition on full Wiki18.

The runner uses frozen first-round states only to choose `INSUFFICIENT` items.
For each routed question, Llama decomposes the decision into a small set of
externally verifiable, necessary facts with one query per fact. Retrieval uses
the full Wiki18 E5 index, and answer revision remains blocked until every fact
has an exact verified quotation. Gold labels are evaluation-only.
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
    revised_answer,
    valid_reanswer,
)
from run_full_index_coverage_repair import load_retrieved_documents, retrieve_all


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--first-round", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--model-path", type=Path, default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--topk", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=192)
    return parser.parse_args()


def decompose_question(runner, question):
    prompt = f"""Decompose this yes/no question into the smallest set of externally
verifiable facts required to decide it. Each fact must state a decisive entity,
relation, and constraint that contributes to the Yes/No conclusion, and must be
independently searchable. Preserve the exact relation in the question: do not
replace "believed in" with "followers", or a named person's property with a
generic fact about all humans. Do not emit generic category facts such as
"X is human" or "Y is an animal" unless the fact explicitly connects that
category to the decision. Do not ask for private preferences when the question
can be resolved from a role, type, physical constraint, or factual relation.
At most three facts.

Question: {question}

Return only JSON:
{{"route":"RETRIEVE","premises":["minimal necessary fact"]}}

Use route DIRECT only when no external fact is required. Use RETRIEVE otherwise.
"""
    response = runner.generate(
        "minimal_premise_decomposition",
        [
            {"role": "system", "content": "You decompose questions into minimal factual requirements."},
            {"role": "user", "content": prompt},
        ],
    )
    parsed = parse_json_object(response["output"])
    premises = []
    raw_premises = parsed.get("premises", [])
    for item in raw_premises if isinstance(raw_premises, list) else []:
        fact = str(item).strip()
        if fact:
            # The fact itself is a concise natural-language E5 query. Do not
            # permit the generator to emit SQL or other non-text query syntax.
            premises.append({"fact": fact, "query": fact})
    return response, parsed, premises[:3]


def main():
    args = parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    source_by_id = {item["id"]: item for item in source}
    first_round = json.loads(args.first_round.read_text(encoding="utf-8"))
    runner = HFRunner(args.model_path.resolve(), args.max_tokens)

    pending = []
    requests = []
    for first in first_round:
        moderator = parse_json_object(first["first_round"]["moderator"]["output"])
        trigger = str(moderator.get("status", "")).upper() == "INSUFFICIENT"
        row = {
            "id": first["id"],
            "question": first["question"],
            "gold": first["gold"],
            "fixed1_pred": first["fixed1_pred"],
            "fixed1_correct": first["fixed1_correct"],
            "triggered": trigger,
        }
        if trigger:
            output, decomposition, premises = decompose_question(runner, first["question"])
            row.update(
                {
                    "decomposition_output": output,
                    "decomposition": decomposition,
                    "minimal_premises": premises,
                }
            )
            for premise_index, premise in enumerate(premises, start=1):
                requests.append(
                    {
                        "id": first["id"],
                        "premise_index": premise_index,
                        "premise": premise["fact"],
                        "query": premise["query"],
                    }
                )
        pending.append(row)

    if not requests:
        raise ValueError("No retrievable minimal premises were produced")
    index = faiss.read_index(str(args.index))
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    raw_hits = retrieve_all(retriever, index, requests, args.topk)
    hit_documents = load_retrieved_documents(args.corpus, raw_hits)
    requests_by_id = {}
    for request, documents in zip(requests, hit_documents):
        requests_by_id.setdefault(request["id"], []).append((request, documents))

    results = []
    for position, row in enumerate(pending, start=1):
        prediction = row["fixed1_pred"]
        audits = []
        for request, documents in requests_by_id.get(row["id"], []):
            output, coverage, covered = assess_premise_coverage(
                runner, row["question"], request["premise"], documents
            )
            audits.append(
                {
                    "premise_index": request["premise_index"],
                    "premise": request["premise"],
                    "query": request["query"],
                    "documents": documents,
                    "coverage_output": output,
                    "coverage": coverage,
                    "covered_with_verified_quote": covered,
                }
            )
        fully_covered = bool(audits) and all(audit["covered_with_verified_quote"] for audit in audits)
        row.update({"premise_audits": audits, "fully_covered": fully_covered, "update_allowed": False})
        if fully_covered:
            new_documents = [document for audit in audits for document in audit["documents"]]
            original = format_documents(source_by_id[row["id"]]["output"]["QueryStage_QueryPool"])
            reanswer_output = revised_answer(runner, row["question"], original, new_documents)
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
        row["minimal_premise_pred"] = prediction
        row["minimal_premise_correct"] = score(prediction, row["gold"])
        results.append(row)
        print(
            f"[{position}/{len(pending)}] {row['id']} trigger={row['triggered']} "
            f"facts={len(row.get('minimal_premises', []))} covered={fully_covered} "
            f"update={row['update_allowed']} fixed1={row['fixed1_correct']:.0f} "
            f"minimal={row['minimal_premise_correct']:.0f}",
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
        "minimal_premise_accuracy": sum(row["minimal_premise_correct"] for row in results) / total,
        "retrieval_triggers": len(triggered),
        "minimal_premises": premise_total,
        "premise_coverage_rate": premise_covered / premise_total if premise_total else 0.0,
        "fully_covered_triggers": sum(row["fully_covered"] for row in triggered),
        "updates_allowed": sum(row["update_allowed"] for row in triggered),
        "fixed1_wrong_minimal_correct": sum(
            not row["fixed1_correct"] and row["minimal_premise_correct"] for row in results
        ),
        "fixed1_correct_minimal_wrong": sum(
            row["fixed1_correct"] and not row["minimal_premise_correct"] for row in results
        ),
        "full_index_vectors": int(index.ntotal),
        "condition": "full Wiki18 E5; question-conditioned minimal premise decomposition",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "results.json", results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
