"""Export all frozen TEST EM regressions for offline review; no model requests."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import sys
import zipfile
sys.path.insert(0, str(Path.cwd()))
from model.response_control import extract_answer
from scripts.run_cached_response_ablation import answer_scores

ROOT = Path.cwd()
RUN = ROOT / 'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_test800'
OUT = ROOT / 'reports/20261102'
DATA = ROOT / 'research/20261030/relation_validation/data'
OUT.mkdir(parents=True, exist_ok=True)


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_support(label):
    meta = label['metadata']
    if 'facts' in meta:
        return {'facts': meta['facts'], 'decomposition': meta.get('decomposition', [])}
    context = meta.get('context', {})
    support = meta.get('supporting_facts', {})
    if not isinstance(context, dict) or not isinstance(support, dict):
        return {'metadata': meta}
    by_title = dict(zip(context.get('title', []), context.get('sentences', context.get('content', []))))
    return {'declared_supporting_facts': support, 'supporting_sentences': [
        {'title': title, 'sentence_id': sid, 'sentence': by_title.get(title, [])[sid]}
        for title, sid in zip(support.get('title', []), support.get('sent_id', []))
        if 0 <= sid < len(by_title.get(title, []))
    ]}


scored_path = RUN / 'analysis/scored_records.json'
labels_path = DATA / 'offline_labels/test800_labels.jsonl'
questions_path = DATA / 'test800_questions.jsonl'
scored = load(scored_path)
labels = {(r['dataset'], r['id']): r for line in labels_path.read_text().splitlines() for r in [json.loads(line)]}
questions = {(r['dataset'], r['id']): r for line in questions_path.read_text().splitlines() for r in [json.loads(line)]}
pairs = defaultdict(dict)
for row in scored:
    pairs[row['dataset'], row['id']][row['method']] = row
losses = sorted(k for k, v in pairs.items() if v['DRAG-Full']['em'] == 1 and v['Relation-D']['em'] == 0)
assert len(losses) == 29
assert Counter(k[0] for k in losses) == {'StrategyQA': 9, 'HotpotQA': 7, 'TriviaQA': 4, '2wiki': 9}
source_hashes = {str(p.relative_to(ROOT)): digest(p) for p in [scored_path, labels_path, questions_path]}
dossier = []
archive = OUT / 'DEEPSEEK_TEST_LOSS29_RAW_EVIDENCE.zip'
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
    for number, key in enumerate(losses, 1):
        dataset, qid = key
        entry = {'number': number, 'dataset': dataset, 'id': qid,
                 'question': questions[key]['question'], 'golden_answers': labels[key]['golden_answers'],
                 'offline_source_support': source_support(labels[key]), 'methods': {}}
        for method in ['DRAG-Full', 'Relation-D']:
            path = RUN / 'records' / method / f'{dataset}_{qid}.json'
            record = load(path)
            assert record['question'] == entry['question']
            assert record['prediction'] == pairs[key][method]['prediction']
            assert record['question_sha256'] == hashlib.sha256(record['question'].encode()).hexdigest()
            calls = [c for c in record['calls'] if c['phase'] == 'response']
            assert len(calls) == 9
            answers = []
            for call in calls:
                answer = extract_answer(call['output'], dataset)
                item = {k: call.get(k) for k in ['call_id', 'round', 'role', 'output', 'finish_reason', 'total_tokens']}
                item.update(extracted_answer=answer, scores=answer_scores(answer, entry['golden_answers'], 'strategyqa' if dataset == 'StrategyQA' else 'hotpotqa'))
                answers.append(item)
            final_judge = [a for a in answers if a['role'] == 'judge'][-1]
            assert final_judge['extracted_answer'] == record['prediction']
            assert final_judge['scores']['em'] == pairs[key][method]['em']
            assert final_judge['scores']['f1'] == pairs[key][method]['f1']
            source_hashes[str(path.relative_to(ROOT))] = digest(path)
            z.write(path, f'records/{method}/{path.name}')
            o = record['output']
            entry['methods'][method] = {
                'score': pairs[key][method], 'raw_path': str(path.relative_to(ROOT)),
                'record_sha256': digest(path),
                'answers': answers,
                'first_answer_prompt': calls[0].get('sent_messages', calls[0].get('actual_sent_prompt')),
                'retrieval_queries': [{
                    'query': e['query'],
                    'candidate_titles': [{'rank': p.get('rank'), 'id': p.get('id'), 'title': p.get('title')} for p in e['candidates']],
                    'selected': e['selected']
                } for e in record['retrieval_events']],
            }
            if method == 'Relation-D':
                entry['relation'] = {k: o.get(k) for k in [
                    'Relation_Plan', 'Relation_Plan_Uncertain', 'Relation_Stop_Reason',
                    'Relation_Evidence', 'Relation_Candidate_Registry', 'Coverage_Evidence_Tokens',
                    'Relation_Final_Sufficient']}
                entry['relation']['controls'] = [{k: v for k, v in t.items() if k not in ['prompt', 'raw_output', 'evidence']} for t in o['Relation_Trace']]
        dossier.append(entry)
    z.writestr('offline_labels_loss29.jsonl', ''.join(json.dumps(labels[k], ensure_ascii=False) + '\n' for k in losses))
    z.writestr('questions_loss29.jsonl', ''.join(json.dumps(questions[k], ensure_ascii=False) + '\n' for k in losses))
    z.writestr('scored_loss29.json', json.dumps([pairs[k][m] for k in losses for m in ['DRAG-Full', 'Relation-D']], ensure_ascii=False, indent=2))
    z.writestr('source_sha256.json', json.dumps(source_hashes, indent=2))
result = {
    'scope': 'All 29 TEST800 Full EM=1 / Relation-D EM=0 pairs; offline retrospective review only. Gold/source support never supplied to model or retrieval.',
    'selection': {'split': 'test800', 'Full_EM': 1, 'Relation_D_EM': 0, 'n': 29,
                  'per_dataset': dict(Counter(k[0] for k in losses))},
    'source_sha256': source_hashes, 'cases': dossier,
}
target = OUT / 'DEEPSEEK_TEST_LOSS29_DOSSIER.json'
target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({p.name: {'sha256': digest(p), 'bytes': p.stat().st_size} for p in [target, archive]}))
