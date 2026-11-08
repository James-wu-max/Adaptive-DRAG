"""Offline census; preserve frozen records, scoring, statistics and human fields."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import sys

ROOT = Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG')
B = ROOT / 'reports/20261104/norelation_validation'
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT))
from run_cached_response_ablation import answer_scores
from model.response_control import extract_answer


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    return json.loads(Path(p).read_text())


def main():
    freeze = read(ROOT / 'research/20261104/norelation_validation/launch_freeze.json')
    for group in ('source_sha256', 'reference_and_data_sha256'):
        for name, expected in freeze[group].items():
            assert sha(ROOT / name) == expected, name
    labels = {(r['dataset'], r['id']): r['golden_answers'] for line in (ROOT / 'research/20261030/relation_validation/data/offline_labels/dev400_labels.jsonl').read_text().splitlines() for r in [json.loads(line)]}
    pairs = list(csv.DictReader((B / 'nogate_vs_norelation.csv').open(encoding='utf-8-sig', newline='')))
    checks = []; cases = []; counters = Counter()
    for pair in pairs:
        key = pair['dataset'], pair['id']
        raws = {m: read(pair[m + '_log_path']) for m in ('nogate', 'norelation')}
        issues = []; counts = Counter(); evidence = {}; metadata = {}
        for m, r in raws.items():
            def check(condition, message):
                if not condition: issues.append(m + ':' + message)
            prefix = 'Relation' if m == 'nogate' else 'NoRelation'
            o = r['output']; traces = o[prefix + '_Trace']; registry = {x['global_id']: x for x in o[prefix + '_Candidate_Registry']}
            check(sha(pair[m + '_log_path']) == pair[m + '_log_sha256'], 'raw_hash')
            check(hashlib.sha256(r['question'].encode()).hexdigest() == r['question_sha256'] == pair['question_sha256'], 'question_hash')
            scores = answer_scores(r['prediction'] or 'Unknown', labels[key], 'strategyqa' if key[0] == 'StrategyQA' else 'hotpotqa')
            check(all(abs(scores[k] - float(pair[m + '_' + k])) < 1e-12 for k in ('em', 'f1')), 'frozen_score_recompute')
            check(r['prediction'] == pair[m + '_prediction'] == extract_answer(o['pred'], key[0]), 'final_prediction')
            check(r['unknown_usage_calls'] == 0 and r['status'] == 'completed', 'status_or_usage')
            answer = [c for c in r['calls'] if c['phase'] == 'response']
            check(len(answer) == 9 and Counter(c['role'] for c in answer) == Counter({'proponent': 3, 'opponent': 3, 'judge': 3}), 'answer_grid')
            check(all(Counter(c['role'] for c in answer if c['round'] == j) == Counter({'proponent': 1, 'opponent': 1, 'judge': 1}) for j in range(3)), 'round_grid')
            for token in ('prompt_tokens', 'completion_tokens', 'total_tokens'):
                check(r[token] == sum(c[token] for c in r['calls']) == int(pair[m + '_' + token]), token + '_sum')
            for c in r['calls']:
                check(c['estimate_sent_with_margin'] <= c['input_limit'], 'input_budget')
                check(c['total_tokens'] == c['prompt_tokens'] + c['completion_tokens'], 'call_usage_sum')
                p = c['request_parameters']
                check(p['model'] == 'deepseek-flash' and p['temperature'] == 0 and p['extra_body']['thinking'] == {'type': 'disabled'}, 'model_contract')
                check(not p.get('tools') and not p.get('functions') and c['model_seed'] is None, 'tools_or_seed')
                check(c['max_new_tokens'] == (256 if c['phase'] == 'response' else 512), 'output_budget')
                check(bool(p.get('response_format')) == (c['phase'] != 'response'), 'JSON_scope')
            corpus = {int(c['corpus_index']): c['contents'] for e in r['retrieval_events'] for c in e['candidates']}
            for s in registry.values():
                counts[m + '_registry_sentences'] += 1
                check(hashlib.sha256(s['sentence'].encode()).hexdigest() == s['sentence_sha256'], 'sentence_hash')
                start, end = s['char_span']
                check(corpus[s['corpus_index']][start:end] == s['sentence'], 'sentence_original_span')
            for t in traces:
                check(t['raw_input_tokens'] <= 3800 and t['evidence_tokens'] <= 900 and len(t['selected_after_budget']) <= 8, 'trace_budget')
                check(all(x in t['candidate_ids'] for x in t['selected_before_filter']), 'selected_not_visible')
                for s in t['evidence']:
                    check(s == registry[s['global_id']], 'trace_sentence_registry')
            evidence[m] = o[prefix + '_Evidence']
            check(len(evidence[m]) <= 8 and o['Coverage_Evidence_Tokens'] <= 900, 'final_budget')
            check(r['retrieval_calls'] <= 4 and len(traces) <= 4, 'round_caps')
            metadata[m] = {'prediction': r['prediction'], 'em': scores['em'], 'f1': scores['f1'], 'control_count': len(traces), 'retrieval_count': r['retrieval_calls'], 'stop': o[prefix + '_Stop_Reason'], 'judges': [c['output'] for c in answer if c['role'] == 'judge'], 'log_path': pair[m + '_log_path'], 'log_sha256': pair[m + '_log_sha256']}
        amap = {c['key']: c for c in raws['nogate']['calls']}
        bmap = {c['key']: c for c in raws['norelation']['calls']}
        shared = set(amap) & set(bmap)
        common_different_output = [k for k in shared if amap[k]['output'] != bmap[k]['output']]
        same_answer_inputs = [a['key'] == b['key'] for a, b in zip([c for c in raws['nogate']['calls'] if c['phase'] == 'response'], [c for c in raws['norelation']['calls'] if c['phase'] == 'response'])]
        textsets = {m: {s['sentence_sha256'] for s in ev} for m, ev in evidence.items()}
        score_changed = any(abs(float(pair[x])) > 1e-12 for x in ('delta_em_nogate_minus_norelation', 'delta_f1_nogate_minus_norelation'))
        prediction_changed = pair['nogate_prediction'] != pair['norelation_prediction']
        row = {'dataset': key[0], 'id': key[1], 'all_engineering_checks_pass': not issues, 'issues_json': json.dumps(issues), 'score_recomputed': not any('score' in x for x in issues), 'shared_request_keys': len(shared), 'same_request_different_output': len(common_different_output), 'identical_answer_inputs': sum(same_answer_inputs), 'same_final_sentence_text_set': textsets['nogate'] == textsets['norelation'], 'score_changed': score_changed, **counts}
        row['prediction_changed'] = prediction_changed
        checks.append(row)
        counters['pairs'] += 1; counters['engineering_fail_pairs'] += bool(issues); counters['score_changed_pairs'] += score_changed; counters['same_request_different_output'] += len(common_different_output); counters['shared_request_keys'] += len(shared)
        counters['same_final_sentence_text_set_pairs'] += row['same_final_sentence_text_set']
        counters['prediction_changed_pairs'] += prediction_changed
        if prediction_changed:
            common = textsets['nogate'] & textsets['norelation']
            compact = lambda ss: [{'id': s['global_id'], 'title': s['title'], 'text': s['sentence']} for s in ss]
            cases.append({'dataset': key[0], 'id': key[1], 'question': raws['nogate']['question'], 'gold': labels[key], 'score_changed': score_changed, 'methods': metadata, 'common_evidence': compact([s for s in evidence['nogate'] if s['sentence_sha256'] in common]), 'nogate_only': compact([s for s in evidence['nogate'] if s['sentence_sha256'] not in common]), 'norelation_only': compact([s for s in evidence['norelation'] if s['sentence_sha256'] not in common]), 'same_request_different_output': len(common_different_output), 'identical_answer_inputs': sum(same_answer_inputs), 'nogate_plan': raws['nogate']['output']['Relation_Plan']})
    assert len(checks) == 400 and len(cases) == 56
    assert not counters['engineering_fail_pairs'], [x for x in checks if not x['all_engineering_checks_pass']][:3]
    payload = {'norelation_pair_checks': {'headers': list(checks[0]), 'rows': [list(x.values()) for x in checks]}}
    (B / 'pair_check_matrix.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    (B / 'norelation_changed_cases.json').write_text(json.dumps(cases, ensure_ascii=False, indent=2) + '\n')
    (B / 'pair_check_summary.json').write_text(json.dumps(dict(counters), indent=2) + '\n')
    print(json.dumps(dict(counters)))


if __name__ == '__main__':
    main()
