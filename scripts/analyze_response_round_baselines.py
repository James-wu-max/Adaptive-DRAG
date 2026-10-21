import argparse
import json
import math
import re
import string
from collections import Counter
from pathlib import Path


VARIANTS = (
    "raw_fixed1",
    "raw_fixed2",
    "raw_fixed3",
    "raw_notes_fixed1",
    "raw_notes_fixed2",
    "raw_notes_fixed3",
    "agreement_only",
    "controller_no_verifier",
    "controlled",
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Reconstruct fixed-round and controller ablations from saved trajectories."
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--task", choices=("strategyqa", "hotpotqa"), required=True)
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


def normalize_yes_no(value):
    text = str(value or "").strip()
    structured = parse_json_object(text)
    if structured:
        text = str(structured.get("answer", text))
    matches = re.findall(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
    return matches[-1].capitalize() if matches else "Unknown"


def normalize_hotpot(value):
    text = str(value or "").lower()
    text = "".join(character for character in text if character not in string.punctuation)
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    return " ".join(text.split())


def answer_scores(prediction, gold_answers, task):
    if task == "strategyqa":
        exact = float(
            normalize_yes_no(prediction)
            == normalize_yes_no(gold_answers[0] if gold_answers else "")
        )
        return exact, exact

    prediction_tokens = normalize_hotpot(prediction).split()
    best_em = 0.0
    best_f1 = 0.0
    for gold in gold_answers:
        gold_tokens = normalize_hotpot(gold).split()
        best_em = max(best_em, float(normalize_hotpot(prediction) == normalize_hotpot(gold)))
        overlap = sum((Counter(prediction_tokens) & Counter(gold_tokens)).values())
        if not prediction_tokens or not gold_tokens:
            f1 = float(prediction_tokens == gold_tokens)
        elif overlap == 0:
            f1 = 0.0
        else:
            precision = overlap / len(prediction_tokens)
            recall = overlap / len(gold_tokens)
            f1 = 2 * precision * recall / (precision + recall)
        best_f1 = max(best_f1, f1)
    return best_em, best_f1


def round_usage(rounds, count):
    usage = [round_data["calls"] for round_data in rounds[:count]]
    flattened = [call for round_calls in usage for call in round_calls]
    return {
        "calls": len(flattened),
        "prompt_tokens": sum(call["prompt_tokens"] for call in flattened),
        "completion_tokens": sum(call["completion_tokens"] for call in flattened),
        "total_tokens": sum(call["total_tokens"] for call in flattened),
        "latency_seconds": sum(call["latency_seconds"] for call in flattened),
    }


def add_usage(left, right):
    return {key: left[key] + right[key] for key in left}


def note_usage(row):
    call = row["evidence_notes_call"]
    return {
        "calls": 1,
        "prompt_tokens": call["prompt_tokens"],
        "completion_tokens": call["completion_tokens"],
        "total_tokens": call["total_tokens"],
        "latency_seconds": call["latency_seconds"],
    }


def answers_agree(round_data, task):
    left = round_data["proponent_answer"]
    right = round_data["opponent_answer"]
    if task == "strategyqa":
        return (
            normalize_yes_no(left) != "Unknown"
            and normalize_yes_no(left) == normalize_yes_no(right)
        )
    normalized = normalize_hotpot(left)
    return bool(normalized) and normalized == normalize_hotpot(right)


def variant_row(source, variant, task):
    gold_answers = source.get("gold_answers") or [source.get("gold", "")]
    if variant.startswith("raw_fixed"):
        round_count = int(variant[-1])
        rounds = source["raw_fixed3"]["rounds"]
        prediction = rounds[round_count - 1]["moderator_answer"]
        usage = round_usage(rounds, round_count)
        selected_round = round_count
    elif variant.startswith("raw_notes_fixed"):
        round_count = int(variant[-1])
        rounds = source["raw_notes_fixed3"]["rounds"]
        prediction = rounds[round_count - 1]["moderator_answer"]
        usage = add_usage(note_usage(source), round_usage(rounds, round_count))
        selected_round = round_count
    elif variant == "agreement_only":
        rounds = source["raw_notes_fixed3"]["rounds"]
        selected_round = next(
            (
                round_data["round"]
                for round_data in rounds
                if answers_agree(round_data, task)
            ),
            len(rounds),
        )
        prediction = rounds[selected_round - 1]["moderator_answer"]
        usage = add_usage(note_usage(source), round_usage(rounds, selected_round))
    elif variant == "controller_no_verifier":
        controller = source["controlled"]
        prediction = controller["selected_answer"]
        selected_round = controller["selected_round"]
        usage = add_usage(note_usage(source), round_usage(source["raw_notes_fixed3"]["rounds"], selected_round))
        controller_usage = {
            "calls": len(controller["controller_calls"]),
            "prompt_tokens": sum(call["prompt_tokens"] for call in controller["controller_calls"]),
            "completion_tokens": sum(call["completion_tokens"] for call in controller["controller_calls"]),
            "total_tokens": sum(call["total_tokens"] for call in controller["controller_calls"]),
            "latency_seconds": sum(call["latency_seconds"] for call in controller["controller_calls"]),
        }
        usage = add_usage(usage, controller_usage)
    elif variant == "controlled":
        controller = source["controlled"]
        prediction = controller["pred"]
        selected_round = controller["selected_round"]
        usage = controller["usage"]
    else:
        raise ValueError(f"Unknown variant: {variant}")

    em, f1 = answer_scores(prediction, gold_answers, task)
    return {
        "pred": prediction,
        "em": em,
        "f1": f1,
        "selected_round": selected_round,
        "usage": usage,
    }


def exact_mcnemar(left_only, right_only):
    discordant = left_only + right_only
    if discordant == 0:
        return 1.0
    tail = sum(
        math.comb(discordant, index)
        for index in range(min(left_only, right_only) + 1)
    ) / (2**discordant)
    return min(1.0, 2 * tail)


def summarize(rows):
    summary = {"samples": len(rows), "variants": {}}
    for variant in VARIANTS:
        values = [row[variant] for row in rows]
        totals = {
            key: sum(value["usage"][key] for value in values)
            for key in (
                "calls",
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
                "latency_seconds",
            )
        }
        summary["variants"][variant] = {
            "exact_match": sum(value["em"] for value in values) / len(values),
            "f1": sum(value["f1"] for value in values) / len(values),
            "avg_calls": totals["calls"] / len(values),
            "avg_total_tokens": totals["total_tokens"] / len(values),
            "avg_latency_seconds": totals["latency_seconds"] / len(values),
            "selected_rounds": {
                str(round_index): sum(
                    value["selected_round"] == round_index for value in values
                )
                for round_index in (1, 2, 3)
            },
        }

    comparisons = {}
    for left, right in (
        ("raw_notes_fixed1", "controlled"),
        ("agreement_only", "controlled"),
        ("controller_no_verifier", "controlled"),
        ("raw_notes_fixed3", "controlled"),
    ):
        left_only = sum(row[left]["em"] > row[right]["em"] for row in rows)
        right_only = sum(row[right]["em"] > row[left]["em"] for row in rows)
        comparisons[f"{right}_vs_{left}"] = {
            "left_only": left_only,
            "right_only": right_only,
            "mcnemar_p": exact_mcnemar(left_only, right_only),
            "em_difference": (
                summary["variants"][right]["exact_match"]
                - summary["variants"][left]["exact_match"]
            ),
            "f1_difference": (
                summary["variants"][right]["f1"]
                - summary["variants"][left]["f1"]
            ),
            "call_difference": (
                summary["variants"][right]["avg_calls"]
                - summary["variants"][left]["avg_calls"]
            ),
            "token_difference": (
                summary["variants"][right]["avg_total_tokens"]
                - summary["variants"][left]["avg_total_tokens"]
            ),
        }
    summary["comparisons"] = comparisons
    return summary


def markdown_report(summary, task, input_path):
    lines = [
        f"# {task} Offline Response-Round Baselines",
        "",
        f"Source trajectories: `{input_path}`",
        "",
        "This report reconstructs alternatives from already-paid trajectories. It makes no new API calls.",
        "",
        "| Variant | EM | F1 | Avg calls | Avg tokens | R1 / R2 / R3 |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for variant in VARIANTS:
        row = summary["variants"][variant]
        rounds = row["selected_rounds"]
        lines.append(
            f"| {variant} | {row['exact_match']:.4f} | {row['f1']:.4f} | "
            f"{row['avg_calls']:.2f} | {row['avg_total_tokens']:.0f} | "
            f"{rounds['1']} / {rounds['2']} / {rounds['3']} |"
        )
    lines.extend(["", "## Critical comparisons", ""])
    for name, comparison in summary["comparisons"].items():
        lines.append(
            f"- `{name}`: EM {comparison['em_difference']:+.4f}, "
            f"F1 {comparison['f1_difference']:+.4f}, calls "
            f"{comparison['call_difference']:+.2f}, tokens "
            f"{comparison['token_difference']:+.0f}, McNemar p="
            f"{comparison['mcnemar_p']:.4f}."
        )
    lines.extend(
        [
            "",
            "## Interpretation rule",
            "",
            "The controller is not justified by cost savings against fixed three rounds alone. "
            "It must improve the quality-cost trade-off relative to `raw_notes_fixed1` and "
            "`agreement_only`, or demonstrate recoveries on hard cases that those simpler "
            "policies miss.",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    args = parse_args()
    source = load_json(args.input.resolve())
    rows = []
    for item in source:
        row = {
            "id": item.get("id"),
            "gold_answers": item.get("gold_answers") or [item.get("gold", "")],
        }
        for variant in VARIANTS:
            row[variant] = variant_row(item, variant, args.task)
        rows.append(row)

    summary = summarize(rows)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "round_baseline_rows.json", rows)
    write_json(args.output_dir / "round_baseline_summary.json", summary)
    (args.output_dir / "round_baseline_report.md").write_text(
        markdown_report(summary, args.task, args.input.resolve()),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
