from model.evidence_controlled_drag import EvidenceControlledDRAG


class FakeItem:
    def __init__(self, question):
        self.question = question
        self.output = {}

    def update_output(self, key, value):
        self.output[key] = value


class PipelineHarness(EvidenceControlledDRAG):
    def __init__(self, outputs, mode="evidence", rounds=3):
        self.config = {
            "dataset_name": "StrategyQA",
            "response_controller_mode": mode,
            "disable_response_verifier": False,
        }
        self.max_answer_debate_rounds = rounds
        self.agents_messages_answer_stage = {
            "Proponent Agent 0": [],
            "Opponent Agent 0": [],
        }
        self.outputs = iter(outputs)
        self.llm_call_count = 0

    def _generate_messages(self, messages):
        self.llm_call_count += 1
        return messages, next(self.outputs)


def test_evidence_controller_stops_only_after_guarded_decision():
    pipeline = PipelineHarness(
        [
            '{"supporting": []}',
            "The answer is: Yes.",
            "The answer is: Yes.",
            '{"answer":"Yes","supported":true,"supporting_doc_ids":["Q1-D1"],'
            '"unresolved_conflict":false,"reason":"supported"}',
            '{"action":"STOP","answer_supported":true,'
            '"unresolved_conflict":false,"stable":true,"reason":"safe"}',
        ]
    )
    item = FakeItem("Is the claim true?")
    pipeline.answer_stage_debate(
        item,
        {"query": [{"contents": '"Title"\nEvidence'}]},
    )

    assert item.output["pred"] == "Yes"
    assert item.output["Response_Control_Action"] == "STOP"
    assert item.output["Response_Selected_Round"] == 1
    assert item.output["Response_Verifier_Used"] is False
    assert pipeline.llm_call_count == 5


def test_fixed_one_round_skips_controller_and_verifier():
    pipeline = PipelineHarness(
        [
            '{"supporting": []}',
            "The answer is: No.",
            "The answer is: Yes.",
            '{"answer":"No","supported":false,"supporting_doc_ids":[],'
            '"unresolved_conflict":true,"reason":"uncertain"}',
        ],
        mode="fixed",
        rounds=1,
    )
    item = FakeItem("Is the claim true?")
    pipeline.answer_stage_debate(
        item,
        {"query": [{"contents": '"Title"\nEvidence'}]},
    )

    assert item.output["pred"] == "No"
    assert item.output["Response_Control_Action"] == "FIXED"
    assert item.output["Response_Selected_Round"] == 1
    assert pipeline.llm_call_count == 4


def test_gated_mode_accepts_only_auditable_consensus_update():
    pipeline = PipelineHarness(
        [
            '{"supporting": []}',
            "The answer is: Yes.",
            "The answer is: No.",
            '{"answer":"Yes","supported":true,"supporting_doc_ids":["Q1-D1"],'
            '"unresolved_conflict":false,"reason":"initial"}',
            "The answer is: No.",
            "The answer is: No.",
            '{"answer":"No","supported":true,"supporting_doc_ids":["Q1-D1"],'
            '"unresolved_conflict":false,"reason":"new evidence"}',
        ],
        mode="gated",
        rounds=3,
    )
    item = FakeItem("Is the claim true?")
    pipeline.answer_stage_debate(
        item,
        {"query": [{"contents": '"Title"\nEvidence'}]},
    )

    assert item.output["pred"] == "No"
    assert item.output["Response_Control_Action"] == "UPDATE"
    assert item.output["Response_Selected_Round"] == 2
    assert item.output["Response_Gated_Update_Accepted"] is True
    assert pipeline.llm_call_count == 7


def test_gated_mode_preserves_initial_answer_without_second_round_consensus():
    pipeline = PipelineHarness(
        [
            '{"supporting": []}',
            "The answer is: Yes.",
            "The answer is: No.",
            '{"answer":"Yes","supported":true,"supporting_doc_ids":["Q1-D1"],'
            '"unresolved_conflict":false,"reason":"initial"}',
            "The answer is: No.",
            "The answer is: Yes.",
            '{"answer":"No","supported":true,"supporting_doc_ids":["Q1-D1"],'
            '"unresolved_conflict":false,"reason":"not a consensus"}',
        ],
        mode="gated",
        rounds=3,
    )
    item = FakeItem("Is the claim true?")
    pipeline.answer_stage_debate(
        item,
        {"query": [{"contents": '"Title"\nEvidence'}]},
    )

    assert item.output["pred"] == "Yes"
    assert item.output["Response_Control_Action"] == "PRESERVE_INITIAL"
    assert item.output["Response_Gated_Update_Accepted"] is False
