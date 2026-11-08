"""Prepare readable priority cases; this never creates a human confirmation."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'20261103/dev400_gate_analysis'
OUT=Path(__file__).resolve().parent
cases=json.loads((WORK/'audit_dossier.json').read_text(encoding='utf-8'))['cases']
annotations={(r['dataset'],r['id']):r for r in json.loads((WORK/'audit_annotations.json').read_text(encoding='utf-8'))['cases']}
order=['dev_10150','dev_6759','dev_7100','dev_3498','dev_8548']
selected=sorted([r for r in cases if r['id'] in order],key=lambda r:order.index(r['id']))
assert len(selected)==5
lines=['# 优先5题：真实人工确认材料','',
       '当前尚无逐题人工确认。下列是原问题、gold、原计分及完整前后原句；AI初审放在每题末尾，仅供对照。',
       '真实审阅后，可填写gate_audit_human_reviewed.csv的人审列，或按ID、分类、事实/表述判断、原句依据在聊天逐题回复。文件名不表示已完成人审。']
for case in selected:
    p=case['paired'];i=case['first_divergence']['control']-1;a=annotations[case['dataset'],case['id']]
    lines+=['','## '+case['dataset']+'/'+case['id'],'',case['question'],'',
            'Gold：'+json.dumps(case['gold_answers'],ensure_ascii=False),'',
            'D：'+p['d_prediction']+'；EM='+str(p['d_em'])+'，F1='+str(p['d_f1']),'',
            'NoGate：'+p['nogate_prediction']+'；EM='+str(p['nogate_em'])+'，F1='+str(p['nogate_f1']),'',
            '首次分叉控制轮：'+str(i+1)+'；多耗token：'+str(p['d_minus_nogate_total_tokens']),'',
            '首个否决理由：'+case['divergence']['first_gate_reasons_json'],'',
            '### 分叉前NoGate实际所选完整原句']
    for e in case['NoGate_traces'][i]['evidence']:
        lines.append(f"- [{e['global_id']}] {e['title']}（corpus={e['corpus_index']}，sentence={e['sentence_id']}）：{e['sentence']}")
    lines+=['','### D最终完整原句']
    for e in case['D_traces'][-1]['evidence']:
        lines.append(f"- [{e['global_id']}] {e['title']}（corpus={e['corpus_index']}，sentence={e['sentence_id']}）：{e['sentence']}")
    lines+=['','### AI初审（未人工确认）',a['audit_class']+'；'+a['finding'],'',
            '### 你的人工判断（待填写）','- 具体否决在语义上是否成立？',
            '- 最终是否真正补出题目所需事实？','- 计分变化是事实修复还是答案别名/粒度？',
            '- 确认或修改分类，并注明原句ID。']
(OUT/'human_review_priority5.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Five complete before/after cases prepared; human confirmations not fabricated.')
