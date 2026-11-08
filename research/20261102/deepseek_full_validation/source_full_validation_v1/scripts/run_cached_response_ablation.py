import argparse
import collections
import hashlib
import json
import os
import re
import string
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / (
    "output/deepseek-chat/DRAG/"
    "StrategyQA_2026_07_07_17_05_DRAG/intermediate_data.json"
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run response-stage ablations using cached DRAG retrieval results."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--sample-num", type=int, default=20)
    parser.add_argument("--sample-offset", type=int, default=0)
    parser.add_argument("--max-rounds", type=int, default=3)
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--retry-limit", type=int, default=4)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument(
        "--task",
        choices=("strategyqa", "hotpotqa"),
        default="strategyqa",
    )
    parser.add_argument(
        "--oracle-evidence-map",
        "--wiki18-evidence-map",
        dest="oracle_evidence_map",
        type=Path,
        help="Optional Wiki18 title-matched evidence map produced for HotpotQA.",
    )
    parser.add_argument(
        "--oracle-eligible-only",
        "--wiki18-eligible-only",
        dest="oracle_eligible_only",
        action="store_true",
        help="Use only Wiki18 samples with complete title matches and answer coverage.",
    )
    parser.add_argument(
        "--augment-gold-facts",
        action="store_true",
        help="Append dataset-provided StrategyQA facts as an evidence-complete condition.",
    )
    return parser.parse_args()


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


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
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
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
    explicit = re.findall(
        r"the answer is\s*:?[ \t]*(yes|no)\b", text, flags=re.IGNORECASE
    )
    if explicit:
        return explicit[-1].capitalize()
    standalone = re.findall(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
    return standalone[-1].capitalize() if standalone else "Unknown"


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
    return text.strip().rstrip(".").strip() or "Unknown"


def extract_answer(value, task):
    if task == "strategyqa":
        return normalize_yes_no(value)
    return normalize_open_answer(value)


def normalize_hotpot_text(value):
    def remove_articles(text):
        return re.sub(r"\b(a|an|the)\b", " ", text)

    def remove_punctuation(text):
        return "".join(character for character in text if character not in string.punctuation)

    return " ".join(
        remove_articles(remove_punctuation(str(value).lower())).split()
    )


def answer_scores(prediction, gold_answers, task):
    if task == "strategyqa":
        gold = normalize_yes_no(gold_answers[0] if gold_answers else "")
        exact = float(normalize_yes_no(prediction) == gold)
        return {"em": exact, "f1": exact}

    prediction_tokens = normalize_hotpot_text(prediction).split()
    best_em = 0.0
    best_f1 = 0.0
    for gold in gold_answers:
        gold_tokens = normalize_hotpot_text(gold).split()
        best_em = max(
            best_em,
            float(normalize_hotpot_text(prediction) == normalize_hotpot_text(gold)),
        )
        common = collections.Counter(prediction_tokens) & collections.Counter(gold_tokens)
        overlap = sum(common.values())
        if not prediction_tokens or not gold_tokens:
            f1 = float(prediction_tokens == gold_tokens)
        elif overlap == 0:
            f1 = 0.0
        else:
            precision = overlap / len(prediction_tokens)
            recall = overlap / len(gold_tokens)
            f1 = 2 * precision * recall / (precision + recall)
        best_f1 = max(best_f1, f1)
    return {"em": best_em, "f1": best_f1}


def format_documents(query_pool, gold_facts=None, oracle_passages=None):
    sections = []
    for query_index, (query, documents) in enumerate(query_pool.items(), start=1):
        sections.append(f"Query Q{query_index}: {query}")
        for document_index, document in enumerate(documents, start=1):
            doc_id = f"Q{query_index}-D{document_index}"
            contents = str(document.get("contents", "")).strip()
            sections.append(f"[{doc_id}] {contents}")
    for fact_index, fact in enumerate(gold_facts or [], start=1):
        sections.append(f"[GOLD-F{fact_index}] {str(fact).strip()}")
    for passage_index, passage in enumerate(oracle_passages or [], start=1):
        title = str(passage.get("title", "")).strip()
        contents = str(passage.get("contents", "")).strip()
        sections.append(f"[GOLD-P{passage_index}] Title: {title}\n{contents}")
    return "\n\n".join(sections)


class DeepSeekRunner:
    def __init__(self, args):
        load_dotenv(PROJECT_ROOT / ".env")
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise RuntimeError("DEEPSEEK_API_KEY is missing from .env")
        self.client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        self.model = args.model
        self.max_tokens = args.max_tokens
        self.temperature = args.temperature
        self.retry_limit = args.retry_limit

    def generate(self, label, messages):
        for attempt in range(1, self.retry_limit + 1):
            started = time.perf_counter()
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    stream=False,
                )
                elapsed = time.perf_counter() - started
                usage = response.usage
                return {
                    "label": label,
                    "output": response.choices[0].message.content or "",
                    "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                    "completion_tokens": int(
                        getattr(usage, "completion_tokens", 0) or 0
                    ),
                    "total_tokens": int(getattr(usage, "total_tokens", 0) or 0),
                    "latency_seconds": elapsed,
                    "attempt": attempt,
                }
            except Exception as error:
                if attempt == self.retry_limit:
                    raise
                delay = min(2 ** (attempt - 1), 8)
                print(
                    f"retry label={label} attempt={attempt} "
                    f"error={type(error).__name__} wait={delay}s",
                    flush=True,
                )
                time.sleep(delay)
        raise AssertionError("unreachable")


