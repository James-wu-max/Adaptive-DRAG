"""Replay fixed response depths and audit lexical visibility on the frozen B1 trajectories."""
import hashlib
import json
import sqlite3
import statistics
import sys
from contextlib import closing
from pathlib import Path

OUT = Path(__file__).resolve().parent
ECAD = OUT.parent
ROOT = ECAD.parents[1]
sys.path[:0] = [str(ECAD), str(ROOT / "scripts"), str(ROOT / "model")]
from analyze_relation_validation import paired_test
from response_control import extract_answer
from run_cached_response_ablation import answer_scores
from score_baseline import evidence_metrics, norm

DATASETS = ("HotpotQA", "2wiki", "NQ", "MuSiQue")
SPLITS = {"new468": slice(32, None), "prefix32": slice(0, 32), "all500": slice(None)}
ROLES = ("Proponent Agent 0", "Opponent Agent 0", "Moderator")
TOKEN_FIELDS = ("prompt_tokens", "completion_tokens", "total_tokens")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def cost(events, search_count):
    return {"llm_calls": len(events), "retriever_calls": search_count,
            **{key: sum(e[key] for e in events) for key in TOKEN_FIELDS}}


def alias_type(alias):
    if alias in {"yes", "no"}:
        return "yes_no"
    if len(alias.split()) == 1 and len(alias) <= 3:
        return "short"
    return "other"


def visibility(docs, aliases):
    fields = []
    for doc in docs:
        title, sep, body = doc["contents"].partition("\n")
        assert sep and norm(title) == norm(doc["title"])
        fields.extend((" " + norm(title) + " ", " " + norm(body) + " "))
    matches = [a for a in aliases if any(" " + a + " " in field for field in fields)]
    return {"any": bool(matches), "non_short_non_binary": any(alias_type(a) == "other" for a in matches)}


def audit_row(dataset, sample, official, label, run, cache):
    question_id = sample["id"]
    record_path = run / "records" / "Original_DRAG" / f"{dataset}_{question_id}.json"
    raw = record_path.read_bytes()
    assert digest(raw) == official["record_sha256"], record_path
    record = json.loads(raw)
    assert record["variant"] == "Original_DRAG" and record["status"] == "completed", record_path
    assert all(record[k] == sample[k] for k in ("dataset", "id", "question", "golden_answers")), record_path
    assert all(record[k] == official[k] for k in ("prediction", "em", "f1", "llm_calls", "retriever_calls", *TOKEN_FIELDS)), record_path
    out = record["output"]
    events = record["generation_events"]
    retrieval = [e for e in events if e["phase"] == "retrieval_debate"]
    response = [e for e in events if e["phase"] == "response"]
    assert len(response) == 9 and events == retrieval + response, record_path
    expected = [out[f"AnswerStage_{role}_Round{r}_Output"] for r in range(3) for role in ROLES]
    assert expected == [e["output"] for e in response] and out["pred"] == expected[-1], record_path
    assert all(e["total_tokens"] == e["prompt_tokens"] + e["completion_tokens"] for e in events)
    answers = [extract_answer(expected[index], dataset) for index in (2, 8)]
    scores = [answer_scores(a, record["golden_answers"], "hotpotqa") for a in answers]
    assert answers[1] == official["prediction"] and all(scores[1][k] == official[k] for k in ("em", "f1")), record_path
    searches = record["search_events"]
    costs = [cost(retrieval + response[:3], len(searches)), cost(events, len(searches))]
    assert all(costs[1][k] == official[k] for k in costs[1]), record_path
    first = searches[0]
    assert first["query"] == record["question"]
    top3 = json.loads(cache.execute("select value from requests where key=?", (first["key"],)).fetchone()[0])
    assert len(top3) == 3 and [x["corpus_index"] for x in top3] == first["selected_indices"], record_path
    final_docs = [d for docs in out["QueryStage_QueryPool"].values() for d in docs]
    aliases = {norm(a) for a in record["golden_answers"] if norm(a)}
    kinds = {alias_type(a) for a in aliases}
    group = ("no_nonempty_alias" if not kinds else "yes_no" if "yes_no" in kinds
             else "short" if "short" in kinds else "other")
    support = official.get("final_verbatim_support_recall")
    if label["facts"]:
        recovered = evidence_metrics(label["facts"], top3, final_docs)
        assert all(official[k] == v for k, v in recovered.items()), record_path
    else:
        assert support is None, record_path
    return {"dataset": dataset, "id": question_id, "record_sha256": official["record_sha256"],
            "first": {"prediction": answers[0], **scores[0], **costs[0]},
            "third": {"prediction": answers[1], **scores[1], **costs[1]},
            "alias_group": group, "initial_hit": visibility(top3, aliases),
            "final_hit": visibility(final_docs, aliases), "verbatim_support_recall": support}


