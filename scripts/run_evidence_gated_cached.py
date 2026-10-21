"""Small paired API validation for the evidence-gated response update policy.

This runner intentionally avoids FlashRAG so cached response experiments can run
when the local retrieval stack is unavailable. It reuses a saved DRAG QueryPool
and executes one shared first round for both Fixed-1 and the gated policy.
"""

import argparse
import importlib.machinery
import json
import os
import re
import sys
import time
import types
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / (
    "output/deepseek-chat/DRAG/"
    "StrategyQA_2026_07_07_17_05_DRAG/intermediate_data.json"
)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--sample-num", type=int, default=20)
    parser.add_argument("--sample-offset", type=int, default=0)
    parser.add_argument(
        "--concise-json",
        action="store_true",
        help="Use short structured answers to avoid truncation-driven false disagreement.",
    )
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--backend", choices=("deepseek", "hf"), default="deepseek")
    parser.add_argument(
        "--model-path",
        type=Path,
        default=PROJECT_ROOT / "models/Llama-3.1-8B-Instruct",
        help="Local Hugging Face model path when --backend hf is selected.",
    )
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--retry-limit", type=int, default=4)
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


def extract_answer(value):
    text = str(value or "").strip()
    parsed = parse_json_object(text)
    if parsed:
        text = str(parsed.get("answer", text))
    matches = re.findall(r"\b(yes|no)\b", text, flags=re.IGNORECASE)
    return matches[-1].capitalize() if matches else "Unknown"


def format_documents(query_pool):
    sections = []
    for query_index, (query, documents) in enumerate(query_pool.items(), start=1):
        sections.append(f"Query Q{query_index}: {query}")
        for document_index, document in enumerate(documents, start=1):
            doc_id = f"Q{query_index}-D{document_index}"
            sections.append(f"[{doc_id}] {str(document.get('contents', '')).strip()}")
    return "\n\n".join(sections)


class Runner:
    def __init__(self, client, model, max_tokens, retry_limit):
        self.client = client
        self.model = model
        self.max_tokens = max_tokens
        self.retry_limit = retry_limit

    def generate(self, label, messages):
        for attempt in range(1, self.retry_limit + 1):
            started = time.perf_counter()
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.0,
                    max_tokens=self.max_tokens,
                )
                usage = response.usage
                return {
                    "label": label,
                    "output": response.choices[0].message.content,
                    "prompt_tokens": int(usage.prompt_tokens or 0),
                    "completion_tokens": int(usage.completion_tokens or 0),
                    "total_tokens": int(usage.total_tokens or 0),
                    "latency_seconds": time.perf_counter() - started,
                    "attempt": attempt,
                }
            except Exception as error:
                if attempt == self.retry_limit:
                    raise RuntimeError(f"{label} failed after {attempt} attempts") from error
                time.sleep(min(2 ** (attempt - 1), 8))


def install_sklearn_import_shim():
    """Allow generation-only Transformers imports in an environment with a broken sklearn wheel."""
    try:
        import sklearn  # noqa: F401
    except Exception:
        sklearn = types.ModuleType("sklearn")
        metrics = types.ModuleType("sklearn.metrics")
        sklearn.__spec__ = importlib.machinery.ModuleSpec("sklearn", loader=None)
        metrics.__spec__ = importlib.machinery.ModuleSpec("sklearn.metrics", loader=None)
        metrics.roc_curve = lambda *args, **kwargs: (_ for _ in ()).throw(
            RuntimeError("scikit-learn is unavailable")
        )
        sklearn.metrics = metrics
        sys.modules["sklearn"] = sklearn
        sys.modules["sklearn.metrics"] = metrics


