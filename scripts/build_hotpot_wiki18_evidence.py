import argparse
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Recover title-matched HotpotQA support passages from the local Wiki18 corpus."
        )
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument(
        "--corpus",
        type=Path,
        default=PROJECT_ROOT / "wiki_corpus/wiki18_100w.jsonl",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--passages-per-title", type=int, default=3)
    return parser.parse_args()


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
    temporary.replace(path)


def passage_title(contents):
    first_line = str(contents).split("\n", 1)[0].strip()
    if len(first_line) >= 2 and first_line[0] == first_line[-1] == '"':
        return first_line[1:-1]
    return first_line


def main():
    args = parse_args()
    source = load_json(args.input.resolve())
    needed_titles = {
        title
        for item in source
        for title in (item.get("metadata") or {})
        .get("supporting_facts", {})
        .get("title", [])
    }
    matches = {title: [] for title in needed_titles}

    with args.corpus.resolve().open("r", encoding="utf-8") as corpus:
        for line_number, line in enumerate(corpus, start=1):
            row = json.loads(line)
            contents = str(row.get("contents", ""))
            title = passage_title(contents)
            if title in matches and len(matches[title]) < args.passages_per_title:
                matches[title].append(contents)
            if line_number % 500_000 == 0:
                found = sum(bool(passages) for passages in matches.values())
                print(
                    f"scanned={line_number} matched_titles={found}/{len(matches)}",
                    flush=True,
                )
            if all(len(passages) >= args.passages_per_title for passages in matches.values()):
                break

    evidence = {}
    for item in source:
        support = (item.get("metadata") or {}).get("supporting_facts", {})
        titles = list(dict.fromkeys(support.get("title", [])))
        passages = [
            {"title": title, "contents": contents}
            for title in titles
            for contents in matches.get(title, [])
        ]
        joined = " ".join(row["contents"] for row in passages).casefold()
        answers = [str(answer) for answer in item.get("golden_answers", [])]
        evidence[item.get("id")] = {
            "support_titles": titles,
            "matched_titles": [title for title in titles if matches.get(title)],
            "complete_title_match": all(matches.get(title) for title in titles),
            "answer_in_passages": any(
                answer.casefold() in joined for answer in answers if answer
            ),
            "passages": passages,
        }

    complete = sum(row["complete_title_match"] for row in evidence.values())
    answer_covered = sum(row["answer_in_passages"] for row in evidence.values())
    output = {
        "input": str(args.input.resolve()),
        "corpus": str(args.corpus.resolve()),
        "passages_per_title": args.passages_per_title,
        "samples": len(source),
        "needed_titles": len(needed_titles),
        "matched_titles": sum(bool(passages) for passages in matches.values()),
        "complete_title_match_samples": complete,
        "answer_in_passages_samples": answer_covered,
        "evidence": evidence,
    }
    write_json(args.output.resolve(), output)
    print(
        json.dumps(
            {
                key: output[key]
                for key in (
                    "samples",
                    "needed_titles",
                    "matched_titles",
                    "complete_title_match_samples",
                    "answer_in_passages_samples",
                )
            },
            ensure_ascii=False,
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
