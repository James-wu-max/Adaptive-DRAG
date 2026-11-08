"""Offline merged evaluation; cumulative attempt costs include the original failure."""
from pathlib import Path
from collections import Counter,defaultdict
from zoneinfo import ZoneInfo
import datetime,hashlib,json,sys,zipfile
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3];sys.path.insert(0,str(ROOT))
from run_resume import verify_inputs,OUT,RUN,COMBINED,MANIFEST,original
from scripts.evaluate_relation_validation import evaluate
from scripts.analyze_relation_validation import load_records,paired_test,holm
DATA=original.shared.BASE/'data'
DATASETS=('StrategyQA','HotpotQA','TriviaQA','2wiki')
METHODS=('DRAG-Full','DRAG-NoRetDebate','Relation-D','Relation-D-NoGate')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')


def physical_ledger(records):
    counts=Counter();fees=defaultdict(float);fingerprints=Counter();models=Counter();by_method=defaultdict(Counter)
    for record in records:
        m=record['method']
        for c in record['calls']:
            if c.get('local_cache_hit') or not c.get('http_request_sent'):continue
            counts['sent_calls']+=1;by_method[m]['sent_calls']+=1
            if type(c.get('total_tokens')) is not int:
                counts['unknown_usage_calls']+=1;by_method[m]['unknown_usage_calls']+=1;continue
            counts['known_usage_calls']+=1;counts['known_tokens']+=c['total_tokens'];by_method[m]['known_tokens']+=c['total_tokens']
            fingerprints[str(c.get('system_fingerprint'))]+=1;models[str(c.get('provider_model'))]+=1
            hit=c.get('prompt_cache_hit_tokens');miss=c.get('prompt_cache_miss_tokens');created=c.get('provider_created')
            if type(hit) is not int or type(created) is not int:counts['unpriced_known_usage_calls']+=1;continue
            if type(miss) is not int:miss=c['prompt_tokens']-hit
            assert hit+miss==c['prompt_tokens']
            dt=datetime.datetime.fromtimestamp(created,ZoneInfo('Asia/Shanghai'));peak=dt.weekday()<5 and (9<=dt.hour<12 or 14<=dt.hour<18)
            fees[m]+=(hit*.02+miss+c['completion_tokens']*4)*(2 if peak else 1)/1_000_000
    return {'counts':dict(counts),'per_method_counts':dict(by_method),'known_fee_subtotal_CNY':dict(fees),'known_fee_total_CNY':sum(fees.values()),'fresh_response_models':dict(models),'fresh_response_fingerprints':dict(fingerprints)}


