from model.response_control import (
    agents_agree,
    extract_answer,
    guarded_action,
    parse_json_object,
)


def test_parse_json_object_rejects_invalid_output():
    assert parse_json_object("not json") == {}


def test_extract_answer_supports_binary_and_open_answers():
    assert extract_answer('{"answer": "yes"}', "StrategyQA") == "Yes"
    assert (
        extract_answer("Reasoning. The answer is: Edmund White.", "HotpotQA")
        == "Edmund White"
    )


def test_open_answer_agreement_uses_official_style_normalization():
    assert agents_agree("The Weeknd", "weeknd", "HotpotQA")
    assert not agents_agree("Milan", "Santos", "HotpotQA")


def test_stop_requires_agreement_support_stability_and_no_conflict():
    valid = {
        "action": "STOP",
        "answer_supported": True,
        "unresolved_conflict": False,
        "stable": True,
    }
    assert guarded_action(valid, agree=True, remaining_rounds=2) == "STOP"
    assert guarded_action(valid, agree=False, remaining_rounds=2) == "VERIFY"

    unsupported = {**valid, "answer_supported": False}
    assert guarded_action(unsupported, agree=True, remaining_rounds=2) == "VERIFY"


def test_continue_requires_remaining_budget():
    decision = {"action": "CONTINUE"}
    assert guarded_action(decision, agree=False, remaining_rounds=1) == "CONTINUE"
    assert guarded_action(decision, agree=False, remaining_rounds=0) == "VERIFY"
