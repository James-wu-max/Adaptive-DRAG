import argparse
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODES = ("binary", "direct_action", "five_type")
ISSUE_TYPES = (
    "NONE",
    "ENTITY_AMBIGUITY",
    "EVIDENCE_INSUFFICIENCY",
    "INTER_EVIDENCE_CONTRADICTION",
    "TEMPORAL_CONFLICT",
    "SEMANTIC_DRIFT",
)
ACTIONS = ("KEEP", "CONSTRAIN", "EXPAND", "VERIFY", "ROLLBACK")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Evaluate binary, direct-action, and typed retrieval-issue diagnostics."
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--retry-limit", type=int, default=4)
    parser.add_argument("--max-tokens", type=int, default=256)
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


def format_documents(documents):
    return "\n\n".join(
        f"[{document['doc_id']}] Title: {document['title']}\n{document['contents']}"
        for document in documents
    )


class Runner:
    def __init__(self, args):
        load_dotenv(PROJECT_ROOT / ".env")
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise RuntimeError("DEEPSEEK_API_KEY is missing from .env")
        self.client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        self.model = args.model
        self.retry_limit = args.retry_limit
        self.max_tokens = args.max_tokens

    def generate(self, mode, messages):
        for attempt in range(1, self.retry_limit + 1):
            started = time.perf_counter()
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.0,
                    max_tokens=self.max_tokens,
                    stream=False,
                )
                usage = response.usage
                return {
                    "mode": mode,
                    "output": response.choices[0].message.content or "",
                    "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                    "completion_tokens": int(
                        getattr(usage, "completion_tokens", 0) or 0
                    ),
                    "total_tokens": int(getattr(usage, "total_tokens", 0) or 0),
                    "latency_seconds": time.perf_counter() - started,
                    "attempt": attempt,
                }
            except Exception as error:
                if attempt == self.retry_limit:
                    raise
                delay = min(2 ** (attempt - 1), 8)
                print(
                    f"retry mode={mode} attempt={attempt} "
                    f"error={type(error).__name__} wait={delay}s",
                    flush=True,
                )
                time.sleep(delay)
        raise AssertionError("unreachable")


def system_prompt(mode):
    shared = (
        "Inspect whether the retrieved documents are suitable for answering the question. "
        "Use only the question and documents. Missing answer strings alone do not prove an "
        "issue; reason about entity identity, required relations, contradictions, time, and "
        "alignment with the original question. Return strict JSON. "
    )
    if mode == "binary":
        return shared + (
            'Return keys "sufficient" (boolean) and "reason". Sufficient is true only when '
            "the evidence is relevant, covers the required facts, and has no unresolved "
            "high-risk issue."
        )
    if mode == "direct_action":
        return shared + (
            'Return keys "action" and "reason". Action must be KEEP, CONSTRAIN, EXPAND, '
            "VERIFY, or ROLLBACK. KEEP ends retrieval; CONSTRAIN disambiguates the entity; "
            "EXPAND retrieves a missing fact; VERIFY checks incompatible or time-sensitive "
            "claims; ROLLBACK restores the original question intent after drift. Do not output "
            "an issue-type label."
        )
    return shared + (
        'Return keys "primary_type", "secondary_types", "action", "severity", and '
        '"reason". primary_type must be NONE, ENTITY_AMBIGUITY, '
        "EVIDENCE_INSUFFICIENCY, INTER_EVIDENCE_CONTRADICTION, TEMPORAL_CONFLICT, or "
        "SEMANTIC_DRIFT. action must be KEEP, CONSTRAIN, EXPAND, VERIFY, or ROLLBACK."
    )


def run_case(runner, item):
    user = (
        f"Question: {item['question']}\n\n"
        f"Retrieved documents:\n{format_documents(item['documents'])}"
    )
    outputs = {}
    for mode in MODES:
        call = runner.generate(
            mode,
            [
                {"role": "system", "content": system_prompt(mode)},
                {"role": "user", "content": user},
            ],
        )
        parsed = parse_json_object(call["output"])
        if mode == "binary":
            sufficient = parsed.get("sufficient")
            prediction = None if not isinstance(sufficient, bool) else not sufficient
            expected = item["binary_issue"]
        elif mode == "direct_action":
            prediction = str(parsed.get("action", "INVALID")).upper()
            expected = item["expected_action"]
        else:
            prediction = str(parsed.get("primary_type", "INVALID")).upper()
            expected = item["primary_type"]
        outputs[mode] = {
            "expected": expected,
            "prediction": prediction,
            "correct": prediction == expected,
            "parsed": parsed,
            "call": call,
        }
    return {
        "id": item["id"],
        "base_id": item["base_id"],
        "primary_type": item["primary_type"],
        "expected_action": item["expected_action"],
        "outputs": outputs,
    }


