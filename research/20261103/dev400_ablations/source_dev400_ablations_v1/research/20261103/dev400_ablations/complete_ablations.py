"""Offline-only evaluation, paired ablations and reviewable delivery artifacts."""
from pathlib import Path
from collections import Counter,defaultdict
from zoneinfo import ZoneInfo
import datetime,hashlib,json,sys,zipfile
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from scripts.evaluate_relation_validation import evaluate
from scripts.analyze_relation_validation import load_records,paired_test,holm
from scripts.run_deepseek_dev400_ablations import verify_freeze,check_records,check_reference_prefixes,BASE,OUT,REFERENCE
DATA=ROOT/'research/20261030/relation_validation/data'
RUN=OUT/'deepseek_dev400_ablations_v1'
DATASETS=('StrategyQA','HotpotQA','TriviaQA','2wiki')
METHODS=('DRAG-Full','DRAG-NoRetDebate','Relation-D','Relation-D-NoGate')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')


def main():
    assert (OUT/'queue_exit_code').read_text().strip()=='0'
    freeze=verify_freeze();records=[json.loads(p.read_text()) for p in RUN.glob('records/*/*.json')]
    check_records(records);check_reference_prefixes(records)
    assert sha(DATA/'offline_labels/dev400_labels.jsonl')==freeze['reference_and_data_sha256']['research/20261030/relation_validation/data/offline_labels/dev400_labels.jsonl']
    evaluate(RUN,'dev400')
    source_only=json.loads((RUN/'analysis/analysis.json').read_text());source_only['dominated_by_NoRetDebate']=None;source_only['scope_note']='Supplemental methods only; comparisons to frozen D computed separately, not the generic absent-D defaults.';dump(RUN/'analysis/analysis.json',source_only)
    combined={**load_records(REFERENCE),**load_records(RUN)}
    assert set(combined)==set(METHODS)
    keys=set(combined['Relation-D']);assert len(keys)==400 and all(set(v)==keys for v in combined.values())
    combined={m:{k:rs[k] for d in DATASETS for k in sorted(rs) if k[0]==d} for m,rs in combined.items()}
    groups={d:{} for d in DATASETS};macro={}
    for m,rs in combined.items():
        for d in DATASETS:
            rows=[v for k,v in rs.items() if k[0]==d];assert len(rows)==100
            groups[d][m]={'n':len(rows),'em':sum(r['em'] for r in rows)/100,'f1':sum(r['f1'] for r in rows)/100,'total_tokens':sum(r['total_tokens'] for r in rows),'prompt_tokens':sum(r['prompt_tokens'] for r in rows),'completion_tokens':sum(r['completion_tokens'] for r in rows)}
        macro[m]={'n':400,'em':sum(groups[d][m]['em'] for d in DATASETS)/4,'f1':sum(groups[d][m]['f1'] for d in DATASETS)/4,'total_tokens':sum(r['total_tokens'] for r in rs.values())}
    stats={m:paired_test(combined[m],combined['Relation-D'],seed=20261030,iterations=10000) for m in ['DRAG-NoRetDebate','Relation-D-NoGate']}
    corrected=holm({m+'|'+metric:p for m,s in stats.items() for metric,p in s['p_one_sided_unadjusted'].items()})
    phase=defaultdict(Counter);physical=Counter();fees=defaultdict(float);unknown_fee=Counter();models=Counter();fingerprints=Counter();control_states=Counter()
    physical_records={}
    for method in METHODS:
        directory=REFERENCE if method in ['DRAG-Full','Relation-D'] else RUN
        physical_records[method]=[json.loads(p.read_text()) for p in (directory/'records'/method).glob('*.json')]
        for record in physical_records[method]:
            for call in record['calls']:
                bucket=phase[method+'|'+call['phase']]
                for name in ['prompt_tokens','completion_tokens','total_tokens']:bucket[name]+=call[name]
                bucket['calls']+=1
                if directory==RUN:
                    models[str(call.get('provider_model'))]+=1;fingerprints[str(call.get('system_fingerprint'))]+=1
                    if not call['local_cache_hit']:
                        physical[method+'|calls']+=1;physical[method+'|tokens']+=call['total_tokens']
                        hit=call.get('prompt_cache_hit_tokens');miss=call.get('prompt_cache_miss_tokens');created=call.get('provider_created')
                        if type(hit) is not int or type(created) is not int:unknown_fee[method]+=1;continue
                        if type(miss) is not int:miss=call['prompt_tokens']-hit
                        assert hit+miss==call['prompt_tokens']
                        dt=datetime.datetime.fromtimestamp(created,ZoneInfo('Asia/Shanghai'));peak=dt.weekday()<5 and (9<=dt.hour<12 or 14<=dt.hour<18)
                        multiplier=2 if peak else 1
                        fees[method]+=(hit*.02+miss+call['completion_tokens']*4)*multiplier/1_000_000
            if directory==RUN:
                for t in record['output'].get('Relation_Trace',[]):
                    control_states['NoGate|controls']+=1;control_states['NoGate|base_guard_events']+=bool(t['base_guard_reasons']);control_states['NoGate|shadow_gate_failures']+=not t['gate_result']['pass'];control_states['NoGate|plan_uncertain_controls']+=t['plan_uncertain']
    summary=json.loads((RUN/'summary.json').read_text())
    assert sum(physical[k] for k in physical if k.endswith('|calls'))==summary['physical_new_generation_calls']
    assert sum(physical[k] for k in physical if k.endswith('|tokens'))==summary['physical_new_generation_tokens']
    result={'scope':'Exploratory DEV400 supplementation; frozen old Full/D plus two new ablations, no TEST claims','groups':groups,'macro':macro,'paired_D_minus_reference':stats,'p_holm_family6':corrected,'phase_costs':dict(phase),'new_physical':dict(physical),'new_API_fee_known_subtotal_CNY':dict(fees),'unpriced_physical_requests':dict(unknown_fee),'supplemental_provider_models':dict(models),'supplemental_system_fingerprints':dict(fingerprints),'NoGate_mechanism_counts':dict(control_states),'new_summary':summary,'engineering_checks':json.loads((OUT/'engineering_checks.json').read_text()),'cache_policy':json.loads((BASE/'cache_seed_receipt.json').read_text())}
    now=datetime.datetime.now(ZoneInfo('Asia/Shanghai'));report_dir=ROOT/'reports'/now.strftime('%Y%m%d');report_dir.mkdir(parents=True,exist_ok=True)
    data_path=report_dir/'DEEPSEEK_DEV400_ABLATIONS_RESULTS.json';dump(data_path,result)
    lines=['# 当前冻结版本DEV400补充消融结果','', '## Material Passport','',f'- 完成日期：{now.isoformat()}。','- 已有Full/D各400题只读保留；新NoRet/NoGate各400题全部完成。四数据集每方法各100题。','- 方法/模型/输入/评分冻结；所有方法三轮9回答。NoGate只关闭新增门槛及其触发的修复/反馈，基础守卫保留。','- DEV在既有结果已查看后补充，属于探索性消融；未运行新的TEST或Adaptive。','- 分叉前确切请求复用当前DEV缓存，所有缓存命中照计逻辑token；新增API费用仅计本次物理发送。','', '## 四组宏指标','', '| 方法 | 宏EM | 宏F1 | 总逻辑token | 均值token |','|---|---:|---:|---:|---:|']
    for m,x in macro.items():lines.append(f"| {m} | {x['em']*100:.3f}% | {x['f1']*100:.3f}% | {x['total_tokens']:,} | {x['total_tokens']/400:.2f} |")
    lines+=['','## 完整D相对两组的配对差异','','质量差为D−参照，成本比为D总token/参照总token。p为既定单侧方向，主校正为两比较共6项Holm；每组三项结果仅附在JSON。95%区间未多重校正。','','| 参照 | Δ宏EM(百分点) | Δ宏F1(百分点) | D/参照token | EM Holm6 p | F1 Holm6 p | token Holm6 p |','|---|---:|---:|---:|---:|---:|---:|']
    for m,s in stats.items():lines.append(f"| {m} | {s['delta_macro_em']*100:+.3f} | {s['delta_macro_f1']*100:+.3f} | {s['total_token_ratio']:.4f} | {corrected[m+'|em']:.6f} | {corrected[m+'|f1']:.6f} | {corrected[m+'|tokens']:.6f} |")
    lines+=['','## 逐数据集结果','','| 数据集 | 方法 | EM | F1 | 总token | 输入token | 输出token |','|---|---|---:|---:|---:|---:|---:|']
    for d in DATASETS:
        for m,x in groups[d].items():lines.append(f"| {d} | {m} | {x['em']*100:.2f}% | {x['f1']*100:.2f}% | {x['total_tokens']:,} | {x['prompt_tokens']:,} | {x['completion_tokens']:,} |")
    lines+=['','## 调用和费用分解','','| 方法/阶段 | 逻辑调用 | 输入token | 输出token |','|---|---:|---:|---:|']
    for name,x in phase.items():lines.append(f"| {name} | {x['calls']} | {x['prompt_tokens']:,} | {x['completion_tokens']:,} |")
    lines+=['',f"本次新增物理调用{summary['physical_new_generation_calls']}次、token {summary['physical_new_generation_tokens']:,}。按既定官方分时价格计算的已知费用小计约{sum(fees.values()):.6f}元；未定价请求{sum(unknown_fee.values())}次。账户账单为准；本地检索计算未定价。共享请求的物理归属受调度影响，不据单方法物理费或共享墙钟作部署速度比较。",'', '## 机制与结论边界','', 'NoGate检查：'+json.dumps(dict(control_states),ensure_ascii=False)+'。门槛shadow失败数不是语义误判率，关闭门槛后的查询/轮数变化属于消融效果。','']
    for m,s in stats.items():
        lines.append(f"- D相对{m}：宏EM差{s['delta_macro_em']*100:+.3f}个百分点，F1差{s['delta_macro_f1']*100:+.3f}个百分点，token比{s['total_token_ratio']:.4f}；三项方向检验Holm6同时通过={all(corrected[m+'|'+k]<.05 for k in ['em','f1','tokens'])}。")
    lines+=['','非显著不等于等效或无损。NoRet用于判断简单取消检索辩论是否足够，NoGate用于检查门槛的增量质量及成本；整体方法与单组件收益分别解释。托管API不能固定权重版本，实际模型/指纹记录在JSON，与旧DEV指纹不同需另行注明。','', '统计误区检查11/11覆盖：保留逐数据集差异及全部配对；不以宏均值推断逐题均受益；冻结样本而不按结果选择；不按停止/正确性筛题；同时给基线和绝对差；DEV不替代新留出验证；不删失败分母；主family固定6项；不切换评分/方向择优；仅对受控开关作有限解释；不作额外反向因果推断。未完成独立AUDIT100。','', '原始结果保持不变。本次不根据这些DEV分数自动改完整方法或继续TEST。']
    md=report_dir/'DEEPSEEK_DEV400_ABLATIONS_RESULTS_ZH.md';md.write_text('\n'.join(lines)+'\n')
    archive=report_dir/'DEEPSEEK_DEV400_ABLATIONS_RESULT_BUNDLE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for method,rows in physical_records.items():
            directory=REFERENCE if method in ['DRAG-Full','Relation-D'] else RUN
            for p in sorted((directory/'records'/method).glob('*.json')):z.write(p,'records/'+method+'/'+p.name)
        for name in freeze['source_sha256']:z.write(ROOT/name,'source/'+name)
        for p,name in [(DATA/'dev400_questions.jsonl','data/dev400_questions.jsonl'),(DATA/'offline_labels/dev400_labels.jsonl','offline_labels/dev400_labels.jsonl'),(BASE/'launch_freeze.json','launch_freeze.json'),(BASE/'cache_seed_receipt.json','cache_seed_receipt.json'),(OUT/'engineering_checks.json','engineering_checks.json'),(data_path,data_path.name),(md,md.name)]:z.write(p,name)
    verify_freeze()
    manifest={p.name:sha(p) for p in [md,data_path,archive]};dump(report_dir/'DEEPSEEK_DEV400_ABLATIONS_SHA256.json',manifest)
    dump(BASE/'experiment_state.json',{'stage':'complete_await_review_and_local_copy','queue_exit_code':0,'offline_exit_code':0,'report_directory':str(report_dir),'artifacts':list(manifest),'updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    print(json.dumps({'report_directory':str(report_dir),'macro':macro,'p_holm_family6':corrected},ensure_ascii=False))


if __name__=='__main__':main()
