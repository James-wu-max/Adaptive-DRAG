"""Freeze split identities before model outputs. Pure stdlib; labels stay offline."""
from pathlib import Path
from collections import Counter,defaultdict
import ast,datetime,difflib,hashlib,json,os,random,re,sys,unicodedata
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'research/20261030/relation_validation';OUT=BASE/'data'
DATASETS=('StrategyQA','HotpotQA','TriviaQA','2wiki')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def norm(q):return ' '.join(re.sub(r'[^\w\s]',' ',unicodedata.normalize('NFKC',str(q)).casefold()).split())
def dataset_name(value):
 value=re.sub(r'[^a-z0-9]','',str(value).lower())
 return {'strategyqa':'StrategyQA','hotpotqa':'HotpotQA','triviaqa':'TriviaQA','2wiki':'2wiki','2wikimultihopqa':'2wiki'}.get(value)
def write_json(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if OUT.exists():raise SystemExit('Frozen data directory already exists; do not overwrite it')
source_manifest=json.loads((ROOT/'research/20261026/retrieval_stages/manifest.json').read_text())
sources={};pools={};question_to_keys=defaultdict(set)
for d in DATASETS:
 path=ROOT/'dataset'/d/'dev.jsonl';digest=sha(path)
 assert digest==source_manifest['datasets'][d]['source_sha256'],(d,'source changed')
 rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
 assert len({str(r['id']) for r in rows})==len(rows),(d,'duplicate source id')
 pools[d]={str(r['id']):r for r in rows}
 for r in rows:question_to_keys[norm(r['question'])].add((d,str(r['id'])))
 sources[d]={'path':str(path),'sha256':digest,'rows':len(rows),'id_prefixes':dict(Counter(str(r['id']).split('_')[0] for r in rows)),'split_description':'Project independent holdout from the supplied converted dev.jsonl source, not official test. StrategyQA IDs use train_; its 2290-row pool is converted training material. Other official upstream split names are not asserted without source provenance.'}
prior_ids={d:set() for d in DATASETS};prior_questions=set();prior_files=[]
def collect_question(q,source,stats):
 if not isinstance(q,str) or not q.strip():return
 nq=norm(q)
 if not nq:return
 prior_questions.add(nq);stats['question_occurrences']+=1
 for d,i in question_to_keys.get(nq,()):prior_ids[d].add(i)
def visit(obj,source,stats):
 if isinstance(obj,list):
  for v in obj:visit(v,source,stats)
 elif isinstance(obj,dict):
  d=dataset_name(obj.get('dataset',obj.get('dataset_name',obj.get('task',''))))
  i=obj.get('id',obj.get('question_id'))
  if d and i is not None and str(i) in pools[d]:prior_ids[d].add(str(i));stats['id_occurrences']+=1
  if 'question' in obj:collect_question(obj['question'],source,stats)
  for key in ('ordered_ids','sample_ids'):
   value=obj.get(key)
   if isinstance(value,dict):
    for dd,ids in value.items():
     dn=dataset_name(dd)
     if dn and isinstance(ids,list):
      for sid in ids:
       if str(sid) in pools[dn]:prior_ids[dn].add(str(sid));stats['id_occurrences']+=1
  for v in obj.values():
   if isinstance(v,(dict,list)):visit(v,source,stats)
def excluded_path(path):return '20261030' in path.parts or any(p.startswith('source_') for p in path.parts) or 'deliverables' in path.parts
for path in sorted((ROOT/'research').rglob('*')):
 if not path.is_file() or excluded_path(path) or path.suffix not in ('.json','.jsonl','.md'):continue
 stats=Counter()
 try:
  if path.suffix=='.json':visit(json.loads(path.read_text(encoding='utf-8')),str(path),stats)
  elif path.suffix=='.jsonl':
   for line in path.read_text(encoding='utf-8').splitlines():
    if line.strip():visit(json.loads(line),str(path),stats)
  else:
   for line in path.read_text(encoding='utf-8').splitlines():
    match=re.match(r'^(?:问题|Question)\s*[:：]\s*(.+)$',line.strip())
    if match:collect_question(match.group(1),str(path),stats)
 except (UnicodeError,json.JSONDecodeError) as error:raise RuntimeError('Cannot safely parse prior research file '+str(path)) from error
 prior_files.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path),'counts':dict(stats)})
# Identify explicit question literals in local project tests/scripts without executing code.
for folder in ('tests','scripts'):
 for path in sorted((ROOT/folder).rglob('*.py')):
  stats=Counter()
  try:tree=ast.parse(path.read_text(encoding='utf-8'))
  except (UnicodeError,SyntaxError):continue
  for node in ast.walk(tree):
   if isinstance(node,ast.Dict):
    for key,value in zip(node.keys,node.values):
     if isinstance(key,ast.Constant) and key.value=='question' and isinstance(value,ast.Constant):collect_question(value.value,str(path),stats)
  if stats:prior_files.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path),'counts':dict(stats),'parse':'AST static question literals only'})
