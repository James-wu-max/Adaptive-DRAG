"""Predeclared dataset/level CIs and descriptive engineering ledger; no new main tests."""
from pathlib import Path
from collections import Counter,defaultdict
from zoneinfo import ZoneInfo
import datetime,hashlib,json,sys
import numpy as np
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');sys.path.insert(0,str(ROOT))
BASE=ROOT/'research/20261104/retrieval_holdout_validation'
REPORT=Path(json.loads((BASE/'experiment_state.json').read_text())['report_directory'])
from scripts.analyze_relation_validation import paired_test
DS=('StrategyQA','HotpotQA','TriviaQA','2wiki')
METHODS=('Relation-D-NoGate','NoRelation','DRAG-NoRetDebate','DRAG-Full')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')
def main():
    original_sha=sha(REPORT/'statistics.json');assert original_sha=='9e5beb54ebc364d466dcc3cfc1135fe1a84903ee89c70abacc4ab4af8999ed39'
    s=read(REPORT/'statistics.json');rows=read(REPORT/'scored_records.json')
    maps={m:{(r['dataset'],r['id']):r for r in rows if r['method']==m} for m in METHODS}
    dataset_intervals={}
    for name,p in s['paired'].items():
        b,a=name.split('__minus__');dataset_intervals[name]={}
        for d in DS:
            aa={k:v for k,v in maps[a].items() if k[0]==d};bb={k:maps[b][k] for k in aa};r=paired_test(aa,bb,seed=20261030,iterations=10000)
            assert abs(r['delta_macro_em']-p['datasets'][d]['delta_em'])<1e-12 and abs(r['delta_macro_f1']-p['datasets'][d]['delta_f1'])<1e-12
            dataset_intervals[name][d]={k:r[k] for k in ('n_pairs','delta_macro_em','delta_macro_f1','total_token_ratio','ci95_unadjusted_stratified_bootstrap')}
    rng=np.random.default_rng(20261030);boot={m:{metric:np.zeros(10000) for metric in ('em','f1')} for m in METHODS};level={m:{} for m in METHODS}
    for d in DS:
        keys=sorted(k for k in maps[METHODS[0]] if k[0]==d);idx=rng.integers(0,400,size=(10000,400))
        for m in METHODS:
            level[m][d]={}
            for metric in ('em','f1'):
                vals=np.array([maps[m][k][metric] for k in keys]);dist=vals[idx].mean(axis=1);boot[m][metric]+=dist/4
                level[m][d][metric]={'mean':float(vals.mean()),'CI95_unadjusted':np.quantile(dist,[.025,.975]).tolist()}
    for m in METHODS:level[m]['macro']={k:{'mean':sum(s['groups'][m][d][k] for d in DS)/4,'CI95_unadjusted':np.quantile(boot[m][k],[.025,.975]).tolist()} for k in ('em','f1')}
    dump(REPORT/'supplementary_intervals.json',{'scope':'Predeclared descriptive dataset paired CIs and all-method quality level CIs; no new reported p-values, no changed primary Holm15','seed':20261030,'iterations':10000,'dataset_paired':dataset_intervals,'quality_levels':level,'primary_statistics_SHA256_unchanged':original_sha})
    diagnostics={m:Counter() for m in METHODS};physical=defaultdict(Counter);models=Counter();fingerprints=Counter();times=[];first={};phase_dates=Counter()
    for path in (ROOT/'experiments/retrieval_holdout_validation_20261104/predictions_and_calls/records').glob('*/*.json'):
        r=read(path);m=r['method'];diag=diagnostics[m];diag['records']+=1;diag['runtime_errors']+=r['status']!='completed';diag['unknown_usage_calls']+=r['unknown_usage_calls'];first[m,r['dataset'],r['id']]=r['retrieval_events'][0]
        pfx='NoRelation' if m=='NoRelation' else 'Relation';traces=r['output'].get(pfx+'_Trace',[])
        for t in traces:
            diag['controller_parse_failure_calls']+=not bool(t['parsed_output']);diag['candidate_trim_calls']+=bool(t['candidates_trimmed']);diag['base_guard_calls']+=bool(t['base_guard_reasons']);diag['budget_removed_calls']+=t['selected_before_budget']!=t['selected_after_budget']
        if traces:
            diag['stop:'+r['output'][pfx+'_Stop_Reason']]+=1;diag['empty_final_packages']+=not bool(r['output'][pfx+'_Evidence']);diag['reported_sufficient_final']+=bool(r['output'][pfx+'_Final_Sufficient'])
        for c in r['calls']:
            diag['logical_calls']+=1;diag['input_truncated:'+c['phase']]+=bool(c['content_truncated']);diag['output_length:'+c['phase']]+=c['finish_reason']=='length';diag['attempt_gt1']+=c.get('attempt',1)>1
            params=c['request_parameters'];assert params['model']=='deepseek-flash' and params['temperature']==0 and params['extra_body']['thinking']['type']=='disabled' and not params.get('tools')
            if c.get('local_cache_hit') or not c.get('http_request_sent'):continue
            v=physical[m+'|'+('answer' if c['phase']=='response' else 'control')];v['calls']+=1
            for k in ['prompt_tokens','completion_tokens','total_tokens','prompt_cache_hit_tokens','prompt_cache_miss_tokens']:v[k]+=c[k]
            assert c['prompt_cache_hit_tokens']+c['prompt_cache_miss_tokens']==c['prompt_tokens']
            dt=datetime.datetime.fromtimestamp(c['provider_created'],ZoneInfo('Asia/Shanghai'));peak=dt.weekday()<5 and (9<=dt.hour<12 or 14<=dt.hour<18);phase_dates['peak' if peak else 'offpeak']+=1
            v['fee_CNY']+=(c['prompt_cache_hit_tokens']*.02+c['prompt_cache_miss_tokens']+c['completion_tokens']*4)*(2 if peak else 1)/1e6
            times.append(c['provider_created']);models[str(c['provider_model'])]+=1;fingerprints[str(c['system_fingerprint'])]+=1
    q=read(BASE/'data/sample_manifest.json');online=[json.loads(line) for line in (BASE/'data/holdout1600_questions.jsonl').read_text().splitlines()];same20=0;same3=0
    for row in online:
        a=first['Relation-D-NoGate',row['dataset'],row['id']];b=first['NoRelation',row['dataset'],row['id']]
        assert a['candidates']==b['candidates'] and a['selected']==b['selected'];same20+=1
        a=first['DRAG-Full',row['dataset'],row['id']];b=first['DRAG-NoRetDebate',row['dataset'],row['id']]
        assert a['candidates']==b['candidates'];same3+=1
    total_calls=sum(v['calls'] for v in physical.values());assert total_calls==64192
    total_fee=sum(v['fee_CNY'] for v in physical.values());assert abs(total_fee-s['new_physical_ledger']['known_fee_total_CNY'])<1e-8
    hit=sum(v['prompt_cache_hit_tokens'] for v in physical.values());miss=sum(v['prompt_cache_miss_tokens'] for v in physical.values())
    dump(REPORT/'engineering_and_cost_checks.json',{'diagnostics':diagnostics,'physical_by_method_phase':physical,'physical_total_calls':total_calls,'physical_known_fee_CNY':total_fee,'provider_input_cache_hit_fraction':hit/(hit+miss),'supplier_time_segments':phase_dates,'provider_created_range_Beijing':[datetime.datetime.fromtimestamp(x,ZoneInfo('Asia/Shanghai')).isoformat() for x in [min(times),max(times)]],'models':models,'fingerprints':fingerprints,'NoGate_NoRelation_same_initial_Top20_and_RRFTop3':same20,'Full_NoRet_same_initial_DenseTop3':same3,'new_primary_tests':False,'primary_statistics_SHA256_unchanged':original_sha})
    assert sha(REPORT/'statistics.json')==original_sha
    print(json.dumps({'supplementary_intervals':'all20 dataset comparisons + all16 dataset method quality levels','physical_calls':total_calls,'provider_hit_fraction':hit/(hit+miss),'fee_CNY':total_fee,'source_and_primary_statistics_unchanged':True}))
if __name__=='__main__':main()
