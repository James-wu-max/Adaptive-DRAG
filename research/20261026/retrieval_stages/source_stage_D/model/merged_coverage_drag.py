"""Stage D: one grounded selection-and-sufficiency controller per retrieval turn."""
from __future__ import annotations

from .coverage_budget_drag import CoverageBudgetDRAG
from .s2g_drag import _DEFAULT_GAP, parse_s2g_judge_output


class MergedCoverageDRAG(CoverageBudgetDRAG):
    def s2g_query_pool(self, item):
        self._merged_report = {}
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

    def _select_budgeted_evidence(self, item, candidates, gaps, turn):
        selected, dropped, report = super()._select_budgeted_evidence(item, candidates, gaps, turn)
        self._merged_report = report
        return selected, dropped, report

    def _s2g_judge(self, item, evidence, turn):
        report = getattr(self, '_merged_report', {})
        proposed = parse_s2g_judge_output(report.get('output', ''))
        forced_empty = not evidence and proposed['sufficient']
        reasons = []
        if not evidence:
            reasons.append('empty_retained_evidence')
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
