from scripts.pcrr_core import anchored_title_rrf, select_minimal_proof_set


def hit(i, title, rank):
    return {"corpus_index": i, "title": title, "rank": rank, "score": 1.0}


def test_anchors_survive_repeated_off_topic_queries():
    q = [hit(1, "Anchor", 1), hit(2, "Bridge", 2)]
    p = [[hit(3, "Distractor", 1)]] * 4
    out = anchored_title_rrf(q, p, 2, 1)
    assert [h["title"] for h in out] == ["Anchor", "Distractor"]
    assert all(h["evidence_verified"] is False for h in out)


def test_duplicate_passages_cannot_multiply_a_query_vote():
    q = [hit(1, "A", 1), hit(2, "B", 2)]
    base = anchored_title_rrf(q, [], 2, 0)
    repeated = anchored_title_rrf(q + [hit(i, "A", i) for i in range(3, 100)], [], 2, 0)
    assert [h["title_rrf_score"] for h in base] == [h["title_rrf_score"] for h in repeated]


def test_dropped_duplicate_cannot_claim_coverage():
    # First A covers queries 0/1. A second passage of A covers query 2,
    # but cannot be emitted because of title deduplication: select B instead.
    out = select_minimal_proof_set([], [
        [hit(1, "A", 1)], [hit(1, "A", 1)],
        [hit(2, "A", 1), hit(3, "B", 2)],
    ], 2)
    assert [h["title"] for h in out] == ["A", "B"]
    assert out[1]["selection_reason"] == "greedy_premise_coverage"


def test_zero_budget():
    assert anchored_title_rrf([hit(1, "A", 1)], [], 0) == []
    assert select_minimal_proof_set([hit(1, "A", 1)], [], 0) == []
