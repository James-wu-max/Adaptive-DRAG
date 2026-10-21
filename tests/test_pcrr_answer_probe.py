from scripts.run_pcrr_answer_probe import answer_variant


def test_fixed_policy_grounding_uses_supplied_documents_and_keeps_opponent_independent():
    class FakeRunner:
        def __init__(self):
            self.messages = []
            self.outputs = iter(['{"supporting":[]}', "The answer is: York.",
                                 "The answer is: York.", '{"answer":"York"}'])
        def generate(self, label, messages):
            self.messages.append((label, messages))
            return {"label": label, "output": next(self.outputs), "prompt_tokens": 1,
                    "completion_tokens": 1, "total_tokens": 2, "latency_seconds": 0, "attempt": 1}
    runner = FakeRunner()
    result, context = answer_variant(runner, "Where was the director born?",
        [{"corpus_index": 7}], {"7": {"contents": '"Director"\nAlice was born in York.'}})
    assert result["pred"] == "York" and result["usage"]["calls"] == 4
    assert "Alice was born in York" in context
    assert "Alice was born in York" not in str(runner.messages[2][1])
    assert "Alice was born in York" in str(runner.messages[1][1])


def test_concise_output_contract_removes_verbose_agent_ending():
    from scripts.run_pcrr_answer_probe import ConciseJSONRunner
    class Capture:
        def generate(self, label, messages):
            self.messages = messages
            return {"output": "{}"}
    base = Capture()
    wrapper = ConciseJSONRunner(base)
    messages = [{"role": "system", "content": "Use evidence. End with exactly 'The answer is: <concise answer>.'"},
                {"role": "user", "content": "Question and evidence stay here."}]
    wrapper.generate("raw_notes_opponent_round_1", messages)
    assert "End with exactly" not in base.messages[0]["content"]
    assert "Return ONLY strict JSON" in base.messages[0]["content"]
    assert base.messages[1] == messages[1]
    assert messages[0]["content"].endswith("answer>.'")
