"""Read-only, stdlib attribution preparation. No model, encoder, network API, or index loading."""
from pathlib import Path
from collections import Counter,defaultdict
import ast,collections,datetime,hashlib,json,re,sqlite3,statistics,string,unicodedata
ROOT=Path('.').resolve();RUN=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027';OUT=ROOT/'research/20261028/attribution_audit';OUT.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def save(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def load_functions(path,names,env):
 tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
score_env={'json':json,'re':re,'string':string,'collections':collections}
load_functions(ROOT/'scripts/run_cached_response_ablation.py',('parse_json_object','normalize_yes_no','normalize_hotpot_text','answer_scores'),score_env)
response_env={'json':json,'re':re};load_functions(ROOT/'model/response_control.py',('parse_json_object','extract_answer'),response_env)
norm=lambda text:score_env['normalize_hotpot_text'](unicodedata.normalize('NFKC',str(text)))
score=score_env['answer_scores'];extract=response_env['extract_answer']
def contains(text,phrase):return (' '+norm(phrase)+' ') in (' '+norm(text)+' ') if norm(phrase) else False
assert contains('His blood is green.','green') and not contains('Greenland','green')
assert not contains('classical','class') and contains('John de Balliol','John de Balliol')
contract=read(RUN/'comparison_contract.json');samples=[json.loads(l) for l in (ROOT/'research/20261026/retrieval_stages/samples100.jsonl').read_text().splitlines() if l.strip()]
datasets=list(contract['ordered_ids']);sample_map={(r['dataset'],r['id']):r for r in samples};manifest=read(ROOT/'research/20261026/retrieval_stages/manifest.json')
metadata={};source_data={}
for d in datasets:
 p=ROOT/'dataset'/d/'dev.jsonl';raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();assert digest==manifest['datasets'][d]['source_sha256']
 source_data[d]={'path':str(p),'sha256':digest,'use':'offline annotation audit only; never fed to a model or retrieval'}
 for line in raw.splitlines():
  r=json.loads(line);key=(d,str(r['id']))
  if key in sample_map:
   assert r['question']==sample_map[key]['question'] and r['golden_answers']==sample_map[key]['golden_answers'];metadata[key]=r.get('metadata',{})
assert len(metadata)==400
names={'Original':'Original_DRAG','S2G':'S2G_DRAG','A':'Gap_DRAG_A','B':'Gap_DRAG_B','Cplain':'Gap_DRAG_C_Plain900','C600':'Gap_DRAG_C600','C900':'Gap_DRAG_C900','D':'Gap_DRAG_D900'}
records={};record_paths={};input_hashes={}
for name,variant in names.items():
 for p in (RUN/'records'/variant).glob('*.json'):
  raw=p.read_bytes();r=json.loads(raw);key=(r['dataset'],r['id']);assert r['status']=='completed' and not r['error']
  assert r['question']==sample_map[key]['question'] and r['golden_answers']==sample_map[key]['golden_answers']
  expected=score(r['prediction'],r['golden_answers'],'strategyqa' if key[0]=='StrategyQA' else 'hotpotqa')
  assert abs(expected['em']-r['em'])<1e-12 and abs(expected['f1']-r['f1'])<1e-12
  records[(name,*key)]=r;record_paths[(name,*key)]=str(p);input_hashes[str(p.relative_to(ROOT))]=hashlib.sha256(raw).hexdigest()
assert len(records)==3200
cache_path=RUN/'requests.sqlite';cache_before=(cache_path.stat().st_size,cache_path.stat().st_mtime_ns);db=sqlite3.connect('file:'+str(cache_path)+'?mode=ro',uri=True);cache={}
def cached_hits(key):
 if key not in cache:
  row=db.execute('SELECT value FROM requests WHERE key=?',(key,)).fetchone();assert row is not None;cache[key]=json.loads(row[0]);assert isinstance(cache[key],list)
 return cache[key]
