"""Stage D: one grounded selection-and-sufficiency controller per retrieval turn."""
from __future__ import annotations

import json

from .coverage_budget_drag import CoverageBudgetDRAG
from .response_control import parse_json_object
from .s2g_drag import _DEFAULT_GAP, parse_s2g_judge_output


class MergedCoverageDRAG(CoverageBudgetDRAG):
    def s2g_query_pool(self, item):
        self._merged_report = {}
        self._raw_controller_output = ''
        return super().s2g_query_pool(item)

    def _selector_messages(self, item, candidates, gaps):
        messages = super()._selector_messages(item, candidates, gaps)
        messages[0]['content'] = (
            'You are a merged retrieval controller. Select at most 8 original sentence ids '
            'from the cumulative candidates. Keep exact entity identity and time qualifiers, '
            'all necessary multi-hop bridge relations and answer attributes, and both sides '
            'of comparisons. Keep adjacent context needed for pronouns. Do not rewrite facts '
            'or output an answer. Group ids that must stay together to support a necessary '
            'fact or connection. Order these coverage groups by importance. '
            f'The final evidence package is limited to {self.evidence_token_budget} tokens. '
            'Then judge sufficiency using ONLY the sentence ids you selected. Unselected '
            'candidates cannot support sufficiency or fill a missing fact. Reasoning from '
            'supported facts is allowed; missing entity links, ambiguity or conflicts mean '
            'insufficient evidence. Return one JSON object with exactly four keys: '
            '"evidence global ids" (integer array), "coverage groups" (arrays of selected ids), '
            '"sufficient" (boolean), and "gap items" (array). If sufficient is true, gap items '
            'must be empty. Otherwise give at most two concrete gaps, each with "category" '
            '(bridge_entity, attribute, relation, evidence_span, or other), "target" '
            '(at most 6 words), "slot" (at most 4 words), and "description" (at most 10 words). '
            'Use only question/evidence entities as established facts. Return concise JSON only.'
        )
        return messages

    def _selector_output(self, output):
        self._raw_controller_output = output
        parsed = parse_json_object(output)
        for key in ('evidence global ids', 'coverage groups', 'gap items'):
            alias = key.replace(' ', '_')
            if alias in parsed:
                if key in parsed and parsed[key] != parsed[alias]:
                    return '{}'  # Conflicting aliases cannot support a decision.
                parsed[key] = parsed.pop(alias)
        return json.dumps(parsed, ensure_ascii=False)

    def _select_budgeted_evidence(self, item, candidates, gaps, turn):
        selected, dropped, report = super()._select_budgeted_evidence(item, candidates, gaps, turn)
        report['raw_output'] = getattr(self, '_raw_controller_output', '')
        raw_ids = parse_json_object(report.get('output', '')).get('evidence global ids')
        report['raw_pointer_mismatch'] = (
            not isinstance(raw_ids, list)
            or any(type(value) is not int or not 1 <= value <= report['candidate_count'] for value in raw_ids)
            or list(dict.fromkeys(raw_ids)) != report['proposed_ids']
        )
        self._merged_report = report
        return selected, dropped, report

    def _s2g_judge(self, item, evidence, turn):
        report = getattr(self, '_merged_report', {})
        proposed = parse_s2g_judge_output(report.get('output', ''))
        forced_empty = not evidence and proposed['sufficient']
        reasons = []
        if not evidence:
            reasons.append('empty_retained_evidence')
        if report.get('raw_pointer_mismatch', False):
            reasons.append('raw_selected_pointers_invalid_or_removed_by_sentence_limit')
        if report.get('pointer_fallback', True):
            reasons.append('untrusted_selected_pointers')
        if report.get('proposed_ids') != report.get('retained_ids'):
            reasons.append('selected_evidence_removed_by_budget')
        decision = proposed
        if reasons:
            decision = {'sufficient': False,
                        'gap_items': proposed['gap_items'] or [dict(_DEFAULT_GAP)]}
        item.update_output(f'Merged_Controller_Turn{turn}', {
            'reported_decision': proposed, 'accepted_decision': decision,
            'guard_reasons': reasons, 'standalone_judge_generation_calls': 0,
        })
        item.update_output(f'S2G_Judge_Turn{turn}_Decision', decision)
        return decision, forced_empty
