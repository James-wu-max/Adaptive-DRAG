"""Offline only: compare frozen NoRelation400 with existing NoGate400."""
from pathlib import Path
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo
import ast
import csv
import datetime
import hashlib
import json
import sys

ROOT = Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG')
BASE = ROOT / 'research/20261104/norelation_validation'
OUT = ROOT / 'experiments/norelation_dev400_20261104'
RUN = OUT / 'norelation_records'
REF = ROOT / 'experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400'
REPORT = ROOT / 'reports/20261104/norelation_validation'
DATASETS = ('StrategyQA', 'HotpotQA', 'TriviaQA', '2wiki')
METHODS = ('Relation-D-NoGate', 'NoRelation')
sys.path.insert(0, str(ROOT))
from scripts.analyze_relation_validation import paired_test


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2,
                                    default=lambda x: x.item()) + '\n')


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    assert (OUT / 'queue_exit_code').read_text().strip() == '0'
    freeze = read(BASE / 'launch_freeze.json')
    assert sha(BASE / 'launch_freeze.json') == 'a15631dc8e3a1186924eab4bdae18d7f3161efffc8b458f5af394cfb4ef11810'
    for category in ('source_sha256', 'reference_and_data_sha256'):
        for name, expected in freeze[category].items():
            assert sha(ROOT / name) == expected, name
    for name, expected in freeze['source_sha256'].items():
        assert sha(RUN / 'source' / name) == expected, name
    assert all(read(OUT / 'engineering_checks.json').values())
    paths = {m: sorted(((RUN if m == 'NoRelation' else REF) / 'records' / m).glob('*.json')) for m in METHODS}
    raw = {m: {(r['dataset'], r['id']): (r, p) for p in paths[m] for r in [read(p)]} for m in METHODS}
    scored = {}
    for m in METHODS:
        all_scores = read((RUN if m == 'NoRelation' else REF) / 'analysis/scored_records.json')
        scored[m] = {(r['dataset'], r['id']): r for d in DATASETS for r in all_scores if r['method'] == m and r['dataset'] == d}
        assert len(raw[m]) == len(scored[m]) == 400
        assert set(raw[m]) == set(scored[m])
        assert Counter(d for d, _ in raw[m]) == Counter({d: 100 for d in DATASETS})
    assert set(raw[METHODS[0]]) == set(raw[METHODS[1]])
    keys = list(scored['NoRelation'])
    phases = {m: defaultdict(Counter) for m in METHODS}
    diagnostics = {m: Counter() for m in METHODS}
    fingerprints = {m: Counter() for m in METHODS}
    request_dates = {m: [] for m in METHODS}
    table = []
    headers = ['dataset', 'id', 'question', 'question_sha256']
    for prefix in ('nogate', 'norelation'):
        headers += [prefix + '_' + x for x in ('prediction', 'em', 'f1', 'total_tokens', 'prompt_tokens', 'completion_tokens', 'control_tokens', 'control_input_tokens', 'control_output_tokens', 'control_calls', 'answer_tokens', 'answer_input_tokens', 'answer_output_tokens', 'answer_calls', 'retrieval_calls', 'evidence_tokens', 'evidence_sentences', 'stop_reason', 'initial_visible_ids', 'initial_trimmed_ids', 'budget_removed_ids', 'log_path', 'log_sha256', 'run_id')]
    headers += ['delta_em_nogate_minus_norelation', 'delta_f1_nogate_minus_norelation', 'delta_total_tokens_nogate_minus_norelation', 'delta_control_tokens_nogate_minus_norelation', 'delta_answer_tokens_nogate_minus_norelation', 'initial_visible_candidates_same', 'initial_dense_candidates_same', 'source_freeze_sha256']
    for key in keys:
        row = [key[0], key[1]]
        a = raw['NoRelation'][key][0]
        b = raw['Relation-D-NoGate'][key][0]
        assert a['question'] == b['question'] and a['question_sha256'] == b['question_sha256']
        row += [a['question'], a['question_sha256']]
        item_phases = {}
        for m in METHODS:
            r, path = raw[m][key]
            s = scored[m][key]
            assert r['status'] == s['status'] == 'completed'
            assert r['prediction'] == s['prediction']
            assert r['unknown_usage_calls'] == 0
            assert r['total_tokens'] == s['total_tokens'] == sum(c['total_tokens'] for c in r['calls'])
            assert r['prompt_tokens'] + r['completion_tokens'] == r['total_tokens']
            answer = [c for c in r['calls'] if c['phase'] == 'response']
            control = [c for c in r['calls'] if c['phase'] != 'response']
            assert len(answer) == 9 and len(control) <= 4 and r['retrieval_calls'] <= 4
            assert Counter(c['role'] for c in answer) == Counter({'proponent': 3, 'opponent': 3, 'judge': 3})
            assert all(c['max_new_tokens'] == 256 for c in answer)
            assert all(c['max_new_tokens'] == 512 for c in control)
            item_phases[m] = {}
            for phase, calls in [('control', control), ('answer', answer)]:
                v = {'calls': len(calls), **{k: sum(c[k] for c in calls) for k in ('total_tokens', 'prompt_tokens', 'completion_tokens')}}
                phases[m][phase].update(v)
                item_phases[m][phase] = v
            for c in r['calls']:
                p = c['request_parameters']
                assert p['model'] == 'deepseek-flash' and p['temperature'] == 0
                assert p['extra_body']['thinking']['type'] == 'disabled'
                assert not p.get('tools') and not p.get('functions')
                assert (p.get('response_format') == {'type': 'json_object'}) == (c['phase'] != 'response')
                assert c.get('model_seed') is None
                assert c['total_tokens'] == c['prompt_tokens'] + c['completion_tokens']
                fingerprints[m][str(c.get('system_fingerprint'))] += 1
                if type(c.get('provider_created')) is int:
                    request_dates[m].append(c['provider_created'])
                diagnostics[m]['output_length_finished_calls'] += c.get('finish_reason') == 'length'
            prefix = 'NoRelation' if m == 'NoRelation' else 'Relation'
            o = r['output']; trace = o[prefix + '_Trace']; evidence = o[prefix + '_Evidence']
            assert o['Coverage_Evidence_Tokens'] <= 900 and len(evidence) <= 8
            assert all(t['raw_input_tokens'] <= 3800 for t in trace)
            if m == 'NoRelation':
                assert all(set(t['parsed_output']) == {'pick', 'enough', 'gap'} for t in trace if t['parsed_output'])
            diagnostics[m]['controls'] += len(trace)
            diagnostics[m]['trimmed_controls'] += sum(bool(t['candidates_trimmed']) for t in trace)
            diagnostics[m]['parse_empty_controls'] += sum(not t['parsed_output'] for t in trace)
            diagnostics[m]['guarded_controls'] += sum(bool(t['base_guard_reasons']) for t in trace)
            diagnostics[m]['budget_removed_controls'] += sum(t['selected_before_budget'] != t['selected_after_budget'] for t in trace)
            diagnostics[m]['empty_final_packages'] += not bool(evidence)
            diagnostics[m]['final_sufficient'] += bool(o[prefix + '_Final_Sufficient'])
            diagnostics[m]['stop:' + o[prefix + '_Stop_Reason']] += 1
            if m == 'Relation-D-NoGate':
                assert all(not t['relation_gate_enabled'] and not t['gate_veto'] for t in trace)
            diagnostics[m]['initial_visible_sentences_total'] += len(trace[0]['candidate_ids'])
            budget_removed = [sorted(set(t['selected_before_budget']) - set(t['selected_after_budget'])) for t in trace]
            ctl = item_phases[m]['control']; ans = item_phases[m]['answer']
            row += [s['prediction'], s['em'], s['f1'], r['total_tokens'], r['prompt_tokens'], r['completion_tokens'], ctl['total_tokens'], ctl['prompt_tokens'], ctl['completion_tokens'], ctl['calls'], ans['total_tokens'], ans['prompt_tokens'], ans['completion_tokens'], ans['calls'], r['retrieval_calls'], o['Coverage_Evidence_Tokens'], len(evidence), o[prefix + '_Stop_Reason'], json.dumps(trace[0]['candidate_ids']), json.dumps(trace[0]['trimmed_candidate_ids']), json.dumps(budget_removed), str(path), sha(path), str((RUN if m == 'NoRelation' else REF).relative_to(ROOT))]
        visible_same = a['output']['NoRelation_Trace'][0]['candidate_ids'] == b['output']['Relation_Trace'][0]['candidate_ids']
        dense_same = a['retrieval_events'][0]['candidates'] == b['retrieval_events'][0]['candidates']
        assert dense_same
        diagnostics['NoRelation']['initial_visibility_matches_NoGate'] += visible_same
        sa = scored['NoRelation'][key]; sb = scored['Relation-D-NoGate'][key]
        row += [sb['em'] - sa['em'], sb['f1'] - sa['f1'], sb['total_tokens'] - sa['total_tokens'], item_phases[METHODS[0]]['control']['total_tokens'] - item_phases[METHODS[1]]['control']['total_tokens'], item_phases[METHODS[0]]['answer']['total_tokens'] - item_phases[METHODS[1]]['answer']['total_tokens'], visible_same, dense_same, sha(BASE / 'launch_freeze.json')]
        assert len(row) == len(headers)
        table.append(row)
    # Execute the exact frozen pure-ledger function without importing model runtimes.
    helper = ROOT / 'research/20261103/dev400_ablations/resume2/complete_resume.py'
    fn = next(x for x in ast.parse(helper.read_text()).body if isinstance(x, ast.FunctionDef) and x.name == 'physical_ledger')
    ns = {'Counter': Counter, 'defaultdict': defaultdict, 'datetime': datetime, 'ZoneInfo': ZoneInfo}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(helper), 'exec'), ns)
    ledger = ns['physical_ledger']([r for r, _ in raw['NoRelation'].values()])
    assert ledger['counts']['sent_calls'] == 3232 and ledger['counts']['known_tokens'] == 2506370
    assert ledger['counts'].get('unknown_usage_calls', 0) == 0
    summary = {}
    for m in METHODS:
        summary[m] = {}
        for d in DATASETS:
            group = [scored[m][k] for k in keys if k[0] == d]
            summary[m][d] = {'n': len(group), **{metric: sum(x[metric] for x in group) / len(group) for metric in ('em', 'f1')}, **{metric: sum(x[metric] for x in group) for metric in ('total_tokens', 'prompt_tokens', 'completion_tokens', 'llm_calls', 'retrieval_calls')}}
    human = REPORT / 'gate_audit_human_reviewed.csv'
    humans = list(csv.DictReader(human.open(encoding='utf-8-sig', newline='')))
    assert len(humans) == 30
    human_count = sum(r['human_confirmed'].strip().lower() == 'true' for r in humans)
    result = {'scope': 'Exploratory DEV400 NoGate minus NoRelation; previous Holm6 and prior exploratory tests unchanged.', 'paired': paired_test(scored['NoRelation'], scored['Relation-D-NoGate']), 'groups': summary, 'phase_costs': phases, 'diagnostics': diagnostics, 'fingerprints_all_logical_calls': fingerprints, 'provider_created_ranges_utc': {m: [datetime.datetime.fromtimestamp(min(v), datetime.timezone.utc).isoformat(), datetime.datetime.fromtimestamp(max(v), datetime.timezone.utc).isoformat()] for m, v in request_dates.items()}, 'new_NoRelation_physical_ledger': ledger, 'freeze_sha256': sha(BASE / 'launch_freeze.json'), 'verified_source_files': len(freeze['source_sha256']), 'verified_reference_and_data_files': len(freeze['reference_and_data_sha256']), 'human_confirmed_count': human_count, 'human_review_total': 30, 'old_Holm6_result_sha256': sha(ROOT / 'reports/20261103/DEEPSEEK_DEV400_ABLATIONS_RESULTS.json'), 'fee_scope': 'Only new physical API calls; supplier usage/timestamp, official peak/offpeak rates. Local compute unpriced. November4 is a normal weekday. Not a provider bill.', 'generic_evaluator_defaults_not_used': ['dominated_by_NoRetDebate', 'joint_goal_point_estimate', 'stop_baseline']}
    dump(REPORT / 'analysis_results_v2.json', result)
    dump(REPORT / 'paired_matrix.json', {'nogate_vs_norelation': {'headers': headers, 'rows': table}})
    dump(BASE / 'experiment_state.json', {'stage': 'offline_statistics_complete_human_review_pending' if human_count < 30 else 'complete', 'queue_exit_code': 0, 'report_directory': str(REPORT), 'human_confirmed_count': human_count, 'prediction_records_complete': 400, 'no_new_model_calls_in_analysis': True})
    print(json.dumps({k: result[k] for k in ('paired', 'phase_costs', 'diagnostics', 'new_NoRelation_physical_ledger', 'human_confirmed_count')}, ensure_ascii=False, default=lambda x: x.item()))


if __name__ == '__main__':
    main()