def title(doc):return str(doc.get('title') or str(doc.get('contents','')).partition('\n')[0]).strip().strip('"')
def pool_docs(r):return [doc for docs in r['output']['QueryStage_QueryPool'].values() for doc in docs]
def support(meta):
 facts=meta.get('supporting_facts',{});result=[];context=meta.get('context',{});titles=context.get('title',[]);texts=context.get('sentences',context.get('content',[]))
 for t,s in zip(facts.get('title',[]),facts.get('sent_id',[])):
  text=None
  if t in titles:
   sentences=texts[titles.index(t)]
   if isinstance(s,int) and s<len(sentences):text=sentences[s]
  result.append({'title':t,'sentence_index':s,'annotation_text':text})
 return result
def lexical_setup(row):
 aliases=list(dict.fromkeys(norm(x) for x in row['golden_answers'] if norm(x)))
 if set(aliases)<= {'yes','no','unknown'}:return [],'binary_label'
 if any(contains(row['question'],a) for a in aliases):return [],'answer_named_in_question'
 aliases=[a for a in aliases if len(a)>=3 or a.isdigit()]
 return aliases,('eligible_lexical_proxy' if aliases else 'short_or_empty_alias')
def hit(text,aliases):return any(contains(text,a) for a in aliases)
def abstain(text):return bool(re.search(r"\b(cannot determine|can't determine|could not determine|not enough information|no information available|there is no information|not available|not specified|couldn't confirm|unable to determine)\b",str(text),re.I))
def rounds(r):
 d=r['dataset'];task='strategyqa' if d=='StrategyQA' else 'hotpotqa'
 return [dict(round=i,answer=extract(r['output'][f'AnswerStage_Moderator_Round{i}_Output'],d),**score(extract(r['output'][f'AnswerStage_Moderator_Round{i}_Output'],d),r['golden_answers'],task)) for i in range(3)]
features={};retrieved={}
for (name,d,i),r in records.items():
 meta=metadata[(d,i)];aliases,elig=lexical_setup(r);dense=[];selected=[];queries=[]
 for e in r['search_events']:
  hits=cached_hits(e['key']);lookup={int(h['corpus_index']):h for h in hits};chosen=[lookup[int(v)] for v in e['selected_indices']]
  dense+=hits;selected+=chosen;queries.append({'query':e['query'],'topk':e['candidate_topk'],'selected_indices':e['selected_indices'],'selected_titles':[title(h) for h in chosen]})
 kept=pool_docs(r);ev=r['output'].get('S2G_Evidence_Context',[]);candidate_text='\n'.join(v.get('prompt','').partition('CUMULATIVE CANDIDATE SENTENCES:\n')[2] for k,v in r['output'].items() if k.startswith('Coverage_Selector_Turn'))
 gs={norm(x['title']) for x in support(meta)};dense_titles={norm(title(x)) for x in dense};selected_titles={norm(title(x)) for x in selected};retained_titles={norm(title(x)) for x in kept}
 rr=rounds(r);phase=defaultdict(Counter)
 for e in r['generation_events']:phase[e['phase']]['calls']+=1;phase[e['phase']]['tokens']+=e['total_tokens']
 f={'dataset':d,'id':i,'type':meta.get('type','untyped'),'prediction':r['prediction'],'em':r['em'],'f1':r['f1'],'tokens':r['total_tokens'],'calls':r['llm_calls'],'retrieval_turns':r['retriever_calls'],'status':r['output'].get('Gap_Retrieval_Status','not_recorded'),'sufficient':r['output'].get('S2G_Final_Decision',{}).get('sufficient'),'rounds':rr,'earlier_moderator_correct_final_wrong':r['em']==0 and any(x['em']==1 for x in rr[:2]),'final_abstention':abstain(r['prediction']),'lexical_eligibility':elig,'gold_mention_dense_candidates':hit('\n'.join(h['contents'] for h in dense),aliases) if aliases else None,'gold_mention_selected_passages':hit('\n'.join(h['contents'] for h in selected),aliases) if aliases else None,'gold_mention_retained':hit('\n'.join(h['contents'] for h in kept),aliases) if aliases else None,'gold_mention_selector_candidates':hit(candidate_text,aliases) if aliases and candidate_text else None,'gold_support_titles':sorted(gs),'gold_support_title_coverage_dense':len(gs&dense_titles) if gs else None,'gold_support_title_coverage_selected':len(gs&selected_titles) if gs else None,'gold_support_title_coverage_retained':len(gs&retained_titles) if gs else None,'all_support_titles_retained':gs<=retained_titles if gs else None,'queries':queries,'selected_titles':sorted(selected_titles),'retained_titles':sorted(retained_titles),'phase_costs':{k:dict(v) for k,v in phase.items()}}
 assert rr[-1]['em']==r['em'] and abs(rr[-1]['f1']-r['f1'])<1e-12
 features[(name,d,i)]=f;retrieved[(name,d,i)]={'dense':dense,'selected':selected,'kept':kept}