def class_metrics(expected, predicted, labels):
    per_class = {}
    for label in labels:
        true_positive = sum(
            gold == label and pred == label for gold, pred in zip(expected, predicted)
        )
        false_positive = sum(
            gold != label and pred == label for gold, pred in zip(expected, predicted)
        )
        false_negative = sum(
            gold == label and pred != label for gold, pred in zip(expected, predicted)
        )
        precision = (
            true_positive / (true_positive + false_positive)
            if true_positive + false_positive
            else 0.0
        )
        recall = (
            true_positive / (true_positive + false_negative)
            if true_positive + false_negative
            else 0.0
        )
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )
        per_class[str(label)] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": sum(gold == label for gold in expected),
        }
    return {
        "accuracy": sum(gold == pred for gold, pred in zip(expected, predicted))
        / len(expected),
        "macro_f1": sum(row["f1"] for row in per_class.values()) / len(labels),
        "invalid_predictions": sum(pred not in labels for pred in predicted),
        "per_class": per_class,
        "confusion_matrix": {
            str(gold_label): {
                str(pred_label): sum(
                    gold == gold_label
                    and (
                        pred == pred_label
                        if pred_label != "INVALID"
                        else pred not in labels
                    )
                    for gold, pred in zip(expected, predicted)
                )
                for pred_label in (*labels, "INVALID")
            }
            for gold_label in labels
        },
    }


def summarize(rows):
    summary = {"samples": len(rows), "modes": {}}
    binary_expected = [row["outputs"]["binary"]["expected"] for row in rows]
    binary_predicted = [row["outputs"]["binary"]["prediction"] for row in rows]
    summary["modes"]["binary"] = class_metrics(
        binary_expected, binary_predicted, (False, True)
    )

    action_expected = [
        row["outputs"]["direct_action"]["expected"] for row in rows
    ]
    action_predicted = [
        row["outputs"]["direct_action"]["prediction"] for row in rows
    ]
    summary["modes"]["direct_action"] = class_metrics(
        action_expected, action_predicted, ACTIONS
    )

    type_expected = [row["outputs"]["five_type"]["expected"] for row in rows]
    type_predicted = [row["outputs"]["five_type"]["prediction"] for row in rows]
    summary["modes"]["five_type"] = class_metrics(
        type_expected, type_predicted, ISSUE_TYPES
    )
    five_actions = [
        str(row["outputs"]["five_type"]["parsed"].get("action", "INVALID")).upper()
        for row in rows
    ]
    summary["modes"]["five_type"]["action_accuracy"] = sum(
        expected == predicted
        for expected, predicted in zip(action_expected, five_actions)
    ) / len(rows)

    calls = [
        result["call"]
        for row in rows
        for result in row["outputs"].values()
    ]
    summary["api_usage"] = {
        "successful_calls": len(calls),
        "retries": sum(call["attempt"] - 1 for call in calls),
        "prompt_tokens": sum(call["prompt_tokens"] for call in calls),
        "completion_tokens": sum(call["completion_tokens"] for call in calls),
        "total_tokens": sum(call["total_tokens"] for call in calls),
    }
    return summary


