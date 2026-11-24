"""Audit one completed HotpotQA baseline run against offline development labels."""
import argparse
import hashlib
import json
import math
import re
import sqlite3
import statistics
import unicodedata
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def norm(text):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold()))


def evidence_metrics(facts, first_hits, final_docs):
    gold = {(norm(f["title"]), norm(f["text"])) for f in facts}
    gold_titles = {t for t, _ in gold}
    hits = {norm(doc["title"]) for doc in first_hits} & gold_titles
    corpus = [(norm(doc["title"]), " " + norm(doc["contents"].partition("\n")[2]) + " ")
              for doc in final_docs]
    found = sum(any(t == title and " " + sent + " " in text for title, text in corpus)
                for t, sent in gold)
    return {"first_title_precision_at_3": len(hits) / 3,
            "first_title_recall_at_3": len(hits) / len(gold_titles),
            "final_verbatim_support_recall": found / len(gold)}


def score_extraction(record, facts, first_hits, cache):
    output = record["output"]
    trace = output["ECAD_Evidence_Trace"]
    selected = set()
    parsed_selectors = 0
    parsed_judges = 0
    for turn, search in zip(trace, record["search_events"], strict=True):
        hits = json.loads(cache.execute("SELECT value FROM requests WHERE key=?", (search["key"],)).fetchone()[0])
        turn_id = turn["turn"]
        selector = output.get(f"Gap_Selector_Turn{turn_id}", {})
        parsed_selectors += selector.get("parse_fallback") is False
        raw_judge = output[f"S2G_Judge_Turn{turn_id}_Output"]
        match = re.search(r"\{.*\}", raw_judge, flags=re.DOTALL)
        try:
            judge = json.loads(match.group()) if match else {}
        except ValueError:
            judge = {}
        parsed_judges += isinstance(judge, dict) and type(judge.get("sufficient")) is bool and isinstance(judge.get("gap items"), list)
        by_id = {hit["corpus_index"]: hit for hit in hits}
        if turn["query"] != search["query"]:
            raise ValueError("Selected evidence and retrieval query differ")
        for e in turn["evidence"]:
            hit = by_id[e["doc_id"]]
            body = hit["contents"].partition("\n")[2]
            sentences = [v.strip() for v in re.split(r"(?<=[.!?])\s+|\n+", body) if v.strip()]
            source = body if record["variant"]=="ECAD_A6" and e["sentence_id"] is None else sentences[e["sentence_id"]]
            if hit["title"] != e["title"] or source != e["sentence"]:
                raise ValueError(f"Invalid source pointer: {e['evidence_id']}")
            selected.add((e["doc_id"], e["sentence_id"]))
    context = [d for hits in output["ECAD_Response_Context"].values() for d in hits]
    return {"parsed_selectors": parsed_selectors, "parsed_judges": parsed_judges,
            "selected_unique_sentences": sum(s is not None for _,s in selected),
            "selected_unique_documents": len({doc for doc, _ in selected}),
            "selector_fallbacks": sum(v["parse_fallback"] for k,v in output.items() if k.startswith("Gap_Selector_Turn")),
            "response_context_support_recall": evidence_metrics(facts, first_hits, context)["final_verbatim_support_recall"] if facts else None,
            "evidence_processing_tokens": sum(e["total_tokens"] for e in record["generation_events"]
                                              if e["phase"] in {"gap_evidence_extractor","evidence_sufficiency"})}