# DEV400 is the exact previous frozen set and order. Labels are recovered separately from source.
dev_path=ROOT/'research/20261026/retrieval_stages/samples100.jsonl';dev=[json.loads(x) for x in dev_path.read_text(encoding='utf-8').splitlines() if x.strip()]
assert len(dev)==400 and Counter(r['dataset'] for r in dev)=={d:100 for d in DATASETS}
for r in dev:
 original=pools[r['dataset']][str(r['id'])];assert original['question']==r['question'] and original['golden_answers']==r['golden_answers']
 prior_ids[r['dataset']].add(str(r['id']));prior_questions.add(norm(r['question']))
class NearIndex:
 def __init__(self,questions):
  self.questions=[];self.tokens=[];self.inverse=defaultdict(list);self.origins=[]
  for q in sorted(questions):self.add(q,'historical')
 def add(self,q,origin):
  words=set(q.split());i=len(self.questions);self.questions.append(q);self.tokens.append(words);self.origins.append(origin)
  for word in sorted(words):self.inverse[word].append(i)
 def match(self,q):
  words=set(q.split());counts=Counter(i for word in sorted(words) for i in self.inverse.get(word,()))
  for i in sorted(counts):
   shared=counts[i];union=len(words)+len(self.tokens[i])-shared
   if union and shared/union>=0.90:
    ratio=difflib.SequenceMatcher(None,q,self.questions[i],autojunk=False).ratio()
    if ratio>=0.92:return {'origin':self.origins[i],'matched_normalized_question_sha256':hashlib.sha256(self.questions[i].encode()).hexdigest(),'token_jaccard':shared/union,'sequence_ratio':ratio}
  return None
probe=NearIndex(['who wrote the book about the old man'])
assert probe.match('who wrote the book about the old man') is not None
assert probe.match('which city is the capital of france') is None
rng=random.Random(20261030);formats=[];pilots=[];format8=[]
for d in DATASETS:
 block=sorted([r for r in dev if r['dataset']==d],key=lambda r:str(r['id']));rng.shuffle(block)
 formats+=block[:5];pilots+=block[5:25];format8+=sorted(block[:5],key=lambda r:str(r['id']))[:2]
near=NearIndex(prior_questions);rng_test=random.Random(20261031);test=[];exclusions={};excluded_candidates=[];selected_norms=set()
for d in DATASETS:
 eligible=[];seen_local=set();stats=Counter()
 for sid,r in sorted(pools[d].items()):
  nq=norm(r['question'])
  if sid in prior_ids[d]:stats['historical_id_excluded']+=1;continue
  if nq in prior_questions:stats['historical_exact_question_excluded']+=1;continue
  if nq in seen_local:stats['source_exact_duplicate_question_excluded']+=1;continue
  seen_local.add(nq);eligible.append(r)
 stats['eligible_after_id_and_exact_filter']=len(eligible);rng_test.shuffle(eligible);chosen=[]
 for r in eligible:
  nq=norm(r['question']);stats['random_permutation_prefix_examined']+=1
  if nq in selected_norms:
   stats['cross_dataset_test_exact_duplicate_excluded']+=1;excluded_candidates.append({'dataset':d,'id':str(r['id']),'reason':'test_exact_duplicate'});continue
  match=near.match(nq)
  if match:
   stats['near_verbatim_excluded']+=1;excluded_candidates.append({'dataset':d,'id':str(r['id']),'reason':'near_verbatim','match':match});continue
  chosen.append(dict(r,dataset=d));selected_norms.add(nq);near.add(nq,'TEST800/'+d+'/'+str(r['id']))
  if len(chosen)==200:break
 assert len(chosen)==200,(d,'insufficient unseen legal pool',dict(stats));test+=chosen;stats['selected']=200;exclusions[d]=dict(stats)
rng_abl=random.Random(20261031);rng_audit=random.Random(20261031);abl=[];audit=[]
for d in DATASETS:
 block=sorted([r for r in test if r['dataset']==d],key=lambda r:str(r['id']));rng_abl.shuffle(block);chosen=block[:100];abl+=chosen
 block=sorted(chosen,key=lambda r:str(r['id']));rng_audit.shuffle(block);audit+=block[:25]