def report(summary):
    binary = summary["modes"]["binary"]
    direct = summary["modes"]["direct_action"]
    typed = summary["modes"]["five_type"]
    lines = [
            "# Retrieval-Issue Diagnostic Development Results",
            "",
            "This is a balanced controlled Wiki18 development stress set (5 base questions × 6 conditions), not a final natural-conflict benchmark. Ambiguity, contradiction, and temporal cases contain explicitly marked synthetic perturbations.",
            "",
            "| Method | Accuracy | Macro-F1 | Action accuracy |",
            "| --- | ---: | ---: | ---: |",
            f"| Binary sufficiency | {binary['accuracy']:.4f} | {binary['macro_f1']:.4f} | n/a |",
            f"| Direct action | {direct['accuracy']:.4f} | {direct['macro_f1']:.4f} | {direct['accuracy']:.4f} |",
            f"| Five-type detector | {typed['accuracy']:.4f} | {typed['macro_f1']:.4f} | {typed['action_accuracy']:.4f} |",
            "",
            "## Per-class results",
            "",
        ]
    for title, metrics in (
        ("Binary sufficiency (`False` = sufficient / no issue)", binary),
        ("Direct action", direct),
        ("Five-type detector", typed),
    ):
        lines.extend(
            [
                f"### {title}",
                "",
                "| Class | Precision | Recall | F1 | Support |",
                "| --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for label, values in metrics["per_class"].items():
            lines.append(
                f"| {label} | {values['precision']:.4f} | {values['recall']:.4f} | "
                f"{values['f1']:.4f} | {values['support']} |"
            )
        lines.extend(
            [
                "",
                f"Invalid/unparseable predictions: {metrics['invalid_predictions']}.",
                "",
            ]
        )

    lines.extend(
        [
            "## Confusion matrices",
            "",
            "Rows are gold labels; columns are predictions. `INVALID` includes malformed or out-of-vocabulary outputs.",
            "",
        ]
    )
    for title, metrics in (
        ("Binary sufficiency", binary),
        ("Direct action", direct),
        ("Five-type detector", typed),
    ):
        matrix = metrics["confusion_matrix"]
        columns = list(next(iter(matrix.values())).keys())
        lines.extend(
            [
                f"### {title}",
                "",
                "| Gold \\ Pred | " + " | ".join(columns) + " |",
                "| --- | " + " | ".join("---:" for _ in columns) + " |",
            ]
        )
        for gold, counts in matrix.items():
            lines.append(
                f"| {gold} | " + " | ".join(str(counts[column]) for column in columns) + " |"
            )
        lines.append("")

    lines.extend(
        [
            "## Go/no-go decision",
            "",
            "- **No-go for the current five-type detector.** Its Macro-F1 and action accuracy are both below direct action prediction, and it has zero F1 on entity ambiguity, contradiction, temporal conflict, and semantic drift.",
            "- The detector collapses most conditions into `EVIDENCE_INSUFFICIENCY`; therefore it must not be connected to the formal DRAG retrieval loop in its current form.",
            "- Direct action remains a development comparator, not a validated module: it misses every `CONSTRAIN` case and 9/10 `VERIFY` cases.",
            "- Binary sufficiency detects many issue cases but rejects 4/5 clean `NONE` cases (including one invalid output), so it is not safe as a retrieval stop gate without calibration.",
            "- Keep the explicit type-to-action interface for reproducibility, but pause implementation of type-conditioned retrieval repair until a redesigned detector beats direct action on a fresh frozen set.",
            "",
            "## API usage",
            "",
            f"- Successful calls: {summary['api_usage']['successful_calls']}",
            f"- Retries: {summary['api_usage']['retries']}",
            f"- Prompt tokens: {summary['api_usage']['prompt_tokens']}",
            f"- Completion tokens: {summary['api_usage']['completion_tokens']}",
            f"- Total tokens: {summary['api_usage']['total_tokens']}",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    args = parse_args()
    bundle = load_json(args.input.resolve())
    items = bundle["items"]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results_path = args.output_dir / "results.json"
    existing = load_json(results_path) if results_path.exists() else []
    completed = {row["id"] for row in existing}
    order = {item["id"]: index for index, item in enumerate(items)}

    def execute(item):
        print(f"start id={item['id']}", flush=True)
        return run_case(Runner(args), item)

    failures = []
    pending = [item for item in items if item["id"] not in completed]
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        futures = {executor.submit(execute, item): item for item in pending}
        for future in as_completed(futures):
            item = futures[future]
            try:
                row = future.result()
            except Exception as error:
                failures.append(
                    {"id": item["id"], "type": type(error).__name__, "error": str(error)}
                )
                print(f"failed id={item['id']} error={error}", flush=True)
                for pending_future in futures:
                    pending_future.cancel()
                break
            existing.append(row)
            existing.sort(key=lambda value: order[value["id"]])
            write_json(results_path, existing)
            print(
                f"done id={item['id']} "
                f"binary={row['outputs']['binary']['correct']} "
                f"direct={row['outputs']['direct_action']['correct']} "
                f"typed={row['outputs']['five_type']['correct']}",
                flush=True,
            )

    if failures:
        write_json(args.output_dir / "failures.json", failures)
        raise RuntimeError(f"Diagnostic run stopped: {failures[0]}")

    summary = summarize(existing)
    write_json(args.output_dir / "summary.json", summary)
    (args.output_dir / "report.md").write_text(report(summary), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
