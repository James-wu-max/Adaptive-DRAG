from __future__ import annotations

import json
import re
import unicodedata

from tqdm import tqdm

from .drag import DebateAugmentedRAG
from .response_control import parse_json_object


_GAP_CATEGORIES = {"bridge_entity", "attribute", "relation", "evidence_span", "other"}
_DEFAULT_GAP = {
    "category": "other",
    "target": "",
    "slot": "",
    "description": "answer-supporting evidence for the original question",
}


def _clean_text(value, limit=160):
    return value.strip()[:limit] if isinstance(value, str) else ""


def _norm(value):
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def parse_s2g_judge_output(output):
    parsed = parse_json_object(output)
    sufficient = type(parsed.get("sufficient")) is bool and parsed["sufficient"]
    raw_gaps = parsed.get("gap items")
    gaps = []
    if isinstance(raw_gaps, list):
        for raw in raw_gaps[:3]:
            if not isinstance(raw, dict):
                continue
            category = _clean_text(raw.get("category")).casefold().replace(" ", "_").replace("-", "_")
            if category not in _GAP_CATEGORIES:
                category = "other"
            gap = {
                "category": category,
                "target": _clean_text(raw.get("target")),
                "slot": _clean_text(raw.get("slot")),
                "description": _clean_text(raw.get("description")),
            }
            if gap["target"] or gap["slot"] or gap["description"]:
                gaps.append(gap)

    # Contradictory sufficiency and gap output fails closed.
    if sufficient and gaps:
        sufficient = False
    if not sufficient and not gaps:
        gaps = [dict(_DEFAULT_GAP)]
    return {"sufficient": sufficient, "gap_items": [] if sufficient else gaps}


def build_s2g_query(question, gap_items, previous_queries=()):
    seen = {_norm(query) for query in previous_queries}
    question = str(question).strip()
    for gap in gap_items[:3]:
        target = _clean_text(gap.get("target"))
        slot = _clean_text(gap.get("slot"))
        description = _clean_text(gap.get("description"))
        phrase = f"{target} {slot}".strip() if target and slot else description
        if not phrase:
            continue
        query = f"{question} {phrase}".strip()
        if _norm(query) not in seen:
            return query
    return None


def parse_evidence_global_ids(output, candidate_count, max_selected=8):
    parsed = parse_json_object(output)
    ids = parsed.get("evidence global ids")
    if not isinstance(ids, list):
        return None
    valid = []
    for value in ids:
        if type(value) is int and 1 <= value <= candidate_count and value not in valid:
            valid.append(value)
        if len(valid) >= max_selected:
            break
    return None if ids and not valid else valid


def _split_sentences(contents):
    raw = str(contents or "")
    _, separator, body = raw.partition("\n")
    if not separator:
        body = raw
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", body) if part.strip()]


def _candidate_sentences(hits, max_candidates=36, max_per_document=12):
    candidates = []
    for hit in hits:
        raw_content = str(hit.get("contents", ""))
        title = str(hit.get("title") or raw_content.partition("\n")[0]).strip()
        for sentence_id, sentence in enumerate(_split_sentences(raw_content)):
            if len(candidates) >= max_candidates:
                return candidates
            if sentence_id >= max_per_document:
                break
            candidates.append({
                "global_id": len(candidates) + 1,
                "corpus_index": int(hit["corpus_index"]),
                "sentence_id": sentence_id,
                "title": title,
                "sentence": sentence,
                "hit": hit,
            })
    return candidates

