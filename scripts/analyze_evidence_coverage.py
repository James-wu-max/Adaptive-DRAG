import argparse
import json
import re
import unicodedata
from pathlib import Path


YES_NO_ANSWERS = {"yes", "no", "true", "false"}


def normalize_text(text):
    text = unicodedata.normalize("NFKD", str(text)).lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_answer(text):
    text = normalize_text(text)
    words = [word for word in text.split() if word not in {"a", "an", "the"}]
    return " ".join(words)


def parse_run_arg(value):
    if "=" in value:
        label, path = value.split("=", 1)
        return label.strip(), Path(path.strip())
    path = Path(value)
    return path.parent.name, path


def load_run(path):
    if path.is_dir():
        path = path / "intermediate_data.json"
    with path.open("r", encoding="utf-8") as file:
        return json.load(file), path


def output_of(item):
    output = item.get("output")
    return output if isinstance(output, dict) else {}


def query_pool_of(item):
    query_pool = output_of(item).get("QueryStage_QueryPool", {})
    return query_pool if isinstance(query_pool, dict) else {}


def iter_retrieved_docs(query_pool):
    for docs in query_pool.values():
        if not isinstance(docs, list):
            continue
        for doc in docs:
            if isinstance(doc, dict):
                yield doc


def doc_title(doc):
    contents = str(doc.get("contents", ""))
    first_line = contents.splitlines()[0].strip() if contents else ""
    return first_line.strip().strip('"').strip("'")


def retrieved_titles(query_pool):
    titles = set()
    for doc in iter_retrieved_docs(query_pool):
        title = normalize_answer(doc_title(doc))
        if title:
            titles.add(title)
    return titles


def retrieved_text(query_pool):
    return "\n".join(str(doc.get("contents", "")) for doc in iter_retrieved_docs(query_pool))


def flatten(value):
    if isinstance(value, list):
        for item in value:
            yield from flatten(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from flatten(item)
    else:
        yield value


def strip_evidence_suffix(value):
    return re.sub(r"-\d+$", "", str(value).strip())


def gold_evidence_titles(item):
    metadata = item.get("metadata") or {}
    titles = set()

    supporting_facts = metadata.get("supporting_facts")
    if isinstance(supporting_facts, dict):
        for title in supporting_facts.get("title", []):
            normalized = normalize_answer(title)
            if normalized:
                titles.add(normalized)

    for value in flatten(metadata.get("evidence", [])):
        if not isinstance(value, str):
            continue
        if value in {"no_evidence", "operation"}:
            continue
        normalized = normalize_answer(strip_evidence_suffix(value))
        if normalized:
            titles.add(normalized)

    return titles


def gold_answers(item):
    answers = item.get("golden_answers", [])
    if isinstance(answers, str):
        answers = [answers]
    return [str(answer) for answer in answers if str(answer).strip()]


def answer_coverage(item, query_pool):
    answers = [normalize_answer(answer) for answer in gold_answers(item)]
    answers = [answer for answer in answers if answer]
    if not answers or all(answer in YES_NO_ANSWERS for answer in answers):
        return None

    haystack = normalize_answer(retrieved_text(query_pool))
    return any(answer in haystack for answer in answers)


def prediction_correct(item):
    metric_score = output_of(item).get("metric_score")
    if isinstance(metric_score, dict) and "em" in metric_score:
        return float(metric_score["em"]) >= 1.0

    pred = output_of(item).get("pred")
    if pred is None:
        return False
    pred = normalize_answer(pred)
    return any(pred == normalize_answer(answer) for answer in gold_answers(item))


def adaptive_skipped_query_debate(item):
    decision = output_of(item).get("Adaptive_Router_Decision")
    if not isinstance(decision, dict):
        return None
    return decision.get("need_retrieval_debate") is False


def evidence_coverage(item, query_pool):
    gold_titles = gold_evidence_titles(item)
    if not gold_titles:
        return None, None, None, set()
    got_titles = retrieved_titles(query_pool)
    matched = gold_titles & got_titles
    return bool(matched), matched == gold_titles, len(matched) / len(gold_titles), matched


def analyze_item(item):
    query_pool = query_pool_of(item)
    answer_hit = answer_coverage(item, query_pool)
    evidence_any, evidence_full, evidence_recall, matched_titles = evidence_coverage(item, query_pool)
    skipped = adaptive_skipped_query_debate(item)
    return {
        "id": item.get("id", ""),
        "question": item.get("question", ""),
        "gold": "; ".join(gold_answers(item)),
        "pred": str(output_of(item).get("pred", "")),
        "correct": prediction_correct(item),
        "answer_hit": answer_hit,
        "evidence_any": evidence_any,
        "evidence_full": evidence_full,
        "evidence_recall": evidence_recall,
        "matched_titles": matched_titles,
        "skipped": skipped,
        "query_count": len(query_pool),
        "doc_count": sum(1 for _ in iter_retrieved_docs(query_pool)),
        "llm_calls": output_of(item).get("LLM_Call_Count"),
        "retriever_calls": output_of(item).get("Retriever_Call_Count"),
    }


def rate(numerator, denominator):
    if denominator == 0:
        return "n/a"
    return f"{numerator / denominator:.3f}"


def count_where(rows, predicate):
    return sum(1 for row in rows if predicate(row))


def summarize(label, rows):
    total = len(rows)
    answer_applicable = [row for row in rows if row["answer_hit"] is not None]
    evidence_applicable = [row for row in rows if row["evidence_any"] is not None]
    skipped_rows = [row for row in rows if row["skipped"] is True]
    not_skipped_rows = [row for row in rows if row["skipped"] is False]
    evidence_recalls = [
        row["evidence_recall"] for row in rows if row["evidence_recall"] is not None
    ]

    return {
        "label": label,
        "samples": total,
        "em": rate(count_where(rows, lambda row: row["correct"]), total),
        "answer_string_coverage": rate(
            count_where(answer_applicable, lambda row: row["answer_hit"]),
            len(answer_applicable),
        ),
        "answer_applicable": len(answer_applicable),
        "any_evidence_title_coverage": rate(
            count_where(evidence_applicable, lambda row: row["evidence_any"]),
            len(evidence_applicable),
        ),
        "full_evidence_title_coverage": rate(
            count_where(evidence_applicable, lambda row: row["evidence_full"]),
            len(evidence_applicable),
        ),
        "avg_evidence_title_recall": (
            f"{sum(evidence_recalls) / len(evidence_recalls):.3f}"
            if evidence_recalls
            else "n/a"
        ),
        "evidence_applicable": len(evidence_applicable),
        "avg_query_count": f"{sum(row['query_count'] for row in rows) / total:.2f}",
        "avg_doc_count": f"{sum(row['doc_count'] for row in rows) / total:.2f}",
        "skipped_count": len(skipped_rows),
        "skipped_em": rate(count_where(skipped_rows, lambda row: row["correct"]), len(skipped_rows)),
        "skipped_any_evidence": rate(
            count_where(skipped_rows, lambda row: row["evidence_any"] is True),
            len(skipped_rows),
        ),
        "not_skipped_em": rate(
            count_where(not_skipped_rows, lambda row: row["correct"]),
            len(not_skipped_rows),
        ),
    }


def likely_retrieval_miss(row):
    answer_miss = row["answer_hit"] is False
    evidence_miss = row["evidence_any"] is False
    if row["answer_hit"] is None and row["evidence_any"] is None:
        return False
    if row["answer_hit"] is None:
        return evidence_miss
    if row["evidence_any"] is None:
        return answer_miss
    return answer_miss and evidence_miss


def markdown_table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(value) for value in row) + " |")
    return "\n".join(lines)


