from model.retrieval_issue import ISSUE_TO_ACTION, parse_retrieval_issue


def test_issue_types_map_to_explicit_actions():
    assert ISSUE_TO_ACTION["NONE"] == "KEEP"
    assert ISSUE_TO_ACTION["ENTITY_AMBIGUITY"] == "CONSTRAIN"
    assert ISSUE_TO_ACTION["EVIDENCE_INSUFFICIENCY"] == "EXPAND"
    assert ISSUE_TO_ACTION["SEMANTIC_DRIFT"] == "ROLLBACK"


def test_invalid_detector_output_uses_conservative_fallback():
    decision = parse_retrieval_issue("not json")
    assert decision["primary_type"] == "UNKNOWN"
    assert decision["recommended_action"] == "EXPAND"
    assert decision["continue_retrieval_debate"] is True


def test_valid_none_state_ends_retrieval():
    decision = parse_retrieval_issue(
        '{"primary_type":"NONE","secondary_types":[],"reason":"complete"}'
    )
    assert decision["recommended_action"] == "KEEP"
    assert decision["continue_retrieval_debate"] is False
