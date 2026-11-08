"""Build a traceable qualitative report from the exported loss29 evidence; stdlib only."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import zipfile

HERE = Path(__file__).resolve().parent
dossier = json.loads((HERE / 'DEEPSEEK_TEST_LOSS29_DOSSIER.json').read_text(encoding='utf-8'))
annotations = json.loads((HERE / 'DEEPSEEK_TEST_LOSS29_ANNOTATIONS.json').read_text(encoding='utf-8'))
cases = {(r['dataset'], r['id']): r for r in dossier['cases']}
reviews = annotations['cases']
assert len(reviews) == len(cases) == 29
assert {(r['dataset'], r['id']) for r in reviews} == set(cases)
assert len({r['number'] for r in reviews}) == 29
category_counts = Counter(r['primary'] for r in reviews)
dataset_counts = Counter(r['dataset'] for r in reviews)
budget_drops = [c['number'] for c in cases.values() if any(t['selected_before_budget'] != t['selected_after_budget'] for t in c['relation']['controls'])]
candidate_trims = [c['number'] for c in cases.values() if any(t['candidates_trimmed'] for t in c['relation']['controls'])]
early_correct = [c['number'] for c in cases.values() if any(a['scores']['em'] == 1 for a in c['methods']['Relation-D']['answers'] if a['role'] == 'judge' and a['round'] < 2)]
early_wording = sum(r['primary'] == '表述' and r['number'] in early_correct for r in reviews)
assert len(early_correct) == 8 and not budget_drops and not candidate_trims
raw_records = {}
with zipfile.ZipFile(HERE / 'DEEPSEEK_TEST_LOSS29_RAW_EVIDENCE.zip') as archive:
    labels = {(r['dataset'], r['id']): r for line in archive.read('offline_labels_loss29.jsonl').decode().splitlines() for r in [json.loads(line)]}
    for key, case in cases.items():
        for method, item in case['methods'].items():
            member = 'records/' + method + '/' + key[0] + '_' + key[1] + '.json'
            content = archive.read(member)
            assert hashlib.sha256(content).hexdigest() == item['record_sha256']
            raw = json.loads(content)
            assert len([c for c in raw['calls'] if c['phase'] == 'response']) == 9
            assert raw['prediction'] == item['score']['prediction']
            raw_records[key, method] = raw


def quote_ref(key, case, ref):
    kind = ref['kind']
    raw = raw_records[key, ref.get('method', 'Relation-D')]
    if kind in ['evidence', 'registry']:
        field = 'Relation_Evidence' if kind == 'evidence' else 'Relation_Candidate_Registry'
        source = next(x for x in raw['output'][field] if x['global_id'] == ref['id'])
        visible = [t['control_call'] for t in raw['output']['Relation_Trace'] if ref['id'] in t['candidate_ids']]
        location = f"D {field}[global_id={ref['id']}]; {source['title']}; corpus={source['corpus_index']}; sentence_id={source['sentence_id']}; 可见控制轮={visible}"
        text = source['sentence']
    elif kind == 'answer':
        call = next(c for c in raw['calls'] if c['phase'] == 'response' and c['role'] == ref['role'] and c['round'] == ref['round'] - 1)
        location = f"D calls[call_id={call['call_id']}]; 回答第{ref['round']}轮 {ref['role']}"
        text = call['output']
    elif kind == 'retrieval':
        event = raw['retrieval_events'][ref['event'] - 1]
        source = next(p for p in event['candidates'] if p['corpus_index'] == ref['corpus_index'])
        selected = any(p.get('corpus_index') == ref['corpus_index'] for p in event['selected'])
        location = f"{ref['method']} retrieval_events[{ref['event'] - 1}]; dense rank={source.get('rank')}; selected={selected}; {source['title']}; corpus={ref['corpus_index']}"
        whole = source['contents']
        assert ref['quote'] in whole, (key, ref)
        start = whole.index(ref['quote'])
        text = whole[max(0, start - 80):start + len(ref['quote']) + 240]
    elif kind == 'label':
        meta = labels[key]['metadata']
        context = meta['context']
        index = context['title'].index(ref['title'])
        text = context.get('sentences', context.get('content'))[index][ref['sentence_id']]
        location = f"offline_labels_loss29.jsonl; metadata.context {ref['title']}; sentence_id={ref['sentence_id']}"
    elif kind == 'control':
        step = next(t for t in raw['output']['Relation_Trace'] if t['control_call'] == ref['step'])
        fields = ['parsed_output', 'plan_uncertain', 'gate_active', 'gate_result', 'enough_reported', 'enough_accepted', 'selected_before_budget', 'selected_after_budget']
        text = json.dumps({k: step.get(k) for k in fields}, ensure_ascii=False)
        location = f"D output.Relation_Trace[control_call={ref['step']}]"
    else:
        raise ValueError(kind)
    if ref.get('quote') and kind != 'retrieval':
        assert ref['quote'] in text, (key, ref)
    return {'location': location, 'text': text}


def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


lines = [
    '# DeepSeek TEST800：29道严格EM退步题逐题诊断', '',
    '## Material Passport', '',
    '- 日期：2026-11-02（北京时间）。',
    '- 范围：完整TEST800中，DRAG-Full严格EM=1、Relation-D严格EM=0的全部29题，无抽样删题。',
    '- 方法：输出后单助手、非盲定性复核；每题核对问题、gold、计划/绑定、候选与最终包、回答轮次，并按需要对照Full检索。不是双人标注、因果消融或AUDIT100。',
    '- Verification Status: VERIFIED 仅指记录筛选、来源哈希、引用定位和逐轮评分核验；人工分类仍属于可修订诊断。',
    '- 不新增API请求，不启用Adaptive，不修改预测、提示、方法、标准答案或既有Holm结果。',
    '- 原始证据：DEEPSEEK_TEST_LOSS29_RAW_EVIDENCE.zip；结构化轨迹：DEEPSEEK_TEST_LOSS29_DOSSIER.json；可编辑注释：DEEPSEEK_TEST_LOSS29_ANNOTATIONS.json。', '',
    '## 总体分布与阅读边界', '',
    '数据集分布：' + '；'.join(f'{k} {v}题' for k, v in dataset_counts.items()) + '。', '',
    '| 主分类 | 题数 |', '|---|---:|',
    *[f'| {k} | {v} |' for k, v in category_counts.items()], '',
    '每题只设一个主分类用于加总，但允许多个次要问题。主分类表示有证据的主要故障位置或候选解释，不是通过反事实重跑证明的根因。标注疑点单列，不强塞进方法错误。', '',
    '11道表述类是严格EM与输出范围/别名形式不一致的诊断，不等于11道都已通过语义正确性审计；其中附加别称、缺另一侧证据、书名源片段缺失等问题单列。不能据此给D单边放宽评分或推算修复后的显著性。', '',
    f'本29题中，已选证据在预算步骤被删的题数={len(budget_drops)}；控制候选因输入预算被裁掉的题数={len(candidate_trims)}。这里的“证据选择/压缩”主要指控制器pick遗漏可见相关句；Top20到Top3的丢失归“检索/重排”。日志为0不代表候选生成不存在每段最多12句等固有窗口限制。', '',
    f'有{len(early_correct)}题的前两轮裁判曾命中原严格EM，编号为{early_correct}。其中{early_wording}题主要为后续扩写表述，{len(early_correct) - early_wording}题为答案方向/实体转错。这仅定位已发生的轮次变化，未定义早停规则，也未用gold择轮替换最终预测。', '',
    '这是只看退步题的条件性清单，不能用分类占比代表全部800题错误率，也不能据此判断某项修复的净收益；Full答对也可能依靠外部知识而非完整检索链。', '',
    '## 分类标准', '',
    *[f'- **{k}**：{v}' for k, v in annotations['primary_definitions'].items()], '',
    '## 全部29题索引', '',
    '| 编号 | 数据集/ID | 中文问题 | 主分类 | 置信度 |', '|---:|---|---|---|---|',
]
for review in reviews:
    lines.append(f"| {review['number']:02d} | {review['dataset']}/{review['id']} | {cell(review['question_zh'])} | {review['primary']} | {review['confidence']} |")
lines += ['', '## 逐题记录', '']
resolved_reviews = []
for review in reviews:
    key = review['dataset'], review['id']
    case = cases[key]
    assert review['number'] == case['number']
    assert case['methods']['DRAG-Full']['score']['em'] == 1
    assert case['methods']['Relation-D']['score']['em'] == 0
    refs = [quote_ref(key, case, ref) for ref in review['refs']]
    judges = [a for a in case['methods']['Relation-D']['answers'] if a['role'] == 'judge']
    enriched = dict(review, question=case['question'], golden_answers=case['golden_answers'],
                    Full=case['methods']['DRAG-Full']['score'], Relation_D=case['methods']['Relation-D']['score'],
                    judge_trajectory=judges, evidence_references=refs, user_notes='')
    resolved_reviews.append(enriched)
    full = enriched['Full']
    rel = enriched['Relation_D']
    lines += [f"### {review['number']:02d}. {review['dataset']}/{review['id']} — {review['primary']}", '',
              '**原题**：' + case['question'], '', '**中文**：' + review['question_zh'], '',
              '**应核对的关系/事实**：' + review['required_evidence'], '',
              '**Gold（冻结全部别名）**：' + compact(case['golden_answers']), '',
              '**Full最终答案**：' + full['prediction'] + f"（EM={full['em']:.0f}，F1={full['f1']:.4f}）。", '',
              '**D最终答案**：' + rel['prediction'] + f"（EM={rel['em']:.0f}，F1={rel['f1']:.4f}）。", '',
              f"**主分类/置信度**：{review['primary']} / {review['confidence']}。次要标签：{'、'.join(review['secondary'])}。", '',
              '**发现**：' + review['finding'], '', '**边界/待核**：' + review['boundary'], '',
              '**D三轮裁判轨迹（仅离线诊断，不改最终计分）**：', '',
              '| 回答轮次 | 提取答案 | 原规则EM |', '|---:|---|---:|']
    lines += [f"| {a['round'] + 1} | {cell(a['extracted_answer'])} | {a['scores']['em']:.0f} |" for a in judges]
    lines += ['', '**检索控制状态**：' + compact({
        'stop': case['relation']['Relation_Stop_Reason'],
        'plan_uncertain': case['relation']['Relation_Plan_Uncertain'],
        'final_sufficient': case['relation']['Relation_Final_Sufficient'],
        'evidence_tokens': case['relation']['Coverage_Evidence_Tokens'],
        'D_logical_tokens': rel['total_tokens'], 'Full_logical_tokens': full['total_tokens'],
    }), '', '**关键原文与定位**：', '']
    for i, ref in enumerate(refs, 1):
        lines += [f"{i}. `{ref['location']}`", '', '> ' + ref['text'].replace('\n', '\n> '), '']
    lines += ['**原始完整记录**：', '',
              '- `' + case['methods']['DRAG-Full']['raw_path'] + '`',
              '- `' + case['methods']['Relation-D']['raw_path'] + '`', '',
              '**你的分析/下一步决定**：待填写。', '', '---', '']
result = {'scope': annotations['scope'], 'selection': dossier['selection'],
          'primary_counts': dict(category_counts), 'early_correct_case_numbers': early_correct,
          'budget_drop_case_numbers': budget_drops, 'candidate_trim_case_numbers': candidate_trims,
          'checks': {'all_29_exact_loss_pairs': True, 'raw_records_sha256_verified': 58,
                     'nine_response_calls_per_record': True, 'all_references_resolved': True,
                     'source_scored_records_unchanged': 'Original score records retained; verification manifest records input digests'},
          'cases': resolved_reviews}
(HERE / 'DEEPSEEK_TEST_LOSS29_REVIEW.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(HERE / 'DEEPSEEK_TEST_LOSS29_REVIEW_ZH.md').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({'primary_counts': dict(category_counts), 'early_correct': early_correct, 'all_references_resolved': True}, ensure_ascii=False))