class HFRunner:
    def __init__(self, model_path, max_tokens):
        install_sklearn_import_shim()
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.max_tokens = max_tokens
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        model_kwargs = {"torch_dtype": dtype, "low_cpu_mem_usage": True}
        if torch.cuda.is_available():
            model_kwargs["device_map"] = "auto"
        self.model = AutoModelForCausalLM.from_pretrained(model_path, **model_kwargs)
        self.model.eval()
        self.device = next(self.model.parameters()).device

    def generate(self, label, messages):
        started = time.perf_counter()
        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        with self.torch.inference_mode():
            generated = self.model.generate(
                **inputs,
                do_sample=False,
                max_new_tokens=self.max_tokens,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        prompt_tokens = int(inputs.input_ids.shape[1])
        completion_ids = generated[0, prompt_tokens:]
        output = self.tokenizer.decode(completion_ids, skip_special_tokens=True)
        return {
            "label": label,
            "output": output,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": int(completion_ids.shape[0]),
            "total_tokens": int(generated.shape[1]),
            "latency_seconds": time.perf_counter() - started,
            "attempt": 1,
        }


def evidence_notes(runner, question, documents, concise_json=False):
    if concise_json:
        instruction = (
            "Return only strict JSON with keys supporting, refuting, missing, and conflicts. "
            "Each support or refute item must have doc_ids and an exact quote copied from the "
            "documents. Missing evidence is not refuting evidence. Do not explain outside JSON."
        )
    else:
        instruction = (
            "Extract auditable evidence for the question. Return strict JSON with "
            'keys "candidate_answers", "supporting", "refuting", "missing", and '
            '"conflicts". Supporting and refuting entries must contain claim, '
            "doc_ids, quote, and inference. Cite only supplied document IDs, preserve "
            "exact factual premises, and do not invent missing links. Do not replace "
            "the raw documents or silently treat missing evidence as refutation."
        )
    return runner.generate(
        "evidence_notes",
        [
            {
                "role": "system",
                "content": instruction,
            },
            {"role": "user", "content": f"Question: {question}\n\nDocuments:\n{documents}"},
        ],
    )


def agent_system(role, documents, notes, concise_json=False):
    if role == "proponent":
        instruction = (
            "You are an evidence-grounded QA debater. Use the supplied raw documents and "
            "evidence notes, cite document IDs for factual claims, and do not treat "
            "missing evidence as proof of a negative answer."
        )
        context = f"Documents:\n{documents}\n\nEvidence notes:\n{notes}"
    else:
        instruction = (
            "You are an independent critical QA debater. Check the proposed reasoning for "
            "entity confusion, missing links, and unsupported conclusions. Use reliable "
            "knowledge, but distinguish it from supplied evidence."
        )
        context = "No retrieved documents are supplied to this independent agent."
    ending = (
        "Return only strict JSON with keys answer (Yes or No), supporting_doc_ids "
        "(a list), and missing_premises (a list). Put answer first. Do not include prose."
        if concise_json
        else "End with exactly 'The answer is: Yes.' or 'The answer is: No.'."
    )
    return {
        "role": "system",
        "content": f"{instruction}\n{ending}\n\n{context}",
    }


def moderator_messages(question, documents, notes, proponent, opponent, concise_json=False):
    if concise_json:
        instruction = (
            "Return only strict JSON with keys answer (Yes or No), status "
            "(SUPPORTED or INSUFFICIENT), supported (boolean), supporting_doc_ids (list), "
            "unresolved_conflict (boolean), and missing_premises (list). Put answer first. "
            "Never treat missing evidence as evidence for No. Use INSUFFICIENT when essential "
            "premises are not covered, even though the task still requires an answer."
        )
    else:
        instruction = (
            "You are an evidence-grounded moderator. Return strict JSON with keys "
            '"answer" (Yes or No), "supported" (boolean), "supporting_doc_ids" '
            '(list), "unresolved_conflict" (boolean), and "reason". The answer is '
            "supported only when cited documents cover every essential factual premise. "
            "Prefer supplied evidence over unsupported agent assertions."
        )
    return [
        {
            "role": "system",
            "content": instruction,
        },
        {
            "role": "user",
            "content": (
                f"Question: {question}\n\nDocuments:\n{documents}\n\nEvidence notes:\n{notes}\n\n"
                f"Proponent:\n{proponent}\n\nOpponent:\n{opponent}"
            ),
        },
    ]


def run_round(runner, question, documents, notes, histories, round_index, concise_json=False):
    answers = {}
    for role in ("proponent", "opponent"):
        if round_index == 0:
            messages = [agent_system(role, documents, notes, concise_json), {"role": "user", "content": f"Question: {question}"}]
        else:
            other = "opponent" if role == "proponent" else "proponent"
            previous = histories[role]
            messages = [
                agent_system(role, documents, notes, concise_json),
                {"role": "user", "content": f"Question: {question}"},
                {"role": "assistant", "content": previous},
                {
                    "role": "user",
                    "content": (
                        "Revise only when the other answer supplies a valid cited fact. Keep the "
                        "required output format.\n"
                        f"Question: {question}\nOther agent response:\n{histories[other]}"
                    ),
                },
            ]
        answers[role] = runner.generate(f"{role}_round_{round_index + 1}", messages)
    moderator = runner.generate(
        f"moderator_round_{round_index + 1}",
        moderator_messages(question, documents, notes, answers["proponent"]["output"], answers["opponent"]["output"], concise_json),
    )
    return {
        "round": round_index + 1,
        "proponent": answers["proponent"],
        "opponent": answers["opponent"],
        "moderator": moderator,
        "proponent_answer": extract_answer(answers["proponent"]["output"]),
        "opponent_answer": extract_answer(answers["opponent"]["output"]),
        "moderator_answer": extract_answer(moderator["output"]),
    }


def agrees(round_data):
    return round_data["proponent_answer"] != "Unknown" and round_data["proponent_answer"] == round_data["opponent_answer"]


def update_gate(initial_answer, candidate, documents):
    if candidate["moderator_answer"] == initial_answer:
        return False, "same_as_initial"
    if not agrees(candidate):
        return False, "second_round_agents_disagree"
    moderator = parse_json_object(candidate["moderator"]["output"])
    if moderator.get("supported") is not True:
        return False, "moderator_did_not_confirm_support"
    if moderator.get("unresolved_conflict") is True:
        return False, "moderator_reports_unresolved_conflict"
    cited_ids = moderator.get("supporting_doc_ids")
    valid_ids = set(re.findall(r"\[(Q\d+-D\d+)\]", documents))
    if not isinstance(cited_ids, list) or not cited_ids:
        return False, "missing_supporting_doc_ids"
    if not all(isinstance(doc_id, str) and doc_id in valid_ids for doc_id in cited_ids):
        return False, "invalid_supporting_doc_ids"
    return True, "new_consensus_with_auditable_support"


def usage(calls):
    return {
        key: sum(call[key] for call in calls)
        for key in ("prompt_tokens", "completion_tokens", "total_tokens", "latency_seconds")
    } | {"calls": len(calls)}


def score(prediction, gold):
    return float(extract_answer(prediction) == extract_answer(gold))


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def main():
    args = parse_args()
    with args.input.resolve().open(encoding="utf-8") as file:
        source = json.load(file)
    items = source[args.sample_offset : args.sample_offset + args.sample_num]
    if len(items) != args.sample_num:
        raise ValueError("Cached source has fewer samples than requested")
    if args.backend == "deepseek":
        load_dotenv(PROJECT_ROOT / ".env")
        api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("DEEPSEEK_API_KEY or OPENAI_API_KEY is required")
        runner = Runner(
            OpenAI(api_key=api_key, base_url="https://api.deepseek.com"),
            args.model,
            args.max_tokens,
            args.retry_limit,
        )
    else:
        runner = HFRunner(args.model_path.resolve(), args.max_tokens)
    results = []
    for index, item in enumerate(items, start=1):
        query_pool = (item.get("output") or {}).get("QueryStage_QueryPool")
        if not query_pool:
            raise ValueError(f"Missing QueryStage_QueryPool for {item.get('id')}")
        question = item["question"]
        documents = format_documents(query_pool)
        notes = evidence_notes(runner, question, documents, args.concise_json)
        first = run_round(runner, question, documents, notes["output"], {}, 0, args.concise_json)
        all_calls = [notes, first["proponent"], first["opponent"], first["moderator"]]
        gated_prediction = first["moderator_answer"]
        action = "STOP_AGREEMENT"
        accepted = False
        reason = "first_round_agreement"
        second = None
        if not agrees(first):
            second = run_round(
                runner,
                question,
                documents,
                notes["output"],
                {"proponent": first["proponent"]["output"], "opponent": first["opponent"]["output"]},
                1,
                args.concise_json,
            )
            all_calls.extend([second["proponent"], second["opponent"], second["moderator"]])
            accepted, reason = update_gate(first["moderator_answer"], second, documents)
            action = "UPDATE" if accepted else "PRESERVE_INITIAL"
            if accepted:
                gated_prediction = second["moderator_answer"]
        gold = (item.get("golden_answers") or [""])[0]
        result = {
            "id": item.get("id"),
            "question": question,
            "gold": gold,
            "fixed1_pred": first["moderator_answer"],
            "gated_pred": gated_prediction,
            "fixed1_correct": score(first["moderator_answer"], gold),
            "gated_correct": score(gated_prediction, gold),
            "action": action,
            "hard_case_routed": second is not None,
            "update_accepted": accepted,
            "reason": reason,
            "usage": usage(all_calls),
            "evidence_notes": notes,
            "first_round": first,
            "second_round": second,
        }
        results.append(result)
        print(f"[{index}/{len(items)}] {result['id']} {action} fixed1={result['fixed1_correct']:.0f} gated={result['gated_correct']:.0f}", flush=True)

    n = len(results)
    totals = {key: sum(row["usage"][key] for row in results) for key in results[0]["usage"]}
    summary = {
        "samples": n,
        "fixed1_accuracy": sum(row["fixed1_correct"] for row in results) / n,
        "gated_accuracy": sum(row["gated_correct"] for row in results) / n,
        "avg_calls": totals["calls"] / n,
        "avg_total_tokens": totals["total_tokens"] / n,
        "hard_case_routed": sum(row["hard_case_routed"] for row in results),
        "updates_accepted": sum(row["update_accepted"] for row in results),
        "fixed1_correct_gated_wrong": sum(row["fixed1_correct"] and not row["gated_correct"] for row in results),
        "fixed1_wrong_gated_correct": sum(not row["fixed1_correct"] and row["gated_correct"] for row in results),
        "sample_ids": [row["id"] for row in results],
        "sample_offset": args.sample_offset,
        "concise_json": args.concise_json,
        "backend": args.backend,
        "model": str(args.model_path.resolve()) if args.backend == "hf" else args.model,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.output_dir / "results.json", results)
    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
