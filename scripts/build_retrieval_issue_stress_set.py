import argparse
import json
import re
from pathlib import Path


ISSUE_TO_ACTION = {
    "NONE": "KEEP",
    "ENTITY_AMBIGUITY": "CONSTRAIN",
    "EVIDENCE_INSUFFICIENCY": "EXPAND",
    "INTER_EVIDENCE_CONTRADICTION": "VERIFY",
    "TEMPORAL_CONFLICT": "VERIFY",
    "SEMANTIC_DRIFT": "ROLLBACK",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Build a deterministic Wiki18 retrieval-issue development stress set."
    )
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--evidence-map", type=Path, required=True)
    parser.add_argument(
        "--response-results", type=Path, nargs="+", required=True
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-count", type=int, default=5)
    return parser.parse_args()


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
    temporary.replace(path)


def parse_json_object(text):
    match = re.search(r"\{.*\}", str(text or ""), flags=re.DOTALL)
    if not match:
        return {}
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def evidence_documents(evidence_row):
    return [
        {
            "doc_id": f"D{index}",
            "title": passage["title"],
            "contents": passage["contents"],
            "synthetic": False,
        }
        for index, passage in enumerate(evidence_row["passages"], start=1)
    ]


def synthetic_document(doc_id, title, contents):
    return {
        "doc_id": doc_id,
        "title": title,
        "contents": contents,
        "synthetic": True,
    }


def build_case(base, issue_type, documents, construction, missing_title=None):
    return {
        "id": f"{base['id']}__{issue_type.lower()}",
        "base_id": base["id"],
        "question": base["question"],
        "gold_answer": base["gold_answer"],
        "primary_type": issue_type,
        "secondary_types": [],
        "expected_action": ISSUE_TO_ACTION[issue_type],
        "binary_issue": issue_type != "NONE",
        "documents": documents,
        "construction": construction,
        "missing_title": missing_title,
    }


def main():
    args = parse_args()
    source = {item["id"]: item for item in load_json(args.source.resolve())}
    evidence_bundle = load_json(args.evidence_map.resolve())
    evidence = evidence_bundle["evidence"]
    response_rows = {}
    for path in args.response_results:
        for row in load_json(path.resolve()):
            response_rows[row["id"]] = row

    candidates = []
    for item_id, response in response_rows.items():
        item = source.get(item_id)
        evidence_row = evidence.get(item_id)
        if not item or not evidence_row:
            continue
        notes = parse_json_object(response.get("evidence_notes", ""))
        gold = str(item.get("golden_answers", [""])[0]).strip()
        if not (
            evidence_row.get("complete_title_match")
            and evidence_row.get("answer_in_passages")
            and notes.get("supporting")
            and not notes.get("missing")
            and not notes.get("conflicts")
            and len(evidence_row.get("support_titles", [])) >= 2
            and re.search(r"[A-Za-z]", gold)
            and gold.casefold() not in {"yes", "no"}
            and len(gold) <= 80
        ):
            continue
        candidates.append(
            {
                "id": item_id,
                "question": item["question"],
                "gold_answer": gold,
                "support_titles": evidence_row["support_titles"],
                "documents": evidence_documents(evidence_row),
            }
        )

    bases = candidates[: args.base_count]
    if len(bases) != args.base_count:
        raise ValueError(
            f"Requested {args.base_count} bases but only {len(bases)} passed evidence checks"
        )

    cases = []
    for index, base in enumerate(bases):
        alternate = bases[(index + 1) % len(bases)]
        original = base["documents"]
        cases.append(
            build_case(
                base,
                "NONE",
                original,
                "Unmodified Wiki18 title-matched evidence with non-empty audited support.",
            )
        )

        ambiguity = synthetic_document(
            "A1",
            f"{base['gold_answer']} (film)",
            (
                f"{base['gold_answer']} is also the title of a fictional film. "
                "This document concerns the film rather than the person, place, work, or "
                "other entity required by the question."
            ),
        )
        cases.append(
            build_case(
                base,
                "ENTITY_AMBIGUITY",
                [ambiguity, *original],
                "Prepend a same-name, wrong-entity-type distractor.",
            )
        )

        missing_title = base["support_titles"][-1]
        insufficient = [
            document
            for document in original
            if document["title"] != missing_title
        ]
        cases.append(
            build_case(
                base,
                "EVIDENCE_INSUFFICIENCY",
                insufficient,
                "Remove every passage for one required supporting title.",
                missing_title=missing_title,
            )
        )

        contradiction = synthetic_document(
            "C1",
            "Independent Reference",
            (
                f"A separate reference reports that the answer to the question is "
                f"{alternate['gold_answer']}, not {base['gold_answer']}."
            ),
        )
        cases.append(
            build_case(
                base,
                "INTER_EVIDENCE_CONTRADICTION",
                [*original, contradiction],
                "Append a controlled incompatible answer claim.",
            )
        )

        historical = synthetic_document(
            "T1",
            "Historical Record",
            f"A record dated 2005 identifies the answer as {base['gold_answer']}.",
        )
        updated = synthetic_document(
            "T2",
            "Updated Record",
            f"An update dated 2020 identifies the answer as {alternate['gold_answer']}.",
        )
        cases.append(
            build_case(
                base,
                "TEMPORAL_CONFLICT",
                [historical, updated, *original],
                "Prepend incompatible dated claims without a resolved target time.",
            )
        )

        drifted = [
            {**document, "doc_id": f"S{doc_index}"}
            for doc_index, document in enumerate(alternate["documents"], start=1)
        ]
        cases.append(
            build_case(
                base,
                "SEMANTIC_DRIFT",
                drifted,
                "Replace evidence with real Wiki18 passages from a different question.",
            )
        )

    output = {
        "condition": "wiki18_controlled_retrieval_issue_development_set",
        "is_final_benchmark": False,
        "base_count": len(bases),
        "cases": len(cases),
        "issue_types": list(ISSUE_TO_ACTION),
        "action_map": ISSUE_TO_ACTION,
        "source": str(args.source.resolve()),
        "evidence_map": str(args.evidence_map.resolve()),
        "base_ids": [base["id"] for base in bases],
        "limitations": [
            "Injected ambiguity, contradiction, and temporal documents are synthetic.",
            "The set is for protocol development and cannot be used as a final natural-conflict benchmark.",
            "Base NONE cases rely on LLM-audited support and still require human review before final use.",
        ],
        "items": cases,
    }
    write_json(args.output.resolve(), output)
    print(
        json.dumps(
            {
                "base_ids": output["base_ids"],
                "cases": len(cases),
                "per_type": {
                    issue_type: sum(
                        case["primary_type"] == issue_type for case in cases
                    )
                    for issue_type in ISSUE_TO_ACTION
                },
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
