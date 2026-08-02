import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from model.debate_utility import build_transition, summarize_transitions  # noqa: E402


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Audit the realized utility of one additional DRAG response-debate round "
            "before training a selective-debate router."
        )
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--task", choices=("strategyqa", "hotpotqa"), required=True)
    parser.add_argument(
        "--format", choices=("drag", "cached"), required=True, dest="input_format"
    )
    parser.add_argument(
        "--variant",
        choices=("raw_fixed3", "raw_notes_fixed3"),
        help="Required for cached response-ablation input.",
    )
    parser.add_argument("--initial-round", type=int, default=1)
    parser.add_argument("--intervention-round", type=int, default=2)
    parser.add_argument("--min-oracle-gain", type=float, default=0.01)
    parser.add_argument("--min-benefit-labels", type=int, default=30)
    parser.add_argument("--min-harm-labels", type=int, default=30)
    parser.add_argument("--min-benefit-harm-ratio", type=float, default=3.0)
    return parser.parse_args()


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2, allow_nan=False)
    temporary.replace(path)


def write_text(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as file:
        file.write(value)
    temporary.replace(path)


def cached_round_pair(row, variant, initial_round, intervention_round):
    if not variant:
        raise ValueError("--variant is required when --format=cached")
    rounds = row[variant]["rounds"]
    return (
        rounds[initial_round - 1]["moderator_answer"],
        rounds[intervention_round - 1]["moderator_answer"],
    )


def drag_round_pair(row, initial_round, intervention_round):
    output = row["output"]
    return (
        output[f"AnswerStage_Moderator_Round{initial_round - 1}_Output"],
        output[f"AnswerStage_Moderator_Round{intervention_round - 1}_Output"],
    )


def build_transitions(rows, task, input_format, variant, initial_round, intervention_round):
    if initial_round < 1 or intervention_round <= initial_round:
        raise ValueError("Rounds must satisfy 1 <= initial_round < intervention_round")

    transitions = []
    for row in rows:
        gold_answers = row.get("gold_answers") or row.get("golden_answers")
        if not gold_answers:
            gold_answers = [row.get("gold", "")]
        if input_format == "cached":
            initial_answer, intervention_answer = cached_round_pair(
                row, variant, initial_round, intervention_round
            )
        else:
            initial_answer, intervention_answer = drag_round_pair(
                row, initial_round, intervention_round
            )
        transitions.append(
            build_transition(
                row.get("id", ""),
                row.get("question", ""),
                gold_answers,
                initial_answer,
                intervention_answer,
                task,
            )
        )
    return transitions


def markdown_report(label, summary):
    ratio = summary["benefit_harm_ratio"]
    ratio_text = "inf" if ratio is None else f"{ratio:.4f}"
    reasons = "\n".join(f"- `{reason}`" for reason in summary["reasons"])
    if not reasons:
        reasons = "- None"
    counts = summary["counts"]
    return f"""# Debate Utility Validation: {label}

## Result

- Decision: **{summary['decision']}**
- Samples: {summary['samples']}
- BENEFIT / HARM / NEUTRAL: {counts['BENEFIT']} / {counts['HARM']} / {counts['NEUTRAL']}
- Initial EM: {summary['initial_em']:.4f}
- Intervention EM: {summary['intervention_em']:.4f}
- EM delta: {summary['em_delta']:+.4f}
- Oracle router gain: {summary['oracle_gain']:+.4f}
- Benefit:Harm ratio: {ratio_text}
- Answer changes: {summary['answer_changes']}

## Go/No-go reasons

{reasons}

## Interpretation

`GO_FOR_ROUTER_TRAINING` means that this exact intervention policy has sufficient
observed headroom, positive net repair, an acceptable benefit-to-harm ratio, and
enough labels to start router training. `NO_GO` means the evidence does not yet
justify training or deploying a learned router. Results from one intervention
policy must not be used as labels for a different policy.
"""


def main():
    args = parse_args()
    rows = load_json(args.input.resolve())
    transitions = build_transitions(
        rows,
        args.task,
        args.input_format,
        args.variant,
        args.initial_round,
        args.intervention_round,
    )
    summary = summarize_transitions(
        transitions,
        min_oracle_gain=args.min_oracle_gain,
        min_benefit_labels=args.min_benefit_labels,
        min_harm_labels=args.min_harm_labels,
        min_benefit_harm_ratio=args.min_benefit_harm_ratio,
    )
    result = {
        "label": args.label,
        "input": str(args.input.resolve()),
        "format": args.input_format,
        "task": args.task,
        "variant": args.variant,
        "initial_round": args.initial_round,
        "intervention_round": args.intervention_round,
        "summary": summary,
        "transitions": transitions,
    }
    write_json(args.output_dir / "result.json", result)
    report = markdown_report(args.label, summary)
    write_text(args.output_dir / "report.md", report)
    print(report)


if __name__ == "__main__":
    main()
