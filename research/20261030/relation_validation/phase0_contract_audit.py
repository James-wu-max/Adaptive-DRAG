"""Phase 0: frozen-contract audit and ten CPU-only exact request-cache replays.
Never loads a model, encoder or FAISS index. Cache is opened mode=ro.
"""
from pathlib import Path
from types import SimpleNamespace
import ast,datetime,hashlib,importlib.metadata,importlib.util,json,os,random,re,sqlite3,sys
ROOT=Path('.').resolve();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
OUT=ROOT/'research/20261030/relation_validation';OUT.mkdir(parents=True,exist_ok=True)
RUN=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
contract=read(RUN/'comparison_contract.json');runtime_contract=contract['runtime'];digest=contract['cache_contract_sha256'];sources=ROOT/'research/20261026/retrieval_stages/source_stage_D_schema_fixed'
source_checks={name:{'archived_matches':sha(sources/name)==expected,'live_matches':sha(ROOT/name)==expected,'expected_sha256':expected} for name,expected in contract['source_sha256'].items()}
assert all(x['archived_matches'] and x['live_matches'] for x in source_checks.values())
# Compare exact method ASTs while ignoring formatting/comments.
def methods(path):
 cls=next(x for x in ast.parse(Path(path).read_text()).body if isinstance(x,ast.ClassDef) and x.name=='DebateAugmentedRAG')
 return {x.name:ast.dump(x,include_attributes=False) for x in cls.body if isinstance(x,ast.FunctionDef)}
original_path=sources/'research/20261016/matched_e2e/original_drag.py';a,b=methods(original_path),methods(ROOT/'model/drag.py')
helper_names=['answer_stage_debate','_answer_stage_system_message','_answer_stage_debate_message','_answer_stage_moderator_message','_format_messages','format_query_pool','_format_reference']
helper_equality={name:a[name]==b[name] for name in helper_names};assert all(helper_equality.values())
fingerprints={}
def check_fingerprint(name,info):
 p=Path(info['path']);st=p.stat();fingerprints[name]={'path':str(p),'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'matches_legacy_fingerprint':st.st_size==info['bytes'] and st.st_mtime_ns==info['mtime_ns']}
 if p.stat().st_size<=32*1024**2:fingerprints[name]['current_sha256']=sha(p)
for key in ('model','generation_config','corpus','index','samples'):check_fingerprint(key,runtime_contract[key])
for kind in ('model_files','encoder_files'):
 for name,info in runtime_contract[kind].items():check_fingerprint(kind+'/'+name,info)
assert all(v['matches_legacy_fingerprint'] for v in fingerprints.values())
metadata={}
for kind,base in [('model',ROOT/'models/Llama-3.1-8B-Instruct'),('encoder',ROOT/'models/e5-base-v2')]:
 metadata[kind]=[{'path':str(p),'revision':p.read_text().splitlines()[0],'etag':p.read_text().splitlines()[1]} for p in sorted((base/'.cache/huggingface/download').glob('*.metadata'))]
pooling=ROOT/'models/e5-base-v2/1_Pooling/config.json';pooling_info={'path':str(pooling),'sha256':sha(pooling),'mtime_ns':pooling.stat().st_mtime_ns,'covered_by_legacy_runtime_fingerprint':False}
context_source=(sources/'scripts/matched_e2e_runtime.py').read_text();max_context=int(re.search(r'max_model_len=(\d+)',context_source).group(1))
assert max_context>=4096+256 and max_context>=3800+512
old_log=(RUN/'run.log').read_text();init_line=next(line for line in old_log.splitlines() if 'Initializing an LLM engine' in line)
assert '(v0.6.6.post1)' in init_line and 'max_seq_len=4352' in init_line
from scripts.run_matched_end_to_end import run_variant,make_pipeline,Item
from flashrag.prompt import PromptTemplate
base_template=PromptTemplate({'framework':'hf','generator_max_input_len':4096,'generator_model_path':str(ROOT/'models/Llama-3.1-8B-Instruct'),'generator_model':'llama3-8B-instruct'})
format_events=[]
class AuditedTemplate:
 def __getattr__(self,name):return getattr(base_template,name)
 def get_string(self,**kw):
  result=base_template.get_string(**kw);messages=kw.get('messages');raw=None
  if messages is not None:
   if base_template.is_chat and base_template.enable_chat:raw=base_template.tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
   else:raw='\n\n'.join(m['content'] for m in messages)
  format_events.append({'raw_rendered_tokens':len(base_template.tokenizer.encode(raw)) if raw is not None else None,'formatted_tokens':len(base_template.tokenizer.encode(result))})
  return result
cache_path=RUN/'requests.sqlite';before=cache_path.stat();cache_identity=(before.st_size,before.st_mtime_ns)
db=sqlite3.connect('file:'+str(cache_path)+'?mode=ro',uri=True);db.execute('PRAGMA query_only=ON')
request_checks=[];retrieval_checks=[]
def cached(key):
 row=db.execute('SELECT value FROM requests WHERE key=?',(key,)).fetchone()
 if row is None:raise RuntimeError('Cache miss: '+key+'; no physical generation/retrieval fallback is permitted')
 return json.loads(row[0])
class Generation:
 def request(self,prompt):
  ids=base_template.tokenizer.encode(prompt);unclipped=len(ids)
  if len(ids)>4096:ids=ids[:2048]+ids[-2048:]
  key=hashlib.sha256((digest+json.dumps(ids)).encode()).hexdigest();event=cached(key)
  assert event['prompt_tokens']==len(ids) and event['total_tokens']==event['prompt_tokens']+event['completion_tokens']
  assert event['prompt']==prompt,'Cached original rendered prompt differs despite same effective IDs'
  request_checks.append({'key':key,'unclipped_tokens':unclipped,'sent_tokens':len(ids),'recorded_completion_tokens':event['completion_tokens'],'exact_cached_prompt':True})
  return dict(event),True
class Retrieval:
 def search(self,query,topk=3):
  key=hashlib.sha256((digest+f'retrieval_top{topk}:'+query).encode()).hexdigest();hits=cached(key)
  assert isinstance(hits,list) and len(hits)==topk;retrieval_checks.append({'key':key,'topk':topk})
  return [dict(x) for x in hits],True,key
runtime=SimpleNamespace(template=AuditedTemplate(),generation=Generation(),retrieval=Retrieval())
spec=importlib.util.spec_from_file_location('model._phase0_frozen_original',original_path);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module);original=module.DebateAugmentedRAG
samples=[json.loads(l) for l in (ROOT/'research/20261026/retrieval_stages/samples100.jsonl').read_text().splitlines() if l.strip()];selected=[]
for di,dataset in enumerate(contract['ordered_ids']):
 options=sorted([r for r in samples if r['dataset']==dataset],key=lambda r:r['id']);random.Random(20261030+di).shuffle(options)
 selected.extend([('Original_DRAG',options[0]),('Gap_DRAG_D900',options[1])])
 if di==0:selected.append(('Original_DRAG',options[2]))
 if di==1:selected.append(('Gap_DRAG_D900',options[2]))