splits={'DEV400':dev,'FORMAT20':formats,'FORMAT8':format8,'PILOT80':pilots,'TEST800':test,'ABL400':abl,'AUDIT100':audit}
key=lambda r:(r['dataset'],str(r['id']))
assert {key(r) for r in formats}.isdisjoint({key(r) for r in pilots})
assert {key(r) for r in format8}<={key(r) for r in formats}
assert {key(r) for r in test}.isdisjoint({key(r) for r in dev})
assert {key(r) for r in abl}<={key(r) for r in test} and {key(r) for r in audit}<={key(r) for r in abl}
assert len({norm(r['question']) for r in test})==800
for r in test:assert str(r['id']) not in prior_ids[r['dataset']] and norm(r['question']) not in prior_questions
reviewed=json.loads((ROOT/'research/20261028/relation_coverage_audit/relation_coverage_review.json').read_text());assert len(reviewed)==51
assert {key(r) for r in test}.isdisjoint({(r['dataset'],str(r['id'])) for r in reviewed})
OUT.mkdir();offline=OUT/'offline_labels';offline.mkdir(mode=0o700);files={}
for split,rows in splits.items():
 online_rows=[{'dataset':r['dataset'],'id':str(r['id']),'question':r['question'],'split':split} for r in rows]
 assert all(set(r)=={'dataset','id','question','split'} for r in online_rows)
 question_file=OUT/(split.lower()+'_questions.jsonl');label_file=offline/(split.lower()+'_labels.jsonl')
 question_file.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in online_rows),encoding='utf-8')
 labels=[]
 for r in rows:
  d=r['dataset'];source=pools[d][str(r['id'])]
  labels.append({'dataset':d,'id':str(r['id']),'split':split,'golden_answers':source['golden_answers'],'metadata':source.get('metadata',{})})
 label_file.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in labels),encoding='utf-8');label_file.chmod(0o600)
 files[split]={'questions_path':str(question_file),'questions_sha256':sha(question_file),'offline_labels_path':str(label_file),'offline_labels_sha256':sha(label_file),'count':len(rows),'counts':dict(Counter(r['dataset'] for r in rows)),'ordered_ids':{d:[str(r['id']) for r in rows if r['dataset']==d] for d in DATASETS}}
assert [(r['dataset'],str(r['id']),r['question']) for r in dev]==[(r['dataset'],r['id'],r['question']) for r in [json.loads(line) for line in (OUT/'dev400_questions.jsonl').read_text().splitlines()]]
write_json(OUT/'excluded_candidates.json',excluded_candidates)
manifest={'status':'FROZEN_BEFORE_MODEL_OUTPUTS','protocol_sha256':sha(BASE/'protocol_source.md'),'frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python_version':sys.version,'dataset_iteration_order':list(DATASETS),'DEV400_source':{'path':str(dev_path),'sha256':sha(dev_path),'unchanged_order':True},'source_pools':sources,'splits':files,'sampling':{'development_seed':20261030,'test_seed':20261031,'ABL_seed':20261031,'AUDIT_seed':20261031,'implementation':'Separate Python3.10 random.Random objects per operation; fixed dataset order StrategyQA,HotpotQA,TriviaQA,2wiki. Within each dataset lexicographically sort string IDs, then RNG.shuffle. DEV selection uses one shared Random(20261030) across datasets: first5 FORMAT, next20 PILOT; FORMAT8 first2 lexicographic IDs from FORMAT. TEST uses one shared Random(20261031) across datasets: shuffle ID/exact-question filtered pool; greedily accept first200 passing historical/within-TEST near-verbatim filters. ABL and AUDIT each use their own Random(20261031), sorted-ID shuffled blocks, selecting100/25. Greedy near-duplicate constraints mean not uniform over all feasible joint subsets.'},'historical_exclusion':{'prior_files':prior_files,'unique_prior_normalized_questions':len(prior_questions),'excluded_ids_by_dataset':{d:len(prior_ids[d]) for d in DATASETS},'normalization':'Unicode NFKC, casefold, non-word punctuation replaced with spaces, whitespace collapsed; no answer/difficulty filtering.','near_verbatim':'Token-set Jaccard>=0.90 AND difflib.SequenceMatcher(autojunk=False) character ratio>=0.92, including previously accepted TEST questions. Prior normalized questions sorted and inverted token candidates sorted for deterministic first matching exclusion.','rules_and_counts':exclusions,'excluded_candidate_count':len(excluded_candidates),'limitations':['Near-verbatim filtering is a conservative identifiable-paraphrase screen, not exhaustive semantic equivalence detection. No embedding/LLM is used.','Only recorded project research JSON/JSONL/question-marked Markdown, explicit script/test question literals and known frozen/audited IDs can be identified; unrecorded outside-chat/manual exposure cannot be exhaustively reconstructed.','Support annotations/answers are stored separately for offline evaluation/audit; neither is present in online question rows.']},'assertions':{'exact_counts':True,'FORMAT_PILOT_disjoint':True,'FORMAT8_subset_FORMAT20':True,'TEST_excludes_all_known_prior_ids_and_questions':True,'TEST_excludes_all_known_reviewed51':True,'TEST_unique_normalized_questions':True,'ABL_subset_TEST_and_AUDIT_subset_ABL':True,'online_rows_contain_no_gold_or_support':True,'offline_labels_permissions':'0600; directory0700','DEV400_membership_and_order_unchanged':True},'script_sha256':sha(Path(__file__))}
write_json(OUT/'sample_manifest.json',manifest)
print(json.dumps({'status':manifest['status'],'manifest':str(OUT/'sample_manifest.json'),'manifest_sha256':sha(OUT/'sample_manifest.json'),'split_counts':{k:v['counts'] for k,v in files.items()},'prior_questions':len(prior_questions),'prior_ids':manifest['historical_exclusion']['excluded_ids_by_dataset'],'test_exclusions':exclusions,'test_answers_printed':False},ensure_ascii=False))
