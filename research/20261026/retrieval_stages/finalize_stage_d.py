"""Verify the completed corrected D pilot and export all-stage paired data."""
from pathlib import Path
from collections import Counter,defaultdict
from types import SimpleNamespace
import datetime,hashlib,json,sqlite3,statistics,sys
sys.path.insert(0,str(Path('.').resolve()))
from model.coverage_budget_drag import CoverageBudgetDRAG
from model.merged_coverage_drag import MergedCoverageDRAG
from model.s2g_drag import parse_s2g_judge_output,parse_evidence_global_ids
from flashrag.prompt import PromptTemplate
from scripts.analyze_additional_benchmarks import mcnemar,bootstrap_f1
import numpy as np
BASE=Path('research/20261026/retrieval_stages')
RUNS={
 'A':Path('experiments/retrieval_stage_A_100x4_20261027'),
 'B_old':Path('experiments/retrieval_stage_B_100x4_20261027'),
 'C_diagnostic':Path('experiments/retrieval_stage_C_100x4_20261027'),
 'C':Path('experiments/retrieval_stage_C_stable_100x4_20261027'),
 'D_diagnostic':Path('experiments/retrieval_stage_D_100x4_20261027'),
 'D':Path('experiments/retrieval_stage_D_schema_fixed_100x4_20261027')}
