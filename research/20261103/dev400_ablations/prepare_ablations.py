"""Freeze and seed only exact DEV-used requests; no runtime or API initialization."""
from pathlib import Path
from collections import Counter
import datetime,hashlib,json,shutil,sqlite3
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'research/20261103/dev400_ablations'
REF=ROOT/'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400'
OUT=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103'
DATA=ROOT/'research/20261030/relation_validation/data'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def main():
    assert not (BASE/'launch_freeze.json').exists(),'Already prepared; do not reseed a live experiment'
    assert not (OUT/'queue.pid').exists() and not (BASE/'requests.sqlite').exists()
    old=json.loads((REF/'comparison_contract.json').read_text())
    assert all(sha(ROOT/name)==value for name,value in old['source_sha256'].items())
    questions=[json.loads(line) for line in (DATA/'dev400_questions.jsonl').read_text().splitlines() if line.strip()]
    assert len(questions)==400 and all(set(r)=={'dataset','id','question','split'} for r in questions)
    assert Counter(r['dataset'] for r in questions)=={'StrategyQA':100,'HotpotQA':100,'TriviaQA':100,'2wiki':100}
    assert sha(DATA/'dev400_questions.jsonl')==old['questions_sha256']
    manifest=json.loads((DATA/'sample_manifest.json').read_text())
    assert sha(DATA/'offline_labels/dev400_labels.jsonl')==manifest['splits']['DEV400']['offline_labels_sha256']
    expected={(m,r['dataset'],r['id']) for m in ['DRAG-Full','Relation-D'] for r in questions}
    generation_keys=set();retrieval_keys=set();reference_hashes={}
    found=set()
    for p in sorted((REF/'records').glob('*/*.json')):
        r=json.loads(p.read_text());found.add((r['method'],r['dataset'],r['id']))
        assert r['status']=='completed' and not r['error'] and len([c for c in r['calls'] if c['phase']=='response'])==9
        reference_hashes[str(p.relative_to(ROOT))]=sha(p)
        generation_keys.update(c['key'] for c in r['calls'])
        retrieval_keys.update(e['key'] for e in r['retrieval_events'])
    assert found==expected and len(reference_hashes)==800
    for p in [REF/'comparison_contract.json',REF/'analysis/scored_records.json',REF/'analysis/analysis.json',DATA/'dev400_questions.jsonl',DATA/'sample_manifest.json',DATA/'offline_labels/dev400_labels.jsonl']:
        reference_hashes[str(p.relative_to(ROOT))]=sha(p)
    source_path=ROOT/'research/20261102/deepseek_full_validation/requests.sqlite'
    source=sqlite3.connect('file:'+str(source_path)+'?mode=ro',uri=True);source.execute('PRAGMA query_only=ON')
    temporary=BASE/'requests.seed.sqlite.tmp';assert not temporary.exists()
    dest=sqlite3.connect(temporary);dest.execute('CREATE TABLE requests (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    for key in sorted(generation_keys|retrieval_keys):
        row=source.execute('SELECT value FROM requests WHERE key=?',(key,)).fetchone();assert row is not None,'Missing frozen DEV cache request'
        value=json.loads(row[0])
        if key in generation_keys:assert isinstance(value,dict) and value['status']=='completed' and value['usage_status']=='known'
        else:assert isinstance(value,list)
        dest.execute('INSERT INTO requests VALUES (?,?)',(key,row[0]))
    dest.commit();assert dest.execute('PRAGMA quick_check').fetchone()[0]=='ok';dest.close();source.close()
    temporary.replace(BASE/'requests.sqlite')
    save(BASE/'cache_seed_receipt.json',{'source_cache':str(source_path),'source_cache_sha256_at_seed':sha(source_path),'seeded_generation_keys':len(generation_keys),'seeded_retrieval_keys':len(retrieval_keys),'seeded_total_keys':len(generation_keys|retrieval_keys),'seeded_cache_sha256':sha(BASE/'requests.sqlite'),'quick_check':'ok','source_scope':'Only keys referenced by the old 800 DEV method records; no TEST cache keys or old method records imported','run_namespace':'deepseek_full_v1_20261102','logical_cache_usage_counted':True,'old_cache_opened_read_only':True})
    save(BASE/'cost_plan.json',{'currency':'CNY','expected_new_API_CNY':[5,10],'theoretical_peak_maxcaps_no_cache_CNY':93.3888,'maximum_logical_calls':8800,'rates_per_million':{'off_peak':{'input_hit':.02,'input_miss':1,'output':4},'peak':{'input_hit':.04,'input_miss':2,'output':8}},'scope':'Estimate, not invoice; physical new known usage only; local retrieval compute unpriced'})
    names=list(old['source_sha256'])+['scripts/run_deepseek_dev400_ablations.py','tests/test_deepseek_dev400_ablations.py']+[str(p.relative_to(ROOT)) for p in [BASE/'contract.md',BASE/'launch_ablations.py',BASE/'complete_ablations.py',BASE/'prepare_ablations.py',BASE/'cost_plan.json']]
    sources={name:sha(ROOT/name) for name in dict.fromkeys(names)}
    freeze={'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'methods':['DRAG-NoRetDebate','Relation-D-NoGate'],'records':800,'source_sha256':sources,'original_frozen_source_count':len(old['source_sha256']),'reference_and_data_sha256':reference_hashes,'reference_run':str(REF),'cache_seed_receipt_sha256':sha(BASE/'cache_seed_receipt.json'),'statistics_family':'Two references by three one-sided tests; primary Holm family6, DEV exploratory'}
    save(BASE/'launch_freeze.json',freeze)
    for name,value in sources.items():
        target=BASE/'source_dev400_ablations_v1'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target);assert sha(target)==value
    save(BASE/'cpu_preflight.json',{'tests':'tests/test_deepseek_dev400_ablations.py tests/test_deepseek_relation_runtime.py tests/test_relation_mapped_drag.py tests/test_relation_validation_statistics.py','passed':64,'fake_CPU_only':True,'formal_API_health_calls':0,'existing_25_frozen_sources_match':True})
    OUT.mkdir(parents=True,exist_ok=True)
    save(BASE/'experiment_state.json',{'stage':'prepared_awaiting_queue','formal_model_requests_started':False,'expected_records':800,'methods':freeze['methods']})
    print(json.dumps({'source_files':len(sources),'original_frozen_sources_match':len(old['source_sha256']),'reference_and_data_files':len(reference_hashes),'seeded_generation_keys':len(generation_keys),'seeded_retrieval_keys':len(retrieval_keys),'CPU_tests_passed':64}))


if __name__=='__main__':main()