def main():
    assert (OUT/'queue_exit_code').read_text().strip()=='0'
    manifest,_=verify_inputs()
    canonical=[json.loads(p.read_text()) for p in COMBINED.glob('records/*/*.json')]
    original.check_records(canonical);original.check_reference_prefixes(canonical)
    assert len(canonical)==800
    evaluate(COMBINED,'dev400')
    assessment=json.loads((COMBINED/'analysis/analysis.json').read_text());assessment['dominated_by_NoRetDebate']=None;assessment['scope_note']='Merged supplemental records only; complete four-method comparisons are in the final report.';dump(COMBINED/'analysis/analysis.json',assessment)
    paired_rows={**load_records(original.REFERENCE),**load_records(COMBINED)};assert set(paired_rows)==set(METHODS)
    paired_rows={m:{k:rs[k] for d in DATASETS for k in sorted(rs) if k[0]==d} for m,rs in paired_rows.items()}
    assert all(len(v)==400 and set(v)==set(paired_rows['Relation-D']) for v in paired_rows.values())
    groups={d:{} for d in DATASETS};macro={};phase=defaultdict(Counter);gate=Counter()
    for method,rs in paired_rows.items():
        for d in DATASETS:
            rows=[r for k,r in rs.items() if k[0]==d];assert len(rows)==100
            groups[d][method]={'n':100,'em':sum(r['em'] for r in rows)/100,'f1':sum(r['f1'] for r in rows)/100,'total_tokens':sum(r['total_tokens'] for r in rows),'prompt_tokens':sum(r['prompt_tokens'] for r in rows),'completion_tokens':sum(r['completion_tokens'] for r in rows),'llm_calls':sum(r['llm_calls'] for r in rows),'retrieval_calls':sum(r['retrieval_calls'] for r in rows)}
        macro[method]={'n':400,'em':sum(groups[d][method]['em'] for d in DATASETS)/4,'f1':sum(groups[d][method]['f1'] for d in DATASETS)/4,'total_tokens':sum(r['total_tokens'] for r in rs.values())}
        directory=original.REFERENCE if method in ['DRAG-Full','Relation-D'] else COMBINED
        for path in (directory/'records'/method).glob('*.json'):
            record=json.loads(path.read_text())
            for c in record['calls']:
                bucket=phase[method+'|'+c['phase']];bucket['calls']+=1
                for k in ['prompt_tokens','completion_tokens','total_tokens']:bucket[k]+=c[k]
            for t in record['output'].get('Relation_Trace',[]):
                bucket=method+'|';gate[bucket+'controls']+=1;gate[bucket+'gate_active']+=t['gate_active'];gate[bucket+'veto_events']+=t['gate_veto'];gate[bucket+'base_guard_events']+=bool(t['base_guard_reasons']);gate[bucket+'shadow_gate_failed']+=not t['gate_result']['pass']
    stats={m:paired_test(paired_rows[m],paired_rows['Relation-D'],seed=20261030,iterations=10000) for m in ['DRAG-NoRetDebate','Relation-D-NoGate']}
    corrected=holm({m+'|'+metric:p for m,s in stats.items() for metric,p in s['p_one_sided_unadjusted'].items()})
    first_dir=original.OUT/'deepseek_dev400_ablations_v1'
    first=[json.loads(p.read_text()) for p in first_dir.glob('records/*/*.json')]
    resumed=[json.loads(p.read_text()) for p in RUN.glob('records/*/*.json')]
    assert len(first)==800 and len(resumed)==274
    previous_dir=original.OUT/'resume1/dev400_resume1'
    previous=[json.loads(p.read_text()) for p in previous_dir.glob('records/*/*.json')]
    assert len(previous)==274 and all(r['status']=='error' for r in previous)
    ledger_initial=physical_ledger(first);ledger_previous=physical_ledger(previous);ledger_resume=physical_ledger(resumed);ledger_total=physical_ledger(first+previous+resumed)
    assert ledger_previous['counts']['sent_calls']==8 and ledger_previous['counts']['known_tokens']==603 and ledger_previous['counts']['unknown_usage_calls']==7
    assert ledger_initial['counts']['sent_calls']==391 and ledger_initial['counts']['known_tokens']==284335 and ledger_initial['counts']['unknown_usage_calls']==2
    summary=json.loads((RUN/'summary.json').read_text())
    assert ledger_resume['counts'].get('sent_calls',0)==summary['physical_new_generation_calls']
    assert ledger_resume['counts'].get('known_tokens',0)==summary['physical_new_generation_tokens']
    assert ledger_total['counts']['unknown_usage_calls']==9
    new_freeze=json.loads((BASE/'resume_freeze.json').read_text());old_freeze=original.verify_freeze()
    result={'scope':'Exploratory current-version DEV400 ablations; user-approved transport-failure resume only, no TEST rerun','macro':macro,'groups':groups,'paired_D_minus_reference':stats,'p_holm_family6':corrected,'phase_costs':dict(phase),'gate_mechanism_counts':dict(gate),'physical_attempt1':ledger_initial,'physical_resume1':ledger_previous,'physical_resume2':ledger_resume,'physical_cumulative':ledger_total,'canonical_record_counts':{'retained_initial_complete':526,'completed_resume2':274,'per_added_method':400},'resume_manifest_sha256':sha(MANIFEST),'engineering_checks':json.loads((OUT/'engineering_checks.json').read_text()),'old_unknown_usage_preserved':True,'cost_scope':'Final-method logical cost uses complete canonical flows; physical overhead includes the initial and resume1 failed/blocked records and this approved resume. Old 9 unknown usage requests remain unknown; known fee subtotal is not a complete bill.'}
    now=datetime.datetime.now(ZoneInfo('Asia/Shanghai'));report=ROOT/'reports'/now.strftime('%Y%m%d');report.mkdir(parents=True,exist_ok=True)
    data_file=report/'DEEPSEEK_DEV400_ABLATIONS_RESULTS.json';dump(data_file,result)
    lines=['# 当前冻结版本DEV400：NoRet与NoGate补充结果','','## Material Passport','',f'- 完成时间：{now.isoformat()}。','- 原Full/D各400题只读保留；新增NoRet/NoGate各400题，四数据集每组各100题。','- 首次API故障版本全部保留；用户明确授权仅续跑274条。526条完整记录保持原字节不变，本次完成259条NoRet和15条NoGate。','- 冻结方法/提示/预算/9回答/评分未变；未加入Adaptive，未新增TEST。已看过的DEV为探索性消融，不是新的独立确认集。','- 分叉前同输入同参数请求复用缓存并全计逻辑token；原失败尝试开销单列，不把缓存复用或请求中断当方法降本。','','## 四组宏指标','','| 方法 | 宏EM | 宏F1 | 总逻辑token | 平均token |','|---|---:|---:|---:|---:|']
    for method in METHODS:
        x=macro[method];lines.append(f"| {method} | {x['em']*100:.3f}% | {x['f1']*100:.3f}% | {x['total_tokens']:,} | {x['total_tokens']/400:.2f} |")
    lines+=['','## 完整D相对两组的差异','','质量差为D−参照、token比为D总量/参照总量。预先固定两个比较共6项单侧检验一个主要Holm family；各自family3仅附JSON，不择优。EM精确McNemar，F1/token配对符号翻转、分层配对bootstrap10000次，seed20261030；区间未校正。','','| 参照 | Δ宏EM(百分点) | Δ宏F1(百分点) | D/参照token | EM Holm6 p | F1 Holm6 p | token Holm6 p |','|---|---:|---:|---:|---:|---:|---:|']
    for method,s in stats.items():lines.append(f"| {method} | {s['delta_macro_em']*100:+.3f} | {s['delta_macro_f1']*100:+.3f} | {s['total_token_ratio']:.4f} | {corrected[method+'|em']:.6f} | {corrected[method+'|f1']:.6f} | {corrected[method+'|tokens']:.6f} |")
    lines+=['','## 逐数据集','','| 数据集 | 方法 | EM | F1 | 总token | 输入token | 输出token | LLM调用 | 检索调用 |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for d in DATASETS:
        for method in METHODS:
            x=groups[d][method];lines.append(f"| {d} | {method} | {x['em']*100:.2f}% | {x['f1']*100:.2f}% | {x['total_tokens']:,} | {x['prompt_tokens']:,} | {x['completion_tokens']:,} | {x['llm_calls']} | {x['retrieval_calls']} |")
    lines+=['','## 控制与回答逻辑成本','','| 方法/阶段 | 逻辑调用 | 输入token | 输出token |','|---|---:|---:|---:|']
    for name,c in phase.items():lines.append(f"| {name} | {c['calls']} | {c['prompt_tokens']:,} | {c['completion_tokens']:,} |")
    lines+=['','## 三次执行的实际新增开销','','| 尝试 | 发送次数 | 已知token小计 | 用量未知次数 | 已知费用小计(元) |','|---|---:|---:|---:|---:|']
    for name,ledger in [('首次（含失败）',ledger_initial),('第一次274条续跑（失败）',ledger_previous),('本次274条续跑',ledger_resume),('三次累计',ledger_total)]:
        c=ledger['counts'];lines.append(f"| {name} | {c.get('sent_calls',0)} | {c.get('known_tokens',0):,} | {c.get('unknown_usage_calls',0)} | {ledger['known_fee_total_CNY']:.6f} |")
    lines+=['','原9次未知usage仍未知，没有以重试结果反填，也未计为零。费用依据逐请求provider_created北京时间及既定官方分时价格计算，完整账单以供应商为准；本地E5/FAISS未定价。共享物理请求归属受调度影响，不能用分方法物理费或共享墙钟宣称部署速度优势。','','## 门槛与解释范围','', '已核对NoRet原问题一次DenseTop3、零控制、9回答；NoGate使用同一关系表示与候选规则、基础守卫保留，新增关系门槛不参与接受/重组/反馈。首检索与NoGate首控制响应与冻结参考一致。','',json.dumps(dict(gate),ensure_ascii=False),'']
    for method,s in stats.items():
        all_pass=all(corrected[method+'|'+metric]<.05 for metric in ['em','f1','tokens'])
        lines.append(f"- D相对{method}：EM差{s['delta_macro_em']*100:+.3f}个百分点，F1差{s['delta_macro_f1']*100:+.3f}个百分点，token比{s['total_token_ratio']:.4f}；三方向Holm6全部通过={all_pass}。")
    lines+=['','NoGate用于检验门槛的增量收益和代价；NoRet用于检查简单取消检索辩论是否已足够。质量不显著不代表等效。门槛shadow统计不是语义审计；本轮未做AUDIT100，也不据结果自动修改方法或继续TEST。', '', '三次尝试新增成功请求模型/指纹：'+json.dumps({'models':ledger_total['fresh_response_models'],'fingerprints':ledger_total['fresh_response_fingerprints']},ensure_ascii=False)+'。托管别名不能保证权重可锁定，缓存复用仅保证相同已保存响应的前缀一致。','', '统计误区11/11检查：保留分组与宏指标；不由宏均值推断逐题获益；不按质量筛样；不按停止/正确性筛选；给出基线与绝对差；DEV不替代留出；保留失败尝试及原分母；固定Holm6；不改评分/方向择优；不把全部收益归给一个未经独立控制的部件；不作额外反向因果推断。']
    md=report/'DEEPSEEK_DEV400_ABLATIONS_RESULTS_ZH.md';md.write_text('\n'.join(lines)+'\n')
    archive=report/'DEEPSEEK_DEV400_ABLATIONS_RESULT_BUNDLE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for method in METHODS:
            directory=original.REFERENCE if method in ['DRAG-Full','Relation-D'] else COMBINED
            for path in sorted((directory/'records'/method).glob('*.json')):z.write(path,'canonical_records/'+method+'/'+path.name)
        for item in manifest['unfinished_pairs']:
            path=ROOT/item['record_path'];z.write(path,'failed_attempt1/'+item['method']+'/'+path.name)
        for path in sorted(previous_dir.glob('records/*/*.json')):z.write(path,'failed_resume1/'+path.parent.name+'/'+path.name)
        previous_freeze=json.loads((BASE.parent/'resume1/resume_freeze.json').read_text())
        for name in {**old_freeze['source_sha256'],**previous_freeze['source_sha256'],**new_freeze['source_sha256']}:z.write(ROOT/name,'source/'+name)
        z.write(previous_dir/'summary.json','resume1_summary.json')
        z.write(BASE.parent/'resume1/resume_freeze.json','resume1_freeze.json')
        for path,name in [(DATA/'dev400_questions.jsonl','data/dev400_questions.jsonl'),(DATA/'offline_labels/dev400_labels.jsonl','offline_labels/dev400_labels.jsonl'),(COMBINED/'record_provenance.json','record_provenance.json'),(MANIFEST,'initial_unfinished_manifest.json'),(BASE/'resume_freeze.json','resume_freeze.json'),(OUT/'engineering_checks.json','engineering_checks.json'),(RUN/'summary.json','resume2_summary.json'),(first_dir/'summary.json','initial_summary.json'),(data_file,data_file.name),(md,md.name)]:z.write(path,name)
    verify_inputs()
    hashes={p.name:sha(p) for p in [md,data_file,archive]};dump(report/'DEEPSEEK_DEV400_ABLATIONS_SHA256.json',hashes)
    dump(BASE/'experiment_state.json',{'stage':'complete_await_review_and_local_copy','queue_exit_code':0,'report_directory':str(report),'artifacts':list(hashes),'retained_complete_records':526,'resumed_records':274})
    print(json.dumps({'report_directory':str(report),'macro':macro,'p_holm_family6':corrected,'cumulative_physical':ledger_total},ensure_ascii=False,default=lambda x:x.item()))


if __name__=='__main__':main()
