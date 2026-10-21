#!/usr/bin/env python
"""Compare saved FlashRAG runs on an identical ordered sample set.

The script never calls a model or retriever.  It aligns every run to the IDs in
the anchor run, reports paired quality/cost summaries, and records every answer
flip so that small development runs remain auditable.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import fmean
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--run",
        action="append",
        required=True,
        metavar="LABEL=DIR",
        help="Saved run directory. May be specified repeatedly.",
    )
    parser.add_argument("--anchor", required=True, help="Label defining sample IDs/order")
    parser.add_argument(
        "--compare",
        action="append",
        default=[],
        metavar="LEFT,RIGHT",
        help="Paired comparison. May be specified repeatedly.",
    )
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--development-label",
        default="Wiki18-20w StrategyQA development audit",
    )
    return parser.parse_args()


def parse_labeled_path(raw: str) -> tuple[str, Path]:
    if "=" not in raw:
        raise ValueError(f"Expected LABEL=DIR, got: {raw}")
    label, path = raw.split("=", 1)
    if not label.strip() or not path.strip():
        raise ValueError(f"Expected non-empty LABEL=DIR, got: {raw}")
    return label.strip(), Path(path.strip())


def read_simple_yaml_value(text: str, key: str) -> str | None:
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.*?)\s*$", text)
    if not match:
        return None
    value = match.group(1).strip().strip("'\"")
    return None if value in {"", "null", "~"} else value


def normalize_answer(value: Any) -> str:
    text = "" if value is None else str(value)
    match = re.search(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
    return match.group(1).lower() if match else " ".join(text.lower().split())


def load_run(label: str, run_dir: Path) -> dict[str, Any]:
    data_path = run_dir / "intermediate_data.json"
    config_path = run_dir / "config.yaml"
    rows = json.loads(data_path.read_text(encoding="utf-8"))
    config_text = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
    by_id: dict[str, dict[str, Any]] = {}
    ordered_ids: list[str] = []
    for row in rows:
        sample_id = str(row["id"])
        if sample_id in by_id:
            raise ValueError(f"Duplicate ID {sample_id!r} in {run_dir}")
        output = row.get("output") or {}
        metric = output.get("metric_score") or {}
        by_id[sample_id] = {
            "id": sample_id,
            "question": row.get("question", ""),
            "gold": row.get("golden_answers", []),
            "prediction": output.get("pred", ""),
            "prediction_normalized": normalize_answer(output.get("pred", "")),
            "em": float(metric.get("em", 0.0)),
            "f1": float(metric.get("f1", 0.0)),
            "acc": float(metric.get("acc", metric.get("em", 0.0))),
            "llm_calls": output.get("LLM_Call_Count"),
            "llm_attempts": output.get("LLM_Attempt_Count"),
            "retriever_calls": output.get("Retriever_Call_Count"),
            "api_successes": output.get("API_Success_Count"),
            "prompt_tokens": output.get("Prompt_Token_Count"),
            "completion_tokens": output.get("Completion_Token_Count"),
            "total_tokens": output.get("Total_Token_Count"),
            "api_latency": output.get("API_Latency_Seconds"),
            "action": output.get("Response_Control_Action"),
            "selected_round": output.get("Response_Selected_Round"),
            "verifier_used": output.get("Response_Verifier_Used"),
            "initial_answer": output.get("Response_Initial_Answer"),
        }
        ordered_ids.append(sample_id)
    return {
        "label": label,
        "dir": str(run_dir.resolve()),
        "ordered_ids": ordered_ids,
        "by_id": by_id,
        "config": {
            key: read_simple_yaml_value(config_text, key)
            for key in (
                "dataset_name",
                "corpus_path",
                "retrieval_method",
                "generator_model",
                "response_controller_mode",
                "max_answer_debate_rounds",
                "disable_response_verifier",
                "cached_query_pool_path",
            )
        },
    }


def mean_recorded(rows: list[dict[str, Any]], key: str) -> tuple[float | None, int]:
    values = [float(row[key]) for row in rows if row.get(key) is not None]
    return (fmean(values), len(values)) if values else (None, 0)


def summarize(run: dict[str, Any], ids: list[str]) -> dict[str, Any]:
    rows = [run["by_id"][sample_id] for sample_id in ids]
    llm_calls, call_n = mean_recorded(rows, "llm_calls")
    attempts, attempt_n = mean_recorded(rows, "llm_attempts")
    retriever_calls, retrieval_n = mean_recorded(rows, "retriever_calls")
    api_successes, api_success_n = mean_recorded(rows, "api_successes")
    prompt_tokens, prompt_token_n = mean_recorded(rows, "prompt_tokens")
    completion_tokens, completion_token_n = mean_recorded(rows, "completion_tokens")
    total_tokens, total_token_n = mean_recorded(rows, "total_tokens")
    api_latency, latency_n = mean_recorded(rows, "api_latency")
    return {
        "label": run["label"],
        "n": len(rows),
        "em": fmean(row["em"] for row in rows),
        "f1": fmean(row["f1"] for row in rows),
        "acc": fmean(row["acc"] for row in rows),
        "avg_llm_calls": llm_calls,
        "llm_call_coverage": call_n,
        "avg_llm_attempts": attempts,
        "attempt_coverage": attempt_n,
        "avg_retriever_calls": retriever_calls,
        "retriever_call_coverage": retrieval_n,
        "avg_api_successes": api_successes,
        "api_success_coverage": api_success_n,
        "avg_prompt_tokens": prompt_tokens,
        "prompt_token_coverage": prompt_token_n,
        "avg_completion_tokens": completion_tokens,
        "completion_token_coverage": completion_token_n,
        "avg_total_tokens": total_tokens,
        "total_token_coverage": total_token_n,
        "avg_api_latency_seconds": api_latency,
        "latency_coverage": latency_n,
        "actions": dict(Counter(str(row["action"]) for row in rows if row["action"])),
        "selected_rounds": dict(
            Counter(str(row["selected_round"]) for row in rows if row["selected_round"] is not None)
        ),
        "verifier_uses": sum(row["verifier_used"] is True for row in rows),
        "config": run["config"],
        "source_dir": run["dir"],
    }


def exact_mcnemar_p(left_wins: int, right_wins: int) -> float:
    discordant = left_wins + right_wins
    if discordant == 0:
        return 1.0
    tail = sum(math.comb(discordant, k) for k in range(min(left_wins, right_wins) + 1))
    return min(1.0, 2.0 * tail / (2**discordant))


def compare(
    left: dict[str, Any], right: dict[str, Any], ids: list[str]
) -> dict[str, Any]:
    left_wins = 0
    right_wins = 0
    prediction_changes = 0
    flips: list[dict[str, Any]] = []
    for sample_id in ids:
        a = left["by_id"][sample_id]
        b = right["by_id"][sample_id]
        a_ok = a["acc"] == 1.0
        b_ok = b["acc"] == 1.0
        if a_ok and not b_ok:
            left_wins += 1
        elif b_ok and not a_ok:
            right_wins += 1
        changed = a["prediction_normalized"] != b["prediction_normalized"]
        prediction_changes += int(changed)
        if changed or a_ok != b_ok:
            flips.append(
                {
                    "id": sample_id,
                    "question": a["question"],
                    "gold": a["gold"],
                    "left_prediction": a["prediction"],
                    "right_prediction": b["prediction"],
                    "left_correct": a_ok,
                    "right_correct": b_ok,
                    "right_initial_answer": b["initial_answer"],
                    "right_action": b["action"],
                    "right_verifier_used": b["verifier_used"],
                }
            )
    left_summary = summarize(left, ids)
    right_summary = summarize(right, ids)
    return {
        "left": left["label"],
        "right": right["label"],
        "n": len(ids),
        "accuracy_delta_right_minus_left": right_summary["acc"] - left_summary["acc"],
        "left_only_correct": left_wins,
        "right_only_correct": right_wins,
        "prediction_changes": prediction_changes,
        "mcnemar_exact_p": exact_mcnemar_p(left_wins, right_wins),
        "flips": flips,
    }


def fmt_number(value: float | None, digits: int = 3) -> str:
    return "—" if value is None else f"{value:.{digits}f}"


def dict_text(value: dict[str, Any]) -> str:
    return ", ".join(f"{key}:{count}" for key, count in sorted(value.items())) or "—"


def write_report(
    path: Path,
    title: str,
    anchor: str,
    ids: list[str],
    runs: list[dict[str, Any]],
    summaries: list[dict[str, Any]],
    comparisons: list[dict[str, Any]],
) -> None:
    corpus_values = sorted(
        {summary["config"].get("corpus_path") for summary in summaries if summary["config"].get("corpus_path")}
    )
    lines = [
        f"# {title}",
        "",
        "## Scope and validity",
        "",
        f"- The `{anchor}` run fixes the ordered sample set (`n={len(ids)}`). Every reported run contains all anchor IDs.",
        "- This is an audit of saved predictions. Shared IDs do not imply shared QueryPools or a frozen held-out protocol; inspect each run's provenance.",
        "- Statistical tests are diagnostic and cannot establish non-inferiority.",
        "- Historical methods are context only when prompts, response logic, or corpus configuration differ.",
        f"- Corpus paths observed: {', '.join(f'`{value}`' for value in corpus_values)}.",
        "- FlashRAG did not retain provider token usage for these formal runs, so the cost comparison is limited to logical LLM calls. Missing attempt counts are reported as missing, not zero.",
        "",
        "## Same-sample results",
        "",
        "| Method | n | Acc | EM | F1 | Avg LLM calls | Avg attempts | Avg provider tokens | Avg API latency (s) | Avg retriever calls | Verifier uses | Actions | Selected rounds |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for summary in summaries:
        attempts = fmt_number(summary["avg_llm_attempts"])
        if summary["attempt_coverage"] not in (0, summary["n"]):
            attempts += f" ({summary['attempt_coverage']}/{summary['n']})"
        lines.append(
            "| {label} | {n} | {acc:.3f} | {em:.3f} | {f1:.3f} | {calls} | {attempts} | {tokens} | {latency} | {retrieval} | {verifier} | {actions} | {rounds} |".format(
                label=summary["label"],
                n=summary["n"],
                acc=summary["acc"],
                em=summary["em"],
                f1=summary["f1"],
                calls=fmt_number(summary["avg_llm_calls"]),
                attempts=attempts,
                tokens=fmt_number(summary["avg_total_tokens"], 1),
                latency=fmt_number(summary["avg_api_latency_seconds"], 2),
                retrieval=fmt_number(summary["avg_retriever_calls"]),
                verifier=summary["verifier_uses"],
                actions=dict_text(summary["actions"]),
                rounds=dict_text(summary["selected_rounds"]),
            )
        )
    lines.extend(
        [
            "",
            "## Paired comparisons",
            "",
            "Positive delta favors the right-hand method.",
            "",
            "| Left → Right | Δ accuracy | Left-only correct | Right-only correct | Prediction changes | Exact McNemar p |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for item in comparisons:
        lines.append(
            f"| {item['left']} → {item['right']} | {item['accuracy_delta_right_minus_left']:+.3f} | "
            f"{item['left_only_correct']} | {item['right_only_correct']} | {item['prediction_changes']} | "
            f"{item['mcnemar_exact_p']:.4f} |"
        )
    lines.extend(["", "## Auditable answer changes", ""])
    for item in comparisons:
        lines.append(f"### {item['left']} → {item['right']}")
        lines.append("")
        if not item["flips"]:
            lines.append("No prediction or correctness changes.")
            lines.append("")
            continue
        lines.append("| ID | Gold | Left | Right | Correctness | Right action / verifier | Question |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for flip in item["flips"]:
            gold = json.dumps(flip["gold"], ensure_ascii=False).replace("|", "\\|")
            question = str(flip["question"]).replace("|", "\\|").replace("\n", " ")
            left_pred = str(flip["left_prediction"]).replace("|", "\\|")
            right_pred = str(flip["right_prediction"]).replace("|", "\\|")
            correctness = f"{int(flip['left_correct'])}→{int(flip['right_correct'])}"
            action = f"{flip['right_action'] or '—'} / {bool(flip['right_verifier_used'])}"
            lines.append(
                f"| {flip['id']} | {gold} | {left_pred} | {right_pred} | {correctness} | {action} | {question} |"
            )
        lines.append("")
    lines.extend(
        [
            "## Decision",
            "",
            "- Fixed-1 is the mandatory minimum-cost baseline; savings against Fixed-3 alone are insufficient evidence for an adaptive controller.",
            "- Agreement-only and controller-without-verifier must be retained as simple baselines in every later full-corpus run.",
            "- The current verifier is a no-go if it lowers paired accuracy relative to the no-verifier controller. Do not scale a rejected verifier before redesign and a fresh frozen development audit.",
            f"- This audit contains {len(ids)} paired samples. Claims of generalization require an independently frozen evaluation protocol.",
            "",
            "## Run provenance",
            "",
        ]
    )
    for summary in summaries:
        config = summary["config"]
        lines.append(
            f"- **{summary['label']}**: `{summary['source_dir']}`; "
            f"mode=`{config.get('response_controller_mode')}`; rounds=`{config.get('max_answer_debate_rounds')}`; "
            f"retrieval=`{config.get('retrieval_method')}`; corpus=`{config.get('corpus_path')}`."
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    run_specs = [parse_labeled_path(raw) for raw in args.run]
    if len({label for label, _ in run_specs}) != len(run_specs):
        raise ValueError("Run labels must be unique")
    runs_by_label = {label: load_run(label, path) for label, path in run_specs}
    if args.anchor not in runs_by_label:
        raise ValueError(f"Unknown anchor label: {args.anchor}")
    ids = runs_by_label[args.anchor]["ordered_ids"]
    for label, run in runs_by_label.items():
        missing = [sample_id for sample_id in ids if sample_id not in run["by_id"]]
        if missing:
            raise ValueError(f"Run {label!r} is missing {len(missing)} anchor IDs: {missing[:5]}")

    summaries = [summarize(runs_by_label[label], ids) for label, _ in run_specs]
    comparisons = []
    for raw in args.compare:
        try:
            left_label, right_label = (part.strip() for part in raw.split(",", 1))
            left = runs_by_label[left_label]
            right = runs_by_label[right_label]
        except (ValueError, KeyError) as exc:
            raise ValueError(f"Invalid comparison {raw!r}") from exc
        comparisons.append(compare(left, right, ids))

    payload = {
        "title": args.development_label,
        "anchor": args.anchor,
        "ordered_ids": ids,
        "all_runs_match_anchor_order": {
            label: run["ordered_ids"][: len(ids)] == ids for label, run in runs_by_label.items()
        },
        "summaries": summaries,
        "comparisons": comparisons,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_report(
        args.output_dir / "report.md",
        args.development_label,
        args.anchor,
        ids,
        [runs_by_label[label] for label, _ in run_specs],
        summaries,
        comparisons,
    )
    print(json.dumps({"report": str(args.output_dir / "report.md"), "n": len(ids)}, indent=2))


if __name__ == "__main__":
    main()
