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


def evidence_metrics(metadata, first_hits, final_docs):
    titles = metadata["context"]["title"]
    sentences = metadata["context"]["sentences"]
    facts = metadata["supporting_facts"]
    gold = {(norm(title), norm(sentences[titles.index(title)][i]))
            for title, i in zip(facts["title"], facts["sent_id"], strict=True)}
    gold_titles = {t for t, _ in gold}
    hits = {norm(doc["title"]) for doc in first_hits} & gold_titles
    corpus = [(norm(doc["title"]), " " + norm(doc["contents"].partition("\n")[2]) + " ")
              for doc in final_docs]
    found = sum(any(t == title and " " + sent + " " in text for title, text in corpus)
                for t, sent in gold)
    return {"first_title_precision_at_3": len(hits) / 3,
            "first_title_recall_at_3": len(hits) / len(gold_titles),
            "final_verbatim_support_recall": found / len(gold)}


def audit(run, dataset):
    manifest = read(run / "manifest.json")
    if manifest["status"] != "completed":
        raise ValueError(f"Incomplete run: {run}")
    contract = read(run / "comparison_contract.json")
    variant, = contract["variants"]
    ids = contract["ordered_ids"]["HotpotQA"]
    wanted = set(ids)
    labels = {r["id"]: r for r in map(json.loads, dataset.open()) if r["id"] in wanted}
    rows = []
    with sqlite3.connect((run / "requests.sqlite").resolve().as_uri() + "?mode=ro", uri=True) as cache:
        for sample_id in ids:
            path = run / "records" / variant / f"HotpotQA_{sample_id}.json"
            r = read(path)
            label = labels[sample_id]
            if r["status"] != "completed" or r["id"] != sample_id or r["question"] != label["question"]:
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
            queries = [s["query"] for s in r["search_events"]]
            row.update(evidence_metrics(label["metadata"], first_hits, docs))
            row.update(query_rounds=sum(k.startswith("QueryStage_Moderator_Round") and k.endswith("_Output")
                                        for k in r["output"]),
                       answer_rounds=sum(k.startswith("AnswerStage_Moderator_Round") and k.endswith("_Output")
                                         for k in r["output"]),
                       repeated_searches=len(queries) - len(set(queries)), final_queries=len(pool),
                       question_seconds=r["task_wall_seconds_in_shared_runtime"],
                       record_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            rows.append(row)
    averages = {k: statistics.mean(r[k] for r in rows) for k,v in rows[0].items() if isinstance(v, (int, float))}
    return {"run": run.name, "commit": manifest["git"]["commit"] if "commit" in manifest["git"] else manifest["git"]["head"],
            "variant": variant, "n": len(rows), "averages": averages,
            "p95_question_seconds": sorted(r["question_seconds"] for r in rows)[math.ceil(.95*len(rows))-1],
            "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--dataset", type=Path, default=Path("dataset/HotpotQA/dev.jsonl"))
    args = parser.parse_args()
    print(json.dumps(audit(args.run, args.dataset), ensure_ascii=False, indent=2))
