"""Pure helpers for proof-carrying retrieval repair (PCRR).

The helpers deliberately operate only on already-retrieved candidates.  Gold
support metadata is not accepted here, which makes it harder to accidentally
use evaluation labels in candidate selection.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable
import unicodedata


def title_key(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def anchored_title_rrf(question_hits, premise_hit_lists, topk, anchor_count=3, constant=60):
    """Preserve question anchors; fuse each title once per query.

    This is candidate ranking, not evidence verification. Repeated passages
    from one page cannot accumulate votes within a single query.
    """
    if topk < 0 or anchor_count < 0 or constant <= 0:
        raise ValueError("Invalid ranking budget or RRF constant")
    if topk == 0:
        return []
    scores, representatives, query_ids = defaultdict(float), {}, defaultdict(set)
    for query_id, hits in enumerate([question_hits, *premise_hit_lists]):
        seen = set()
        for hit in sorted(hits, key=lambda h: h["rank"]):
            key = title_key(str(hit["title"]))
            if key in seen:
                continue
            seen.add(key)
            scores[key] += 1.0 / (constant + int(hit["rank"]))
            query_ids[key].add(query_id)
            representatives.setdefault(key, hit)
    selected, selected_keys = [], set()

    def add(hit):
        key = title_key(str(hit["title"]))
        if key not in selected_keys and len(selected) < topk:
            selected_keys.add(key)
            selected.append(hit | {"title_rrf_score": scores[key],
                                   "retrieved_by_query_indices": sorted(query_ids[key]),
                                   "evidence_verified": False})

    for hit in sorted(question_hits, key=lambda h: h["rank"]):
        if len(selected) >= min(anchor_count, topk):
            break
        add(hit)
    for key in sorted(scores, key=lambda k: (-scores[k], k)):
        add(representatives[key])
    return selected


def rrf_fuse(hit_lists: Iterable[Iterable[dict[str, Any]]], topk: int, constant: int = 60) -> list[dict[str, Any]]:
    """Fuse ranked hit lists while keeping one representative per title."""
    if topk <= 0:
        return []
    scores: dict[int, float] = defaultdict(float)
    documents: dict[int, dict[str, Any]] = {}
    for hits in hit_lists:
        for hit in hits:
            corpus_index = int(hit["corpus_index"])
            scores[corpus_index] += 1.0 / (constant + int(hit["rank"]))
            documents[corpus_index] = hit
    selected, seen_titles = [], set()
    for hit in sorted(documents.values(), key=lambda item: (scores[int(item["corpus_index"])], item["score"]), reverse=True):
        title = str(hit["title"]).casefold()
        if title in seen_titles:
            continue
        selected.append(hit | {"rrf_score": scores[int(hit["corpus_index"])]})
        seen_titles.add(title)
        if len(selected) == topk:
            break
    return selected


def select_minimal_proof_set(
    question_hits: list[dict[str, Any]],
    premise_hit_lists: list[list[dict[str, Any]]],
    topk: int,
) -> list[dict[str, Any]]:
    """Legacy name: greedily cover retrieval query memberships, not proofs.

    Query membership does NOT establish semantic premise support. The legacy
    covered_premise_indices field is only a retrieval provenance signal.
    Ties prefer better summed reciprocal rank and then
    question-level relevance.  Remaining slots are filled by fused retrieval,
    so the selector remains useful when a premise query misses entirely.
    """
    if topk <= 0:
        return []
    by_index: dict[int, dict[str, Any]] = {}
    coverage: dict[int, set[int]] = defaultdict(set)
    reciprocal_rank: dict[int, float] = defaultdict(float)
    question_score: dict[int, float] = defaultdict(float)

    for hit in question_hits:
        index = int(hit["corpus_index"])
        by_index[index] = hit
        question_score[index] = max(question_score[index], float(hit["score"]))
    for premise_index, hits in enumerate(premise_hit_lists):
        for hit in hits:
            index = int(hit["corpus_index"])
            by_index[index] = hit
            coverage[index].add(premise_index)
            reciprocal_rank[index] += 1.0 / int(hit["rank"])

    uncovered = set(range(len(premise_hit_lists)))
    chosen: list[dict[str, Any]] = []
    chosen_indices, chosen_titles = set(), set()
    while uncovered and len(chosen) < topk:
        candidates = [index for index in by_index if index not in chosen_indices
                      and str(by_index[index]["title"]).casefold() not in chosen_titles]
        if not candidates:
            break
        best = max(
            candidates,
            key=lambda index: (
                len(coverage[index] & uncovered),
                reciprocal_rank[index],
                question_score[index],
            ),
        )
        gain = coverage[best] & uncovered
        if not gain:
            break
        title = str(by_index[best]["title"]).casefold()
        chosen_indices.add(best)
        uncovered -= gain
        if title in chosen_titles:
            continue
        chosen_titles.add(title)
        chosen.append(
            by_index[best]
            | {
                "covered_premise_indices": sorted(coverage[best]),
                "evidence_verified": False,
                "selection_reason": "greedy_premise_coverage",
            }
        )

    fallback = rrf_fuse([question_hits, *premise_hit_lists], topk=max(topk * 3, topk))
    for hit in fallback:
        if len(chosen) == topk:
            break
        index = int(hit["corpus_index"])
        title = str(hit["title"]).casefold()
        if index in chosen_indices or title in chosen_titles:
            continue
        chosen_indices.add(index)
        chosen_titles.add(title)
        chosen.append(
            hit
            | {
                "covered_premise_indices": sorted(coverage[index]),
                "evidence_verified": False,
                "selection_reason": "rrf_backfill",
            }
        )
    return chosen


def evidence_text(value):
    """Canonical tokens for exact reference-span matching, not entailment."""
    import html
    import re
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", html.unescape(str(value))).casefold()))


def body_sentences(contents):
    """Stable pointers into body text; the title alone is not evidence."""
    import re
    body = str(contents).partition("\n")[2]
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"(])|\n+", body) if s.strip()]


def validate_anchored_query(plan, documents, previous_queries=()):
    """Validate source binding only; this deliberately makes no entailment claim."""
    query, anchor = plan.get("query"), plan.get("anchor")
    if not isinstance(query, str) or not query.strip():
        return {"valid": False, "reason": "no_query"}
    if not isinstance(anchor, str) or not evidence_text(anchor):
        return {"valid": False, "reason": "missing_anchor"}
    if evidence_text(query) in {evidence_text(q) for q in previous_queries}:
        return {"valid": False, "reason": "duplicate_query"}
    doc_id = plan.get("doc_id")
    document = documents.get(doc_id) if isinstance(doc_id, str) else None
    sid = plan.get("sentence_id")
    if document is None or type(sid) is not int:
        return {"valid": False, "reason": "invalid_pointer"}
    sentences = body_sentences(document["contents"])
    if not 0 <= sid < len(sentences):
        return {"valid": False, "reason": "invalid_pointer"}
    quote = sentences[sid]
    needle = " " + evidence_text(anchor) + " "
    if needle not in " " + evidence_text(quote) + " ":
        return {"valid": False, "reason": "anchor_not_in_sentence"}
    if needle not in " " + evidence_text(query) + " ":
        return {"valid": False, "reason": "query_drops_anchor"}
    return {"valid": True, "reason": "source_pointer_validated",
            "query": query.strip(), "anchor": anchor.strip(),
            "doc_id": plan["doc_id"], "sentence_id": sid, "quote": quote,
            "evidence_verified": False}


def reference_evidence_metrics(record, hits, documents):
    """Evaluation-only reference-span proxy. Never use gold in retrieval."""
    gold = {title_key(t) for t in record["gold_support_titles"]}
    found = {title_key(h["title"]) for h in hits}
    references = record.get("gold_support_sentences", [])
    labelled = {title_key(s["title"]) for s in references if evidence_text(s["sentence"])}
    eligible = bool(gold) and gold <= labelled
    matches = []
    for reference in references:
        needle = evidence_text(reference["sentence"])
        matching = [h["corpus_index"] for h in hits
                    if title_key(h["title"]) == title_key(reference["title"])
                    and needle and (" " + needle + " ") in
                    (" " + evidence_text(documents[h["corpus_index"]]["contents"].partition("\n")[2]) + " ")]
        matches.append({"title": reference["title"], "reference_sentence": reference["sentence"],
                        "matching_corpus_indices": matching})
    return {"title_recall": len(gold & found) / len(gold) if gold else 0.0,
            "complete_titles": bool(gold) and gold <= found,
            "any_title": bool(gold & found), "reference_eligible": eligible,
            "reference_sentence_recall": sum(bool(m["matching_corpus_indices"]) for m in matches) / len(matches) if matches else None,
            "complete_reference_proxy": all(m["matching_corpus_indices"] for m in matches) if eligible else None,
            "reference_matches": matches}