run=RUNS['D'];out=run/'analysis';out.mkdir(exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def write(name,value):(out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
samples=[json.loads(line) for line in (BASE/'samples100.jsonl').read_text().splitlines() if line.strip()]
sample_map={(r['dataset'],r['id']):r for r in samples};datasets=list(dict.fromkeys(r['dataset'] for r in samples))
contract=read(run/'comparison_contract.json');variants=contract['variants'];summary=read(run/'summary.json')
assert int((run/'queue_exit_code').read_text())==0
assert summary['status']=='completed' and summary['completed_method_samples']==summary['target_method_samples']==3200
records={};checks=Counter();protocol=Counter();phases=defaultdict(Counter);final_evidence=[]
template=PromptTemplate({'framework':'hf','generator_max_input_len':4096,'generator_model_path':str(Path('models/Llama-3.1-8B-Instruct').resolve()),'generator_model':'llama3-8B-instruct'})
controller=MergedCoverageDRAG.__new__(MergedCoverageDRAG);controller.prompt_template=template
for f in (run/'records').glob('*/*.json'):
 r=read(f);key=(r['dataset'],r['id'],r['variant']);assert key not in records
 sample=sample_map[key[:2]];assert r['question']==sample['question'] and r['golden_answers']==sample['golden_answers']
 assert r['status']=='completed' and not r['error']
 for field in ('prompt_tokens','completion_tokens','total_tokens'):
  assert r[field]==sum(e[field] for e in r['generation_events'])
 assert r['total_tokens']==r['prompt_tokens']+r['completion_tokens']
 assert r['llm_calls']==len(r['generation_events']) and r['retriever_calls']==len(r['search_events'])
 assert sum(e['phase']=='response' for e in r['generation_events'])==9
 checks['records_with_nine_answer_calls']+=1;records[key]=r
 if r['variant']!='Gap_DRAG_D900':
  old=read(RUNS['C']/'records'/r['variant']/f.name)
  fields=('dataset','id','question','golden_answers','status','prediction','em','f1','llm_calls','retriever_calls','prompt_tokens','completion_tokens','total_tokens','output')
  assert all(old[k]==r[k] for k in fields),(key,'parent mismatch')
  checks['parent_exact_records']+=1
  continue
 o=r['output'];assert not any(e['phase']=='coverage_judge' for e in r['generation_events'])
 assert o['Coverage_Token_Budget']==900
 actual=controller._evidence_tokens(r['question'],o['S2G_Evidence_Context'])
 assert actual==o['Coverage_Evidence_Tokens']<=900
 assert template.tokenizer.encode(controller.format_query_pool(o['QueryStage_QueryPool']))==template.tokenizer.encode(controller.format_query_pool(__import__('model.coverage_budget_drag',fromlist=['make_evidence_pool']).make_evidence_pool(r['question'],o['S2G_Evidence_Context'])))
 final_evidence.append(actual);checks['D_final_budget_checks']+=1
 protocol['retrieval_turns_'+str(r['retriever_calls'])]+=1;protocol['stop_'+o['Gap_Retrieval_Status']]+=1
 for e in r['generation_events']:
  phases[e['phase']]['calls']+=1;phases[e['phase']]['prompt_tokens']+=e['prompt_tokens'];phases[e['phase']]['completion_tokens']+=e['completion_tokens'];phases[e['phase']]['total_tokens']+=e['total_tokens'];phases[e['phase']]['logical_cache_hit_calls']+=e['reused_physical_request']
 for k,s in o.items():
  if k.startswith('Coverage_Selector_Turn'):
   checks['D_selector_input_checks']+=1
   assert s['raw_input_tokens']==len(template.tokenizer.encode(s['prompt']))<=3800
   assert controller._selector_output(s['raw_output'])==s['output']
   assert parse_evidence_global_ids(s['output'],s['candidate_count'],8)==s['proposed_ids'] if not s['pointer_fallback'] else True
   protocol['pointer_fallback_turns']+=s['pointer_fallback'];protocol['raw_pointer_mismatch_turns']+=s['raw_pointer_mismatch'];protocol['coverage_group_fallback_turns']+=s['coverage_group_fallback'];protocol['selected_ids_shortened_by_budget_turns']+=(s['proposed_ids']!=s['retained_ids'])
   raw=parse_s2g_judge_output(s['output']);protocol['reported_concrete_gap_turns']+=bool(raw['gap_items'] and raw['gap_items'][0]['target'])
  elif k.startswith('Merged_Controller_Turn'):
   turn=k.removeprefix('Merged_Controller_Turn');sreport=o['Coverage_Selector_Turn'+turn]
   assert s['reported_decision']==parse_s2g_judge_output(sreport['output'])
   assert s['standalone_judge_generation_calls']==0
   assert not(s['guard_reasons'] and s['accepted_decision']['sufficient'])
   if sreport['raw_pointer_mismatch'] or sreport['pointer_fallback'] or sreport['proposed_ids']!=sreport['retained_ids']:
    assert s['accepted_decision']['sufficient'] is False
   protocol['merged_decision_records']+=1;protocol['accepted_sufficient_turns']+=s['accepted_decision']['sufficient'];protocol.update('guard_'+v for v in s['guard_reasons'])
  elif k=='S2G_Trace':
   for turn in s:
    if 'selected_evidence' in turn:
     assert controller._evidence_tokens(r['question'],turn['selected_evidence'])==turn['evidence_tokens']<=900
     sr=o['Coverage_Selector_Turn'+str(turn['turn'])]
     if turn['dropped_required_groups'] or sr['pointer_fallback'] or sr['raw_pointer_mismatch'] or sr['proposed_ids']!=sr['retained_ids']:
      assert turn['decision']['sufficient'] is False
      checks['D_guard_or_reused_insufficiency_turn_checks']+=1
     checks['D_per_turn_evidence_budget_checks']+=1
expected={(d,i,v) for d,ids in contract['ordered_ids'].items() for i in ids for v in variants};assert records.keys()==expected
assert checks['parent_exact_records']==2800 and checks['D_final_budget_checks']==400
archives={'A':'source_stage_A','B_old':'source_stage_B','C':'source_stage_C_stable','D_diagnostic':'source_stage_D','D':'source_stage_D_schema_fixed'};source_checks={}
for stage,folder in archives.items():
 source=read(RUNS[stage]/'comparison_contract.json')['source_sha256']
 for name,digest in source.items():
  assert hashlib.sha256((BASE/folder/name).read_bytes()).hexdigest()==digest,(stage,name)
  if stage=='D':assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
 source_checks[stage]={'files':len(source),'archived_sha256_match':True}
checks['source_snapshot_versions_checked']=len(source_checks)
validation={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'run':str(run),'grid_complete':True,'errors':0,'checks':dict(checks),'protocol':dict(protocol),'final_evidence_tokens_mean':statistics.mean(final_evidence),'final_evidence_tokens_max':max(final_evidence),'D_phase_costs':{k:dict(v) for k,v in phases.items()},'source_checks':source_checks,'scope':'Exact protocol and parent reproduction verified; semantic sufficiency is still a model judgement, not guaranteed entailment.'}
write('validation.json',validation)
old_b={ (r['dataset'],r['id']):r for p in (RUNS['B_old']/'records'/'Gap_DRAG_B').glob('*.json') for r in [read(p)]}
names=['Original','S2G','A','B_original','B_stable','C_Plain900','C600','C900','D900']
lookup={'Original':'Original_DRAG','S2G':'S2G_DRAG','A':'Gap_DRAG_A','B_stable':'Gap_DRAG_B','C_Plain900':'Gap_DRAG_C_Plain900','C600':'Gap_DRAG_C600','C900':'Gap_DRAG_C900','D900':'Gap_DRAG_D900'}
rows={n:{d:[old_b[(d,i)] if n=='B_original' else records[(d,i,lookup[n])] for i in contract['ordered_ids'][d]] for d in datasets} for n in names}
def metric(rr):return {'n':len(rr),'errors':sum(r['status']!='completed' for r in rr),'em':statistics.mean(r['em'] for r in rr),'f1':statistics.mean(r['f1'] for r in rr),'total_tokens':sum(r['total_tokens'] for r in rr),'mean_tokens':statistics.mean(r['total_tokens'] for r in rr),'llm_calls':sum(r['llm_calls'] for r in rr),'retrieval_calls':sum(r['retriever_calls'] for r in rr)}
metrics={d:{n:metric(rows[n][d]) for n in names} for d in datasets}
macro={n:metric([r for d in datasets for r in rows[n][d]]) for n in names}
previous={'S2G':'Original','A':'Original','B_original':'A','B_stable':'A','C_Plain900':'B_stable','C600':'B_stable','C900':'B_stable','D900':'C900'}
def delta(value,reference):return {'em_pp':100*(value['em']-reference['em']),'f1_pp':100*(value['f1']-reference['f1']),'total_tokens_delta':value['total_tokens']-reference['total_tokens'],'token_percent':100*(value['total_tokens']/reference['total_tokens']-1)}
comparisons={d:{n:{'vs_Original':delta(metrics[d][n],metrics[d]['Original']),'previous_reference':previous.get(n),'vs_previous':delta(metrics[d][n],metrics[d][previous[n]]) if n in previous else None} for n in names} for d in datasets}
macro_comp={n:{'vs_Original':delta(macro[n],macro['Original']),'previous_reference':previous.get(n),'vs_previous':delta(macro[n],macro[previous[n]]) if n in previous else None,'joint_target_met_point_estimate':macro[n]['em']>macro['Original']['em'] and macro[n]['f1']>macro['Original']['f1'] and macro[n]['total_tokens']<macro['Original']['total_tokens']} for n in names}
secondary={}
for di,d in enumerate(datasets):
 a,b=rows['C900'][d],rows['D900'][d]
 secondary[d]={'reference':'C900','candidate':'D900','mcnemar':mcnemar([r['em'] for r in a],[r['em'] for r in b]),'f1_bootstrap_unadjusted':bootstrap_f1(a,b,20420+di),'delta':delta(metrics[d]['D900'],metrics[d]['C900'])}
running=0
for rank,(p,d) in enumerate(sorted((v['mcnemar']['p_exact_unadjusted'],d) for d,v in secondary.items())):
 running=max(running,min(1,(4-rank)*p));secondary[d]['mcnemar']['p_holm_4_datasets']=running
macro_intervals={}
for reference in ('Original','C900'):
 rng=np.random.default_rng(20261027);reps={field:np.zeros(10000) for field in ('em','f1')}
 for d in datasets:
  indices=rng.integers(0,100,size=(10000,100))
  for field in reps:
   differences=np.array([b[field]-a[field] for a,b in zip(rows[reference][d],rows['D900'][d])]);reps[field]+=differences[indices].mean(axis=1)/4
 macro_intervals[reference]={field:{'delta':macro['D900'][field]-macro[reference][field],'ci95_unadjusted_stratified_bootstrap':np.quantile(values,[.025,.975]).tolist()} for field,values in reps.items()}
physical=[];previous_run=None
for stage,path in RUNS.items():
 db=sqlite3.connect('file:'+str(path/'requests.sqlite')+'?mode=ro',uri=True)
 query='SELECT value FROM requests'
 if previous_run is not None:
  db.execute('ATTACH DATABASE ? AS previous_cache',('file:'+str(previous_run/'requests.sqlite')+'?mode=ro',));query+=' WHERE key NOT IN (SELECT key FROM previous_cache.requests)'
 cost=Counter()
 for (value,) in db.execute(query):
  v=json.loads(value)
  if isinstance(v,dict):cost['committed_new_generation_calls']+=1;cost['committed_new_generation_tokens']+=v['total_tokens']
  else:cost['committed_new_retrieval_queries']+=1
 if (path/'summary.json').exists():
  native=read(path/'summary.json');assert native['physical_generation_calls']==cost['committed_new_generation_calls'],stage;assert native['physical_generation_tokens']==cost['committed_new_generation_tokens'],stage
 physical.append({'stage':stage,'run':str(path),'status':'controlled_stop_partial_diagnostic' if stage=='C_diagnostic' else 'completed_invalid_protocol_diagnostic' if stage=='D_diagnostic' else 'completed_valid_pilot',**dict(cost)})
 previous_run=path;db.close()
physical_report={'lineage':physical,'total_committed_new_generation_calls':sum(r.get('committed_new_generation_calls',0) for r in physical),'total_committed_new_generation_tokens':sum(r.get('committed_new_generation_tokens',0) for r in physical),'scope':'Exact committed request-cache lineage including old C controlled-stop and D invalid-protocol diagnostic runs. Uncommitted/in-flight computation at controlled stop is not recoverable and is excluded; total physical computation is therefore a lower bound. Token costs are model input/output tokens, not GPU energy or latency.'}
previous_paired={}
for ni,(candidate,reference) in enumerate(previous.items()):
 if candidate=='D900':
  previous_paired[candidate]=secondary
  continue
 tests={}
 for di,d in enumerate(datasets):
  a,b=rows[reference][d],rows[candidate][d]
  tests[d]={'reference':reference,'candidate':candidate,'mcnemar':mcnemar([r['em'] for r in a],[r['em'] for r in b]),'f1_bootstrap_unadjusted':bootstrap_f1(a,b,20261027+ni*10+di),'delta':delta(metrics[d][candidate],metrics[d][reference])}
 running=0
 for rank,(raw,d) in enumerate(sorted((v['mcnemar']['p_exact_unadjusted'],d) for d,v in tests.items())):
  running=max(running,min(1,(4-rank)*raw));tests[d]['mcnemar']['p_holm_4_datasets']=running
 previous_paired[candidate]=tests
fallacy_scan={
 'coverage':'11/11 checked; descriptive exploratory pilot',
 'Simpson':'Macro averages can conceal HotpotQA gains and losses elsewhere; all four datasets are reported.',
 'Ecological':'Question-level pairs are used; no group-average inference about individual real-world queries.',
 'Selection_Berkson':'Frozen development sample excludes prior frozen IDs; repeated development use limits external validity.',
 'Collider':'No covariate adjustment or conditioning on model success; not applicable to this paired scoring design.',
 'Base_rate':'No diagnostic predictive-value claims; all paired questions remain in each denominator.',
 'Regression_to_mean':'Questions not selected for extreme model scores; no claim from a worst-only before/after group.',
 'Survivorship':'All finalized 100-question grids include failures in the denominator; diagnostic runs are preserved and labelled.',
 'Look_elsewhere':'All specified methods and C budgets, including negative outcomes, are reported; correction families are explicit.',
 'Forking_paths':'Same development set used repeatedly; budget decision and numerical/schema corrections disclosed; no independent-test claim.',
 'Causal':'Only observed paired pilot changes reported; merged-controller effects are not isolated to call count alone.',
 'Reverse_causality':'No observational directional causal claim; not applicable.'}
write('previous_stage_paired.json',previous_paired);write('statistical_cautions.json',fallacy_scan)
write('D_vs_C900_secondary_paired.json',secondary);write('D_macro_stratified_intervals.json',macro_intervals);write('physical_compute_lineage.json',physical_report)
all_results={'date':'2026-10-27','scope':'Four datasets, each 100 frozen paired development questions, reused across stages; not independent official tests. Original is local reproduction, not paper headline numbers.','method_order':names,'datasets':datasets,'metrics':metrics,'macro_metrics':macro,'dataset_comparisons':comparisons,'macro_comparisons':macro_comp,'D_vs_C900_secondary':secondary,'previous_stage_paired':previous_paired,'statistical_cautions':fallacy_scan,'D_macro_intervals':macro_intervals,'physical_compute':physical_report,'validation':validation,'original_comparisons_statistics':'analysis.json: EM Holm across seven method comparisons within each dataset, not across all datasets/stages. F1 10k bootstrap CIs unadjusted. Secondary D-vs-C900 EM additionally Holm-adjusted across four datasets; macro bootstrap stratified by dataset, unadjusted.'}
write('ALL_STAGE_COMPARISON.json',all_results);write('macro_metrics.json',macro)
print(json.dumps({'validation':validation,'macro':macro,'physical':physical_report},ensure_ascii=False))