def short_text(text, limit=100):
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text if len(text) <= limit else text[: limit - 3] + "..."


def build_report(analyses):
    lines = [
        "# Evidence Coverage Analysis",
        "",
        "Coverage is computed from saved retrieval results in `QueryStage_QueryPool`.",
        "Answer-string coverage is a literal lower-bound and is skipped for yes/no answers.",
        "Evidence-title coverage compares retrieved document titles with dataset gold evidence titles when metadata provides them.",
        "",
        "## Summary",
        "",
    ]

    summary_headers = [
        "Run",
        "Samples",
        "EM",
        "Answer coverage",
        "Answer n",
        "Any evidence title",
        "Full evidence title",
        "Avg evidence recall",
        "Evidence n",
        "Avg queries",
        "Avg docs",
        "Skipped",
        "Skipped EM",
        "Skipped any evidence",
        "Non-skipped EM",
    ]
    summary_rows = []
    for label, rows in analyses:
        summary = summarize(label, rows)
        summary_rows.append(
            [
                summary["label"],
                summary["samples"],
                summary["em"],
                summary["answer_string_coverage"],
                summary["answer_applicable"],
                summary["any_evidence_title_coverage"],
                summary["full_evidence_title_coverage"],
                summary["avg_evidence_title_recall"],
                summary["evidence_applicable"],
                summary["avg_query_count"],
                summary["avg_doc_count"],
                summary["skipped_count"],
                summary["skipped_em"],
                summary["skipped_any_evidence"],
                summary["not_skipped_em"],
            ]
        )
    lines.append(markdown_table(summary_headers, summary_rows))

    for label, rows in analyses:
        misses = [row for row in rows if likely_retrieval_miss(row)]
        skipped_misses = [row for row in misses if row["skipped"] is True]
        lines.extend(["", f"## {label}", ""])
        lines.append(f"- Likely retrieval misses: {len(misses)} / {len(rows)}")
        if skipped_misses:
            lines.append(f"- Skipped-query likely misses: {len(skipped_misses)} / {len(rows)}")

        sample_rows = []
        for row in misses[:10]:
            sample_rows.append(
                [
                    row["id"],
                    row["gold"],
                    row["pred"],
                    row["correct"],
                    row["answer_hit"],
                    row["evidence_any"],
                    row["skipped"],
                    short_text(row["question"]),
                ]
            )
        if sample_rows:
            lines.extend(
                [
                    "",
                    "Top likely retrieval misses:",
                    "",
                    markdown_table(
                        [
                            "ID",
                            "Gold",
                            "Pred",
                            "Correct",
                            "Answer hit",
                            "Evidence hit",
                            "Skipped",
                            "Question",
                        ],
                        sample_rows,
                    ),
                ]
            )

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Analyze evidence coverage from FlashRAG intermediate outputs.")
    parser.add_argument(
        "--run",
        action="append",
        required=True,
        help="Run label and path as LABEL=path, or just a path to intermediate_data.json/run directory.",
    )
    parser.add_argument("--output", help="Optional markdown report path.")
    args = parser.parse_args()

    analyses = []
    for run_arg in args.run:
        label, path = parse_run_arg(run_arg)
        data, resolved_path = load_run(path)
        rows = [analyze_item(item) for item in data]
        analyses.append((label, rows))
        print(f"loaded {label}: {len(rows)} samples from {resolved_path}")

    report = build_report(analyses)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
        print(f"wrote {output_path}")
    else:
        print(report)


if __name__ == "__main__":
    main()
