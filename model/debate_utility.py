import json
import re
import string
from collections import Counter


BENEFIT = "BENEFIT"
HARM = "HARM"
NEUTRAL = "NEUTRAL"


def normalize_yes_no(value):
    text = str(value or "").strip()
    structured = parse_json_object(text)
    if structured:
        text = str(structured.get("answer", text))
    explicit = re.findall(
        r"the answer is\s*:?[ \t]*(yes|no)\b", text, flags=re.IGNORECASE
    )
    if explicit:
        return explicit[-1].capitalize()
    matches = re.findall(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
    return matches[-1].capitalize() if matches else "Unknown"


def normalize_open_answer(value):
    text = str(value or "").strip()
    structured = parse_json_object(text)
    if structured and structured.get("answer") is not None:
        text = str(structured["answer"])
    else:
        explicit = re.findall(
            r"the answer is\s*:?\s*(.+?)(?:\n|$)", text, flags=re.IGNORECASE
        )
        if explicit:
            text = explicit[-1]
    text = text.lower()
    text = "".join(character for character in text if character not in string.punctuation)
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    return " ".join(text.split())


def parse_json_object(text):
    match = re.search(r"\{.*\}", str(text or ""), flags=re.DOTALL)
    if not match:
        return {}
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def exact_match(prediction, gold_answers, task):
    if task == "strategyqa":
        gold = normalize_yes_no(gold_answers[0] if gold_answers else "")
        return normalize_yes_no(prediction) == gold

    normalized_prediction = normalize_open_answer(prediction)
    return any(
        normalized_prediction == normalize_open_answer(gold) for gold in gold_answers
    )


def token_f1(prediction, gold_answers, task):
    if task == "strategyqa":
        return float(exact_match(prediction, gold_answers, task))

    prediction_tokens = normalize_open_answer(prediction).split()
    best_f1 = 0.0
    for gold in gold_answers:
        gold_tokens = normalize_open_answer(gold).split()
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
    return best_f1


def transition_label(initial_correct, intervention_correct):
    if not initial_correct and intervention_correct:
        return BENEFIT
    if initial_correct and not intervention_correct:
        return HARM
    return NEUTRAL


def build_transition(item_id, question, gold_answers, initial_answer, intervention_answer, task):
    initial_correct = exact_match(initial_answer, gold_answers, task)
    intervention_correct = exact_match(intervention_answer, gold_answers, task)
    return {
        "id": item_id,
        "question": question,
        "gold_answers": gold_answers,
        "initial_answer": initial_answer,
        "intervention_answer": intervention_answer,
        "initial_correct": initial_correct,
        "intervention_correct": intervention_correct,
        "initial_f1": token_f1(initial_answer, gold_answers, task),
        "intervention_f1": token_f1(intervention_answer, gold_answers, task),
        "answer_changed": normalize_answer(initial_answer, task)
        != normalize_answer(intervention_answer, task),
        "label": transition_label(initial_correct, intervention_correct),
    }


def normalize_answer(value, task):
    if task == "strategyqa":
        return normalize_yes_no(value)
    return normalize_open_answer(value)


def summarize_transitions(
    transitions,
    min_oracle_gain=0.01,
    min_benefit_labels=30,
    min_harm_labels=30,
    min_benefit_harm_ratio=3.0,
):
    sample_count = len(transitions)
    if sample_count == 0:
        raise ValueError("At least one transition is required")

    counts = {
        label: sum(row["label"] == label for row in transitions)
        for label in (BENEFIT, HARM, NEUTRAL)
    }
    changed = sum(row["answer_changed"] for row in transitions)
    initial_correct = sum(row["initial_correct"] for row in transitions)
    intervention_correct = sum(row["intervention_correct"] for row in transitions)
    initial_f1 = sum(row["initial_f1"] for row in transitions) / sample_count
    intervention_f1 = sum(row["intervention_f1"] for row in transitions) / sample_count
    benefit_harm_ratio = (
        counts[BENEFIT] / counts[HARM]
        if counts[HARM]
        else None if counts[BENEFIT] else 0.0
    )
    oracle_gain = counts[BENEFIT] / sample_count
    net_gain = (counts[BENEFIT] - counts[HARM]) / sample_count

    reasons = []
    if oracle_gain < min_oracle_gain:
        reasons.append("oracle_gain_below_threshold")
    if counts[BENEFIT] < min_benefit_labels:
        reasons.append("insufficient_benefit_labels")
    if counts[HARM] < min_harm_labels:
        reasons.append("insufficient_harm_labels")
    if net_gain <= 0:
        reasons.append("intervention_net_gain_not_positive")
    ratio_passes = benefit_harm_ratio is None or (
        benefit_harm_ratio >= min_benefit_harm_ratio
    )
    if not ratio_passes:
        reasons.append("benefit_harm_ratio_below_threshold")

    return {
        "samples": sample_count,
        "counts": counts,
        "answer_changes": changed,
        "initial_em": initial_correct / sample_count,
        "intervention_em": intervention_correct / sample_count,
        "em_delta": net_gain,
        "initial_f1": initial_f1,
        "intervention_f1": intervention_f1,
        "f1_delta": intervention_f1 - initial_f1,
        "oracle_router_em": (initial_correct + counts[BENEFIT]) / sample_count,
        "oracle_gain": oracle_gain,
        "benefit_harm_ratio": benefit_harm_ratio,
        "thresholds": {
            "min_oracle_gain": min_oracle_gain,
            "min_benefit_labels": min_benefit_labels,
            "min_harm_labels": min_harm_labels,
            "min_benefit_harm_ratio": min_benefit_harm_ratio,
        },
        "decision": "GO_FOR_ROUTER_TRAINING" if not reasons else "NO_GO",
        "reasons": reasons,
    }