assert len(selected)==len({(r['dataset'],r['id']) for _,r in selected})==10
replays=[];no_ret_candidate=None
fields=('status','prediction','em','f1','llm_calls','retriever_calls','prompt_tokens','completion_tokens','total_tokens','output')
for variant,row in selected:
 old=read(RUN/'records'/variant/(row['dataset']+'_'+row['id']+'.json'));start=len(request_checks);render_start=len(format_events)
 new=run_variant(variant,row,runtime,original)
 differences={k:True for k in fields if old[k]!=new[k]};assert not differences,(variant,row['dataset'],row['id'],differences)
 assert len([e for e in new['generation_events'] if e['phase']=='response'])==9
 assert new['total_tokens']==sum(e['total_tokens'] for e in new['generation_events'])
 stop=old['output'].get('Gap_Retrieval_Status','original_query_debate');replays.append({'dataset':row['dataset'],'id':row['id'],'variant':variant,'source_record':str(RUN/'records'/variant/(row['dataset']+'_'+row['id']+'.json')),'exact_prediction_metrics_calls_token_and_output':True,'answer_calls':9,'llm_calls':new['llm_calls'],'retrieval_calls':new['retriever_calls'],'total_tokens':new['total_tokens'],'stop_reason':stop,'generation_requests_checked':len(request_checks)-start,'raw_prompt_formatting_checks':len(format_events)-render_start})
 if variant=='Original_DRAG' and old['retriever_calls']==1 and no_ret_candidate is None:no_ret_candidate=(row,old)
