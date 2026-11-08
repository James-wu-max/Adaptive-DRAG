"""Independent RFC4180 round trip and research-table reconciliation."""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,math,random,sys
folder=Path(sys.argv[1]);matrices=json.loads((folder/'csv_matrices.json').read_text(encoding='utf-8'))
results=json.loads((folder/'analysis_results.json').read_text(encoding='utf-8'));selection=json.loads((folder/'audit_selection.json').read_text(encoding='utf-8'))
loaded={};checks={}
for name,table in matrices.items():
    with (folder/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);rows=list(reader);assert reader.fieldnames==table['headers']
    assert len(rows)==len(table['rows'])
    for row,expected in zip(rows,table['rows']):
        for column,value in zip(table['headers'],expected):
            actual=row[column]
            if value is None:assert actual==''
            elif isinstance(value,bool):assert actual==str(value).lower()
            elif isinstance(value,(int,float)):assert math.isclose(float(actual),value,rel_tol=0,abs_tol=1e-12)
            else:assert actual==value,(name,column)
    loaded[name]=rows;checks[name]={'rows':len(rows),'columns':len(table['headers']),'all_cells_roundtrip_match':True}
p=loaded['paired_results'];g=loaded['gate_divergence'];a=loaded['gate_audit']
assert len({(r['dataset'],r['id']) for r in p})==400
assert {(r['dataset'],r['id']) for r in p}=={(r['dataset'],r['id']) for r in g}
assert Counter(r['dataset'] for r in p)=={'StrategyQA':100,'HotpotQA':100,'TriviaQA':100,'2wiki':100}
stats=results['statistics']
assert math.isclose(sum(float(r['nogate_minus_noret_em']) for r in p)/400,stats['delta_macro_em'],abs_tol=1e-12)
assert math.isclose(sum(float(r['nogate_minus_noret_f1']) for r in p)/400,stats['delta_macro_f1'],abs_tol=1e-12)
assert math.isclose(sum(int(r['nogate_total_tokens']) for r in p)/sum(int(r['noret_total_tokens']) for r in p),stats['total_token_ratio'],abs_tol=1e-12)
assert sum(int(r['d_minus_nogate_total_tokens']) for r in p)==292234
assert sum(r['gate_causal_confirmed']=='true' for r in g)==100
assert sum(r['first_behavior_divergence']=='no_behavior_difference' for r in g)==300
assert sum(int(r['answer_same_input_different_output_count']) for r in g)==0
for r in g:
    actions=json.loads(r['post_D_actions_json'])
    if actions:assert actions[0]['query'] is None,'Pre-gate query counted as post-gate retrieval'
frame=[tuple(k) for k in selection['frame_keys']]
assert frame==sorted(frame) and random.Random(20261103).sample(frame,25)==[tuple(k) for k in selection['random_sample_keys']]
assert len(a)==30 and sum(r['sampling_method']=='all_EM_or_F1_changed' for r in a)==5
assert sum(r['sampling_method']=='fixed_random_unchanged_EM_F1_cost_increased' for r in a)==25
assert all(r['human_review_status']=='待人工确认' and not r['human_classification'] and not r['human_notes'] for r in a)
for r in a:
    for field in ['cited_before_original_sentences_json','cited_after_original_sentences_json']:
        for quote in json.loads(r[field]):assert hashlib.sha256(quote['sentence'].encode()).hexdigest()==quote['sentence_sha256']
checks.update({'paired_macro_and_total_ratio_reconciled':True,'all_400_gate_rows_including_300_no_divergence':True,'fixed_audit_selection_reproduced':True,'all_quoted_original_sentence_SHA256_valid':True,'human_confirmed_audits':0,'AI_first_review_rows':30,'new_experimental_model_calls':0,'new_retrieval_calls':0})
(folder/'validation_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(checks,ensure_ascii=True))
