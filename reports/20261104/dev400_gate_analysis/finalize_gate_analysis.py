"""Validate the 30 semantic reviews and prepare the requested CSV matrices/report."""
from pathlib import Path
from collections import Counter,defaultdict
import datetime,hashlib,json
ROOT=Path.cwd()
WORK=ROOT/'reports/20261103/dev400_gate_analysis'
OUT=ROOT/'reports/20261104/dev400_gate_analysis'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canon(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def save(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    tables=json.loads((WORK/'table_data.json').read_text());statistics=json.loads((WORK/'statistics_and_provenance.json').read_text());selection=json.loads((WORK/'audit_selection.json').read_text())
    review=json.loads((WORK/'audit_annotations.json').read_text());dossier=json.loads((WORK/'audit_dossier.json').read_text())
    cases={(r['dataset'],r['id']):r for r in dossier['cases']};annotations=review['cases']
    assert len(annotations)==30 and len({(r['dataset'],r['id']) for r in annotations})==30
    assert {(r['dataset'],r['id']) for r in annotations}==set(cases)
    assert sha(WORK/'audit_selection.json')==statistics['audit_selection_sha256']
    for name,value in statistics['source_hashes'].items():assert sha(ROOT/name)==value,'Source changed: '+name
    old=json.loads((ROOT/'reports/20261103/DEEPSEEK_DEV400_ABLATIONS_RESULTS.json').read_text());assert old['p_holm_family6']==statistics['previous_family6_unchanged']
    categories=Counter();by_sample=defaultdict(Counter);audit=[]
    for annotation in annotations:
        key=annotation['dataset'],annotation['id'];case=cases[key];div=case['divergence'];root=case['first_divergence']['control']
        assert div['gate_causal_confirmed']
        before={e['global_id']:e for e in case['NoGate_traces'][root-1]['evidence']}
        after={e['global_id']:e for e in case['D_traces'][-1]['evidence']}
        assert all(gid in before for gid in annotation['before_ids']) and all(gid in after for gid in annotation['after_ids']),key
        quote_before=[before[gid] for gid in annotation['before_ids']];quote_after=[after[gid] for gid in annotation['after_ids']]
        categories[annotation['audit_class']]+=1;by_sample[case['sampling_method']][annotation['audit_class']]+=1
        p=case['paired']
        audit.append({'dataset':key[0],'id':key[1],'question':case['question'],'sampling_method':case['sampling_method'],'sampling_seed':case['sampling_seed'],'sampling_frame_n':5 if case['sampling_method']=='all_EM_or_F1_changed' else 87,'audit_class':annotation['audit_class'],'repair_scope':annotation['repair_scope'],'confidence':annotation['confidence'],'question_relation_requirement':annotation['requirement'],'gate_causal_confirmed':True,'first_gate_behavior_control':root,'first_gate_reasons_json':div['first_gate_reasons_json'],'before_evidence_status':annotation['evidence_before_status'],'after_evidence_status':annotation['evidence_after_status'],'cited_before_original_sentences_json':canon(quote_before),'cited_after_original_sentences_json':canon(quote_after),'veto_assessment':annotation['veto_assessment'],'judgement_reason':annotation['finding'],'score_change_interpretation':annotation['score_interpretation'],'tags_json':canon(annotation['tags']),'D_prediction':p['d_prediction'],'NoGate_prediction':p['nogate_prediction'],'D_EM':p['d_em'],'NoGate_EM':p['nogate_em'],'D_F1':p['d_f1'],'NoGate_F1':p['nogate_f1'],'delta_EM_D_minus_NoGate':p['d_minus_nogate_em'],'delta_F1_D_minus_NoGate':p['d_minus_nogate_f1'],'delta_total_tokens_D_minus_NoGate':p['d_minus_nogate_total_tokens'],'post_gate_D_actions_json':div['post_D_actions_json'],'D_run_id':p['d_run_id'],'NoGate_run_id':p['nogate_run_id'],'D_log_path':p['d_resolved_log_path'],'NoGate_log_path':p['nogate_resolved_log_path'],'reviewer_type':review['reviewer_type'],'human_review_status':review['human_review_status'],'human_classification':'','human_notes':''})
    audit.sort(key=lambda r:(r['dataset'],r['id']))
    divs=tables['gate_divergence'];pairs=tables['paired_results']
    assert len(pairs)==len(divs)==400 and len(audit)==30
    assert {(r['dataset'],r['id']) for r in pairs}=={(r['dataset'],r['id']) for r in divs}
    census=json.loads((WORK/'gate_census_summary.json').read_text())
    reason_cases=Counter()
    for r in divs:
        if not r['gate_causal_confirmed']:continue
        report=json.loads(r['first_gate_reasons_json']).get('report',{})
        seen={reason.split(':',1)[0] for path in report.get('paths',[]) for reasons in path.get('reasons',{}).values() for reason in reasons}
        reason_cases.update(seen)
    census['first_failure_reason_case_counts_multilabel']=dict(reason_cases)
    census['raw_regroup_success_events']=sum(r['regroup_count_D'] for r in divs)
    census['raw_regroup_success_questions']=sum(r['regroup_count_D']>0 for r in divs)
    census['controller_calls_D']=sum(r['d_control_calls'] for r in pairs);census['controller_calls_NoGate']=sum(r['nogate_control_calls'] for r in pairs)
    census['retrieval_calls_D']=sum(r['d_retrieval_calls'] for r in pairs);census['retrieval_calls_NoGate']=sum(r['nogate_retrieval_calls'] for r in pairs)
    def matrix(rows):
        headers=list(rows[0]);assert all(set(r)==set(headers) for r in rows)
        return {'headers':headers,'rows':[[r[h] for h in headers] for r in rows]}
    save(OUT/'csv_matrices.json',{'paired_results':matrix(pairs),'gate_divergence':matrix(divs),'gate_audit':matrix(audit)})
    stats=statistics['new_exploratory_NoGate_vs_NoRet'];ci=stats['ci95_unadjusted_stratified_bootstrap'];counter=census['gate_census_counts']
    ref=ROOT/'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400';combined=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400'
    contract=json.loads((ref/'comparison_contract.json').read_text());config=contract['inference_contract']
    analysis_metadata={'report_date_beijing':'2026-11-04','pair_count':400,'paired_rows':400,'divergence_rows':400,'audit_rows':30,'new_comparison_scope':'Exploratory separate family3; previous family6 file and values unchanged','statistics':stats,'previous_family6':statistics['previous_family6_unchanged'],'previous_results_sha256':statistics['previous_results_sha256'],'census':census,'audit_category_counts':dict(categories),'audit_category_counts_by_sampling_method':{k:dict(v) for k,v in by_sample.items()},'human_review_status':'All 30 are AI single-assistant unblinded first reviews; no human confirmation is claimed','source_config':config,'method_source_sha256':contract['source_sha256'],'original_analysis_work_directory':str(WORK),'reference_run_id':ref.name,'supplemental_canonical_run_id':str(combined),'audit_selection_sha256':sha(WORK/'audit_selection.json'),'new_model_calls':0,'new_retrieval_calls':0,'new_API_fee_CNY':0,'local_analysis_compute_unpriced':True}
    save(OUT/'analysis_results.json',analysis_metadata)
    for name in ['audit_selection.json','audit_annotations.json','statistics_and_provenance.json','analysis_protocol.md','prepare_gate_analysis.py','finalize_gate_analysis.py','test_gate_trace.py']:(OUT/name).write_bytes((WORK/name).read_bytes())
    save(OUT/'gate_census_summary.json',census)
    lines=['# 当前冻结版DEV400：NoGate配对比较与门槛分叉审计','', '## Material Passport','', '- 交付日期：2026-11-04（北京时间）。400个相同问题，四数据集各100题。仅离线分析，无新增模型或检索调用、无新增API费用；本地计算未定价。','- 当前方法、提示、检索/预算、三轮9回答、答案提取和评分均未改变；原六项检验及Holm校正文件逐字节保持不变。','- 审计由AI助手逐题作单助手非盲初审，**不是人类标注或双人审阅**。gate_audit.csv的human_review_status均为待人工确认，并保留人工分类/备注空列。真实人工终审尚未完成。','', '## 结论与取舍','', '**建议将现有NoGate作为下一步候选，当前完整D保持冻结归档，本轮不实施方法修改。** NoGate对NoRet有探索性的质量增益，但token也更高；完整D新增门槛额外消耗292234 token，没有得到显著增量质量支持。该选择是本批DEV的工程取舍，不是NoGate与D等效或非劣效的证明，也不是新TEST结论。','', '若研究目标必须保留门槛，只建议下一版围绕一个已定位问题修订：**未通过门槛的关系被写入known_support，并据此把补检强制路由为pool重选**。本轮只给出证据和建议，不修改该规则、不追加组件或预算，也不运行新版本。','', '## 1. NoGate相对NoRet的新增探索性配对统计','', '差值方向为NoGate−NoRet，宏质量对四数据集等权；成本比是同批总token之比。按数据集分层、保留题目配对bootstrap 10000次，seed20261030。95%区间为未多重校正的双侧区间。','', '| 指标 | NoRet | NoGate | 配对差或比 | 95%区间 |','|---|---:|---:|---:|---|',f"| 宏EM | {old['macro']['DRAG-NoRetDebate']['em']*100:.3f}% | {old['macro']['Relation-D-NoGate']['em']*100:.3f}% | +{stats['delta_macro_em']*100:.3f}个百分点 | [{ci['em_delta'][0]*100:.3f}, {ci['em_delta'][1]*100:.3f}]个百分点 |",f"| 宏F1 | {old['macro']['DRAG-NoRetDebate']['f1']*100:.3f}% | {old['macro']['Relation-D-NoGate']['f1']*100:.3f}% | +{stats['delta_macro_f1']*100:.3f}个百分点 | [{ci['f1_delta'][0]*100:.3f}, {ci['f1_delta'][1]*100:.3f}]个百分点 |",f"| 总逻辑token | {old['macro']['DRAG-NoRetDebate']['total_tokens']:,} | {old['macro']['Relation-D-NoGate']['total_tokens']:,} | 比率{stats['total_token_ratio']:.6f}（高{100*(stats['total_token_ratio']-1):.2f}%） | [{ci['token_ratio'][0]:.6f}, {ci['token_ratio'][1]:.6f}] |",'', '新增检验明确为探索性：EM精确单侧McNemar、F1/token配对符号翻转，方向为NoGate质量提高/token降低。另列本新增三项的探索性Holm3，不合并、不替换原Holm6。CI不作同时覆盖保证；该探索性发现仍须新独立样本确认。','', '| 新增方向检验 | 原始p | 新探索性Holm3 p |','|---|---:|---:|']
    for metric,label in [('em','EM提高'),('f1','F1提高'),('tokens','token降低')]:lines.append(f"| {label} | {stats['p_one_sided_unadjusted'][metric]:.6f} | {stats['p_holm_family3'][metric]:.6f} |")
    lines+=['','逐数据集点估计并不一致，不能由宏提升推断每个数据集都受益：','','| 数据集 | 配对数 | ΔEM(百分点) | ΔF1(百分点) | NoGate/NoRet token |','|---|---:|---:|---:|---:|']
    for dataset,x in stats['datasets'].items():lines.append(f"| {dataset} | {x['n']} | {100*x['delta_em']:+.2f} | {100*x['delta_f1']:+.2f} | {x['token_ratio']:.4f} |")
    lines+=['','### 原六项校正口径保持不变','', '| 原检验 | 原Holm6 p |','|---|---:|']
    for name,p in statistics['previous_family6_unchanged'].items():lines.append(f'| {name} | {p:.6f} |')
    lines+=['','原结果JSON SHA256：`'+statistics['previous_results_sha256']+'`。分析前后校验相同；本报告不声称全部新旧九项共同控制FWER。','', '## 2. 全400题的首次门槛行为分叉','', '逐控制轮对齐实际请求参数/key和原始响应。gate_enabled标志不同本身不算行为分叉；只有接受/否决、实际选句、重组、下一查询/重选/反馈或停止决定不同才记录。首次分叉之前及当轮的共同控制输入/输出保持一致，能把第一个执行差异定位到门槛分支。分叉后不同提示导致的回答选择仍是单次生成路径，无法据此估计稳定语义因果效应。','', '| 全体日志项目 | 题数/数量 |','|---|---:|', '| 无实际行为分叉 | 300题 |','| 首次门槛行为分叉 | 100题 |','| 成本增加 / 不变 / 降低 | 92 / 308 / 0题 |','| 最终证据包顺序或内容改变 | 22题 |','| 分叉但最终证据包完全相同 | 78题 |','| 成本增加但最终包完全相同 | 70题 |','| 分叉后最终未增加任何新原句文本 | 86题 |','| 同一回答输入出现不同输出 | 0题 |',f"| D/NoGate控制调用 | {census['controller_calls_D']} / {census['controller_calls_NoGate']} |",f"| D/NoGate检索调用 | {census['retrieval_calls_D']} / {census['retrieval_calls_NoGate']} |",f"| 多出的控制token / 回答token | {census['cost_control_delta_sum']:,} / {census['cost_answer_delta_sum']:,} |",f"| 多出的总token | {census['total_delta']:,} |",'', '原句跨方法用(corpus_index, sentence_id, sentence_sha256)比对，保留顺序。局部global_id不可跨方法直接当同一证据。CSV分别给新指针、新文本、原先Top20是否已召回/Top3是否已选/控制器是否已可见，避免把重复分块当新事实。首轮进入前的查询不计作门槛后的补检。','', '首分叉中99题为否决型，1题为重组型。程序自报重组成功共'+str(census['raw_regroup_success_events'])+'个事件、涉及'+str(census['raw_regroup_success_questions'])+'题，不能直接等同语义有效修复。', '', '### 一个明确的控制状态一致性问题','', '100个分叉题中，65题首次被判缺失的关系同时在known_support中；60题紧接着进行池内重选。源代码先根据LLM的S状态、有效指针和已有变量写入known，不要求该关系通过门槛；随后gate_veto且chosen_gap已有known时把where改为pool。这个“既缺失又已知”的状态可把本应补证的分支反复留在旧池。它是可复核的程序路径事实，不证明这65题的否决语义都错误。','', '冻结`model/relation_mapped_drag.py`中known更新约216–219行、pool路由约220–231行。未来若只做一个修订，应只处理“未验证支持不应作为强制pool依据”这一状态契约，另行冻结验证；不能据本轮分析宣称修订必然提高EM/F1。','', '## 3. 固定审计样本及分类','', '全部5题EM或F1变化都纳入，其中3题严格EM变化；另从EM、F1均未变且D成本增加的87题中，按(dataset,id)字典序排序，Python random.Random(20261103).sample固定抽25题。抽样清单SHA256：`'+sha(WORK/'audit_selection.json')+'`，读案例前已固定，后续离线重整表格未换样本。','', '以下仅为30个定向样本的AI初审数量，**不估计400题或总体的语义误判比例**。分类评价具体触发关系和后续动作；“错误否决”不自动表示整包已充分，“有效修复”另标局部/完整。一个非否决型冗余重组无法诚实塞入四类，单列待定。','', '| AI初审类别 | 全部质量变化5题 | 随机成本样本25题 | 合计 |','|---|---:|---:|---:|']
    for category,n in categories.items():lines.append(f"| {category} | {by_sample['all_EM_or_F1_changed'][category]} | {by_sample['fixed_random_unchanged_EM_F1_cost_increased'][category]} | {n} |")
    lines+=['','### 全部最终计分变化样本','', '| 题目 | D / NoGate答案 | ΔEM / ΔF1 | 初审解释 |','|---|---|---|---|']
    for a in audit:
        if a['sampling_method']=='all_EM_or_F1_changed':lines.append(f"| {a['dataset']}/{a['id']} | {a['D_prediction']} / {a['NoGate_prediction']} | {a['delta_EM_D_minus_NoGate']:+.0f} / {a['delta_F1_D_minus_NoGate']:+.4f} | {a['score_change_interpretation']} |")
    lines+=['','3道EM改善不能写成3次证据链被修复：Queen Mathilde是人物答案改正，但包内没有新增关键配偶原句；singer与singer (musician)、Italy与Kingdom of Italy主要受严格答案范围影响。两个F1-only差异也单列，未通过改别名或规范化回写主分数。','', '## 4. 典型成功与失败案例','']
    highlights=[('HotpotQA','dev_3367'),('HotpotQA','dev_4358'),('2wiki','dev_7055'),('TriviaQA','dev_3002'),('HotpotQA','dev_6759'),('2wiki','dev_10150'),('HotpotQA','dev_4181')]
    indexed={(a['dataset'],a['id']):a for a in audit}
    for key in highlights:
        a=indexed[key];lines += ['### '+key[0]+'/'+key[1]+'：'+a['audit_class'],'',a['question'],'',a['judgement_reason'],'', '原句依据：','']
        for when,field in [('分叉前','cited_before_original_sentences_json'),('最终D','cited_after_original_sentences_json')]:
            quotes=json.loads(a[field])
            for e in quotes[:3]:lines += [f"- {when} [{e['global_id']}] {e['title']}，corpus={e['corpus_index']}，sentence={e['sentence_id']}：{e['sentence']}"]
        lines += ['', '日志：`'+a['D_log_path']+'`；NoGate：`'+a['NoGate_log_path']+'`。','']
    lines+=['## 5. 交付表字段与复现','', '- paired_results.csv：400行，四方法预测、原EM/F1（0–1）、控制/回答输入输出/总token、调用、配对差值和总量比；每方法run_id、实际日志路径及SHA256。表中逐题成本比仅供查题，宏成本使用总量之比。','- gate_divergence.csv：400行，包含全部300个无分叉题；首个接受/选择/查询/反馈分叉、否决理由（重组前理由用冻结纯函数从日志还原）、后续动作、最终包与新增/删除原句、分阶段成本及同输入输出检查。','- gate_audit.csv：30行，审计方式/seed、问题关系要求、原句引用、AI初审分类/理由、真实计分变化及待人工确认列。不能称已完成人类审计。','- CSV为UTF-8 BOM、RFC4180，JSON列保存结构化列表，缺失/不适用使用空值，不能按零解释。','', '复现统计和分叉：从项目根目录运行`python reports/20261103/dev400_gate_analysis/prepare_gate_analysis.py`；运行finalize脚本校验固定30题审阅注释并生成矩阵/报告。CSV通过本地bundled artifact-tool写入、读回校验后按RFC4180导出，不生成额外XLSX。','', '## 6. 源码、配置与run_id','', '- 原Full/D run_id：`'+ref.name+'`，路径：`'+str(ref)+'`。','- NoRet/NoGate合并视图：`'+str(combined)+'`，逐题resolved_log_path指出首次完整记录或resume2真实来源，不冒称全部由同次API生成。','- 历史失败尝试仍留在原目录与此前包中；本轮只读取最终完整流程，不新增模型调用、也不重新发送失败请求。','- 模型：官方deepseek-flash，temperature0、thinking disabled、seed=null，记录的成功响应fingerprint为bc19ba97cbe016479903222bb1578db6。托管别名不能强制固定权重版本。','- 9次回答，每次输出256；关系控制512，仅控制JSON Output；输入4096/控制3800，E5/Wiki18、RRF Top20→Top3，最多4控制/4检索，8句/900token。NoRet原问题DenseTop3/零控制。','', '| 关键源码 | SHA256 |','|---|---|']
    for name in ['model/relation_mapped_drag.py','model/retrieval_reranking.py','model/response_control.py','scripts/deepseek_relation_runtime.py','scripts/evaluate_relation_validation.py','scripts/analyze_relation_validation.py']:
        value=contract['source_sha256'][name];assert sha(ROOT/name)==value;lines.append(f'| {name} | `{value}` |')
    lines+=['','原问题/标签/逐题日志输入SHA与全部来源见statistics_and_provenance.json；冻结抽样清单与逐题原句见audit_selection.json、gate_audit.csv。旧六项结果JSON的SHA在分析前后相同。','', '## 7. 解释限制与统计误区检查','', '覆盖11/11项：比较各数据集与宏方向；不以宏均值推断个体；定向选样不估总体比例；不按最终质量删题；同时给基线与绝对差；已看DEV不替代独立确认；保留全部400题；新探索性与旧六项分别披露；固定seed/评分/方向不择优；首次执行分叉可定位但终局单次生成不等于稳定语义因果；不作反向因果推断。','', '人类终审尚待完成。当前证据支持以NoGate作为后续候选、将现门槛保持归档/诊断用途；不支持宣称NoGate已证明与D等效，或宣称门槛在所有问题上无用。真实补证案例与错误拒绝均存在，下一步选择应在人工确认后明确质量/成本取舍，并用新独立样本验证。']
    (OUT/'analysis_report.md').write_text('\n'.join(lines)+'\n')
    assert sha(ROOT/'reports/20261103/DEEPSEEK_DEV400_ABLATIONS_RESULTS.json')==statistics['previous_results_sha256']
    print(json.dumps({'output':str(OUT),'paired_rows':400,'divergence_rows':400,'audit_rows':30,'AI_review_categories':dict(categories),'new_comparison':stats,'previous_Holm6_unchanged':True,'matrix_columns':{k:len(v['headers']) for k,v in json.loads((OUT/'csv_matrices.json').read_text()).items()}},ensure_ascii=True))


if __name__=='__main__':main()