def evidence_notes(runner, question, documents, task):
    if task == "strategyqa":
        system_prompt = (
            "Extract auditable evidence for a yes/no question. Return strict JSON with "
            'keys "supporting", "refuting", "missing", and "conflicts". Supporting and '
            "refuting must be lists of objects with keys claim, doc_ids, quote, and "
            "inference. A supplied fact may support or refute the answer through a short, "
            "explicit commonsense inference; it does not need to state the final Yes/No "
            "verbatim. Preserve the quoted premise and explain the inference separately. "
            "Do not answer the question. Record genuinely absent premises under missing."
        )
    else:
        system_prompt = (
            "Extract auditable evidence for an open-answer multi-hop question. Return strict "
            'JSON with keys "candidate_answers", "supporting", "missing", and "conflicts". '
            "Supporting must be a list of objects with keys claim, doc_ids, quote, and "
            "inference. Record the shortest sufficient answer span; prefer a canonical full "
            "entity name when the evidence supplies one, and do not append a unit already "
            "specified by the question. Connect the multi-hop premises explicitly, do not "
            "invent missing links, and do not select a final answer merely because it appears "
            "in the question."
        )
    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": f"Question: {question}\n\nDocuments:\n{documents}",
        },
    ]
    return runner.generate("evidence_notes", messages)


def agent_system(role, context, task):
    if role == "proponent" and task == "strategyqa":
        instruction = (
            "You are an evidence-grounded QA debater. Decide Yes or No using the supplied "
            "documents. Cite document IDs for factual claims. Do not treat missing evidence "
            "as evidence for No."
        )
    elif role == "opponent" and task == "strategyqa":
        instruction = (
            "You are an independent critical QA debater. Check the proposed reasoning for "
            "mistakes and decide Yes or No. Use reliable knowledge, but explicitly distinguish "
            "it from facts supported by the supplied documents."
        )
        context = "No retrieved documents are supplied to this independent agent."
    elif role == "proponent":
        instruction = (
            "You are an evidence-grounded multi-hop QA debater. Give one concise answer using "
            "the supplied documents and cite document IDs for factual claims. Return the "
            "shortest sufficient answer span; prefer the canonical full entity name when the "
            "evidence supplies one, and do not append a unit already specified in the question."
        )
    else:
        instruction = (
            "You are an independent critical multi-hop QA debater. Check the proposed chain "
            "for entity confusion, missing links, and wrong answer granularity. Use reliable "
            "knowledge, but distinguish it from supplied evidence."
        )
        context = "No retrieved documents are supplied to this independent agent."
    if task == "strategyqa":
        ending = (
            "End with exactly 'The answer is: Yes.' or "
            "'The answer is: No.'."
        )
    else:
        ending = "End with exactly 'The answer is: <concise answer>.'"
    return (
        f"{instruction}\n{ending}\n\n{context}"
    )