no_ret_probe=None
if no_ret_candidate:
 row,old=no_ret_candidate;p=make_pipeline(original,row,runtime);p.max_query_debate_rounds=0;p.retrieval_candidate_topk=3;p.rerank_retrieval_candidates=False;item=Item({'id':row['id'],'question':row['question']})
 p.phase='direct_retrieval';pool=original.query_stage_debate(p,item);assert not p.events
 p.phase='response';original.answer_stage_debate(p,item,pool)
 assert len(p.events)==9 and len(p.search_events)==1 and all(e['phase']=='response' for e in p.events)
 assert item.output['pred']==old['output']['pred']
 no_ret_probe={'dataset':row['dataset'],'id':row['id'],'max_query_debate_rounds':0,'original_zero_round_branch_exists':True,'control_calls':0,'answer_calls':9,'retrieval_calls':1,'candidate_topk':3,'reranking':False,'raw_paragraphs':True,'answer_output_exact_original_one_query_case':True,'scope':'CPU cached interface probe, not a new NoRetDebate benchmark quality result'}
assert cache_identity==(cache_path.stat().st_size,cache_path.stat().st_mtime_ns)
import torch
assert not torch.cuda.is_initialized(),'CPU audit unexpectedly initialized CUDA'
versions={k:importlib.metadata.version(k) for k in ('torch','transformers','vllm')}
report={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'protocol_version':'2026-10-30 plan v1.0','status':'phase0_cpu_audit_passed_with_documented_resource_hash_todo','source_checks':source_checks,'answer_and_format_helper_ast_equality':helper_equality,'cache_contract_sha256':digest,'legacy_runtime_fingerprints':fingerprints,'download_metadata':metadata,'encoder_pooling_config':pooling_info,'runtime_versions':versions,'legacy_run_engine_initialization':init_line,'context_checks':{'max_model_len':max_context,'answer_max_input':4096,'answer_max_output':256,'answer_fits':True,'relation_512_only_with_input_at_most':max_context-512,'proposed_relation_input_3800_plus_output512':4312,'relation_fits':True},'cache_key_audit':{'generation':'SHA256(legacy_runtime_contract_digest + JSON(actual_sent_input_token_ids)); max_output=256,temp0,seed2024 are fixed in legacy runtime digest','retrieval':'SHA256(legacy_runtime_contract_digest + retrieval_topK: + exact query); Top3/Top20 separate','caveats':['Changing control output to512 requires a different generation key/parameter contract; do not reuse a256-capped output as512.','Legacy model/corpus/index identities are size+mtime fingerprints, not content hashes; root must compute actual large-asset hashes before new experiment freeze.','Legacy encoder fingerprint omitted1_Pooling/config.json; include recursive relevant encoder configuration in new resource identity.','PromptTemplate can truncate before AsyncGeneration: log raw rendering and formatted/sent token lengths separately.','Legacy contract contains the DEV400 sample fingerprint; new experiment must keep question/label manifests explicit and separate from inference-cache compatibility.']},'sample_selection':'For each dataset, stable ID sort, shuffle with Random(20261030+dataset_index), Original first and D second; add StrategyQA third Original and HotpotQA third D;10 distinct question IDs.','cached_replays':replays,'cached_replays_passed':len(replays),'NoRetDebate_zero_round_branch_probe':no_ret_probe,'generation_requests_checked_total':len(request_checks),'retrieval_requests_checked_total':len(retrieval_checks),'prompt_truncation_observations':{'format_calls':len(format_events),'raw_above4096':sum(e['raw_rendered_tokens'] is not None and e['raw_rendered_tokens']>4096 for e in format_events),'formatted_above4096':sum(e['formatted_tokens']>4096 for e in format_events),'generation_request_clip_above4096':sum(e['unclipped_tokens']>4096 for e in request_checks),'max_raw_rendered_tokens':max(e['raw_rendered_tokens'] or 0 for e in format_events),'max_sent_tokens':max(e['sent_tokens'] for e in request_checks)},'new_gpu_generation_calls':0,'new_retrieval_calls':0,'cache_file_unchanged':True,'cuda_initialized':False,'blocking_issues':[],'pre_freeze_todo':['Compute actual content hashes for corpus,index,and all active Llama weights.','Pin exact local model/encoder asset identities; Llama README revision alone does not prove weight revision.','Preserve max_model_len4352 and log role-specific output limits;512 controls require input<=3840.']}
(OUT/'phase0_contract_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':report['status'],'replays_passed':len(replays),'NoRetDebate_probe':no_ret_probe,'context':report['context_checks'],'truncation':report['prompt_truncation_observations'],'new_gpu_calls':0,'output':str(OUT/'phase0_contract_audit.json')},ensure_ascii=False))