transitions=[('Original','A'),('A','B'),('B','Cplain'),('B','C600'),('B','C900'),('C900','D'),('Original','D')]
paired={}
for a,b in transitions:
 groups={}
 for d in [*datasets,'ALL']:
  keys=[k for k in sample_map if d=='ALL' or k[0]==d];stats=Counter();cells=defaultdict(lambda:Counter())
  for dd,i in keys:
   x,y=features[(a,dd,i)],features[(b,dd,i)];cell=f"{int(x['em'])}{int(y['em'])}";cells[cell]['n']+=1;cells[cell]['f1_delta_sum']+=y['f1']-x['f1'];cells[cell]['token_delta']+=y['tokens']-x['tokens']
   stats['n']+=1;stats['lost_correct']+=x['em']==1 and y['em']==0;stats['gained_correct']+=x['em']==0 and y['em']==1;stats['f1_delta_sum']+=y['f1']-x['f1'];stats['tokens_delta']+=y['tokens']-x['tokens']
  stats['em_delta_pp']=100*(stats['gained_correct']-stats['lost_correct'])/stats['n'];stats['f1_delta_pp']=100*stats['f1_delta_sum']/stats['n'];groups[d]={**dict(stats),'correctness_cells':{k:dict(v) for k,v in cells.items()}}
 paired[a+'->'+b]=groups
regressions=[k for k in sample_map if features[('Original',*k)]['em']==1 and features[('D',*k)]['em']==0]
gains=[k for k in sample_map if features[('Original',*k)]['em']==0 and features[('D',*k)]['em']==1]
assert len(regressions)==40 and len(gains)==37
contrasts=[min([k for k in gains if k[0]==d],key=lambda k:hashlib.sha256(('attribution20261028|'+str(k)).encode()).hexdigest()) for d in datasets]
partial_contrasts=[]
for d in datasets:
 candidates=[k for k in sample_map if k[0]==d and k not in regressions and features[('C900',*k)]['em']==features[('D',*k)]['em']==0 and features[('C900',*k)]['f1']>features[('D',*k)]['f1']]
 partial_contrasts+=sorted(candidates,key=lambda k:(features[('D',*k)]['f1']-features[('C900',*k)]['f1'],k[1]))[:2]
def snippets(docs,aliases,gold_titles):
 found=[]
 for doc in docs:
  text=doc['contents'];nt=norm(title(doc))
  if aliases:
   for sentence in re.split(r'(?<=[.!?])\s+|\n+',text):
    if hit(sentence,aliases):found.append({'title':title(doc),'text':sentence});break
  if nt in gold_titles and not any(x['title']==title(doc) for x in found):found.append({'title':title(doc),'text':text})
 return found
case_rows=[]
for d,i in regressions+contrasts+partial_contrasts:
 row=sample_map[(d,i)];alias,elig=lexical_setup(row);meta=metadata[(d,i)];golds={norm(x['title']) for x in support(meta)};dr=records[('D',d,i)];ds=retrieved[('D',d,i)]
 cases={name:{'path':record_paths[(name,d,i)],'sha256':input_hashes[str(Path(record_paths[(name,d,i)]).relative_to(ROOT))],'features':features[(name,d,i)]} for name in names}
 selector_reports={k:{kk:vv for kk,vv in val.items() if kk!='prompt'} for k,val in dr['output'].items() if k.startswith(('Coverage_Selector_Turn','Merged_Controller_Turn'))}
 case_rows.append({'dataset':d,'id':i,'cohort':'Original_correct_D_wrong' if (d,i) in regressions else 'D_gain_contrast' if (d,i) in contrasts else 'partial_F1_regression','question':row['question'],'golden_answers':row['golden_answers'],'offline_dataset_type':meta.get('type'),'offline_annotated_facts':meta.get('facts',[]),'offline_support':support(meta),'methods':cases,'D_actual_evidence':dr['output']['S2G_Evidence_Context'],'D_selected_raw_passages':ds['selected'],'D_candidate_gold_or_support_snippets':snippets(ds['dense'],alias,golds),'Original_gold_or_support_snippets':snippets(retrieved[('Original',d,i)]['kept'],alias,golds),'D_controller_reports':selector_reports})