def audit(run, dataset, variant=None, dataset_name="HotpotQA", questions=None):
    manifest = read(run / "manifest.json")
    if manifest["status"] != "completed":
        raise ValueError(f"Incomplete run: {run}")
    contract = read(run / "comparison_contract.json")
    if variant is None:
        variant, = contract["variants"]
    assert variant in contract["variants"]
    ids = contract["ordered_ids"][dataset_name]
    wanted = set(ids)
    labels = {r["id"]: r for r in map(json.loads, dataset.open()) if r["id"] in wanted}
    rows = []
    with sqlite3.connect((run / "requests.sqlite").resolve().as_uri() + "?mode=ro", uri=True) as cache:
        for sample_id in ids:
            path = run / "records" / variant / f"{dataset_name}_{sample_id}.json"
            r = read(path)
            label = labels[sample_id]
            if r["status"] != "completed" or r["id"] != sample_id or r["question"] != (questions[sample_id] if questions is not None else label["question"]):
                raise ValueError(f"Incomplete or mismatched record: {path}")
            events = r["generation_events"]
            if any(e["prompt_tokens"] + e["completion_tokens"] != e["total_tokens"] for e in events):
                raise ValueError(f"Token accounting mismatch: {path}")
            first = r["search_events"][0]
            first_hits = json.loads(cache.execute("SELECT value FROM requests WHERE key=?", (first["key"],)).fetchone()[0])
            assert len(first_hits) == 3 and first["query"] == r["question"]
            pool = r["output"]["QueryStage_QueryPool"]
            docs = [doc for hits in pool.values() for doc in hits]
            row = {k: r[k] for k in ("id", "prediction", "em", "f1", "llm_calls", "retriever_calls",
                                     "prompt_tokens", "completion_tokens", "total_tokens")}
            if variant.startswith("ECAD_"):
                row.update(score_extraction(r, label["facts"], first_hits, cache))
            if "ECAD_Ledger_Rounds" in r["output"]:
                rounds = r["output"]["ECAD_Ledger_Rounds"]
                stop = r["output"]["ECAD_Retrieval_Stop"]
                active = r["output"]["ECAD_Response_Context"]
                assert {q for q in active} == {q for q in pool}
                passed = stop["status"] == "SUFFICIENT"
                if passed:
                    last = rounds[-1]
                    assert last["before"] == last["after"] and last["state"]["sufficient"]
                    assert last["state"]["valid"] and not last["state"]["open_gaps"]
                    assert all(c["status"]=="SUPPORTED" and c["for"] for c in last["state"]["claims"].values())
                row.update(retrieval_pass=int(passed), valid_ledgers=sum(k["state"]["valid"] for k in rounds),
                           valid_verdicts=sum(k["error"]!="invalid_verdict" for k in rounds),
                           pool_changes=sum(k["before"]!=k["after"] for k in rounds),
                           blocked_actions=sum(bool(k["error"]) for k in rounds),
                           insufficient_keep_overrides=sum(k["insufficiency_override"] for k in rounds),
                           pass_missing_literal_chain=int(passed and row["response_context_support_recall"]<1) if label["facts"] else None,
                           stop_reason=stop["reason"])
            if "ECAD_Response_Rounds" in r["output"]:
                turns = r["output"]["ECAD_Response_Rounds"]
                state = turns[-1]["state"]
                reason = r["output"]["ECAD_Response_Stop"]
                assert 1 <= len(turns) <= 3 and len([e for e in events if e["phase"].startswith("response_")])==3*len(turns)
                if reason in ("stable_supported","fixed_supported"):
                    assert turns[-1]["stable"] and state["grounded"] and passed
                row.update(response_reason=reason, final_claims=state["claim_count"],
                           citation_linked_claims=state["linked_claims"], parsed_response_rounds=sum(t["state"]["valid"] for t in turns),
                           judge_format_valid=int(bool(state["signature"][0])), answer_rounds_saved=3-len(turns),
                           agreed_but_wrong=int(state["agreed"] and not r["em"]))
            reads = [e for e in events if e["phase"]=="response" or e["phase"].startswith("response_")]
            row.update(response_tokens=sum(e["total_tokens"] for e in reads),response_calls=len(reads),
                       logical_generation_seconds=sum(e["latency_seconds"] for e in events))
            queries = [s["query"] for s in r["search_events"]]
            if label["facts"]:
                row.update(evidence_metrics(label["facts"], first_hits, docs))
            row.update(query_rounds=sum(k.startswith("QueryStage_Moderator_Round") and k.endswith("_Output")
                                        for k in r["output"]),
                       answer_rounds=sum(k.startswith("AnswerStage_Moderator_Round") and k.endswith("_Output")
                                         for k in r["output"]),
                       repeated_searches=len(queries) - len(set(queries)), final_queries=len(pool),
                       question_seconds=r["task_wall_seconds_in_shared_runtime"],
                       record_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            rows.append(row)
    numeric = {k for row in rows for k,v in row.items() if isinstance(v,(int,float))}
    values = {k:[row[k] for row in rows if isinstance(row.get(k),(int,float))] for k in sorted(numeric)}
    averages = {k:statistics.mean(v) for k,v in values.items()}
    return {"run": run.name, "commit": manifest["git"]["head"],
            "variant": variant, "n": len(rows), "averages": averages,"metric_n":{k:len(v) for k,v in values.items()},
            "p95_question_seconds": sorted(r["question_seconds"] for r in rows)[math.ceil(.95*len(rows))-1],
            "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--dataset", type=Path, default=Path(__file__).with_name("offline_support_dev32.jsonl"))
    args = parser.parse_args()
    print(json.dumps(audit(args.run, args.dataset), ensure_ascii=False, indent=2))
