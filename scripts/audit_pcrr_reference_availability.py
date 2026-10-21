"""Evaluation-only availability of the supplied reference sentences in Wiki18."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import time

try:
    from .pcrr_core import reference_evidence_metrics
except ImportError:
    from pcrr_core import reference_evidence_metrics


def scan_reference_pages(corpus, titles, progress=None):
    # Exact escaped title prefixes avoid JSON-decoding all 21 million rows.
    prefixes = {json.dumps(display, ensure_ascii=ascii_only)[:-1].encode("utf-8"): title
                for title in titles for display in (title, '"' + title + '"')
                for ascii_only in (True, False)}
    documents, hits = {}, []
    with Path(corpus).open("rb") as source:
        for index, line in enumerate(source):
            prefix = line.partition(b'"contents":')[2].lstrip().partition(b"\\n")[0]
            title = prefixes.get(prefix)
            if title is not None:
                document = json.loads(line)
                documents[index] = document
                hits.append({"corpus_index": index, "title": title})
            if progress and (index + 1) % 2000000 == 0:
                progress(index + 1, len(documents))
    return documents, hits, index + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    records = [json.loads(line) for line in args.benchmark.read_text(encoding="utf-8").splitlines() if line.strip()]
    titles = {title for row in records for title in row["gold_support_titles"]}
    started = time.perf_counter()
    documents, hits, count = scan_reference_pages(args.corpus, titles,
        lambda scanned, found: print(json.dumps({"scanned": scanned, "matched_passages": found,
                                                   "elapsed_seconds": time.perf_counter() - started}), flush=True))
    results = [{"id": row["id"], "metrics": reference_evidence_metrics(row, hits, documents)} for row in records]
    eligible = [row for row in results if row["metrics"]["reference_eligible"]]
    summary = {"mode": "evaluation_only_exact_reference_availability", "corpus_rows": count,
        "samples": len(records), "reference_eligible_samples": len(eligible),
        "exact_support_titles_found": len({hit["title"] for hit in hits}), "expected_support_titles": len(titles),
        "matched_passages": len(documents),
        "complete_reference_proxy_attainable_count": sum(row["metrics"]["complete_reference_proxy"] for row in eligible),
        "attainable_ids": [row["id"] for row in eligible if row["metrics"]["complete_reference_proxy"]],
        "elapsed_seconds": time.perf_counter() - started,
        "reporting_limit": "Exact title lookup and within-passage reference-span matching only; absence does not establish semantic unanswerability. Gold is evaluation-only."}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if (args.output_dir / "results.json").exists():
        raise ValueError("Existing results; use a fresh versioned directory")
    for name, value in [("results.json", results), ("summary.json", summary)]:
        (args.output_dir / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
