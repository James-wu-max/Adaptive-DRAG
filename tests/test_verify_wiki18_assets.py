import json

import pytest

from scripts.verify_wiki18_assets import (
    FLAT_INDEX_HEADER_BYTES,
    infer_flat_index_count,
    inspect_corpus,
)


def test_infer_flat_index_count_from_serialized_size(tmp_path):
    index = tmp_path / "index.bin"
    index.write_bytes(b"0" * (FLAT_INDEX_HEADER_BYTES + 3 * 4 * 2))

    assert infer_flat_index_count(index, dimension=3) == 2


def test_inspect_corpus_validates_and_counts_jsonl(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text(
        "\n".join(
            json.dumps({"id": value, "contents": f"doc {value}"})
            for value in ("a", "b")
        )
        + "\n",
        encoding="utf-8",
    )

    assert inspect_corpus(corpus, count_all=True) == {
        "line_count": 2,
        "first_id": "a",
        "last_id": "b",
    }


def test_inspect_corpus_rejects_missing_required_fields(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text('{"id": "a"}\n', encoding="utf-8")

    with pytest.raises(ValueError, match="id and contents"):
        inspect_corpus(corpus, count_all=False)
