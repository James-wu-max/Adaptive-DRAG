"""Stdlib historical-exposure census and outcome-blind HOLDOUT1600 sampling."""
from pathlib import Path
from collections import Counter, defaultdict
import ast, csv, datetime, difflib, hashlib, json, os, random, re, sqlite3, unicodedata

ROOT = Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG')
BASE = ROOT/'research/20261104/retrieval_holdout_validation'
OUT = ROOT/'experiments/retrieval_holdout_validation_20261104'
REPORT = ROOT/'reports/20261104/retrieval_holdout_validation'
DATASETS = ('StrategyQA','HotpotQA','TriviaQA','2wiki')
SEED = 20261104
N_PER_DATASET = 400

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norm(q): return ' '.join(re.sub(r'[^\w\s]',' ',unicodedata.normalize('NFKC',str(q)).casefold()).split())
def ds(value): return {'strategyqa':'StrategyQA','hotpotqa':'HotpotQA','triviaqa':'TriviaQA','2wiki':'2wiki','2wikimultihopqa':'2wiki'}.get(re.sub('[^a-z0-9]','',str(value).lower()))
def dump(p,v): Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')

class NearIndex:
    def __init__(self,questions):
        self.questions=[];self.tokens=[];self.inverse=defaultdict(list)
        for q in sorted(questions):self.add(q)
    def add(self,q):
        i=len(self.questions);words=set(q.split());self.questions.append(q);self.tokens.append(words)
        for w in words:self.inverse[w].append(i)
    def match(self,q):
        words=set(q.split());counts=Counter(i for w in words for i in self.inverse.get(w,()))
        for i in sorted(counts):
            union=len(words)+len(self.tokens[i])-counts[i]
            if union and counts[i]/union>=.90 and difflib.SequenceMatcher(None,q,self.questions[i],autojunk=False).ratio()>=.92:return True
        return False

