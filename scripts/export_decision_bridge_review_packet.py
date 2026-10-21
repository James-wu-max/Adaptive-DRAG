"""Export a human-review packet for freezing a decision-bridge manifest.

This exporter makes no annotation decision.  The generated packet separates
dataset-provided support metadata from the blank reviewer fields required by
the PCRR experiment contract.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROJECT_ROOT / "dataset/decision_bridge_hotpotqa_v1.jsonl")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.input.open(encoding="utf-8") if line.strip()]

    lines = [
        "# Decision-Bridge Human Review Packet",
        "",
        "Do not use the support titles or sentences to formulate retrieval queries. They are displayed only for human validation after sample selection.",
        "A record can be marked `frozen` only after a reviewer confirms that its listed chain is necessary, sufficient for the question, and has no title/entity error. Otherwise mark `excluded` and state why.",
        "",
    ]
    for number, row in enumerate(rows, start=1):
        review = row.get("review") or {}
        lines.extend(
            [
                f"## {number}. {row['id']}",
                "",
                f"- Question: {row['question']}",
                f"- Dataset answer (review only): {', '.join(row.get('answer', []))}",
                f"- Current status: {row.get('annotation_status', 'missing')}",
                f"- Dataset support titles (review only): {', '.join(row.get('gold_support_titles', []))}",
                "- Dataset support sentences (review only):",
            ]
        )
        lines.extend(f"  - [{item['title']}] {item['sentence']}" for item in row.get("gold_support_sentences", []))
        lines.extend(
            [
                "- Reviewer: ____________________",
                "- Decision (`frozen` / `excluded`): ____________________",
                "- Minimal necessary premises (ordered):",
                "  1. ____________________",
                "  2. ____________________",
                "  3. ____________________",
                "- Decisive constraints / expected entity relations: ____________________",
                "- Review notes or exclusion reason: ____________________",
                "",
            ]
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "records": len(rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
