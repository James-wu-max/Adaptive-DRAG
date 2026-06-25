import json
import re

from tqdm import tqdm

from .drag import DebateAugmentedRAG


class AdaptiveDebateAugmentedRAG(DebateAugmentedRAG):
    """DRAG with conservative routing, evidence compression, and debate early stop."""

    def run(self, dataset, do_eval=True):
        for item in tqdm(dataset, desc="Inference: "):
            self._reset_call_counts()

            route = self._route_question(item)
            if route["need_retrieval_debate"]:
                query_pool = self.query_stage_debate(item)
            else:
                query_pool = {item.question.strip(): self._search(item.question)}
            item.update_output("QueryStage_QueryPool", query_pool)

            evidence_notes = self._extract_evidence(item, query_pool)
            initial_answer = self._generate_initial_answer(item, evidence_notes)
            judge = self._judge_initial_answer(item, evidence_notes, initial_answer)

            if not judge["need_response_debate"]:
                item.update_output("pred", self._extract_final_answer(initial_answer))
                item.update_output("Adaptive_Debate_Rounds", 0)
                item.update_output("Adaptive_Early_Stop", True)
            else:
                self._adaptive_answer_stage_debate(item, evidence_notes)

            item.update_output("LLM_Call_Count", self.llm_call_count)
            item.update_output("Retriever_Call_Count", self.retriever_call_count)

        self.evaluate(dataset, do_eval=do_eval)

    def _route_question(self, item):
        messages = [
            {
                "role": "system",
                "content": (
                    "Classify the question for retrieval-augmented QA. Return strict JSON with "
                    'keys "complexity", "need_retrieval_debate", and "need_response_debate". '
                    'complexity must be one of "single-hop", "multi-hop", or "uncertain". '
                    "Use false only for an obviously simple single-hop question. For multi-hop "
                    "or uncertain questions, both debate flags must be true."
                ),
            },
            {"role": "user", "content": f"Question: {item.question}"},
        ]
        input_prompt, output = self._generate_messages(messages)
        route = self._parse_decision(
            output,
            {
                "complexity": "uncertain",
                "need_retrieval_debate": True,
                "need_response_debate": True,
            },
        )
        if route["complexity"] not in {"single-hop", "multi-hop", "uncertain"}:
            route["complexity"] = "uncertain"
        if route["complexity"] != "single-hop":
            route["need_retrieval_debate"] = True
            route["need_response_debate"] = True

        item.update_output("Adaptive_Router_InputPrompt", input_prompt)
        item.update_output("Adaptive_Router_Output", output)
        item.update_output("Adaptive_Router_Decision", route)
        return route

    def _extract_evidence(self, item, query_pool):
        messages = [
            {
                "role": "system",
                "content": (
                    "Extract compact evidence for answering the question. Separate supporting "
                    "evidence, conflicting evidence, and missing information. Do not answer the "
                    "question. Keep only facts relevant to deciding the final answer."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {item.question}\n{self.format_query_pool(query_pool)}",
            },
        ]
        input_prompt, output = self._generate_messages(messages)
        item.update_output("Adaptive_Evidence_InputPrompt", input_prompt)
        item.update_output("Adaptive_Evidence_Notes", output)
        return output

    def _generate_initial_answer(self, item, evidence_notes):
        if self.config["dataset_name"] == "StrategyQA":
            answer_instruction = (
                "Choose Yes or No. Explain briefly and end with 'The answer is: Yes.' or "
                "'The answer is: No.'."
            )
        else:
            answer_instruction = "Explain briefly and end with 'The answer is: answer.'."
        messages = [
            {
                "role": "system",
                "content": (
                    "Use the evidence notes when they contain relevant facts. If the notes "
                    "explicitly say the needed information is missing, use reliable general "
                    "knowledge instead of defaulting to No. Lack of retrieved evidence is not "
                    f"evidence that a claim is false. {answer_instruction}"
                ),
            },
            {
                "role": "user",
                "content": f"Question: {item.question}\nEvidence notes:\n{evidence_notes}",
            },
        ]
        input_prompt, output = self._generate_messages(messages)
        item.update_output("Adaptive_InitialAnswer_InputPrompt", input_prompt)
        item.update_output("Adaptive_InitialAnswer_Output", output)
        return output

    def _judge_initial_answer(self, item, evidence_notes, initial_answer):
        messages = [
            {
                "role": "system",
                "content": (
                    "Judge whether the proposed answer is adequately supported. Return strict "
                    'JSON with boolean keys "answer_supported", "evidence_conflict", and '
                    '"need_response_debate". Set need_response_debate to true if evidence is '
                    "missing, conflicting, or the answer is not clearly supported."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {item.question}\nEvidence notes:\n{evidence_notes}\n"
                    f"Proposed answer:\n{initial_answer}"
                ),
            },
        ]
        input_prompt, output = self._generate_messages(messages)
        decision = self._parse_decision(
            output,
            {
                "answer_supported": False,
                "evidence_conflict": True,
                "need_response_debate": True,
            },
        )
        item.update_output("Adaptive_Judge_InputPrompt", input_prompt)
        item.update_output("Adaptive_Judge_Output", output)
        item.update_output("Adaptive_Judge_Decision", decision)
        return decision

    def _adaptive_answer_stage_debate(self, item, evidence_notes):
        self.agents_messages_answer_stage = {
            agent_name: [] for agent_name in self.agents_messages_answer_stage
        }

        for round_index in range(self.max_answer_debate_rounds):
            round_answers = []
            for agent_name in self.agents_messages_answer_stage:
                if round_index == 0:
                    self.agents_messages_answer_stage[agent_name] = [
                        self._adaptive_answer_system_message(agent_name, evidence_notes),
                        {"role": "user", "content": f"Question: {item.question}"},
                    ]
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
                round_answers.append(self._extract_final_answer(output))

            agents_responses = "\n".join(
                f"{name}: {history[-1]['content']}"
                for name, history in self.agents_messages_answer_stage.items()
            )
            moderator_messages = [
                self._answer_stage_moderator_message(),
                {
                    "role": "user",
                    "content": (
                        f"Question: {item.question}\nEvidence notes:\n{evidence_notes}\n"
                        f"Agents responses:\n{agents_responses}"
                    ),
                },
            ]
            input_prompt, output = self._generate_messages(moderator_messages)
            item.update_output(
                f"AnswerStage_Moderator_Round{round_index}_InputPrompt", input_prompt
            )
            item.update_output(
                f"AnswerStage_Moderator_Round{round_index}_Output", output
            )
            item.update_output("pred", self._extract_final_answer(output))

            agents_agree = (
                len(round_answers) == 2
                and round_answers[0].lower() == round_answers[1].lower()
            )
            if agents_agree:
                item.update_output("Adaptive_Debate_Rounds", round_index + 1)
                item.update_output("Adaptive_Early_Stop", True)
                return

        item.update_output("Adaptive_Debate_Rounds", self.max_answer_debate_rounds)
        item.update_output("Adaptive_Early_Stop", False)

    def _adaptive_answer_system_message(self, agent_name, evidence_notes):
        if "Proponent" in agent_name:
            role = (
                "Construct the strongest answer using the evidence notes. If the notes are "
                "missing the needed facts, use reliable general knowledge; absence of retrieved "
                "evidence is not proof that the answer is No."
            )
            context = f"\nEvidence notes:\n{evidence_notes}"
        else:
            role = (
                "Answer independently using your own reliable knowledge. Do not assume that "
                "missing retrieved evidence makes the answer No."
            )
            context = ""
        if self.config["dataset_name"] == "StrategyQA":
            output_format = (
                "Choose Yes or No and end with 'The answer is: Yes.' or 'The answer is: No.'."
            )
        else:
            output_format = "End with 'The answer is: answer.'."
        return {
            "role": "system",
            "content": f"{role}\n{output_format}{context}",
        }

    @staticmethod
    def _parse_decision(output, default):
        match = re.search(r"\{.*\}", output, flags=re.DOTALL)
        if match is None:
            return default.copy()
        try:
            parsed = json.loads(match.group(0))
        except json.JSONDecodeError:
            return default.copy()

        decision = default.copy()
        for key, default_value in default.items():
            value = parsed.get(key, default_value)
            if isinstance(default_value, bool):
                decision[key] = value if isinstance(value, bool) else default_value
            elif isinstance(value, str):
                decision[key] = value
        return decision

    def _extract_final_answer(self, output):
        if self.config["dataset_name"] == "StrategyQA":
            matches = re.findall(
                r"(?:the answer is\s*:?\s*)?\b(yes|no)\b",
                output,
                flags=re.IGNORECASE,
            )
            if matches:
                return matches[-1].capitalize()
        match = re.search(
            r"the answer is\s*:?\s*(.+?)(?:\n|$)", output, flags=re.IGNORECASE
        )
        return match.group(1).strip().rstrip(".") if match else output.strip()