def run_fixed_debate(
    runner, question, documents, notes, max_rounds, variant, task
):
    if variant == "raw":
        grounded_context = f"Documents:\n{documents}"
        moderator_context = grounded_context
    elif variant == "raw_notes":
        grounded_context = (
            f"Documents:\n{documents}\n\nAuditable evidence notes:\n{notes}"
        )
        moderator_context = grounded_context
    else:
        raise ValueError(f"Unknown variant: {variant}")

    previous = {"proponent": "", "opponent": ""}
    rounds = []
    for round_index in range(max_rounds):
        calls = []
        answers = {}
        for role in ("proponent", "opponent"):
            if round_index == 0:
                round_prompt = f"Question: {question}"
            else:
                other = "opponent" if role == "proponent" else "proponent"
                round_prompt = (
                    f"Question: {question}\n\nYour previous answer:\n{previous[role]}"
                    f"\n\nOther agent's previous answer:\n{previous[other]}\n\n"
                    "Revise only when the other answer provides a valid factual or logical reason."
                )
            call = runner.generate(
                f"{variant}_{role}_round_{round_index + 1}",
                [
                    {
                        "role": "system",
                        "content": agent_system(role, grounded_context, task),
                    },
                    {"role": "user", "content": round_prompt},
                ],
            )
            calls.append(call)
            answers[role] = call["output"]

        if task == "strategyqa":
            moderator_system = (
                "You are an evidence-grounded moderator. Return strict JSON with keys "
                '"answer" (Yes or No), "supported" (boolean), "supporting_doc_ids" '
                '(list), and "reason". Prefer claims supported by the supplied documents. '
                "A conclusion is supported when cited documents provide essential factual "
                "premises and the remaining inference is explicit, ordinary commonsense. "
                "Do not require a document to state the final Yes/No verbatim, and do not "
                "infer No merely because evidence is missing."
            )
        else:
            moderator_system = (
                "You are an evidence-grounded multi-hop QA moderator. Return strict JSON with "
                'keys "answer" (one concise span), "supported" (boolean), '
                '"supporting_doc_ids" (list), and "reason". The answer is supported only when '
                "the cited documents cover every essential hop. Resolve entity aliases, and "
                "return the shortest sufficient answer span. Prefer the canonical full entity "
                "name when the evidence supplies one, and do not append a unit already "
                "specified in the question. Do not choose an answer just because it appears "
                "in the question or in an unsupported agent response."
            )
        moderator_call = runner.generate(
            f"{variant}_moderator_round_{round_index + 1}",
            [
                {
                    "role": "system",
                    "content": moderator_system,
                },
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\n{moderator_context}\n\n"
                        f"Proponent:\n{answers['proponent']}\n\n"
                        f"Opponent:\n{answers['opponent']}"
                    ),
                },
            ],
        )
        calls.append(moderator_call)
        rounds.append(
            {
                "round": round_index + 1,
                "proponent": answers["proponent"],
                "proponent_answer": extract_answer(answers["proponent"], task),
                "opponent": answers["opponent"],
                "opponent_answer": extract_answer(answers["opponent"], task),
                "moderator": moderator_call["output"],
                "moderator_answer": extract_answer(moderator_call["output"], task),
                "calls": calls,
            }
        )
        previous = answers
    return rounds


