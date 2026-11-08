"""Sample500 each from two project-unseen pools; reuse the recorded exposure census."""
from pathlib import Path
from collections import Counter
import ast,datetime,hashlib,importlib.util,json,random,sys
sys.dont_write_bytecode=True
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG')
BASE=ROOT/'research/20261105/llama_sampled_validation'
OUT=ROOT/'experiments/retrieval_llama_sampled_validation_20261105'
REPORT=ROOT/'reports/20261105/llama_sampled_validation'
DS=('HotpotQA','2wiki')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def main():
    assert not (BASE/'data').exists(),'Samples already frozen; do not resample'
    old=ROOT/'research/20261104/retrieval_holdout_validation/prepare_holdout.py'
    oldfreeze=json.loads((old.parent/'launch_freeze.json').read_text());assert sha(old)==oldfreeze['source_sha256'][str(old.relative_to(ROOT))]
    spec=importlib.util.spec_from_file_location('recorded_exposure_census',old);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    mod.BASE=BASE;mod.OUT=OUT;mod.REPORT=REPORT
    tree=ast.parse(old.read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    stop=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='eligible' for x in n.targets))
    fn.name='census_only';fn.body=fn.body[:stop]+[ast.Return(value=ast.Tuple(elts=[ast.Name(id=n,ctx=ast.Load()) for n in ['pools','sources','prior','questions','origins','ledger','cache_ledger','skips']],ctx=ast.Load()))]
    exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(old),'exec'),mod.__dict__)
    pools,sources,prior,questions,origins,ledger,cache_ledger,skips=mod.census_only();assert not skips,skips
    near=mod.NearIndex(questions);rng=random.Random(20261105);chosen=[];counts={};rejected=[]
    for d in DS:
        eligible=[];seen=set();stats=Counter()
        for sid,row in sorted(pools[d].items()):
            nq=mod.norm(row['question'])
            if sid in prior[d] or nq in questions:stats['known_seen_excluded']+=1;continue
            if nq in seen:stats['source_exact_duplicate_excluded']+=1;continue
            seen.add(nq);eligible.append(row)
        stats['eligible_after_exact_filter']=len(eligible);rng.shuffle(eligible);block=[]
        for row in eligible:
            nq=mod.norm(row['question'])
            if near.match(nq):stats['near_duplicate_excluded']+=1;rejected.append({'dataset':d,'id':str(row['id'])});continue
            near.add(nq);block.append(dict(row,dataset=d))
            if len(block)==500:break
        assert len(block)==500,(d,dict(stats));chosen+=block;stats['selected']=500;counts[d]=dict(stats)
    random.Random(20261106).shuffle(chosen)
    data=BASE/'data';data.mkdir();labels=data/'offline_labels';labels.mkdir(mode=0o700)
    online=[{'dataset':r['dataset'],'id':str(r['id']),'question':r['question'],'split':'LLAMA_500X2'} for r in chosen]
    qpath=data/'sampled_questions.jsonl';qpath.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in online))
    lpath=labels/'sampled_labels.jsonl';lpath.write_text(''.join(json.dumps({'dataset':r['dataset'],'id':str(r['id']),'golden_answers':r['golden_answers']},ensure_ascii=False)+'\n' for r in chosen));lpath.chmod(0o600)
    smoke=[json.loads(line) for line in (ROOT/'research/20261030/relation_validation/data/format8_questions.jsonl').read_text().splitlines() if json.loads(line)['dataset'] in DS]
    assert len(smoke)==4 and {(r['dataset'],r['id']) for r in smoke}.isdisjoint({(r['dataset'],r['id']) for r in online})
    spath=data/'format4_questions.jsonl';spath.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in smoke))
    dump(data/'exposure_files.json',ledger);dump(data/'rejected_near_duplicates.json',rejected)
    manifest={'status':'FROZEN_BEFORE_NEW_MODEL_OUTPUTS','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'two datasets only,500 each; replaces unstarted full-API plan','dataset_iteration_order':DS,'n_questions':1000,'n_per_dataset':500,'n_method_records':3000,'methods':['NoRelation','DRAG-Full','DRAG-NoRetDebate'],'sampling_seed':20261105,'execution_order_seed':20261106,'source_pools':{d:sources[d] for d in DS},'selection_counts':counts,'exposure_status':'unseen_in_traceable_project_records_at_freeze','normalization_and_near_filter':'NFKC/casefold/word whitespace; tokenJaccard>=.90 AND SequenceMatcher>=.92 against prior+new accepted','prior_id_counts':{d:len(prior[d]) for d in DS},'cache_exposure_scan':cache_ledger,'census_source_file':str(old),'census_source_sha256':sha(old),'exposure_files_sha256':sha(data/'exposure_files.json'),'questions_sha256':sha(qpath),'offline_labels_sha256':sha(lpath),'format4_sha256':sha(spath),'format4_scope':'4 old seen questions,12 complete method records; engineering only, no quality gate','ordered_ids':{d:[r['id'] for r in online if r['dataset']==d] for d in DS},'question_manifest':[{'dataset':r['dataset'],'id':r['id'],'question_sha256':hashlib.sha256(r['question'].encode()).hexdigest(),'exposure_status':'unseen_recorded_at_freeze'} for r in online],'limitations':['Project holdout from converted supplied dev files; not official test or guaranteed pretraining-unseen.','Excludes recorded outputs/selections/diagnostics/code literals/recoverable generation questions; unrecorded external exposure cannot be proven absent.','Greedy near filtering is not uniform over all feasible subsets.','No gold/difficulty/outcome filtering; no old DeepSeek or Llama generations imported.']}
    dump(data/'sample_manifest.json',manifest)
    print(json.dumps({'samples_frozen':1000,'per_dataset':counts,'format_questions':4,'question_sha256':sha(qpath),'manifest_sha256':sha(data/'sample_manifest.json'),'labels_printed':False}),flush=True)
if __name__=='__main__':main()