class S2GDRAG(DebateAugmentedRAG):
    # Prompt-only S2G controller, with the original DRAG answer debate retained.
    max_s2g_retrieval_turns = 4
    max_s2g_candidates = 36
    max_s2g_candidates_per_document = 12
    max_s2g_selected_sentences = 8

    def _s2g_judge(self, item, evidence, turn):
        context = "\n".join(
            f"[E{row['evidence_id']}] Title: {row['title']}\n{row['sentence']}"
            for row in evidence
        ) or "(No retrieved evidence yet.)"
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a QA/RAG sufficiency judge. Decide whether the EVIDENCE CONTEXT "
                    "alone contains enough explicit information to reliably answer the QUESTION. "
                    "Use only the context, not parametric knowledge. If information is missing, "
                    "list concrete gap items. Return exactly one JSON object with exactly two keys: "
                    '"sufficient" (boolean) and "gap items" (array). Each gap item must have '
                    '"category" (bridge_entity, attribute, relation, evidence_span, or other), '
                    '"target", "slot", and "description". If sufficient is true, gap items must be []. '
                    "When evidence is incomplete, conflicting, or only topically related, set sufficient=false."
                ),
            },
            {
                "role": "user",
                "content": f"QUESTION:\n{item.question}\n\nEVIDENCE CONTEXT:\n{context}\n\nReturn JSON only.",
            },
        ]
        prompt, output = self._generate_messages(messages)
        decision = parse_s2g_judge_output(output)
        forced = not evidence and decision["sufficient"]
        if forced:
            decision = {"sufficient": False, "gap_items": [dict(_DEFAULT_GAP)]}
        item.update_output(f"S2G_Judge_Turn{turn}_InputPrompt", prompt)
        item.update_output(f"S2G_Judge_Turn{turn}_Output", output)
        item.update_output(f"S2G_Judge_Turn{turn}_Decision", decision)
        return decision, forced

    def s2g_query_pool(self, item):
        evidence = []
        evidence_keys = set()
        seen_titles = set()
        used_queries = set()
        query_pool = {}
        trace = []

        decision, forced = self._s2g_judge(item, evidence, 0)
        trace.append({"turn": 0, "decision": decision, "forced_insufficient_empty_context": forced})

        for turn in range(1, self.max_s2g_retrieval_turns + 1):
            if decision["sufficient"] and evidence:
                break
            query = build_s2g_query(item.question, decision["gap_items"], used_queries)
            if query is None:
                trace.append({"turn": turn, "stop_reason": "no_new_gap_query"})
                break
            used_queries.add(_norm(query))

            self.phase = "s2g_retrieval"
            hits = self._search(query)
            fresh_hits = []
            for hit in hits:
                title = str(hit.get("title") or "").strip()
                title_key = _norm(title)
                if not title_key or title_key in seen_titles:
                    continue
                seen_titles.add(title_key)
                fresh_hits.append(hit)
            if not fresh_hits:
                trace.append({"turn": turn, "query": query, "stop_reason": "no_new_titles"})
                break

            candidates = _candidate_sentences(
                fresh_hits,
                self.max_s2g_candidates,
                self.max_s2g_candidates_per_document,
            )
            if not candidates:
                trace.append({"turn": turn, "query": query, "stop_reason": "no_sentences"})
                break
            candidate_text = "\n".join(
                f"[{candidate['global_id']}] (Title: {candidate['title']}) {candidate['sentence']}"
                for candidate in candidates
            )
            missing = json.dumps(decision["gap_items"], ensure_ascii=False)
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a sentence-level evidence selector. Prioritize sentences that fill "
                        "the MISSING FACTS, then sentences that directly support the original question. "
                        "Prefer explicit, self-contained sentences. Do not infer, rewrite, or paraphrase. "
                        'Return exactly one JSON object: {"evidence global ids": [1, 5]}. '
                        f"Select at most {self.max_s2g_selected_sentences} valid ids from the supplied list; "
                        "do not repeat ids. Return an empty list if none is useful."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"ORIGINAL QUESTION:\n{item.question}\n\nMISSING FACTS:\n{missing}"
                        f"\n\nNUMBERED SENTENCES:\n{candidate_text}"
                    ),
                },
            ]
            self.phase = "s2g_evidence_extractor"
            extractor_prompt, extractor_output = self._generate_messages(messages)
            selected_ids = parse_evidence_global_ids(
                extractor_output,
                len(candidates),
                self.max_s2g_selected_sentences,
            )
            fallback = selected_ids is None
            if fallback:
                # Malformed pointers fall back to top-ranked verbatim evidence, never generated text.
                selected_ids = list(range(1, min(self.max_s2g_selected_sentences, len(candidates)) + 1))

            selected = [candidates[index - 1] for index in selected_ids]
            grouped = {}
            selected_trace = []
            for candidate in selected:
                key = (candidate["corpus_index"], candidate["sentence_id"])
                if key in evidence_keys:
                    continue
                evidence_keys.add(key)
                row = {
                    "evidence_id": len(evidence) + 1,
                    "corpus_index": candidate["corpus_index"],
                    "sentence_id": candidate["sentence_id"],
                    "title": candidate["title"],
                    "sentence": candidate["sentence"],
                }
                evidence.append(row)
                selected_trace.append(row)
                doc = grouped.get(candidate["corpus_index"])
                if doc is None:
                    doc = dict(candidate["hit"])
                    doc["contents"] = f'{candidate["title"]}\n{candidate["sentence"]}'
                    grouped[candidate["corpus_index"]] = doc
                else:
                    doc["contents"] += f'\n{candidate["sentence"]}'

            if grouped:
                query_pool[query] = list(grouped.values())
            trace.append({
                "turn": turn,
                "query": query,
                "gap_items": decision["gap_items"],
                "candidate_count": len(candidates),
                "extractor_prompt": extractor_prompt,
                "extractor_output": extractor_output,
                "extractor_parse_fallback": fallback,
                "selected_evidence": selected_trace,
            })
            decision, forced = self._s2g_judge(item, evidence, turn)
            trace.append({
                "turn": turn,
                "decision": decision,
                "forced_insufficient_empty_context": forced,
            })

        item.update_output("S2G_Trace", trace)
        item.update_output("S2G_Evidence_Context", evidence)
        item.update_output("S2G_Final_Decision", decision)
        item.update_output("S2G_Retrieval_Turns", sum("query" in row for row in trace))
        return query_pool

    def run(self, dataset, do_eval=True):
        for item in tqdm(dataset, desc="Inference: "):
            self._reset_call_counts()
            query_pool = self.s2g_query_pool(item)
            item.update_output("QueryStage_QueryPool", query_pool)
            self.answer_stage_debate(item, query_pool)
            self._save_call_counts(item)
        return self.evaluate(dataset, do_eval=do_eval)