def run_controller(runner, question, documents, notes, raw_notes_rounds, task):
    controller_calls = []
    selected_round = len(raw_notes_rounds)
    action = "VERIFY"
    moderator_history = []

    for round_data in raw_notes_rounds:
        moderator_history.append(round_data["moderator_answer"])
        remaining = len(raw_notes_rounds) - round_data["round"]
        call = runner.generate(
            f"controller_round_{round_data['round']}",
            [
                {
                    "role": "system",
                    "content": (
                        "Control a response debate. Return strict JSON with keys action, "
                        "answer_supported, unresolved_conflict, stable, and reason. Action must "
                        "be STOP, CONTINUE, or VERIFY. STOP only when both agents agree, the "
                        "moderator answer is supported by cited documents, and no high-risk "
                        "conflict remains. CONTINUE only if another round can resolve a reasoning "
                        "disagreement. Use VERIFY for unsupported consensus, instability, or the "
                        "last unresolved round."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\nEvidence notes:\n{notes}\n\n"
                        f"Round: {round_data['round']}\nRemaining rounds: {remaining}\n"
                        f"Moderator history: {moderator_history}\n"
                        f"Proponent answer: {round_data['proponent']}\n\n"
                        f"Opponent answer: {round_data['opponent']}\n\n"
                        f"Moderator: {round_data['moderator']}"
                    ),
                },
            ],
        )
        controller_calls.append(call)
        decision = parse_json_object(call["output"])
        proposed_action = str(decision.get("action", "VERIFY")).upper()
        if task == "strategyqa":
            agents_agree = (
                round_data["proponent_answer"] != "Unknown"
                and round_data["proponent_answer"] == round_data["opponent_answer"]
            )
        else:
            agents_agree = (
                normalize_hotpot_text(round_data["proponent_answer"])
                and normalize_hotpot_text(round_data["proponent_answer"])
                == normalize_hotpot_text(round_data["opponent_answer"])
            )
        supported = decision.get("answer_supported") is True

        if proposed_action == "STOP" and agents_agree and supported:
            action = "STOP"
            selected_round = round_data["round"]
            break
        if proposed_action == "CONTINUE" and remaining > 0:
            action = "CONTINUE"
            continue
        action = "VERIFY"
        selected_round = round_data["round"]
        break

    selected = raw_notes_rounds[selected_round - 1]
    initial_answer = raw_notes_rounds[0]["moderator_answer"]
    selected_answer = selected["moderator_answer"]
    verifier_call = None
    final_answer = selected_answer
    if action == "VERIFY" or selected_answer != initial_answer:
        if task == "strategyqa":
            verifier_system = (
                "Verify a yes/no answer against the raw documents. Return strict JSON "
                'with keys "answer" (Yes or No), "supported" (boolean), '
                '"supporting_doc_ids" (list), and "reason". Compare the initial and '
                "current answers. Select an answer only because it is better supported, "
                "not because it is newer or appears later in the debate. A cited factual "
                "premise plus an explicit, ordinary commonsense inference counts as "
                "support; the document need not state the final Yes/No verbatim."
            )
        else:
            verifier_system = (
                "Verify an open-answer multi-hop prediction against the raw documents. Return "
                'strict JSON with keys "answer" (one concise span), "supported" (boolean), '
                '"supporting_doc_ids" (list), and "reason". Compare the initial and current '
                "answers and require evidence for every essential hop. Resolve entity aliases "
                "and return the shortest sufficient answer span. Prefer the canonical full "
                "entity name when the evidence supplies one, and do not append a unit already "
                "specified in the question. Select an answer only because it is better "
                "supported, not because it appears later."
            )
        verifier_call = runner.generate(
            "final_verifier",
            [
                {
                    "role": "system",
                    "content": verifier_system,
                },
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\nDocuments:\n{documents}\n\n"
                        f"Evidence notes:\n{notes}\n\nInitial answer: {initial_answer}\n"
                        f"Current answer: {selected_answer}\n\n"
                        f"Current moderator reasoning:\n{selected['moderator']}"
                    ),
                },
            ],
        )
        final_answer = extract_answer(verifier_call["output"], task)

    return {
        "selected_round": selected_round,
        "action": action,
        "initial_answer": initial_answer,
        "selected_answer": selected_answer,
        "pred": final_answer,
        "controller_calls": controller_calls,
        "verifier_call": verifier_call,
    }


