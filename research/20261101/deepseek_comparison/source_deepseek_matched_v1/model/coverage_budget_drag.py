"""Stage C: budget cumulative verbatim evidence while protecting fact groups."""
from __future__ import annotations

import json

from .gap_controlled_drag import GapControlledDRAG, build_gap_query, sentence_key
from .response_control import parse_json_object
from .s2g_drag import _DEFAULT_GAP, _candidate_sentences, parse_evidence_global_ids


C_SETTINGS = {
    'Gap_DRAG_C_Plain900': (900, False),
    'Gap_DRAG_C600': (600, True),
    'Gap_DRAG_C900': (900, True),
}


def make_evidence_pool(question, rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(int(row['corpus_index']), []).append(row)
    documents = []
    for index, sentences in grouped.items():
        ordered = sorted(sentences, key=lambda row: int(row['sentence_id']))
        title = ordered[0]['title']
        documents.append({'corpus_index': index, 'title': title,
                          'contents': title + '\n' + '\n'.join(row['sentence'] for row in ordered)})
    return {question: documents} if documents else {}


def fit_evidence_budget(candidates, selected_ids, groups, budget, count_tokens, protect=True):
    by_id = {row['global_id']: row for row in candidates}
    ids = list(dict.fromkeys(value for value in selected_ids if value in by_id))
    valid_groups = [list(dict.fromkeys(group)) for group in groups
                    if group and all(type(value) is int and value in ids for value in group)]
    if protect and ids and not valid_groups:
        valid_groups = [ids]  # Unknown dependencies: keep the selection together.
    covered = {value for group in valid_groups for value in group} if protect else set()
    units = [(group, True) for group in valid_groups] if protect else []
    units += [([value], False) for value in ids if value not in covered]
    chosen, dropped = set(), []
    for unit, required in units:
        proposal = chosen | set(unit)
        rows = [by_id[value] for value in ids if value in proposal]
        if count_tokens(rows) <= budget:
            chosen = proposal
        elif required:
            dropped.append(unit)
    return [by_id[value] for value in ids if value in chosen], dropped


class CoverageBudgetDRAG(GapControlledDRAG):
    evidence_token_budget = 900
    protect_coverage = True
    max_selector_input_tokens = 3800

    def _evidence_tokens(self, question, rows):
        pool = make_evidence_pool(question, rows)
        return len(self.prompt_template.tokenizer.encode(self.format_query_pool(pool))) if pool else 0

    def _selector_messages(self, item, candidates, gaps):
        instruction = (
            'You are a sentence-level evidence selector. Select a minimal set of original '
            'sentences relevant to the QUESTION and MISSING FACTS. Reconsider the cumulative '
            'evidence: previously selected sentences are candidates, not mandatory facts. '
            'Never rewrite, infer new facts, or output an answer. Select at most 8 sentence ids. '
        )
        if self.protect_coverage:
            instruction += (
                'Preserve exact entity identity and temporal qualifiers. For multi-hop questions, '
                'keep the entity-identification, bridge relation, and answer-attribute sentences. '
                'For comparisons, cover both entities. Include adjacent context needed to resolve '
                'pronouns. List coverage groups: each group contains all selected ids that must '
                'stay together to support a necessary fact or connection. Order necessary groups '
                'by importance; only use selected ids. '
                'Return JSON: {"evidence global ids":[1,2],"coverage groups":[[1,2]]}. '
            )
        else:
            instruction += 'Return JSON: {"evidence global ids":[1,2]}. '
        instruction += f'The final evidence package has a {self.evidence_token_budget}-token limit. Return JSON only.'
        text = '\n'.join(f"[{row['global_id']}] (Title: {row['title']}) {row['sentence']}" for row in candidates)
        return [{'role': 'system', 'content': instruction}, {'role': 'user', 'content': (
            f'QUESTION:\n{item.question}\n\nMISSING FACTS:\n{json.dumps(gaps, ensure_ascii=False)}'
            f'\n\nCUMULATIVE CANDIDATE SENTENCES:\n{text}'
        )}]

    def _raw_prompt_tokens(self, messages):
        tokenizer = self.prompt_template.tokenizer
        if hasattr(tokenizer, 'apply_chat_template'):
            if self.prompt_template.is_chat and self.prompt_template.enable_chat:
                raw = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            else:
                raw = '\n\n'.join(message['content'] for message in messages)
        else:
            raw = self.prompt_template.get_string(messages=messages)
        return len(tokenizer.encode(raw))

    def _selector_output(self, output):
        return output

    def _select_budgeted_evidence(self, item, candidates, gaps, turn):
        candidates = list(candidates)
        original_count = len(candidates)
        messages = self._selector_messages(item, candidates, gaps)
        while candidates and self._raw_prompt_tokens(messages) > self.max_selector_input_tokens:
            candidates.pop()
            messages = self._selector_messages(item, candidates, gaps)
        if not candidates:
            return [], [], {'candidate_count': 0, 'input_budget_exhausted': True}
        self.phase = 'coverage_selector'
        prompt, output = self._generate_messages(messages)
        output = self._selector_output(output)
        ids = parse_evidence_global_ids(output, len(candidates), self.max_s2g_selected_sentences)
        fallback = ids is None
        if fallback:
            ids = list(range(1, min(self.max_s2g_selected_sentences, len(candidates)) + 1))
        parsed = parse_json_object(output)
        raw_groups = parsed.get('coverage groups')
        groups_valid = isinstance(raw_groups, list) and bool(raw_groups) and all(
            isinstance(group, list) and bool(group)
            and all(type(value) is int and value in ids for value in group) for group in raw_groups
        )
        groups = raw_groups if groups_valid else []
        selected, dropped = fit_evidence_budget(
            candidates, ids, groups, self.evidence_token_budget,
            lambda rows: self._evidence_tokens(item.question, rows), self.protect_coverage,
        )
        report = {'candidate_count': len(candidates), 'candidates_trimmed': original_count-len(candidates),
                  'raw_input_tokens': self._raw_prompt_tokens(messages), 'pointer_fallback': fallback,
                  'coverage_group_fallback': self.protect_coverage and bool(ids) and not groups_valid,
                  'proposed_ids': ids, 'retained_ids': [row['global_id'] for row in selected],
                  'dropped_required_groups': dropped, 'prompt': prompt, 'output': output}
        item.update_output(f'Coverage_Selector_Turn{turn}', report)
        return selected, dropped, report

    def s2g_query_pool(self, item):
        evidence, memory, queries, trace = [], {}, [], []
        decision = {'sufficient': False, 'gap_items': [dict(_DEFAULT_GAP)]}
        status, no_gain, last_dropped = 'budget_exhausted', 0, []
        for turn in range(1, self.max_s2g_retrieval_turns + 1):
            query = item.question if turn == 1 else build_gap_query(item.question, decision['gap_items'], queries, evidence)
            if query is None:
                status = 'evidence_budget_limited' if last_dropped else 'stalled'
                trace.append({'turn': turn, 'stop_reason': 'no_distinct_gap_query'})
                break
            queries.append(query)
            self.phase = 'coverage_retrieval'
            hits = self._search(query)
            fresh = _candidate_sentences(hits, self.max_s2g_candidates, self.max_s2g_candidates_per_document)
            for row in fresh:
                memory.setdefault(sentence_key(row), row)
            old_keys = {sentence_key(row) for row in evidence}
            keys = list(dict.fromkeys([sentence_key(row) for row in evidence]
                                      + [sentence_key(row) for row in fresh] + list(memory)))
            candidates = [dict(memory[key], global_id=index) for index, key in
                          enumerate(keys[:self.max_s2g_candidates], 1)]
            selected, last_dropped, report = self._select_budgeted_evidence(
                item, candidates, decision['gap_items'], turn
            ) if candidates else (evidence, [], {'candidate_count': 0})
            evidence = [dict(evidence_id=index, corpus_index=row['corpus_index'],
                             sentence_id=row['sentence_id'], title=row['title'], sentence=row['sentence'])
                        for index, row in enumerate(selected, 1)]
            new_keys = {sentence_key(row) for row in evidence}
            no_gain = 0 if new_keys-old_keys else no_gain+1
            if new_keys != old_keys or turn == 1:
                self.phase = 'coverage_judge'
                decision, forced = self._s2g_judge(item, evidence, turn)
            else:
                forced = False
            if last_dropped and decision['sufficient']:
                decision = {'sufficient': False, 'gap_items': [dict(_DEFAULT_GAP)]}
                report['forced_insufficient_dropped_required_group'] = True
            tokens = self._evidence_tokens(item.question, evidence)
            assert tokens <= self.evidence_token_budget
            trace.append({'turn': turn, 'query': query, 'decision': decision,
                          'evidence_tokens': tokens, 'selected_evidence': evidence,
                          'dropped_required_groups': last_dropped,
                          'forced_insufficient_empty_context': forced})
            if decision['sufficient'] and evidence:
                status = 'sufficient'
                break
            if no_gain >= 2:
                status = 'evidence_budget_limited' if last_dropped else 'stalled'
                trace.append({'turn': turn, 'stop_reason': 'two_turns_without_new_evidence'})
                break
        item.update_output('S2G_Trace', trace)
        item.update_output('S2G_Evidence_Context', evidence)
        item.update_output('S2G_Final_Decision', decision)
        item.update_output('S2G_Retrieval_Turns', len(queries))
        item.update_output('Gap_Retrieval_Status', status)
        item.update_output('Coverage_Evidence_Tokens', self._evidence_tokens(item.question, evidence))
        item.update_output('Coverage_Token_Budget', self.evidence_token_budget)
        item.update_output('Coverage_Protection_Enabled', self.protect_coverage)
        return make_evidence_pool(item.question, evidence)