def audit_dataset(dataset, protocol):
    spec = ECAD / "expansion500"
    policy = protocol["datasets"][dataset]
    sample_bytes = (spec / f"{dataset}_samples.jsonl").read_bytes()
    label_bytes = (spec / f"{dataset}_offline.jsonl").read_bytes()
    assert digest(sample_bytes) == policy["sample_sha256"] and digest(label_bytes) == policy["offline_sha256"]
    samples = list(map(json.loads, sample_bytes.splitlines()))
    labels = {r["id"]: r for r in map(json.loads, label_bytes.splitlines())}
    assert len({r["id"] for r in samples}) == len(samples) == 500 and policy["prefix"] == 32
    rows, sources = [], []
    for number in range(1, 6):
        path = ECAD / f"{dataset}_500_block{number:02d}.json"
        manifest_bytes = path.read_bytes()
        block = json.loads(manifest_bytes)
        official = block["methods"]["B1"]["rows"]
        sample = samples[(number - 1) * 100:number * 100]
        assert block["dataset"] == dataset and block["block"] == number and block["n"] == 100
        assert block["inference_revision"] == protocol["inference_revision"]
        assert [r["id"] for r in official] == [r["id"] for r in sample]
        run = ROOT / "experiments" / block["run"]
        assert read_json(run / "comparison_contract.json")["ordered_ids"][dataset] == [s["id"] for s in sample]
        sources.append({"manifest": path.name, "sha256": digest(manifest_bytes), "run": block["run"]})
        with closing(sqlite3.connect((run / "requests.sqlite").as_uri() + "?mode=ro", uri=True)) as cache:
            for s, o in zip(sample, official, strict=True):
                rows.append(audit_row(dataset, s, o, labels[s["id"]], run, cache))
    return rows, sources


def summarize(rows):
    by_round = {}
    for name in ("first", "third"):
        items = [r[name] for r in rows]
        by_round[name] = {"em": statistics.mean(r["em"] for r in items), "f1": statistics.mean(r["f1"] for r in items),
                          "totals": {k: sum(r[k] for r in items) for k in ("llm_calls", "retriever_calls", *TOKEN_FIELDS)}}
    reference = {(r["dataset"], r["id"]): r["third"] for r in rows}
    candidate = {(r["dataset"], r["id"]): r["first"] for r in rows}
    paired = paired_test(reference, candidate, seed=2024)
    errors = [r for r in rows if not r["third"]["em"]]
    visibility_by_group = {}
    for name in ("all", "yes_no", "short", "other", "no_nonempty_alias"):
        group = errors if name == "all" else [r for r in errors if r["alias_group"] == name]
        visibility_by_group[name] = {"b1_errors": len(group)}
        for metric in ("any", "non_short_non_binary"):
            initial = sum(r["initial_hit"][metric] for r in group)
            final = sum(r["final_hit"][metric] for r in group)
            both = sum(r["initial_hit"][metric] and r["final_hit"][metric] for r in group)
            visibility_by_group[name][metric] = {"initial": initial, "final": final, "both": both,
                                                 "initial_only": initial - both, "final_only": final - both}
    strata = {}
    for label in ("complete", "incomplete", "unavailable"):
        def stratum(r):
            x = r["verbatim_support_recall"]
            return "unavailable" if x is None else "complete" if x == 1 else "incomplete"
        group = [r for r in rows if stratum(r) == label]
        strata[label] = {"n": len(group), "b1_exact": sum(int(r["third"]["em"]) for r in group),
                         "first_exact": sum(int(r["first"]["em"]) for r in group)}
    return {"n": len(rows), **by_round, "paired_first_minus_third": {
            "gained_correct": sum(x["gained_correct"] for x in paired["datasets"].values()),
            "lost_correct": sum(x["lost_correct"] for x in paired["datasets"].values()),
            **{k: paired[k] for k in ("delta_macro_em", "delta_macro_f1", "total_token_ratio", "ci95_unadjusted_stratified_bootstrap")}},
            "gold_alias_in_b1_error_documents": visibility_by_group, "strict_support_strata": strata}


def main():
    protocol = read_json(ECAD / "expansion500" / "protocol.json")
    result = {
        "inference_revision": protocol["inference_revision"],
        "scope": "CPU replay of original Llama B1. Primary contrast is fixed round 1 minus fixed round 3 on the additional 468 per dataset. Both policies share B1 retrieval. Labels are used only after generation. No best-of-rounds oracle or wall-time estimate.",
        "cost": "All logical LLM calls including retrieval debate plus responses through the chosen round. Both charge the same number of retriever calls. Tokens sum prompt plus completion even for physically reused requests.",
        "visibility": "Any normalized contiguous reference alias wholly within one retrieved title or body. NFKC, case-folding and Unicode alphanumeric tokens; no stemming, article or stopword removal. No cross-field, passage or query matches. Query pool is the actual final response evidence. The exclusive group priority is any yes/no alias, any one-token alias of <=3 characters, remaining nonempty aliases, empty. The non_short_non_binary counts exclude fragile aliases from matching even on mixed-alias questions. Literal matches do not establish semantic support.",
        "support_strata": "All annotated (title, verbatim sentence) pairs present together in final documents versus fewer; offline corpus alignment diagnostic. Missing annotations are shown separately.",
        "stats": "Equal-size dataset groups; pooled EM/F1 equal the macro mean. Paired, dataset-stratified 10,000-resample percentile bootstrap (seed 2024); intervals are unadjusted. EM and F1 are proportions.",
        "datasets": {},
    }
    pooled = {key: [] for key in SPLITS}
    for dataset in DATASETS:
        rows, sources = audit_dataset(dataset, protocol)
        splits = {name: summarize(rows[indices]) for name, indices in SPLITS.items()}
        formal = read_json(ECAD / f"{dataset}_500_result.json")
        for name, indices in SPLITS.items():
            b1 = formal[name]["methods"]["B1"]
            assert all(splits[name]["third"][k] == b1["averages"][k] for k in ("em", "f1"))
            assert splits[name]["third"]["totals"] == b1["totals"]
            pooled[name].extend(rows[indices])
        result["datasets"][dataset] = {"sources": sources, "splits": splits, "rows": rows}
        print(f"{dataset}: {len(rows)} verified", flush=True)
    result["pooled"] = {name: summarize(rows) for name, rows in pooled.items()}
    path = OUT / "archive_audit.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
