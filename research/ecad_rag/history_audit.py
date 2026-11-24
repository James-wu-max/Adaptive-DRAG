"""Offline replay on the frozen 32 development IDs using archived, ranked search returns."""
import argparse
import hashlib
import json
import sqlite3
import statistics
from pathlib import Path

from score_baseline import norm, read


def covered(facts, documents):
    passages = [(norm(d["title"]), " " + norm(d["contents"].partition("\n")[2]) + " ") for d in documents]
    return {i for i, f in enumerate(facts) if any(
        t == norm(f["title"]) and " " + norm(f["text"]) + " " in body for t, body in passages)}


def replay(archive, destination):
    local = Path(__file__).parent
    labels = {r["id"]: r for r in map(json.loads, (local/"offline_support_dev32.jsonl").open())}
    samples = list(map(json.loads, (local/"hotpot_dev32.jsonl").open()))
    assert read(archive/"manifest.json")["status"] == "completed"
    contract = read(archive/"comparison_contract.json")
    assert contract["ordered_ids"]["HotpotQA"][:len(samples)] == [s["id"] for s in samples]
    records = []
    with sqlite3.connect((archive/"requests.sqlite").resolve().as_uri()+"?mode=ro", uri=True) as db:
        for s in samples:
            l = labels[s["id"]]
            assert s["question"] == l["question"]
            per_question = {"id":s["id"], "reference_fact_count":len(l["facts"])}
            for method in ("Original_DRAG","S2G_DRAG"):
                path = archive/"records"/method/f"HotpotQA_{s['id']}.json"
                r = read(path)
                assert r["status"] == "completed" and r["question"] == s["question"]
                rounds = []
                for event in r["search_events"]:
                    hits = json.loads(db.execute("SELECT value FROM requests WHERE key=?", (event["key"],)).fetchone()[0])
                    assert len(hits) == 3
                    rounds.append(hits)
                final = [d for hits in r["output"]["QueryStage_QueryPool"].values() for d in hits]
                first = covered(l["facts"],rounds[0])
                ever = covered(l["facts"],[d for hits in rounds for d in hits])
                kept = covered(l["facts"],final)
                # Normalization can bridge two non-contiguous extracted sentences in S2G's rendered text.
                if method == "Original_DRAG":
                    assert kept <= ever
                per_question[method] = {
                    "em":r["em"], "f1":r["f1"], "llm_calls":r["llm_calls"], "tokens":r["total_tokens"],
                    "first":sorted(first), "ever":sorted(ever), "final":sorted(kept),
                    "source_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
            records.append(per_question)
    summary = {}
    for method in ("Original_DRAG","S2G_DRAG"):
        summary[method] = {k:statistics.mean(r[method][k] for r in records) for k in ("em","f1","llm_calls","tokens")}
        for stage in ("first","ever","final"):
            summary[method][stage+"_fact_count"] = sum(len(r[method][stage]) for r in records)
            summary[method][stage+"_complete_chains"] = sum(len(r[method][stage])==r["reference_fact_count"] for r in records)
        summary[method]["any_facts_lost_questions"] = sum(bool(set(r[method]["ever"])-set(r[method]["final"])) for r in records)
    summary["legacy_em_gains_losses"] = [sum(r["S2G_DRAG"]["em"]-r["Original_DRAG"]["em"]==d for r in records) for d in (1,-1)]
    data={"archive":str(archive), "n":len(records), "n_facts":sum(r["reference_fact_count"] for r in records),
          "summary":summary,"rows":records,
          "scope":"Retrospective archive, identical development IDs. S2G_DRAG is the historical retrieval controller. Facts are strict normalized title and original-span matches, an offline proxy."}
    destination.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    replay(args.archive,args.out)