def main():
    assert not (BASE/'data').exists(),'A frozen sample already exists; do not resample'
    BASE.mkdir(parents=True,exist_ok=True)
    source_old=json.loads((ROOT/'research/20261030/relation_validation/data/sample_manifest.json').read_text())['source_pools']
    pools={};qkeys=defaultdict(set);sources={}
    for d in DATASETS:
        p=ROOT/'dataset'/d/'dev.jsonl';assert sha(p)==source_old[d]['sha256']
        rows=[json.loads(line) for line in p.open() if line.strip()];pools[d]={str(r['id']):r for r in rows}
        assert len(pools[d])==len(rows)
        for r in rows:qkeys[norm(r['question'])].add((d,str(r['id'])))
        sources[d]={'path':str(p),'sha256':sha(p),'n':len(rows)}
    prior={d:set() for d in DATASETS};questions=set();origins={};ledger=[];skips=[];files=[];cache_paths=[]
    def add_id(d,i,origin):
        i=str(i)
        if d and i in pools[d]:
            prior[d].add(i);origins.setdefault((d,i),origin);questions.add(norm(pools[d][i]['question']))
    def add_q(q,origin):
        if not isinstance(q,str) or not 5<=len(q)<=2500:return
        nq=norm(q)
        if not nq:return
        questions.add(nq)
        for d,i in qkeys.get(nq,()):add_id(d,i,origin)
    def visit(obj,origin,context=None):
        if isinstance(obj,list):
            for v in obj:visit(v,origin,context)
        elif isinstance(obj,dict):
            d=ds(obj.get('dataset',obj.get('dataset_name',obj.get('task','')))) or context
            i=obj.get('id',obj.get('question_id'))
            if i is not None:
                for dd in ([d] if d else DATASETS):add_id(dd,i,origin)
            if isinstance(obj.get('question'),str):add_q(obj['question'],origin)
            for k,v in obj.items():
                dd=ds(k)
                if dd and isinstance(v,list) and all(isinstance(x,(str,int)) for x in v):
                    for sid in v:add_id(dd,sid,origin)
                elif isinstance(v,(dict,list)):visit(v,origin,dd or d)
                elif isinstance(v,str):
                    if norm(v) in qkeys:add_q(v,origin)
                    for match in re.finditer(r'(?im)^(?:question|query\s*1|问题)\s*[:：]\s*([^\n]+)',v):add_q(match.group(1),origin)
                    if v.lstrip().startswith(('[','{')) and len(v)<500000:
                        try: nested=json.loads(v)
                        except json.JSONDecodeError:pass
                        else:visit(nested,origin,d)
    # Recorded research, experiments and reports; prune snapshots/dependencies, not live records.
    for folder in ('research','experiments','reports'):
        for parent,dirs,names in os.walk(ROOT/folder,followlinks=False):
            pp=Path(parent)
            if pp in (BASE,OUT,REPORT):dirs[:]=[];continue
            dirs[:]=[d for d in dirs if d not in ('node_modules','__pycache__','.git') and d!='source' and not d.startswith('source_')]
            for name in sorted(names):
                p=pp/name
                if p.is_symlink() or any(word in name.lower() for word in ('credential','.env','private_key')):continue
                if p.suffix=='.sqlite' and 'requests' in name:cache_paths.append(p);continue
                if p.suffix not in ('.json','.jsonl','.csv','.md'):continue
                files.append(p)
    for p in sorted(files):
        origin=str(p.relative_to(ROOT));match=re.search(r'(StrategyQA|HotpotQA|TriviaQA|2wiki)_(train_\d+|dev_\d+)',p.stem,re.I)
        if match:
            add_id(ds(match.group(1)),match.group(2),origin);ledger.append({'path':origin,'parse':'dataset/ID in filename'});continue
        context=next((ds(x) for x in reversed(p.parts) if ds(x)),None)
        before=sum(map(len,prior.values()))
        try:
            if p.suffix=='.json':visit(json.loads(p.read_text()),origin,context)
            elif p.suffix=='.jsonl':
                for line in p.open():
                    if line.strip():visit(json.loads(line),origin,context)
            elif p.suffix=='.csv':
                for row in csv.DictReader(p.open(encoding='utf-8-sig',newline='')):visit(row,origin,context)
            else:
                for line in p.open():
                    text=line.strip().lstrip('*>- ')
                    m=re.match(r'(?:问题|Question)\s*[:：]\s*(.+)',text,re.I)
                    if m:add_q(m.group(1),origin)
                    for cell in text.split('|'):
                        if norm(cell) in qkeys:add_q(cell.strip(),origin)
                    for m in re.finditer(r'(StrategyQA|HotpotQA|TriviaQA|2wiki)[/_: ]+(train_\d+|dev_\d+)',line,re.I):add_id(ds(m.group(1)),m.group(2),origin)
        except (UnicodeError,json.JSONDecodeError,csv.Error) as error:
            skips.append({'path':origin,'reason':type(error).__name__});continue
        ledger.append({'path':origin,'sha256':sha(p),'new_excluded_ids':sum(map(len,prior.values()))-before})
    for folder in ('scripts','tests','research'):
        for p in sorted((ROOT/folder).rglob('*.py')):
            if BASE in p.parents or any(x in ('source','__pycache__') or x.startswith('source_') for x in p.parts):continue
            try:tree=ast.parse(p.read_text())
            except (SyntaxError,UnicodeError):continue
            for n in ast.walk(tree):
                if isinstance(n,ast.Constant) and isinstance(n.value,str) and norm(n.value) in qkeys:add_q(n.value,str(p.relative_to(ROOT)))
    cache_seen=set();cache_ledger=[]
    for p in sorted(cache_paths):
        c=sqlite3.connect('file:'+str(p)+'?mode=ro',uri=True);count=parsed=0
        try:
            if not c.execute("SELECT name FROM sqlite_master WHERE name='requests'").fetchone():continue
            for key,value in c.execute('SELECT key,value FROM requests'):
                count+=1
                if key in cache_seen:continue
                cache_seen.add(key)
                try:v=json.loads(value)
                except json.JSONDecodeError:continue
                visit(v,str(p.relative_to(ROOT)));parsed+=1
            cache_ledger.append({'path':str(p.relative_to(ROOT)),'entries':count,'distinct_entries_parsed':parsed})
        finally:c.close()
    # Count exact eligible pools before freezing any sample. Never inspect labels for eligibility.
    eligible={};counts={}
    for d in DATASETS:
        seen=set();eligible[d]=[];stats=Counter()
        for i,r in sorted(pools[d].items()):
            nq=norm(r['question'])
            if i in prior[d] or nq in questions:stats['historical_excluded']+=1;continue
            if nq in seen:stats['within_source_duplicate']+=1;continue
            seen.add(nq);eligible[d].append(r)
        stats['eligible_after_exact_filter']=len(eligible[d]);counts[d]=dict(stats)
    dump(BASE/'exposure_census.json',{'source_pools':sources,'prior_ids':{d:len(prior[d]) for d in DATASETS},'prior_normalized_questions':len(questions),'eligible_counts':counts,'structured_files_scanned':len(ledger),'skipped_files':skips,'generation_cache_exposure_scan':cache_ledger})
    print(json.dumps({'stage':'census_complete','eligible_counts':counts,'prior_ids':{d:len(prior[d]) for d in DATASETS},'skips':len(skips)}),flush=True)
    assert not skips,'Resolve unparsed exposure artifacts before sampling'
    assert all(len(eligible[d])>=N_PER_DATASET for d in DATASETS),'Insufficient unexposed source pool'
    near=NearIndex(questions);rng=random.Random(SEED);selected=[];rejected=[]
    for d in DATASETS:
        block=eligible[d];rng.shuffle(block);chosen=[]
        for r in block:
            nq=norm(r['question'])
            if near.match(nq):rejected.append({'dataset':d,'id':str(r['id']),'reason':'near_verbatim'});continue
            chosen.append(dict(r,dataset=d));near.add(nq)
            if len(chosen)==N_PER_DATASET:break
        assert len(chosen)==N_PER_DATASET,(d,'near-filtered pool too small')
        selected+=chosen
    assert len({norm(r['question']) for r in selected})==1600
    rng_audit=random.Random(20261105);audit=[]
    for d in DATASETS:
        block=sorted([r for r in selected if r['dataset']==d],key=lambda x:str(x['id']));rng_audit.shuffle(block)
        audit += [{'dataset':d,'id':str(r['id'])} for r in block[:10]]
    rng_order=random.Random(20261108);rng_order.shuffle(selected)
    data=BASE/'data';data.mkdir();offline=data/'offline_labels';offline.mkdir(mode=0o700)
    qpath=data/'holdout1600_questions.jsonl';lpath=offline/'holdout1600_labels.jsonl'
    qrows=[{'dataset':r['dataset'],'id':str(r['id']),'question':r['question'],'split':'HOLDOUT1600'} for r in selected]
    qpath.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in qrows))
    lpath.write_text(''.join(json.dumps({'dataset':r['dataset'],'id':str(r['id']),'golden_answers':r['golden_answers'],'metadata':r.get('metadata',{})},ensure_ascii=False)+'\n' for r in selected));lpath.chmod(0o600)
    dump(data/'audit_ids.json',{'seed':20261105,'sampling':'Within each dataset sort selected IDs then shuffle, first10; identical40 questions for all4 methods','n_questions':40,'ids':audit})
    dump(data/'exposure_files.json',ledger);dump(data/'rejected_near_duplicates.json',rejected)
    methods=['Relation-D-NoGate','NoRelation','DRAG-NoRetDebate','DRAG-Full'];random.Random(20261107).shuffle(methods)
    manifest={'status':'FROZEN_BEFORE_MODEL_OUTPUTS','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sample_seed':SEED,'audit_seed':20261105,'method_order_seed':20261107,'execution_question_order_seed':20261108,'dataset_iteration_order':DATASETS,'n':1600,'per_dataset':400,'source_pools':sources,'questions_path':str(qpath),'questions_sha256':sha(qpath),'offline_labels_path':str(lpath),'offline_labels_sha256':sha(lpath),'audit_ids_sha256':sha(data/'audit_ids.json'),'exposure_census_sha256':sha(BASE/'exposure_census.json'),'exposure_files_sha256':sha(data/'exposure_files.json'),'methods_order':methods,'ordered_ids':{d:[r['id'] for r in qrows if r['dataset']==d] for d in DATASETS},'exposure_excluded_ids':{d:sorted(prior[d]) for d in DATASETS},'normalization':'NFKC/casefold/non-word to spaces/whitespace collapse','near_filter':'token Jaccard>=.90 AND SequenceMatcher ratio>=.92 against known prior and already accepted new questions','limitations':['Project holdout from converted supplied source pools, not an official unseen/pretraining-unseen benchmark.','Excludes traceable prior records, selected manifests, diagnostic artifacts, code question literals and recoverable cache-generation questions; cannot exclude unrecorded manual/external exposure.','Retrieval-only cache entries without stored query cannot independently reconstruct exposure; all traceable experiment IDs/questions are excluded.','Greedy near-duplicate screening means not uniform over all feasible joint subsets.','No answer, support annotation, difficulty or outcome is used to choose the sample.']}
    dump(data/'sample_manifest.json',manifest)
    print(json.dumps({'stage':'sample_frozen','n':1600,'per_dataset':400,'audit_questions':40,'questions_sha256':sha(qpath),'labels_printed':False,'methods_order':methods}),flush=True)

if __name__=='__main__':main()
