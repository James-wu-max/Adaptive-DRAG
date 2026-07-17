import argparse
import json
from pathlib import Path

import faiss
import numpy as np


def read_ids(corpus_path: Path) -> list[int]:
    ids = []
    with corpus_path.open("r", encoding="utf-8") as corpus:
        for line_number, line in enumerate(corpus, start=1):
            item = json.loads(line)
            try:
                ids.append(int(item["id"]))
            except KeyError as exc:
                raise ValueError(f"Missing 'id' on line {line_number}") from exc
    return ids


def build_index_from_full(
    corpus_path: Path,
    full_index_path: Path,
    output_path: Path,
    dimension: int,
    header_bytes: int,
    batch_size: int,
) -> None:
    doc_ids = read_ids(corpus_path)
    full_size = full_index_path.stat().st_size
    vector_bytes = dimension * np.dtype("<f4").itemsize
    ntotal = (full_size - header_bytes) // vector_bytes

    index = faiss.IndexFlatIP(dimension)
    with full_index_path.open("rb") as full_index:
        for start in range(0, len(doc_ids), batch_size):
            batch_ids = doc_ids[start : start + batch_size]
            vectors = np.empty((len(batch_ids), dimension), dtype=np.float32)
            for row, doc_id in enumerate(batch_ids):
                if doc_id < 0 or doc_id >= ntotal:
                    raise ValueError(f"Document id {doc_id} is outside index range 0..{ntotal - 1}")
                full_index.seek(header_bytes + doc_id * vector_bytes)
                vectors[row] = np.frombuffer(full_index.read(vector_bytes), dtype="<f4")
            index.add(vectors)
            print(f"added {index.ntotal:,}/{len(doc_ids):,} vectors", flush=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(output_path))
    print(f"corpus={corpus_path} documents={len(doc_ids)}")
    print(f"index={output_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--full-index", default="wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--output-index", required=True)
    parser.add_argument("--dimension", type=int, default=768)
    parser.add_argument("--header-bytes", type=int, default=45)
    parser.add_argument("--batch-size", type=int, default=4096)
    args = parser.parse_args()

    build_index_from_full(
        corpus_path=Path(args.corpus),
        full_index_path=Path(args.full_index),
        output_path=Path(args.output_index),
        dimension=args.dimension,
        header_bytes=args.header_bytes,
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
