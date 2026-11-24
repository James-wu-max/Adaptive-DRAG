"""Locate strict reference-fact losses in B2, or measure candidate supply on B1 trajectories."""
import argparse
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from history_audit import covered
from score_baseline import read

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from model.s2g_drag import _candidate_sentences


def sentence_passages(rows):
    return [{"title": r["title"], "contents": r["title"] + "\n" + r["sentence"]} for r in rows]


def diagnose(run, variant, ids):
    labels = {r["id"]: r for r in map(json.loads, Path(__file__).with_name("offline_support_dev32.jsonl").open())}
    counts = Counter()
    details = []
    with sqlite3.connect((run/"requests.sqlite").resolve().as_uri()+"?mode=ro", uri=True) as db:
        for sample_id in ids:
            label = labels[sample_id]
            record = read(run/"records"/variant/f"HotpotQA_{sample_id}.json")
            if record["question"] != label["question"] or record["status"] != "completed":
                raise ValueError(f"Incomplete or mismatched record: {sample_id}")
            facts = label["facts"]
            raw, candidates, selected, active = set(), set(), set(), set()
            fallback = set()
            trace = record["output"].get("ECAD_Evidence_Trace")
            if variant in ("ECAD_B2","ECAD_B3"):
                assert trace is not None and len(trace) == len(record["search_events"])
            final_by_query = {}
            for i, event in enumerate(record["search_events"]):
                docs = json.loads(db.execute("SELECT value FROM requests WHERE key=?", (event["key"],)).fetchone()[0])
                assert len(docs) == 3
                rows = _candidate_sentences(docs)
                raw |= covered(facts, docs)
                candidates |= covered(facts, sentence_passages(rows))
                fallback |= covered(facts, sentence_passages(rows[:8]))
                if trace is not None:
                    assert event["query"] == trace[i]["query"]
                    chosen = covered(facts, sentence_passages(trace[i]["evidence"]))
                    selected |= chosen
                    final_by_query[event["query"].strip()] = chosen
            if trace is not None:
                for query in record["output"]["ECAD_Response_Context"]:
                    active |= final_by_query[query.strip()]
            assert active <= selected <= candidates <= raw and fallback <= candidates
            per_fact = []
            for j in range(len(facts)):
                if j not in raw:
                    step = "absent_from_retrieved_passages"
                elif j not in candidates:
                    step = "absent_from_single_numbered_sentences"
                elif trace is None:
                    step = "available_to_B2_selector"
                elif j not in selected:
                    step = "candidate_not_selected"
                elif j not in active:
                    step = "selected_only_under_inactive_query"
                else:
                    step = "present_in_active_selection"
                counts[step] += 1
                per_fact.append({"fact_index":j,"stage":step})
            details.append({"id":sample_id,"facts":per_fact,"first_eight_available":len(fallback),
                            "numbered_available":len(candidates)})
    return {"run":run.name,"method":variant,"n":len(ids),"fact_counts":dict(counts),
            "numbered_available":sum(row["numbered_available"] for row in details),
            "first_eight_available":sum(row["first_eight_available"] for row in details),"questions":details,
            "scope":"Exact normalized same-title span. A fact split between numbered sentences is not a single-sentence match. First eight is the production parse-error fallback replayed offline; it is not a new model selection."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    parser.add_argument("variant",choices=("Original_DRAG","ECAD_B2","ECAD_B3"))
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    assert read(args.run/"manifest.json")["status"] == "completed"
    ids = [r["id"] for r in map(json.loads, Path(__file__).with_name("hotpot_dev32.jsonl").open())]
    frozen = read(args.run/"comparison_contract.json")["ordered_ids"]["HotpotQA"]
    subset = ids[:min(len(ids),len(frozen))]
    assert frozen[:len(subset)] == subset
    args.output.write_text(json.dumps(diagnose(args.run,args.variant,subset), indent=2)+"\n")
