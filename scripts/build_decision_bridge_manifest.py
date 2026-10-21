"""Build a reviewable HotpotQA decision-bridge benchmark draft.

The dataset-provided support titles and sentences are copied as evaluation
metadata only.  They are never supplied to retrieval.  A human reviewer must
confirm the listed facts form a necessary decision bridge before this draft is
used to support a research claim.
"""

import argparse
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=PROJECT_ROOT / "dataset/HotpotQA/dev.jsonl"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "dataset/decision_bridge_hotpotqa_v1.jsonl",
    )
    parser.add_argument("--samples", type=int, default=30)
    parser.add_argument("--offset", type=int, default=0)
    return parser.parse_args()


def unique(values):
    return list(dict.fromkeys(str(value) for value in values if str(value).strip()))


def source_sentences(item):
    metadata = item.get("metadata") or {}
    support = metadata.get("supporting_facts") or {}
    context = metadata.get("context") or {}
    context_by_title = {
        title: sentences
        for title, sentences in zip(context.get("title", []), context.get("sentences", []))
    }
    evidence = []
    for title, sent_id in zip(support.get("title", []), support.get("sent_id", [])):
        sentences = context_by_title.get(title, [])
        if isinstance(sent_id, int) and 0 <= sent_id < len(sentences):
            evidence.append({"title": title, "sentence_id": sent_id, "sentence": sentences[sent_id].strip()})
    return evidence


def is_eligible(item):
    metadata = item.get("metadata") or {}
    support = metadata.get("supporting_facts") or {}
    titles = unique(support.get("title", []))
    return len(titles) >= 2 and len(source_sentences(item)) >= 2


def main():
    args = parse_args()
    rows = [json.loads(line) for line in args.input.open(encoding="utf-8")]
    candidates = [item for item in rows if is_eligible(item)]
    selected = candidates[args.offset : args.offset + args.samples]
    if len(selected) != args.samples:
        raise ValueError(f"Requested {args.samples} samples but only {len(selected)} are available")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as destination:
        for item in selected:
            metadata = item.get("metadata") or {}
            support = metadata.get("supporting_facts") or {}
            record = {
                "id": item["id"],
                "question": item["question"],
                "answer": item.get("golden_answers", []),
                "question_type": metadata.get("type"),
                "gold_support_titles": unique(support.get("title", [])),
                "gold_support_sentences": source_sentences(item),
                "annotation_status": "draft_requires_human_review",
                "review": {
                    "reviewer": "",
                    "decision_bridge_complete": None,
                    "necessary_entities": [],
                    "necessary_relations": [],
                    "decisive_constraints": [],
                    "exclude_reason": "",
                    "notes": "",
                },
            }
            destination.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(json.dumps({"output": str(args.output), "samples": len(selected)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
