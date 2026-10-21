import json
import re
from pathlib import Path

from tqdm import tqdm

from .drag import DebateAugmentedRAG
from .response_control import (
    agents_agree,
    extract_answer,
    guarded_action,
    normalize_answer,
    parse_json_object,
)


class EvidenceControlledDRAG(DebateAugmentedRAG):
    """DRAG with auditable evidence notes and guarded response control."""

    def __init__(self, config, *args, retriever=None, **kwargs):
        cache_path = config["cached_query_pool_path"]
        self.cached_query_pools = None
        if cache_path:
            with Path(cache_path).resolve().open("r", encoding="utf-8") as file:
                rows = json.load(file)
            self.cached_query_pools = {
                row.get("id"): (row.get("output") or {}).get(
                    "QueryStage_QueryPool", {}
                )
                for row in rows
            }
            retriever = retriever or _CachedQueryPoolOnlyRetriever()
        super().__init__(config, *args, retriever=retriever, **kwargs)

    def run(self, dataset, do_eval=True):
        for item in tqdm(dataset, desc="Inference: "):
            self._reset_call_counts()
            if self.cached_query_pools is None:
                query_pool = self.query_stage_debate(item)
                item.update_output("Response_Used_Cached_Query_Pool", False)
            else:
                item_id = getattr(item, "id", None)
                query_pool = self.cached_query_pools.get(item_id)
                if not query_pool:
                    raise ValueError(
                        f"Cached QueryStage_QueryPool missing for sample {item_id}"
                    )
                item.update_output("Response_Used_Cached_Query_Pool", True)
            item.update_output("QueryStage_QueryPool", query_pool)
            self.answer_stage_debate(item, query_pool)
            self._save_call_counts(item)
        return self.evaluate(dataset, do_eval=do_eval)

    def answer_stage_debate(self, item, query_pool):
        self.agents_messages_answer_stage = {
            agent_name: [] for agent_name in self.agents_messages_answer_stage
        }
        documents = self._format_documents_with_ids(query_pool)
        notes = self._extract_evidence_notes(item, documents)
        mode = self.config["response_controller_mode"]

        if mode == "gated":
            self._evidence_gated_answer_update(item, documents, notes)
            return

        rounds = []
        controller_history = []
        selected_round = self.max_answer_debate_rounds
        action = "FIXED" if mode == "fixed" else "VERIFY"

        for round_index in range(self.max_answer_debate_rounds):
            round_data = self._run_answer_round(
                item,
                documents,
                notes,
                round_index,
            )
            rounds.append(round_data)
            selected_round = round_index + 1

            if mode == "fixed":
                continue

            agree = agents_agree(
                round_data["proponent_answer"],
                round_data["opponent_answer"],
                self.config["dataset_name"],
            )
            if mode == "agreement":
                if agree:
                    action = "STOP"
                    break
                action = "CONTINUE" if round_index + 1 < self.max_answer_debate_rounds else "STOP"
                continue

            remaining = self.max_answer_debate_rounds - round_index - 1
            decision, controller_call = self._controller_decision(
                item,
                notes,
                round_data,
                controller_history,
                remaining,
            )
            controller_history.append(round_data["moderator_answer"])
            item.update_output(
                f"Response_Controller_Round{round_index}_InputPrompt",
                controller_call["input"],
            )
            item.update_output(
                f"Response_Controller_Round{round_index}_Output",
                controller_call["output"],
            )
            item.update_output(
                f"Response_Controller_Round{round_index}_Decision", decision
            )
            action = guarded_action(decision, agree, remaining)
            if action != "CONTINUE":
                break

        selected = rounds[selected_round - 1]
        initial_answer = rounds[0]["moderator_answer"]
        final_answer = selected["moderator_answer"]
        verifier_used = False

        if (
            mode == "evidence"
            and not self.config["disable_response_verifier"]
            and (action == "VERIFY" or final_answer != initial_answer)
        ):
            final_answer = self._verify_answer(
                item,
                documents,
                notes,
                initial_answer,
                selected,
            )
            verifier_used = True

        item.update_output("Response_Control_Mode", mode)
        item.update_output("Response_Control_Action", action)
        item.update_output("Response_Selected_Round", selected_round)
        item.update_output("Response_Initial_Answer", initial_answer)
        item.update_output("Response_Verifier_Used", verifier_used)
        item.update_output("pred", final_answer)

    def _evidence_gated_answer_update(self, item, documents, notes):
        """Preserve the first moderator answer unless a short, auditable update clears the gate."""
        first_round = self._run_answer_round(item, documents, notes, 0)
        initial_answer = first_round["moderator_answer"]
        item.update_output("Response_Control_Mode", "gated")
        item.update_output("Response_Initial_Answer", initial_answer)
        item.update_output("Response_Verifier_Used", False)

        if agents_agree(
            first_round["proponent_answer"],
            first_round["opponent_answer"],
            self.config["dataset_name"],
        ):
            item.update_output("Response_Control_Action", "STOP_AGREEMENT")
            item.update_output("Response_Selected_Round", 1)
            item.update_output("Response_Hard_Case_Routed", False)
            item.update_output("Response_Gated_Update_Accepted", False)
            item.update_output("Response_Gated_Update_Reason", "first_round_agreement")
            item.update_output("pred", initial_answer)
            return

        # A single extra round is reserved for a genuine first-round disagreement.
        second_round = self._run_answer_round(item, documents, notes, 1)
        accepted, reason = self._accept_evidence_gated_update(
            initial_answer,
            second_round,
            documents,
        )
        final_answer = second_round["moderator_answer"] if accepted else initial_answer
        item.update_output("Response_Control_Action", "UPDATE" if accepted else "PRESERVE_INITIAL")
        item.update_output("Response_Selected_Round", 2 if accepted else 1)
        item.update_output("Response_Hard_Case_Routed", True)
        item.update_output("Response_Gated_Update_Accepted", accepted)
        item.update_output("Response_Gated_Update_Reason", reason)
        item.update_output("pred", final_answer)

    def _accept_evidence_gated_update(self, initial_answer, candidate_round, documents):
        candidate_answer = candidate_round["moderator_answer"]
        if normalize_answer(initial_answer, self.config["dataset_name"]) == normalize_answer(
            candidate_answer, self.config["dataset_name"]
        ):
            return False, "same_as_initial"
        if not agents_agree(
            candidate_round["proponent_answer"],
            candidate_round["opponent_answer"],
            self.config["dataset_name"],
        ):
            return False, "second_round_agents_disagree"

        moderator = parse_json_object(candidate_round["moderator"])
        if moderator.get("supported") is not True:
            return False, "moderator_did_not_confirm_support"
        if moderator.get("unresolved_conflict") is True:
            return False, "moderator_reports_unresolved_conflict"
        cited_ids = moderator.get("supporting_doc_ids")
        if not isinstance(cited_ids, list) or not cited_ids:
            return False, "missing_supporting_doc_ids"
        valid_ids = set(re.findall(r"\[(Q\d+-D\d+)\]", documents))
        if not all(isinstance(doc_id, str) and doc_id in valid_ids for doc_id in cited_ids):
            return False, "invalid_supporting_doc_ids"
        return True, "new_consensus_with_auditable_support"

    def _format_documents_with_ids(self, query_pool):
        sections = []
        for query_index, (query, documents) in enumerate(query_pool.items(), start=1):
            sections.append(f"Query Q{query_index}: {query}")
            for document_index, document in enumerate(documents, start=1):
                doc_id = f"Q{query_index}-D{document_index}"
                contents = str(document.get("contents", "")).strip()
                sections.append(f"[{doc_id}] {contents}")
        return "\n\n".join(sections)

    def _extract_evidence_notes(self, item, documents):
        messages = [
            {
                "role": "system",
                "content": (
                    "Extract auditable evidence for the question. Return strict JSON with "
                    'keys "candidate_answers", "supporting", "refuting", "missing", and '
                    '"conflicts". Supporting and refuting entries must contain claim, '
                    "doc_ids, quote, and inference. Cite only supplied document IDs, preserve "
                    "exact factual premises, and do not invent missing links. Do not replace "
                    "the raw documents or silently treat missing evidence as refutation."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {item.question}\n\nDocuments:\n{documents}",
            },
        ]
        input_prompt, output = self._generate_messages(messages)
        item.update_output("Response_Evidence_Notes_InputPrompt", input_prompt)
        item.update_output("Response_Evidence_Notes_Output", output)
        return output

    def _run_answer_round(self, item, documents, notes, round_index):
        answers = {}
        for agent_name in self.agents_messages_answer_stage:
            if round_index == 0:
                messages = [
                    self._controlled_agent_system(agent_name, documents, notes),
                    {"role": "user", "content": f"Question: {item.question}"},
                ]
                self.agents_messages_answer_stage[agent_name] = messages
            else:
                other_agents = {
                    name: history
                    for name, history in self.agents_messages_answer_stage.items()
                    if name != agent_name
                }
                self.agents_messages_answer_stage[agent_name].append(
                    self._answer_stage_debate_message(
                        other_agents, item.question, round_index
                    )
                )

            input_prompt, output = self._generate_messages(
                self.agents_messages_answer_stage[agent_name]
            )
            item.update_output(
                f"AnswerStage_{agent_name}_Round{round_index}_InputPrompt",
                input_prompt,
            )
            item.update_output(
                f"AnswerStage_{agent_name}_Round{round_index}_Output", output
            )
            self.agents_messages_answer_stage[agent_name].append(
                {"role": "assistant", "content": output}
            )
            answers[agent_name] = output

        proponent = next(
            output for name, output in answers.items() if "Proponent" in name
        )
        opponent = next(
            output for name, output in answers.items() if "Opponent" in name
        )
        moderator_messages = [
            {
                "role": "system",
                "content": self._moderator_system_prompt(),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {item.question}\n\nDocuments:\n{documents}\n\n"
                    f"Evidence notes:\n{notes}\n\nProponent:\n{proponent}\n\n"
                    f"Opponent:\n{opponent}"
                ),
            },
        ]
        input_prompt, moderator_output = self._generate_messages(moderator_messages)
        item.update_output(
            f"AnswerStage_Moderator_Round{round_index}_InputPrompt", input_prompt
        )
        item.update_output(
            f"AnswerStage_Moderator_Round{round_index}_Output", moderator_output
        )
        dataset_name = self.config["dataset_name"]
        return {
            "round": round_index + 1,
            "proponent": proponent,
            "opponent": opponent,
            "proponent_answer": extract_answer(proponent, dataset_name),
            "opponent_answer": extract_answer(opponent, dataset_name),
            "moderator": moderator_output,
            "moderator_answer": extract_answer(moderator_output, dataset_name),
        }

    def _controlled_agent_system(self, agent_name, documents, notes):
        if "Proponent" in agent_name:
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

        if self.config["dataset_name"] == "StrategyQA":
            ending = (
                "End with exactly 'The answer is: Yes.' or 'The answer is: No.'."
            )
        else:
            ending = (
                "End with exactly 'The answer is: <shortest sufficient answer span>.'"
            )
        return {"role": "system", "content": f"{instruction}\n{ending}\n\n{context}"}

    def _moderator_system_prompt(self):
        if self.config["dataset_name"] == "StrategyQA":
            answer_format = '"answer" (Yes or No)'
        else:
            answer_format = '"answer" (one shortest sufficient answer span)'
        return (
            "You are an evidence-grounded moderator. Return strict JSON with keys "
            f"{answer_format}, \"supported\" (boolean), \"supporting_doc_ids\" "
            '(list), "unresolved_conflict" (boolean), and "reason". The answer is '
            "supported only when cited documents cover every essential factual premise. "
            "Prefer supplied evidence over unsupported agent assertions."
        )

    def _controller_decision(
        self,
        item,
        notes,
        round_data,
        moderator_history,
        remaining,
    ):
        messages = [
            {
                "role": "system",
                "content": (
                    "Control a response debate. Return strict JSON with keys action, "
                    "answer_supported, unresolved_conflict, stable, and reason. Action must "
                    "be STOP, CONTINUE, or VERIFY. STOP only when both agents agree, the "
                    "moderator answer is supported by cited documents, and no high-risk "
                    "conflict remains. CONTINUE only when another reasoning round can resolve "
                    "the disagreement. Use VERIFY for unsupported consensus, instability, or "
                    "the last unresolved round."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {item.question}\n\nEvidence notes:\n{notes}\n\n"
                    f"Round: {round_data['round']}\nRemaining rounds: {remaining}\n"
                    f"Moderator history: {moderator_history}\n"
                    f"Proponent: {round_data['proponent']}\n\n"
                    f"Opponent: {round_data['opponent']}\n\n"
                    f"Moderator: {round_data['moderator']}"
                ),
            },
        ]
        input_prompt, output = self._generate_messages(messages)
        decision = parse_json_object(output)
        return decision, {"input": input_prompt, "output": output}

    def _verify_answer(
        self,
        item,
        documents,
        notes,
        initial_answer,
        selected,
    ):
        if self.config["dataset_name"] == "StrategyQA":
            answer_format = '"answer" (Yes or No)'
        else:
            answer_format = '"answer" (one shortest sufficient answer span)'
        messages = [
            {
                "role": "system",
                "content": (
                    "Verify an answer against the raw documents. Return strict JSON with keys "
                    f"{answer_format}, \"supported\" (boolean), \"supporting_doc_ids\" "
                    '(list), "unresolved" (boolean), and "reason". Compare the initial and '
                    "current answers. Select an answer only because it is better supported, "
                    "not because it is newer. Do not invent a relation absent from the raw "
                    "documents."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {item.question}\n\nDocuments:\n{documents}\n\n"
                    f"Evidence notes:\n{notes}\n\nInitial answer: {initial_answer}\n"
                    f"Current answer: {selected['moderator_answer']}\n\n"
                    f"Current moderator reasoning:\n{selected['moderator']}"
                ),
            },
        ]
        input_prompt, output = self._generate_messages(messages)
        item.update_output("Response_Verifier_InputPrompt", input_prompt)
        item.update_output("Response_Verifier_Output", output)
        return extract_answer(output, self.config["dataset_name"])


class _CachedQueryPoolOnlyRetriever:
    def _save_cache(self):
        return None

    def search(self, query):
        raise RuntimeError(
            "Live retrieval is disabled when cached_query_pool_path is configured"
        )
