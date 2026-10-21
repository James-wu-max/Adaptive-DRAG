#!/usr/bin/env python
"""Read-only preflight checks for the Wiki18 corpus and flat E5 index."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


FLAT_INDEX_HEADER_BYTES = 45


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--dimension", type=int, default=768)
    parser.add_argument("--expected-count", type=int)
    parser.add_argument(
        "--count-corpus",
        action="store_true",
        help="Stream the entire JSONL file and verify every row (slow but recommended once).",
    )
    return parser.parse_args()


def infer_flat_index_count(index_path: Path, dimension: int) -> int:
    payload_bytes = index_path.stat().st_size - FLAT_INDEX_HEADER_BYTES
    vector_bytes = dimension * 4
    if payload_bytes < 0 or payload_bytes % vector_bytes:
        raise ValueError(
            "Index size is incompatible with the expected serialized IndexFlat "
            f"layout (header={FLAT_INDEX_HEADER_BYTES}, dimension={dimension})"
        )
    return payload_bytes // vector_bytes


def validate_row(raw: bytes, position: str):
    try:
        row = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Invalid JSON at {position}: {error}") from error
    if not isinstance(row, dict) or not {"id", "contents"} <= row.keys():
        raise ValueError(f"Row at {position} must contain id and contents")
    return row


def inspect_corpus(corpus_path: Path, count_all: bool):
    with corpus_path.open("rb") as file:
        first = file.readline()
        if not first:
            raise ValueError("Corpus is empty")
        first_row = validate_row(first, "first line")
        if not count_all:
            return {"line_count": None, "first_id": str(first_row["id"]), "last_id": None}

        line_count = 1
        last = first
        for line_count, line in enumerate(file, start=2):
            if not line.strip():
                raise ValueError(f"Blank corpus row at line {line_count}")
            validate_row(line, f"line {line_count}")
            last = line
        last_row = validate_row(last, f"line {line_count}")
        return {
            "line_count": line_count,
            "first_id": str(first_row["id"]),
            "last_id": str(last_row["id"]),
        }


def main():
    args = parse_args()
    corpus = args.corpus.resolve()
    index = args.index.resolve()
    if not corpus.is_file() or not index.is_file():
        raise FileNotFoundError("Both --corpus and --index must be regular files")

    index_count = infer_flat_index_count(index, args.dimension)
    corpus_info = inspect_corpus(corpus, args.count_corpus)
    if args.expected_count is not None and index_count != args.expected_count:
        raise ValueError(
            f"Index count {index_count} != expected count {args.expected_count}"
        )
    if corpus_info["line_count"] is not None and corpus_info["line_count"] != index_count:
        raise ValueError(
            f"Corpus lines {corpus_info['line_count']} != index vectors {index_count}"
        )

    print(
        json.dumps(
            {
                "status": "ok",
                "corpus": str(corpus),
                "corpus_bytes": corpus.stat().st_size,
                **corpus_info,
                "index": str(index),
                "index_bytes": index.stat().st_size,
                "dimension": args.dimension,
                "index_vectors": index_count,
                "full_corpus_count_verified": args.count_corpus,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
