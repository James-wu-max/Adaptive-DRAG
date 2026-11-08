import json
import re
import string


def parse_json_object(text):
    match = re.search(r"\{.*\}", str(text or ""), flags=re.DOTALL)
    if not match:
        return {}
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def extract_answer(value, dataset_name):
    text = str(value or "").strip()
    structured = parse_json_object(text)
    if structured:
        text = str(structured.get("answer", structured.get("final_answer", text)))
    if dataset_name == "StrategyQA":
        matches = re.findall(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
        return matches[-1].capitalize() if matches else "Unknown"
    matches = re.findall(
        r"the answer is\s*:?\s*(.+?)(?:\n|$)", text, flags=re.IGNORECASE
    )
    if matches:
        text = matches[-1]
    return text.strip().rstrip(".").strip() or "Unknown"


def normalize_for_agreement(value, dataset_name):
    answer = extract_answer(value, dataset_name)
    if dataset_name == "StrategyQA":
        return answer
    answer = answer.lower()
    answer = "".join(
        character for character in answer if character not in string.punctuation
    )
    answer = re.sub(r"\b(a|an|the)\b", " ", answer)
    return " ".join(answer.split())


def normalize_answer(value, dataset_name):
    return normalize_for_agreement(value, dataset_name)


def agents_agree(left, right, dataset_name):
    normalized_left = normalize_for_agreement(left, dataset_name)
    normalized_right = normalize_for_agreement(right, dataset_name)
    return normalized_left not in {"", "Unknown"} and normalized_left == normalized_right


def guarded_action(decision, agree, remaining_rounds):
    proposed = str(decision.get("action", "VERIFY")).upper()
    supported = decision.get("answer_supported") is True
    unresolved = decision.get("unresolved_conflict") is True
    stable = decision.get("stable") is True

    if proposed == "STOP" and agree and supported and stable and not unresolved:
        return "STOP"
    if proposed == "CONTINUE" and remaining_rounds > 0:
        return "CONTINUE"
    return "VERIFY"
