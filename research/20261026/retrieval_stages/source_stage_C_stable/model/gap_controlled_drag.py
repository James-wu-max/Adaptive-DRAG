"""Stage A: grounded gap queries and sentence-level retrieval memory."""
from __future__ import annotations

import json
import re

from .s2g_drag import (
    S2GDRAG, _DEFAULT_GAP, _candidate_sentences, _clean_text, _norm,
    parse_evidence_global_ids,
)


def build_gap_query(question, gaps, previous_queries=(), evidence=()):
    """Try grounded target/slot queries, then one distinct description per gap."""
    seen = {_norm(query) for query in previous_queries}
    anchors = _norm(' '.join([str(question), *[
        str(row['title']) + ' ' + str(row['sentence']) for row in evidence
    ]]))
    primary, alternatives = [], []
    for gap in gaps[:3]:
        target = _clean_text(gap.get('target'))
        slot = _clean_text(gap.get('slot'))
        description = _clean_text(gap.get('description'))
        grounded = bool(target and re.search(r'(?<!\w)' + re.escape(_norm(target)) + r'(?!\w)', anchors))
        if grounded and slot:
            primary.append(f'{target} {slot}')
        elif slot:
            primary.append(f'{question} {slot}')
        if description and description != _DEFAULT_GAP['description']:
            # A description is a search hypothesis, never an established fact.
            alternatives.append(description)
    for query in primary + alternatives:
        if _norm(query) not in seen:
            return query.strip()
    return None


def sentence_key(row):
    return int(row['corpus_index']), int(row['sentence_id'])


class GapControlledDRAG(S2GDRAG):
    """Keep the original answer debate; change only the retrieval controller."""

    def _select_gap_evidence(self, item, candidates, gaps, turn):
        candidate_text = '\n'.join(
            f"[{row['global_id']}] (Title: {row['title']}) {row['sentence']}"
            for row in candidates
        )
        messages = [
            {'role': 'system', 'content': (
                'You are a sentence-level evidence selector. Prioritize sentences that fill '
                'the MISSING FACTS, then sentences that directly support the original question. '
                'Prefer explicit, self-contained sentences. Do not infer, rewrite, or paraphrase. '
                'Return exactly one JSON object: {"evidence global ids": [1, 5]}. '
                f'Select at most {self.max_s2g_selected_sentences} valid ids from the supplied list; '
                'do not repeat ids. Return an empty list if none is useful.'
            )},
            {'role': 'user', 'content': (
                f'ORIGINAL QUESTION:\n{item.question}\n\nMISSING FACTS:\n'
                f'{json.dumps(gaps, ensure_ascii=False)}\n\nNUMBERED SENTENCES:\n{candidate_text}'
            )},
        ]
        self.phase = 'gap_evidence_extractor'
        prompt, output = self._generate_messages(messages)
        selected_ids = parse_evidence_global_ids(
            output, len(candidates), self.max_s2g_selected_sentences
        )
        fallback = selected_ids is None
        if fallback:
            selected_ids = list(range(1, min(self.max_s2g_selected_sentences, len(candidates)) + 1))
        item.update_output(f'Gap_Selector_Turn{turn}', {
            'prompt': prompt, 'output': output, 'parse_fallback': fallback,
        })
        return [candidates[index - 1] for index in selected_ids]

    def s2g_query_pool(self, item):
        evidence, evidence_keys, used_queries = [], set(), []
        candidate_memory, query_pool, trace = {}, {}, []
        decision = {'sufficient': False, 'gap_items': [dict(_DEFAULT_GAP)]}
        status = 'budget_exhausted'
        no_gain_turns = 0
        for turn in range(1, self.max_s2g_retrieval_turns + 1):
            query = (item.question if turn == 1 else build_gap_query(
                item.question, decision['gap_items'], used_queries, evidence
            ))
            if query is None:
                status = 'stalled'
                trace.append({'turn': turn, 'stop_reason': 'no_distinct_gap_query'})
                break
            used_queries.append(query)
            self.phase = 'gap_retrieval'
            hits = self._search(query)
            fresh = _candidate_sentences(
                hits, self.max_s2g_candidates, self.max_s2g_candidates_per_document
            )
            for candidate in fresh:
                candidate_memory.setdefault(sentence_key(candidate), candidate)
            # Revisit unselected sentences, including new passages with an old title.
            keys = list(dict.fromkeys(
                [sentence_key(row) for row in fresh] + list(candidate_memory)
            ))
            candidates = [candidate_memory[key] for key in keys if key not in evidence_keys]
            candidates = candidates[:self.max_s2g_candidates]
            candidates = [dict(row, global_id=index) for index, row in enumerate(candidates, 1)]
            selected = self._select_gap_evidence(
                item, candidates, decision['gap_items'], turn
            ) if candidates else []
            grouped, selected_trace = {}, []
            for candidate in selected:
                key = sentence_key(candidate)
                if key in evidence_keys:
                    continue
                evidence_keys.add(key)
                row = {
                    'evidence_id': len(evidence) + 1,
                    'corpus_index': candidate['corpus_index'],
                    'sentence_id': candidate['sentence_id'],
                    'title': candidate['title'], 'sentence': candidate['sentence'],
                }
                evidence.append(row)
                selected_trace.append(row)
                if candidate['corpus_index'] not in grouped:
                    doc = dict(candidate['hit'])
                    doc['contents'] = f"{candidate['title']}\n{candidate['sentence']}"
                    grouped[candidate['corpus_index']] = doc
                else:
                    grouped[candidate['corpus_index']]['contents'] += '\n' + candidate['sentence']
            if grouped:
                query_pool[query] = list(grouped.values())
            no_gain_turns = 0 if selected_trace else no_gain_turns + 1
            trace.append({
                'turn': turn, 'query': query, 'candidate_count': len(candidates),
                'retrieved_indices': [int(hit['corpus_index']) for hit in hits],
                'selected_evidence': selected_trace, 'gap_items': decision['gap_items'],
            })
            # No evidence changed: reuse the previous insufficiency decision.
            if selected_trace or turn == 1:
                self.phase = 'gap_judge'
                decision, forced = self._s2g_judge(item, evidence, turn)
                trace.append({'turn': turn, 'decision': decision,
                              'forced_insufficient_empty_context': forced})
            if decision['sufficient'] and evidence:
                status = 'sufficient'
                break
            if no_gain_turns >= 2:
                status = 'stalled'
                trace.append({'turn': turn, 'stop_reason': 'two_turns_without_new_evidence'})
                break
        item.update_output('S2G_Trace', trace)
        item.update_output('S2G_Evidence_Context', evidence)
        item.update_output('S2G_Final_Decision', decision)
        item.update_output('S2G_Retrieval_Turns', len(used_queries))
        item.update_output('Gap_Retrieval_Status', status)
        return query_pool
