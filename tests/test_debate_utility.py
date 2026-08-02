import pytest

from model.debate_utility import (
    BENEFIT,
    HARM,
    NEUTRAL,
    build_transition,
    exact_match,
    summarize_transitions,
    transition_label,
)
from scripts.analyze_debate_utility_oracle import build_transitions


def test_transition_labels_distinguish_benefit_harm_and_neutral():
    assert transition_label(False, True) == BENEFIT
    assert transition_label(True, False) == HARM
    assert transition_label(True, True) == NEUTRAL
    assert transition_label(False, False) == NEUTRAL


def test_exact_match_uses_task_normalization():
    assert exact_match("The answer is: Yes.", ["yes"], "strategyqa")
    assert exact_match(
        '{"answer": "No", "reason": "Missing evidence does not support Yes."}',
        ["no"],
        "strategyqa",
    )
    assert exact_match("The Weeknd", ["weeknd"], "hotpotqa")
    assert not exact_match("Milan", ["Santos"], "hotpotqa")


def test_summary_rejects_sparse_and_harmful_intervention():
    transitions = [
        build_transition("1", "q1", ["yes"], "No", "Yes", "strategyqa"),
        build_transition("2", "q2", ["yes"], "Yes", "No", "strategyqa"),
        build_transition("3", "q3", ["yes"], "Yes", "Yes", "strategyqa"),
    ]
    summary = summarize_transitions(transitions)

    assert summary["counts"] == {BENEFIT: 1, HARM: 1, NEUTRAL: 1}
    assert summary["oracle_gain"] == pytest.approx(1 / 3)
    assert summary["em_delta"] == 0
    assert summary["decision"] == "NO_GO"
    assert "insufficient_benefit_labels" in summary["reasons"]
    assert "intervention_net_gain_not_positive" in summary["reasons"]
    assert "benefit_harm_ratio_below_threshold" in summary["reasons"]


def test_summary_accepts_policy_that_passes_all_thresholds():
    transitions = []
    for index in range(3):
        transitions.append(
            build_transition(str(index), "q", ["yes"], "No", "Yes", "strategyqa")
        )
    transitions.append(
        build_transition("harm", "q", ["yes"], "Yes", "No", "strategyqa")
    )
    summary = summarize_transitions(
        transitions,
        min_oracle_gain=0.1,
        min_benefit_labels=3,
        min_harm_labels=1,
        min_benefit_harm_ratio=3.0,
    )

    assert summary["decision"] == "GO_FOR_ROUTER_TRAINING"
    assert summary["benefit_harm_ratio"] == 3.0
    assert summary["reasons"] == []


def test_cached_and_drag_trajectory_formats_produce_same_transition():
    cached = [
        {
            "id": "x",
            "question": "q",
            "gold": "yes",
            "raw_fixed3": {
                "rounds": [
                    {"moderator_answer": "No"},
                    {"moderator_answer": "Yes"},
                ]
            },
        }
    ]
    drag = [
        {
            "id": "x",
            "question": "q",
            "golden_answers": ["yes"],
            "output": {
                "AnswerStage_Moderator_Round0_Output": "No",
                "AnswerStage_Moderator_Round1_Output": "Yes",
            },
        }
    ]

    cached_result = build_transitions(
        cached, "strategyqa", "cached", "raw_fixed3", 1, 2
    )
    drag_result = build_transitions(drag, "strategyqa", "drag", None, 1, 2)

    assert cached_result[0]["label"] == BENEFIT
    assert cached_result == drag_result


def test_round_order_must_match_the_deployed_intervention():
    with pytest.raises(ValueError):
        build_transitions([], "strategyqa", "drag", None, 2, 1)
