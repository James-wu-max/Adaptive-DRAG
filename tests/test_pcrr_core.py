from scripts.pcrr_core import rrf_fuse, select_minimal_proof_set
from scripts.run_pcrr_retrieval_probe import plan_premises


def hit(index, title, rank, score=1.0):
    return {"corpus_index": index, "title": title, "rank": rank, "score": score}


def test_rrf_fuse_deduplicates_title():
    selected = rrf_fuse([[hit(1, "A", 1), hit(2, "A", 2)], [hit(3, "B", 1)]], topk=2)
    assert [item["title"] for item in selected] == ["A", "B"]


def test_minimal_proof_set_prefers_shared_premise_coverage():
    selected = select_minimal_proof_set(
        question_hits=[hit(1, "Question page", 1)],
        premise_hit_lists=[
            [hit(2, "Bridge page", 1), hit(1, "Question page", 2)],
            [hit(2, "Bridge page", 1), hit(3, "Second page", 2)],
        ],
        topk=2,
    )
    assert selected[0]["title"] == "Bridge page"
    assert selected[0]["covered_premise_indices"] == [0, 1]


def test_minimal_proof_set_backfills_when_no_premise_hit_exists():
    selected = select_minimal_proof_set([hit(1, "Question page", 1)], [[]], topk=1)
    assert selected[0]["selection_reason"] == "rrf_backfill"


class _Planner:
    def __init__(self, output):
        self.output = output

    def generate(self, *args, **kwargs):
        return {"output": self.output}


def test_planner_accepts_plural_field_and_unambiguous_closing_suffix():
    output, parsed, premises = plan_premises(
        _Planner('{"premises":[{"premises":"A fact","query":"A query"}'),
        "Question",
        3,
    )
    assert parsed["premises"][0]["query"] == "A query"
    assert output["parse_repaired"] is True
    assert premises == [{"premise": "A fact", "query": "A query"}]