by_method={}
for name in names:
 fs=[features[(name,*k)] for k in sample_map];by_method[name]={'n':len(fs),'em':statistics.mean(f['em'] for f in fs),'f1':statistics.mean(f['f1'] for f in fs),'tokens':sum(f['tokens'] for f in fs),'retrievals':sum(f['retrieval_turns'] for f in fs),'final_abstentions':sum(f['final_abstention'] for f in fs),'sufficient_answer_incorrect':sum(f['sufficient'] is True and f['em']==0 for f in fs),'sufficient_final_abstention':sum(f['sufficient'] is True and f['final_abstention'] for f in fs),'earlier_correct_moderator_final_wrong':sum(f['earlier_moderator_correct_final_wrong'] for f in fs),'phase_costs':{}}
 for f in fs:
  for phase,cost in f['phase_costs'].items():
   target=by_method[name]['phase_costs'].setdefault(phase,{'calls':0,'tokens':0});target['calls']+=cost['calls'];target['tokens']+=cost['tokens']
 assert sum(v['tokens'] for v in by_method[name]['phase_costs'].values())==by_method[name]['tokens']
full_features=[{'dataset':d,'id':i,'question':sample_map[(d,i)]['question'],'methods':{name:features[(name,d,i)] for name in names}} for d,i in sample_map]
reg_stats=Counter()
for k in regressions:
 f=features[('D',*k)];reg_stats['n']+=1;reg_stats['sufficient']+=f['sufficient'] is True;reg_stats['one_retrieval']+=f['retrieval_turns']==1;reg_stats['earlier_correct_moderator_final_wrong']+=f['earlier_moderator_correct_final_wrong'];reg_stats['final_abstention']+=f['final_abstention'];reg_stats['C900_correct']+=features[('C900',*k)]['em']==1;reg_stats[f['lexical_eligibility']]+=1
 if f['lexical_eligibility']=='eligible_lexical_proxy':
  for field in ('gold_mention_dense_candidates','gold_mention_selected_passages','gold_mention_selector_candidates','gold_mention_retained'):reg_stats[field]+=bool(f[field])
source_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'scripts/run_cached_response_ablation.py',ROOT/'model/response_control.py',RUN/'comparison_contract.json')}
summary={'date':'2026-10-28','scope':'Read-only analysis of existing final valid pilot; no new model generation/retrieval. Gold metadata used offline only. Lexical mentions and support-title overlap are proxies, not entailment or proven causes. All40 Original-correct/D-wrong cases plus four deterministic positive contrasts and up to two largest additional both-EM-wrong F1 losses per dataset prepared for single-assistant semantic review.','paired':paired,'by_method':by_method,'Original_to_D_regression_signals':dict(reg_stats),'positive_contrast_selection':'one D-correct/Original-wrong case per dataset, minimum SHA256(attribution20261028|dataset,id), not chosen for appealing examples','source_data':source_data,'source_hashes':source_hashes,'input_record_tree_sha256':hashlib.sha256(json.dumps(input_hashes,sort_keys=True).encode()).hexdigest(),'model_calls':0,'retrieval_calls':0}
assert cache_before==(cache_path.stat().st_size,cache_path.stat().st_mtime_ns);db.close()
save('quantitative_analysis.json',summary);save('all400_features.json',full_features);save('review_dossiers.json',case_rows);save('input_record_sha256.json',input_hashes)
print(json.dumps({'output':str(OUT),'paired':paired,'by_method':by_method,'regression_signals':dict(reg_stats),'review_cases':len(case_rows),'partial_contrasts':partial_contrasts},ensure_ascii=False))