def flatten_calls(value):
    if isinstance(value, dict):
        if {"label", "total_tokens", "latency_seconds"} <= value.keys():
            yield value
        else:
            for nested in value.values():
                yield from flatten_calls(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from flatten_calls(nested)


def usage_summary(calls):
    calls = list(calls)
    return {
        "calls": len(calls),
        "prompt_tokens": sum(call["prompt_tokens"] for call in calls),
        "completion_tokens": sum(call["completion_tokens"] for call in calls),
        "total_tokens": sum(call["total_tokens"] for call in calls),
        "latency_seconds": sum(call["latency_seconds"] for call in calls),
    }


def controller_counterfactual_usage(notes_call, raw_notes_rounds, controller):
    calls = [notes_call]
    for round_data in raw_notes_rounds[: controller["selected_round"]]:
        calls.extend(round_data["calls"])
    calls.extend(controller["controller_calls"])
    if controller["verifier_call"]:
        calls.append(controller["verifier_call"])
    return usage_summary(calls)


def run_item(
    runner,
    item,
    max_rounds,
    task="strategyqa",
    augment_gold_facts=False,
    oracle_evidence=None,
):
    question = item["question"]
    gold_answers = [str(answer) for answer in item.get("golden_answers", [])]
    gold = (
        normalize_yes_no(gold_answers[0] if gold_answers else "")
        if task == "strategyqa"
        else normalize_open_answer(gold_answers[0] if gold_answers else "")
    )
    query_pool = item.get("output", {}).get("QueryStage_QueryPool", {})
    if not query_pool:
        raise ValueError(f"Missing QueryStage_QueryPool for {item.get('id')}")
    metadata = item.get("metadata") or {}
    gold_facts = metadata.get("facts", []) if augment_gold_facts else []
    oracle_row = (oracle_evidence or {}).get(item.get("id"), {})
    oracle_passages = oracle_row.get("passages", [])
    documents = format_documents(
        query_pool,
        gold_facts=gold_facts,
        oracle_passages=oracle_passages,
    )

    notes_call = evidence_notes(runner, question, documents, task)
    notes = notes_call["output"]
    raw_rounds = run_fixed_debate(
        runner, question, documents, notes, max_rounds, variant="raw", task=task
    )
    raw_notes_rounds = run_fixed_debate(
        runner,
        question,
        documents,
        notes,
        max_rounds,
        variant="raw_notes",
        task=task,
    )
    controller = run_controller(
        runner, question, documents, notes, raw_notes_rounds, task
    )

    raw_pred = raw_rounds[-1]["moderator_answer"]
    raw_notes_pred = raw_notes_rounds[-1]["moderator_answer"]
    raw_scores = answer_scores(raw_pred, gold_answers, task)
    raw_notes_scores = answer_scores(raw_notes_pred, gold_answers, task)
    controlled_scores = answer_scores(controller["pred"], gold_answers, task)
    raw_initial_scores = answer_scores(
        raw_rounds[0]["moderator_answer"], gold_answers, task
    )
    raw_notes_initial_scores = answer_scores(
        raw_notes_rounds[0]["moderator_answer"], gold_answers, task
    )
    result = {
        "id": item.get("id"),
        "question": question,
        "gold": gold,
        "gold_answers": gold_answers,
        "source_query_count": len(query_pool),
        "gold_facts_augmented": bool(gold_facts),
        "gold_fact_count": len(gold_facts),
        "oracle_passages_augmented": bool(oracle_passages),
        "oracle_passage_count": len(oracle_passages),
        "evidence_notes": notes,
        "evidence_notes_call": notes_call,
        "raw_fixed3": {
            "pred": raw_pred,
            "correct": bool(raw_scores["em"]),
            **raw_scores,
            "initial_answer": raw_rounds[0]["moderator_answer"],
            "initial_em": raw_initial_scores["em"],
            "rounds": raw_rounds,
            "usage": usage_summary(flatten_calls(raw_rounds)),
        },
        "raw_notes_fixed3": {
            "pred": raw_notes_pred,
            "correct": bool(raw_notes_scores["em"]),
            **raw_notes_scores,
            "initial_answer": raw_notes_rounds[0]["moderator_answer"],
            "initial_em": raw_notes_initial_scores["em"],
            "rounds": raw_notes_rounds,
            "usage": usage_summary(
                [notes_call, *list(flatten_calls(raw_notes_rounds))]
            ),
        },
        "controlled": {
            **controller,
            "correct": bool(controlled_scores["em"]),
            **controlled_scores,
            "initial_em": raw_notes_initial_scores["em"],
            "usage": controller_counterfactual_usage(
                notes_call, raw_notes_rounds, controller
            ),
        },
    }
    return result


def summarize(results):
    variants = ("raw_fixed3", "raw_notes_fixed3", "controlled")
    summary = {"samples": len(results), "variants": {}}
    for variant in variants:
        rows = [row[variant] for row in results]
        correct = sum(row["correct"] for row in rows)
        initial_correct_final_wrong = sum(
            row.get(
                "initial_em",
                float(row.get("initial_answer") == results[index]["gold"]),
            )
            == 1.0
            and not row["correct"]
            for index, row in enumerate(rows)
        )
        initial_wrong_final_correct = sum(
            row.get(
                "initial_em",
                float(row.get("initial_answer") == results[index]["gold"]),
            )
            == 0.0
            and row["correct"]
            for index, row in enumerate(rows)
        )
        exact_match = sum(row.get("em", float(row["correct"])) for row in rows)
        f1 = sum(row.get("f1", float(row["correct"])) for row in rows)
        usage = {
            key: sum(row["usage"][key] for row in rows)
            for key in (
                "calls",
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
                "latency_seconds",
            )
        }
        summary["variants"][variant] = {
            "correct": correct,
            "accuracy": correct / len(rows) if rows else 0.0,
            "exact_match": exact_match / len(rows) if rows else 0.0,
            "f1": f1 / len(rows) if rows else 0.0,
            "initial_correct_final_wrong": initial_correct_final_wrong,
            "initial_wrong_final_correct": initial_wrong_final_correct,
            **usage,
            "avg_calls": usage["calls"] / len(rows) if rows else 0.0,
            "avg_total_tokens": usage["total_tokens"] / len(rows) if rows else 0.0,
            "avg_latency_seconds": (
                usage["latency_seconds"] / len(rows) if rows else 0.0
            ),
        }
    summary["controlled_actions"] = {
        action: sum(row["controlled"]["action"] == action for row in results)
        for action in ("STOP", "CONTINUE", "VERIFY")
    }
    summary["controlled_rounds"] = {
        str(round_index): sum(
            row["controlled"]["selected_round"] == round_index for row in results
        )
        for round_index in range(1, 4)
    }
    return summary


def main():
    args = parse_args()
    input_path = args.input.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    results_path = output_dir / "results.json"
    summary_path = output_dir / "summary.json"
    manifest_path = output_dir / "manifest.json"

    source = load_json(input_path)
    oracle_evidence_path = (
        args.oracle_evidence_map.resolve() if args.oracle_evidence_map else None
    )
    oracle_bundle = load_json(oracle_evidence_path) if oracle_evidence_path else {}
    oracle_evidence = oracle_bundle.get("evidence", {})
    if args.oracle_eligible_only:
        if not oracle_evidence:
            raise ValueError("--oracle-eligible-only requires --oracle-evidence-map")
        source = [
            item
            for item in source
            if oracle_evidence.get(item.get("id"), {}).get("complete_title_match")
            and (
                oracle_evidence.get(item.get("id"), {}).get("answer_in_passages")
                or str(item.get("golden_answers", [""])[0]).casefold()
                in {"yes", "no"}
            )
        ]
    selected = source[args.sample_offset : args.sample_offset + args.sample_num]
    if len(selected) != args.sample_num:
        raise ValueError(
            f"Requested {args.sample_num} samples at offset {args.sample_offset}, "
            f"but only {len(selected)} are available"
        )
    existing = load_json(results_path) if results_path.exists() else []
    completed_ids = {row["id"] for row in existing}

    manifest = {
        "created_or_updated_utc": datetime.now(timezone.utc).isoformat(),
        "input": str(input_path),
        "input_sha256": file_sha256(input_path),
        "sample_num": args.sample_num,
        "sample_offset": args.sample_offset,
        "sample_ids": [item.get("id") for item in selected],
        "model": args.model,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "max_rounds": args.max_rounds,
        "task": args.task,
        "augment_gold_facts": args.augment_gold_facts,
        "oracle_evidence_map": (
            str(oracle_evidence_path) if oracle_evidence_path else None
        ),
        "oracle_evidence_sha256": (
            file_sha256(oracle_evidence_path) if oracle_evidence_path else None
        ),
        "oracle_eligible_only": args.oracle_eligible_only,
        "evidence_condition": (
            "wiki18_title_matched_enrichment" if oracle_evidence_path else "cached_retrieval"
        ),
        "variants": ["raw_fixed3", "raw_notes_fixed3", "controlled"],
    }
    write_json(manifest_path, manifest)

    pending = [
        (index, item)
        for index, item in enumerate(selected, start=1)
        if item.get("id") not in completed_ids
    ]
    for index, item in enumerate(selected, start=1):
        if item.get("id") in completed_ids:
            print(
                f"skip {index}/{len(selected)} id={item.get('id')} already complete",
                flush=True,
            )

    def execute(index, item):
        print(f"start {index}/{len(selected)} id={item.get('id')}", flush=True)
        runner = DeepSeekRunner(args)
        result = run_item(
            runner,
            item,
            args.max_rounds,
            task=args.task,
            augment_gold_facts=args.augment_gold_facts,
            oracle_evidence=oracle_evidence,
        )
        return index, result

    order = {item.get("id"): index for index, item in enumerate(selected)}
    failures = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        futures = {
            executor.submit(execute, index, item): (index, item)
            for index, item in pending
        }
        for future in as_completed(futures):
            index, item = futures[future]
            try:
                _, result = future.result()
            except Exception as error:
                failures.append((item.get("id"), type(error).__name__, str(error)))
                print(
                    f"failed {index}/{len(selected)} id={item.get('id')} "
                    f"error={type(error).__name__}: {error}",
                    flush=True,
                )
                for pending_future in futures:
                    pending_future.cancel()
                break

            existing.append(result)
            existing.sort(key=lambda row: order.get(row.get("id"), len(order)))
            write_json(results_path, existing)
            current_summary = summarize(existing)
            write_json(summary_path, current_summary)
            print(
                f"done {index}/{len(selected)} id={item.get('id')} "
                f"raw={result['raw_fixed3']['pred']} "
                f"raw_notes={result['raw_notes_fixed3']['pred']} "
                f"controlled={result['controlled']['pred']} "
                f"gold={result['gold']} action={result['controlled']['action']} "
                f"round={result['controlled']['selected_round']}",
                flush=True,
            )

    if failures:
        write_json(
            output_dir / "failures.json",
            [
                {"id": item_id, "error_type": error_type, "error": message}
                for item_id, error_type, message in failures
            ],
        )
        raise RuntimeError(f"Experiment stopped after failure: {failures[0]}")

    final_summary = summarize(existing)
    write_json(summary_path, final_summary)
    print(json.dumps(final_summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
