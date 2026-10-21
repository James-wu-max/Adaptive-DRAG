"""Evaluate answer-neutral premise planning with entity-constrained full-index reranking.

This is a small frozen development probe. It replaces free-form factual claims
with `entity + relation to verify`, retrieves a wider E5 candidate set, then
reranks candidates using exact entity/title evidence before applying the same
exact-quote coverage gate used by earlier experiments.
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
from run_coverage_gated_retrieval import assess_premise_coverage, revised_answer, valid_reanswer
from run_full_index_coverage_repair import load_retrieved_documents, retrieve_all


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STOP_WORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "is", "of", "on", "or", "the", "to", "with"}
GENERIC_RELATIONS = {"is", "are", "wears", "wear", "has", "have", "is worn by", "can be applied to by a finisher"}


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--first-round", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index", type=Path, default=PROJECT_ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=PROJECT_ROOT / "models/e5-base-v2")
    parser.add_argument("--model-path", type=Path, default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--candidate-k", type=int, default=30)
    parser.add_argument("--topk", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=192)
    return parser.parse_args()


def normalize(value):
    return " ".join(re.findall(r"[a-z0-9]+", str(value).casefold()))


def token_set(value):
    return {token for token in normalize(value).split() if token not in STOP_WORDS and len(token) > 1}


def answer_neutral_plan(runner, question):
    prompt = f"""List the smallest set of external relations that must be verified to answer the yes/no question.

Question: {question}

Return only JSON:
{{"route":"RETRIEVE","premises":[{{"entity":"verbatim entity from question","relation":"answer-neutral relation to verify"}}]}}

Rules: at most three premises; preserve entity names exactly as written; the
relation must request an unknown fact, not assert a value or conclusion; never
invent a number, date, Yes/No answer, private preference, or generic category
fact. A relation must contain at least two concrete content words, and may not
be a bare verb such as "is", "has", or "wears". Use DIRECT only if no external
fact is required.
"""
    response = runner.generate(
        "entity_relation_plan",
        [
            {"role": "system", "content": "You identify answer-neutral factual relations for retrieval."},
            {"role": "user", "content": prompt},
        ],
    )
    parsed = parse_json_object(response["output"])
    question_norm = normalize(question)
    plans = []
    raw = parsed.get("premises", [])
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict):
            continue
        entity = str(item.get("entity", "")).strip()
        relation = str(item.get("relation", "")).strip()
        if not entity or not relation or normalize(entity) not in question_norm:
            continue
        relation_tokens = token_set(relation)
        if (
            {"yes", "no"} & relation_tokens
            or relation.casefold() in GENERIC_RELATIONS
            or len(relation_tokens) < 2
        ):
            continue
        if any(token.isdigit() and token not in token_set(question) for token in relation_tokens):
            continue
        query = f"{entity} {relation}"
        plans.append({"entity": entity, "relation": relation, "query": query})
    return response, parsed, plans[:3]


def title_of(document):
    return str(document.get("contents", "")).split("\n", 1)[0].strip(' "')


def rerank_by_entity(documents, entity):
    entity_normalized = normalize(entity)
    entity_tokens = token_set(entity)
    reranked = []
    for document in documents:
        title = title_of(document)
        title_normalized = normalize(title)
        title_tokens = token_set(title)
        exact = int(bool(entity_normalized) and entity_normalized in title_normalized)
        overlap = len(entity_tokens & title_tokens) / max(len(entity_tokens), 1)
        rerank_score = float(document["score"]) + 2.0 * exact + overlap
        reranked.append(document | {"title": title, "entity_exact_title": bool(exact), "entity_title_overlap": overlap, "rerank_score": rerank_score})
    return sorted(reranked, key=lambda item: item["rerank_score"], reverse=True)


def relation_anchor_covered(relation, quote):
    relation_tokens = token_set(relation)
    quote_tokens = token_set(quote)
    return bool(relation_tokens & quote_tokens)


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
            output, parsed, plans = answer_neutral_plan(runner, first["question"])
            row.update({"planner_output": output, "planner_parsed": parsed, "premise_plans": plans})
            for premise_index, plan in enumerate(plans, start=1):
                requests.append({"id": first["id"], "premise_index": premise_index, **plan})
        pending.append(row)
    if not requests:
        raise ValueError("No answer-neutral premises were produced")

    index = faiss.read_index(str(args.index))
    retriever = SentenceTransformer(str(args.retriever_model), device="cuda")
    retriever.max_seq_length = 128
    raw_hits = retrieve_all(retriever, index, requests, args.candidate_k)
    candidates = load_retrieved_documents(args.corpus, raw_hits)
    requests_by_id = {}
    for request, documents in zip(requests, candidates):
        selected = rerank_by_entity(documents, request["entity"])[: args.topk]
        requests_by_id.setdefault(request["id"], []).append((request, selected))

    results = []
    for position, row in enumerate(pending, start=1):
        prediction = row["fixed1_pred"]
        audits = []
        for request, documents in requests_by_id.get(row["id"], []):
            premise = f"{request['entity']}: {request['relation']}"
            output, coverage, covered = assess_premise_coverage(runner, row["question"], premise, documents)
            quote = str(coverage.get("quote", ""))
            relation_valid = relation_anchor_covered(request["relation"], quote)
            covered = covered and relation_valid
            audits.append(
                {
                    "premise_index": request["premise_index"],
                    "entity": request["entity"],
                    "relation": request["relation"],
                    "query": request["query"],
                    "documents": documents,
                    "coverage_output": output,
                    "coverage": coverage,
                    "relation_anchor_valid": relation_valid,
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
            row.update({"reanswer_output": reanswer_output, "reanswer_parsed": parsed, "candidate_pred": candidate, "update_allowed": acceptable})
            if acceptable:
                prediction = candidate
        row["entity_constrained_pred"] = prediction
        row["entity_constrained_correct"] = score(prediction, row["gold"])
        results.append(row)
        print(
            f"[{position}/{len(pending)}] {row['id']} trigger={row['triggered']} "
            f"plans={len(row.get('premise_plans', []))} covered={fully_covered} "
            f"update={row['update_allowed']} fixed1={row['fixed1_correct']:.0f} entity={row['entity_constrained_correct']:.0f}",
            flush=True,
        )

    triggered = [row for row in results if row["triggered"]]
    premise_total = sum(len(row["premise_audits"]) for row in triggered)
    premise_covered = sum(audit["covered_with_verified_quote"] for row in triggered for audit in row["premise_audits"])
    total = len(results)
    summary = {
        "samples": total,
        "fixed1_accuracy": sum(row["fixed1_correct"] for row in results) / total,
        "entity_constrained_accuracy": sum(row["entity_constrained_correct"] for row in results) / total,
        "retrieval_triggers": len(triggered),
        "answer_neutral_premises": premise_total,
        "premise_coverage_rate": premise_covered / premise_total if premise_total else 0.0,
        "fully_covered_triggers": sum(row["fully_covered"] for row in triggered),
        "updates_allowed": sum(row["update_allowed"] for row in triggered),
        "fixed1_wrong_entity_correct": sum(not row["fixed1_correct"] and row["entity_constrained_correct"] for row in results),
        "fixed1_correct_entity_wrong": sum(row["fixed1_correct"] and not row["entity_constrained_correct"] for row in results),
        "candidate_k": args.candidate_k,
        "topk": args.topk,
        "full_index_vectors": int(index.ntotal),
        "condition": "full Wiki18 E5 Top-30 with entity-title rerank; answer-neutral premises",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "results.json", results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
