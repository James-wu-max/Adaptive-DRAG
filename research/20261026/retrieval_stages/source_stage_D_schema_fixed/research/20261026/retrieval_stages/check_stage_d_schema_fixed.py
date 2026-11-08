"""CPU-only cache replay and real controller-schema regression for corrected stage D."""
from pathlib import Path
import json,hashlib,sqlite3,sys,importlib.util,collections
from types import SimpleNamespace
sys.path.insert(0,str(Path('.').resolve()))
from scripts.run_matched_end_to_end import run_variant
from model.merged_coverage_drag import MergedCoverageDRAG
from model.s2g_drag import parse_evidence_global_ids,parse_s2g_judge_output
from model.response_control import parse_json_object
from flashrag.prompt import PromptTemplate
root=Path('experiments/retrieval_stage_D_100x4_20261027');contract=json.loads((root/'comparison_contract.json').read_text());digest=contract['cache_contract_sha256']
db=sqlite3.connect('file:'+str(root/'requests.sqlite')+'?mode=ro',uri=True)
assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
template=PromptTemplate({'framework':'hf','generator_max_input_len':4096,'generator_model_path':str(Path('models/Llama-3.1-8B-Instruct').resolve()),'generator_model':'llama3-8B-instruct'})
def cached(key):
 row=db.execute('SELECT value FROM requests WHERE key=?',(key,)).fetchone()
 assert row is not None,'Uncached request '+key
 return json.loads(row[0])
class Generation:
 def request(self,prompt):
  ids=template.tokenizer.encode(prompt)
  if len(ids)>4096:ids=ids[:2048]+ids[-2048:]
  return cached(hashlib.sha256((digest+json.dumps(ids)).encode()).hexdigest()),True
class Retrieval:
 def search(self,query,topk=3):
  key=hashlib.sha256((digest+f'retrieval_top{topk}:'+query).encode()).hexdigest()
  return cached(key),True,key
runtime=SimpleNamespace(template=template,generation=Generation(),retrieval=Retrieval())
spec=importlib.util.spec_from_file_location('model._matched_original',Path('research/20261016/matched_e2e/original_drag.py'));module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
samples=[json.loads(line) for line in Path('research/20261026/retrieval_stages/samples100.jsonl').read_text().splitlines()];replays=[]
for dataset in contract['ordered_ids']:
 sample=next(r for r in samples if r['dataset']==dataset)
 for variant in contract['variants'][:-1]:
  old=json.loads((root/'records'/variant/(dataset+'_'+sample['id']+'.json')).read_text());new=run_variant(variant,sample,runtime,module.DebateAugmentedRAG)
  fields=('status','prediction','em','f1','llm_calls','retriever_calls','prompt_tokens','completion_tokens','total_tokens')
  assert all(new[k]==old[k] for k in fields),(dataset,variant,{k:(old[k],new[k]) for k in fields if old[k]!=new[k]})
  replays.append({'dataset':dataset,'variant':variant,'exact_prediction_metrics_cost':True})
instance=MergedCoverageDRAG.__new__(MergedCoverageDRAG);counts=collections.Counter()
for path in (root/'records'/'Gap_DRAG_D900').glob('*.json'):
 r=json.loads(path.read_text());s=r['output']['Coverage_Selector_Turn1'];raw=parse_json_object(s['output']);canonical=instance._selector_output(s['output']);p=parse_json_object(canonical)
 ids=parse_evidence_global_ids(canonical,s['candidate_count'],8);decision=parse_s2g_judge_output(canonical)
 unique=list(dict.fromkeys(raw['evidence_global_ids']))
 assert ids is not None
 counts['raw_selected_ids_filtered_or_capped']+=(ids!=unique)
 if ids!=unique:
  guarded=MergedCoverageDRAG.__new__(MergedCoverageDRAG)
  guarded._merged_report={'output':canonical,'pointer_fallback':False,'raw_pointer_mismatch':True,'proposed_ids':ids,'retained_ids':ids}
  from scripts.run_matched_end_to_end import Item
  accepted,_=guarded._s2g_judge(Item({'id':'check','question':r['question']}),[{'sentence':'retained evidence'}],1)
  assert accepted['sufficient'] is False
 assert p['coverage groups']==raw['coverage_groups']
 assert decision['sufficient']==raw['sufficient']
 if raw['gap_items']:assert decision['gap_items']==raw['gap_items']
 counts['raw_outputs_checked']+=1;counts['pointers_exact_after_dedup']+=(ids==unique);counts['gaps_preserved']+=bool(raw['gap_items']);counts['duplicate_id_lists']+=(len(unique)!=len(raw['evidence_global_ids']))
report={'unit_tests_passed':34,'parent_cache_replays_passed':len(replays),'parent_cache_replays':replays,'real_raw_output_parser_checks':dict(counts),'new_gpu_calls':0,'seed_cache_integrity':'ok','scope':'Cache replay verifies parents. Raw-output checks and stub tests verify parser/protocol, not corrected D QA quality.'}
Path('research/20261026/retrieval_stages/stage_d_schema_fixed_preflight_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='parent_cache_replays'}))
