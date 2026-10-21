import argparse
import json
import math
import re
import string
from collections import Counter
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Reconstruct the evidence-gated update policy from saved fixed-three trajectories."
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--task", choices=("strategyqa", "hotpotqa"), required=True)
    return parser.parse_args()


def parse_json_object(text):
    match = re.search(r"\{.*\}", str(text or ""), flags=re.DOTALL)
    if not match:
        return {}
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def extract_answer(value, task):
    text = str(value or "").strip()
    parsed = parse_json_object(text)
    if parsed:
        text = str(parsed.get("answer", text))
    if task == "strategyqa":
        matches = re.findall(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
        return matches[-1].capitalize() if matches else "Unknown"
    match = re.search(r"the answer is\s*:?\s*(.+?)(?:\n|$)", text, re.I)
    return (match.group(1) if match else text).strip().rstrip(".").strip() or "Unknown"


def normalized_answer(value, task):
    answer = extract_answer(value, task)
    if task == "strategyqa":
        return answer
    answer = answer.lower()
    answer = "".join(char for char in answer if char not in string.punctuation)
    answer = re.sub(r"\b(a|an|the)\b", " ", answer)
    return " ".join(answer.split())


def agents_agree(round_data, task):
    left = normalized_answer(round_data["proponent_answer"], task)
    right = normalized_answer(round_data["opponent_answer"], task)
    return left not in {"", "Unknown"} and left == right


def valid_doc_ids(evidence_notes):
    return set(re.findall(r"\b(?:Q\d+-D\d+|GOLD-F\d+)\b", str(evidence_notes)))


def candidate_is_auditable(initial, candidate, evidence_notes, task):
    candidate_answer = candidate["moderator_answer"]
    if normalized_answer(initial, task) == normalized_answer(candidate_answer, task):
        return False, "same_as_initial"
    if not agents_agree(candidate, task):
        return False, "second_round_agents_disagree"
    moderator = parse_json_object(candidate["moderator"])
    if moderator.get("supported") is not True:
        return False, "moderator_did_not_confirm_support"
    if moderator.get("unresolved_conflict") is True:
        return False, "moderator_reports_unresolved_conflict"
    cited_ids = moderator.get("supporting_doc_ids")
    if not isinstance(cited_ids, list) or not cited_ids:
        return False, "missing_supporting_doc_ids"
    available_ids = valid_doc_ids(evidence_notes)
    if not all(isinstance(doc_id, str) and doc_id in available_ids for doc_id in cited_ids):
        return False, "invalid_supporting_doc_ids"
    return True, "new_consensus_with_auditable_support"


def score(prediction, gold_answers, task):
    if task == "strategyqa":
        return float(normalized_answer(prediction, task) == normalized_answer(gold_answers[0], task))
    prediction_tokens = normalized_answer(prediction, task).split()
    best = 0.0
    for gold in gold_answers:
        gold_tokens = normalized_answer(gold, task).split()
        overlap = sum((Counter(prediction_tokens) & Counter(gold_tokens)).values())
        if prediction_tokens and gold_tokens and overlap:
            precision = overlap / len(prediction_tokens)
            recall = overlap / len(gold_tokens)
            best = max(best, 2 * precision * recall / (precision + recall))
        else:
            best = max(best, float(prediction_tokens == gold_tokens))
    return best


def usage_for_rounds(row, count):
    calls = [call for round_data in row["raw_notes_fixed3"]["rounds"][:count] for call in round_data["calls"]]
    notes = row["evidence_notes_call"]
    calls = [notes, *calls]
    return {
        key: sum(call[key] for call in calls)
        for key in ("prompt_tokens", "completion_tokens", "total_tokens", "latency_seconds")
    } | {"calls": len(calls)}


def exact_mcnemar(left_only, right_only):
    total = left_only + right_only
    if total == 0:
        return 1.0
    tail = sum(math.comb(total, index) for index in range(min(left_only, right_only) + 1))
    return min(1.0, 2 * tail / (2**total))


def main():
    args = parse_args()
    with args.input.open(encoding="utf-8") as file:
        source = json.load(file)

    rows = []
    for row in source:
        rounds = row["raw_notes_fixed3"]["rounds"]
        initial = rounds[0]["moderator_answer"]
        routed = not agents_agree(rounds[0], args.task)
        accepted = False
        reason = "first_round_agreement"
        prediction = initial
        selected_round = 1
        executed_rounds = 1
        if routed:
            executed_rounds = 2
            accepted, reason = candidate_is_auditable(
                initial, rounds[1], row["evidence_notes"], args.task
            )
            if accepted:
                prediction = rounds[1]["moderator_answer"]
                selected_round = 2
        gold = row.get("gold_answers") or [row.get("gold", "")]
        rows.append(
            {
                "id": row["id"],
                "pred": prediction,
                "initial_pred": initial,
                "fixed3_pred": row["raw_notes_fixed3"]["pred"],
                "score": score(prediction, gold, args.task),
                "initial_score": score(initial, gold, args.task),
                "fixed3_score": score(row["raw_notes_fixed3"]["pred"], gold, args.task),
                "routed": routed,
                "accepted": accepted,
                "reason": reason,
                "selected_round": selected_round,
                "executed_rounds": executed_rounds,
                "usage": usage_for_rounds(row, executed_rounds),
            }
        )

    n = len(rows)
    exact = lambda row: float(row["score"] == 1.0)
    initial_exact = lambda row: float(row["initial_score"] == 1.0)
    fixed3_exact = lambda row: float(row["fixed3_score"] == 1.0)
    left_only = sum(initial_exact(row) > exact(row) for row in rows)
    right_only = sum(exact(row) > initial_exact(row) for row in rows)
    totals = {key: sum(row["usage"][key] for row in rows) for key in rows[0]["usage"]}
    summary = {
        "samples": n,
        "gated": {
            "exact_match": sum(exact(row) for row in rows) / n,
            "f1": sum(row["score"] for row in rows) / n,
            "avg_calls": totals["calls"] / n,
            "avg_total_tokens": totals["total_tokens"] / n,
            "hard_case_routed": sum(row["routed"] for row in rows),
            "updates_accepted": sum(row["accepted"] for row in rows),
            "initial_correct_final_wrong": sum(initial_exact(row) and not exact(row) for row in rows),
            "initial_wrong_final_correct": sum(not initial_exact(row) and exact(row) for row in rows),
        },
        "fixed1": {
            "exact_match": sum(initial_exact(row) for row in rows) / n,
            "f1": sum(row["initial_score"] for row in rows) / n,
        },
        "fixed3": {
            "exact_match": sum(fixed3_exact(row) for row in rows) / n,
            "f1": sum(row["fixed3_score"] for row in rows) / n,
        },
        "vs_fixed1": {
            "left_only": left_only,
            "right_only": right_only,
            "mcnemar_p": exact_mcnemar(left_only, right_only),
        },
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "evidence_gated_rows.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (args.output_dir / "evidence_gated_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
