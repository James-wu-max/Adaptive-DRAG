import argparse
import json
import random
from pathlib import Path

import faiss
import numpy as np
from huggingface_hub import snapshot_download
from sentence_transformers import SentenceTransformer


def sample_corpus(source: Path, output: Path, sample_size: int, seed: int) -> None:
    rng = random.Random(seed)
    reservoir = []

    with source.open("r", encoding="utf-8") as src:
        for line_number, line in enumerate(src):
            if line_number < sample_size:
                reservoir.append(line)
            else:
                replacement = rng.randint(0, line_number)
                if replacement < sample_size:
                    reservoir[replacement] = line

            if (line_number + 1) % 100_000 == 0:
                print(f"scanned {line_number + 1:,} documents", flush=True)

    if len(reservoir) < sample_size:
        raise ValueError(f"Corpus only contains {len(reservoir)} documents")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as dst:
        dst.writelines(reservoir)


def load_contents(corpus_path: Path) -> list[str]:
    contents = []
    with corpus_path.open("r", encoding="utf-8") as corpus:
        for line_number, line in enumerate(corpus, start=1):
            item = json.loads(line)
            if "contents" not in item:
                raise ValueError(f"Missing 'contents' on line {line_number}")
            contents.append(item["contents"])
    return contents


def build_index(
    corpus_path: Path,
    model_dir: Path,
    index_path: Path,
    batch_size: int,
    max_length: int,
) -> None:
    if not (model_dir / "config.json").exists():
        snapshot_download(
            repo_id="intfloat/e5-base-v2",
            local_dir=model_dir,
        )

    model = SentenceTransformer(str(model_dir), device="cpu")
    model.max_seq_length = max_length

    passages = [f"passage: {content}" for content in load_contents(corpus_path)]
    embeddings = model.encode(
        passages,
        batch_size=batch_size,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    embeddings = np.asarray(embeddings, dtype=np.float32, order="C")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_path))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--corpus", default="wiki_corpus/wiki18_2w.jsonl")
    parser.add_argument("--model-dir", default="models/e5-base-v2")
    parser.add_argument("--index", default="wiki_corpus/e5_2w_flat_inner.index")
    parser.add_argument("--sample-size", type=int, default=20_000)
    parser.add_argument("--seed", type=int, default=2024)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--max-length", type=int, default=128)
    args = parser.parse_args()

    source = Path(args.source)
    corpus = Path(args.corpus)
    model_dir = Path(args.model_dir)
    index_path = Path(args.index)

    if not corpus.exists():
        sample_corpus(source, corpus, args.sample_size, args.seed)
    build_index(corpus, model_dir, index_path, args.batch_size, args.max_length)

    print(f"corpus={corpus} documents={args.sample_size}")
    print(f"index={index_path}")
    print(f"model={model_dir}")


if __name__ == "__main__":
    main()
