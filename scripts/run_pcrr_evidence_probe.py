"""Audit source-body coverage; gold reference sentences are evaluation-only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics

from pcrr_core import reference_evidence_metrics

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def aggregate(rows):
    result = {}
    for variant in sorted({key for row in rows for key in row["metrics"]}):
        metrics = [row["metrics"][variant] for row in rows if variant in row["metrics"]]
        eligible = [m for m in metrics if m["reference_eligible"]]
        result[variant] = {
            "samples": len(metrics),
            "mean_title_recall": statistics.mean(m["title_recall"] for m in metrics),
            "complete_title_count": sum(m["complete_titles"] for m in metrics),
            "reference_eligible_samples": len(eligible),
            "complete_reference_proxy_count": sum(m["complete_reference_proxy"] for m in eligible),
            "complete_reference_proxy_rate": statistics.mean(m["complete_reference_proxy"] for m in eligible) if eligible else None,
            "mean_reference_sentence_recall": statistics.mean(m["reference_sentence_recall"] for m in metrics if m["reference_sentence_recall"] is not None),
        }
    return result


def score_rows(rows, records, documents):
    # This is the first point where reference titles/sentences enter the computation.
    for row in rows:
        row["metrics"] = {name: reference_evidence_metrics(records[row["id"]], hits, documents)
                          for name, hits in row["variants"].items()}
    return rows


def load_documents(corpus, hit_lists):
    # Reuse the existing streaming loader; do not materialize the 14GB corpus in RAM.
    from run_full_index_coverage_repair import load_retrieved_documents
    loaded = load_retrieved_documents(corpus, hit_lists)
    return {hit["corpus_index"]: hit for hits in loaded for hit in hits}


def audit_cached(args, records):
    rows, all_hits = [], []
    for cache in args.cache:
        for old in json.loads(cache.read_text(encoding="utf-8")):
            if old["id"] not in records:
                continue
            if old["question"] != records[old["id"]]["question"]:
                raise ValueError("Cached question differs from benchmark")
            variants = {key: value for key, value in old.items()
                        if isinstance(value, list) and value and isinstance(value[0], dict)
                        and "corpus_index" in value[0]}
            all_hits.extend(variants.values())
            rows.append({"id": old["id"], "source": str(cache), "variants": variants})
    print(f"Materializing body text for {len(rows)} cached records", flush=True)
    documents = load_documents(args.corpus, all_hits)
    # Keep methods from separate caches separate; their sample sets can differ.
    scored = score_rows(rows, records, documents)
    summaries = {str(cache): aggregate([r for r in scored if r["source"] == str(cache)]) for cache in args.cache}
    write_json(args.output_dir / "results.json", scored)
    write_json(args.output_dir / "documents.json", documents)
    summary = {"mode": "cached_body_audit", "sources": summaries,
               "reporting_limit": "Development-only exact reference-span proxy; no entailment or human validation claim.",
               "excluded_from_complete_reference_metric": [r["id"] for r in records.values()
                    if set(r["gold_support_titles"]) - {s["title"] for s in r["gold_support_sentences"]}]}
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary), flush=True)




def budget_context(hits, documents, tokenizer, token_limit):
    from pcrr_core import body_sentences
    selected, sections = [], []
    for hit in hits:
        document = documents[hit["corpus_index"]]
        sentences = body_sentences(document["contents"])
        section = f'[D{hit["corpus_index"]}] {hit["title"]}\n' + "\n".join(
            f"{i}: {sentence}" for i, sentence in enumerate(sentences))
        proposed = "\n\n".join(sections + [section])
        if len(tokenizer.encode(proposed, add_special_tokens=False)) <= token_limit:
            selected.append(hit)
            sections.append(section)
    text = "\n\n".join(sections)
    return selected, text, len(tokenizer.encode(text, add_special_tokens=False))


def next_query(runner, question, context, previous_queries):
    response = runner.generate("source_bound_query", [
        {"role": "system", "content":
         "Plan ONE follow-up search for the unresolved relation in the QUESTION. "
         "Bind a concrete anchor entity to an actual numbered BODY sentence. "
         "Do not guess an unseen bridge entity or answer the question. The anchor "
         "must be copied from that sentence and included in the search query. "
         "Preserve the question's decisive relationship and constraints. "
         'Return only JSON: {"anchor":"entity","doc_id":"D123","sentence_id":0,'
         '"missing_relation":"fact still needed","query":"anchor plus missing relation"}. '
         'If no useful source-bound query is possible, return {"query":null}.'},
        {"role": "user", "content": "Question: " + question +
         "\nPreviously searched: " + json.dumps(previous_queries) +
         "\nNumbered body sentences:\n" + context}
    ])
    from run_evidence_gated_cached import parse_json_object
    return response, parse_json_object(response["output"])


def paired_comparison(rows, left, right):
    eligible = [r for r in rows if r["metrics"][left]["reference_eligible"]]
    gains = [r["id"] for r in eligible if not r["metrics"][left]["complete_reference_proxy"]
             and r["metrics"][right]["complete_reference_proxy"]]
    losses = [r["id"] for r in eligible if r["metrics"][left]["complete_reference_proxy"]
              and not r["metrics"][right]["complete_reference_proxy"]]
    return {"eligible_samples": len(eligible), "gains": gains, "losses": losses,
            "net_complete_reference_gain": len(gains) - len(losses)}


def live_retrieval(args, records):
    import time
    import random
    import faiss
    import numpy as np
    import torch
    from sentence_transformers import SentenceTransformer
    from run_evidence_gated_cached import HFRunner
    from run_pcrr_retrieval_probe import plan_premises
    from run_decision_bridge_retrieval import title_from_contents
    from pcrr_core import anchored_title_rrf, validate_anchored_query

    started = time.perf_counter()
    def progress(stage, **details):
        value = {"stage": stage, "elapsed_seconds": time.perf_counter() - started, **details}
        write_json(args.output_dir / "progress.json", value)
        print(json.dumps(value), flush=True)

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.set_num_threads(args.threads)
    faiss.omp_set_num_threads(args.threads)
    progress("loading_full_index")
    index = faiss.read_index(str(args.index))
    if index.ntotal != 21015324 or index.d != 768:
        raise ValueError("Unexpected full Wiki18 E5 index dimensions")
    progress("loading_local_models", index_vectors=int(index.ntotal))
    encoder = SentenceTransformer(str(args.retriever_model), device="cuda")
    encoder.max_seq_length = 128
    runner = HFRunner(args.model_path.resolve(), args.max_tokens)
    documents = {}
    rows = [{"id": r["id"], "question": r["question"], "annotation_status": r["annotation_status"],
             "requests": [], "sequential_steps": []} for r in records.values()]

    def search(requests):
        if not requests:
            return
        progress("dense_search", queries=len(requests))
        embeddings = encoder.encode(
            ["query: " + request["query"] for request in requests], batch_size=16,
            normalize_embeddings=True, convert_to_numpy=True).astype(np.float32, copy=False)
        scores, indices = index.search(embeddings, args.candidate_k)
        for request, values, positions in zip(requests, scores, indices):
            request["hits"] = [
                {"rank": rank, "corpus_index": int(position), "score": float(value)}
                for rank, (position, value) in enumerate(zip(positions, values), 1) if position >= 0]
        missing = [[h for h in request["hits"] if h["corpus_index"] not in documents] for request in requests]
        if any(missing):
            progress("materializing_body", new_documents=len({h["corpus_index"] for group in missing for h in group}))
            documents.update(load_documents(args.corpus, missing))
        for request in requests:
            for hit in request["hits"]:
                hit["title"] = title_from_contents(documents[hit["corpus_index"]]["contents"])

    initial_requests = []
    for position, row in enumerate(rows, 1):
        generation, parsed, premises = plan_premises(runner, row["question"], args.repair_rounds)
        row["parallel_plan"] = {"generation": generation, "parsed": parsed, "premises": premises}
        requests = [{"kind": "question", "query": row["question"]}] + [
            {"kind": "parallel", "query": item["query"]} for item in premises]
        row["requests"].extend(requests)
        initial_requests.extend(requests)
        progress("upfront_planning", completed=position, total=len(rows))
    search(initial_requests)

    def select(row, kinds):
        q = next(request["hits"] for request in row["requests"] if request["kind"] == "question")
        extra = [request["hits"] for request in row["requests"] if request["kind"] in kinds]
        hits = anchored_title_rrf(q, extra, args.topk, min(3, args.topk))
        return budget_context(hits, documents, runner.tokenizer, args.context_tokens)

    for round_index in range(args.repair_rounds):
        new_requests = []
        for position, row in enumerate(rows, 1):
            if row["sequential_steps"] and not row["sequential_steps"][-1]["validation"]["valid"]:
                continue
            hits, context, tokens = select(row, {"sequential"})
            previous = [r["query"] for r in row["requests"] if r["kind"] in {"question", "sequential"}]
            response, plan = next_query(runner, row["question"], context, previous)
            supplied = {f'D{hit["corpus_index"]}': documents[hit["corpus_index"]] for hit in hits}
            validation = validate_anchored_query(plan, supplied, previous)
            row["sequential_steps"].append({"round": round_index + 1, "generation": response,
                                            "plan": plan, "context_tokens": tokens, "validation": validation})
            if validation["valid"]:
                request = {"kind": "sequential", "round": round_index + 1, "query": validation["query"]}
                row["requests"].append(request)
                new_requests.append(request)
            progress("source_bound_planning", round=round_index + 1, completed=position,
                     total=len(rows), valid=validation["valid"], reason=validation["reason"])
        search(new_requests)
        write_json(args.output_dir / f"round{round_index + 1}_checkpoint.json", rows)

    # All retrieval and selection decisions finish before any gold scoring begins.
    for row in rows:
        row["variants"], row["context_tokens"], row["candidate_pools"] = {}, {}, {}
        for name, kinds in [("question_only", set()), ("parallel_rrf", {"parallel"}),
                            ("source_bound_rrf", {"sequential"})]:
            hits, context, tokens = select(row, kinds)
            row["variants"][name] = hits
            row["context_tokens"][name] = tokens
            pool = {}
            for request in row["requests"]:
                if request["kind"] == "question" or request["kind"] in kinds:
                    pool.update({h["corpus_index"]: h for h in request["hits"]})
            row["candidate_pools"][name] = list(pool.values())
        row["query_counts"] = {"question_only": 1,
            "parallel_rrf": sum(r["kind"] in {"question", "parallel"} for r in row["requests"]),
            "source_bound_rrf": sum(r["kind"] in {"question", "sequential"} for r in row["requests"])}
    score_rows(rows, records, documents)
    for row in rows:
        row["candidate_metrics"] = {name: reference_evidence_metrics(records[row["id"]], hits, documents)
                                    for name, hits in row["candidate_pools"].items()}
    summary = {"mode": "live_source_bound_retrieval", "samples": len(rows), "seed": args.seed,
        "index_vectors": int(index.ntotal), "candidate_k": args.candidate_k, "topk": args.topk,
        "context_token_limit": args.context_tokens, "query_budget_ceiling": 1 + args.repair_rounds,
        "metrics": aggregate(rows), "paired": {
            "vs_question_only": paired_comparison(rows, "question_only", "source_bound_rrf"),
            "vs_parallel_rrf": paired_comparison(rows, "parallel_rrf", "source_bound_rrf")},
        "invalid_anchor_reasons": {}, "costs": {},
        "evidence_verified": False, "answer_updates": 0,
        "reporting_limit": "Draft development-only exact reference-span proxy; source binding is not semantic entailment. No formal held-out result."}
    for name in ["question_only", "parallel_rrf", "source_bound_rrf"]:
        calls = ([] if name == "question_only" else
                 [row["parallel_plan"]["generation"] for row in rows] if name == "parallel_rrf" else
                 [step["generation"] for row in rows for step in row["sequential_steps"]])
        summary["costs"][name] = {
            "mean_e5_queries": statistics.mean(row["query_counts"][name] for row in rows),
            "planning_calls": len(calls), "planning_tokens": sum(call["total_tokens"] for call in calls),
            "planning_latency_seconds": sum(call["latency_seconds"] for call in calls),
            "mean_context_tokens": statistics.mean(row["context_tokens"][name] for row in rows)}
    for row in rows:
        for step in row["sequential_steps"]:
            if not step["validation"]["valid"]:
                reason = step["validation"]["reason"]
                summary["invalid_anchor_reasons"][reason] = summary["invalid_anchor_reasons"].get(reason, 0) + 1
    summary["retrieval_gate_met"] = all(value["net_complete_reference_gain"] > 0 for value in summary["paired"].values())
    summary["candidate_pool_metrics"] = aggregate([
        {"metrics": row["candidate_metrics"]} for row in rows])
    summary["elapsed_seconds"] = time.perf_counter() - started
    write_json(args.output_dir / "results.json", rows)
    write_json(args.output_dir / "documents.json", documents)
    write_json(args.output_dir / "summary.json", summary)
    progress("completed", retrieval_gate_met=summary["retrieval_gate_met"])
    print(json.dumps(summary), flush=True)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, default=ROOT / "wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--cache", type=Path, action="append", default=[])
    parser.add_argument("--allow-draft", action="store_true")
    parser.add_argument("--index", type=Path, default=ROOT / "wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--retriever-model", type=Path, default=ROOT / "models/e5-base-v2")
    parser.add_argument("--model-path", type=Path, default=ROOT / "models/Llama-3.1-8B-Instruct")
    parser.add_argument("--candidate-k", type=int, default=50)
    parser.add_argument("--topk", type=int, default=10)
    parser.add_argument("--repair-rounds", type=int, default=2)
    parser.add_argument("--context-tokens", type=int, default=2200)
    parser.add_argument("--max-tokens", type=int, default=192)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--seed", type=int, default=2024)
    args = parser.parse_args()
    if not (args.candidate_k >= args.topk > 0 and args.repair_rounds > 0 and args.context_tokens > 0):
        parser.error("Invalid retrieval or context budget")
    return args


def main():
    args = parse_args()
    records = {r["id"]: r for r in (json.loads(line) for line in args.benchmark.read_text(encoding="utf-8").splitlines() if line.strip())}
    if any(r.get("annotation_status") != "frozen" for r in records.values()) and not args.allow_draft:
        raise ValueError("Draft benchmark requires --allow-draft")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if (args.output_dir / "results.json").exists():
        raise ValueError("Results already exist; use a fresh versioned directory")
    if args.cache:
        audit_cached(args, records)
    else:
        live_retrieval(args, records)


if __name__ == "__main__":
    main()
