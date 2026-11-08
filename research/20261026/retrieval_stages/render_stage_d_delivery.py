"""Render reviewed numeric exports and package the complete A-D pilot evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
base=Path('research/20261026/retrieval_stages');run=Path('experiments/retrieval_stage_D_schema_fixed_100x4_20261027');out=run/'analysis';delivery=run/'delivery';delivery.mkdir(exist_ok=True)
(delivery/'ALL_STAGES_BUNDLE_MANIFEST.json').unlink(missing_ok=True)
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=read(out/'ALL_STAGE_COMPARISON.json');v=r['validation'];names=r['method_order'];datasets=r['datasets'];macro=r['macro_metrics'];metrics=r['metrics'];local=''
labels={'Original':'Original_DRAG','S2G':'S2G_DRAG','A':'A','B_original':'B（原发布版）','B_stable':'B（稳定排序版）','C_Plain900':'C 普通900','C600':'C 保护600','C900':'C 保护900','D900':'D 900（修正解析版）'}
def link(name,label=None):return f'[{label or name}]({local+name})'
def table(header,rows):return ['| '+' | '.join(header)+' |','|'+'|'.join('---' for _ in header)+'|']+['| '+' | '.join(str(x) for x in row)+' |' for row in rows]+['']
def quality(m):return [f"{100*m['em']:.2f}",f"{100*m['f1']:.2f}",f"{m['total_tokens']:,}",f"{m['mean_tokens']:,.2f}"]
def passport(id):return ['## Material Passport','','- Origin Skill: academic-research-suite / experiment-agent；代码最小化遵循 ponytail。',f'- ID: {id}','- Origin Date: 2026-10-27','- Verification Status: ANALYZED；逐题协议、成本、源码及旧方法重现核验通过。','- Scope: 四数据集各100条冻结开发题，反复开发比较；不是独立正式测试。本地Original为复现值，不是原论文指标。','']
conditions=['固定 Llama-3.1-8B-Instruct、E5-base-v2、完整 Wiki18（21,015,324篇）、temperature=0、模型seed=2024、输入4096/输出256。生成始终两个辩手加裁判、三轮、九次回答调用。样本seed=20261026，排除既有冻结ID和重复问题；gold和支持事实只用于离线评分，不输入在线控制。','B/C/D召回Top20、每查询最终三篇；标题加权的候选池内IDF词项分数与E5顺序用RRF融合，并非全语料BM25。稳定C/D固定PYTHONHASHSEED=0及8线程。','全部token为检索控制、选句、Judge和回答的prompt+completion，缓存命中仍计方法逻辑成本；物理新增推理另列。失败保持在分母；本次正式D完整3200条均无逐题运行异常。','']
conclusion='A–D指定实验全部完成，但未达到宏平均EM、F1同时高于Original且token更低的联合目标。D降低了成本，同时损失部分质量，不能称为联合优化成功。'
lines=['# Adaptive DRAG：A–D 全阶段实验结果','',conclusion,'']+passport('retrieval_stages_A_to_D_20261027')+conditions
lines+=['## 全阶段宏平均与逻辑成本','','每方法均400题；四数据集题量相等，因此宏平均与汇总均值一致。旧B与稳定B分别列出，全部C配置保留。','']
lines+=table(['方法','EM (%)','F1 (%)','400题总token','每题平均token','相对Original token变化'],[[labels[n],*quality(macro[n]),f"{r['macro_comparisons'][n]['vs_Original']['token_percent']:+.2f}%"] for n in names])
lines+=['## 各数据集完整结果','','以下每行分母均100题。','']
for d in datasets:
 lines+=[f'### {d}','']+table(['方法','EM (%)','F1 (%)','100题总token','每题平均token'],[[labels[n],*quality(metrics[d][n])] for n in names])
lines+=['## 相对Original及上一阶段的变化','','ΔEM、ΔF1为百分点；token变化为相对比例。上一阶段固定为A对Original、B对A、各C对稳定B、D对C保护900；S2G作为并列参照对Original。稳定B与旧B的版本差异另列，不能算作算法收益。','']
lines+=table(['方法','相对Original ΔEM','相对Original ΔF1','相对Original token','上一阶段','相对上一阶段 ΔEM','相对上一阶段 ΔF1','相对上一阶段 token'],[[labels[n],f"{r['macro_comparisons'][n]['vs_Original']['em_pp']:+.2f}",f"{r['macro_comparisons'][n]['vs_Original']['f1_pp']:+.2f}",f"{r['macro_comparisons'][n]['vs_Original']['token_percent']:+.2f}%",labels[r['macro_comparisons'][n]['previous_reference']],f"{r['macro_comparisons'][n]['vs_previous']['em_pp']:+.2f}",f"{r['macro_comparisons'][n]['vs_previous']['f1_pp']:+.2f}",f"{r['macro_comparisons'][n]['vs_previous']['token_percent']:+.2f}%"] for n in names if n!='Original'])
for d in datasets:
 lines+=[f'### {d} 变化','']+table(['方法','对Original ΔEM / ΔF1','对Original token','对上一阶段 ΔEM / ΔF1','对上一阶段 token'],[[labels[n],f"{r['dataset_comparisons'][d][n]['vs_Original']['em_pp']:+.2f} / {r['dataset_comparisons'][d][n]['vs_Original']['f1_pp']:+.2f}",f"{r['dataset_comparisons'][d][n]['vs_Original']['token_percent']:+.2f}%",f"{r['dataset_comparisons'][d][n]['vs_previous']['em_pp']:+.2f} / {r['dataset_comparisons'][d][n]['vs_previous']['f1_pp']:+.2f}",f"{r['dataset_comparisons'][d][n]['vs_previous']['token_percent']:+.2f}%"] for n in names if n!='Original'])
lines+=['## 阶段结果与版本解释','','A改变查询、去重和停止控制，宏质量下降且成本增加。B相对A改善，但相对Original仍未达到联合目标。B的两个Dense20等深度控制共800条，与各自父方法逐题预测、指标和成本一致；扩大候选深度和局部重排的含义已区分。','旧B词项遍历顺序和普通浮点sum导致同分排序跨进程不稳定；改为排序词项和math.fsum，保持RRF参数。完整400题核对只有HotpotQA/dev_7222变化：EM同为0，F1从2/3变0，token从12702变5249。原发布B报告和源码保留，最终C/D参照为稳定B。','C保护900宏EM略高于Original，但F1低于Original；普通900成本下降更多，质量也未同时超过Original。保护900相对普通900仅+0.25个百分点EM、约+0.33个百分点F1，token多11.58%。C600未在两项质量均不低于C900的同时更省token，因此按既定开发集规则D统一900，不按数据集挑预算。C最终包平均约130/208/207 token、最大541/573/573，预算截断罕见，600/900差异不能全部归因于容量。','旧C诊断运行在1900条时受控终止（退出143），不作为完整C结果；稳定C2800条完整。旧D虽然3200条完成且退出0，但400条D全部由于下划线字段与空格字段不兼容而回退并停滞，不能将该版token节省当作方法收益。两项诊断的逐题记录、源码、契约和计算开销均保留。','D正式修正仅增加字段别名规范化及原始指针删除保护，保留raw_output；C基类新增恒等解析钩子供D覆写，原有C行为通过七方法2800条完整逐题重现。D提示和模型参数没有随解析修正改变。','']
lines+=['## D 的协议、成本与质量核验','',f"全部3200条均保留九次回答生成；七个旧方法2800条预测、EM/F1、调用、token和输出轨迹完整重现稳定C。D的400个最终证据包、560个逐轮证据包及560次原始控制提示检查通过：证据≤900 token，原始提示≤3800 token。五个版本源码快照与各自契约哈希一致；新D源码也与实时文件一致。",f"修正后560次控制生成只有{v['protocol']['pointer_fallback_turns']}次指针解析回退；6次原始指针有过滤/超限，相关实际决策全部不充分。64次覆盖组格式回退采用保守整组选句；本轮无预算导致的选句删除，预算删句失效行为由回归测试覆盖。最终证据平均{v['final_evidence_tokens_mean']:.2f}、最大{v['final_evidence_tokens_max']} token。合并控制的语义判断仍可能错误，格式和预算验证不等于事实蕴含验证。",'检索1/2/3/4轮分别318/32/22/28题；最终充分360题、stalled 17题、预算轮次耗尽23题。560次控制生成中，5次证据集合不变时沿用此前的不充分决策，所以记录555次合并决策解析；无独立Judge生成。C900最终充分143题，D为360题，不能把更频繁判充分解释为同等判断质量。','']
cdiag=read(Path('experiments/retrieval_stage_C_stable_100x4_20261027/analysis/coverage_cost_diagnostics.json'))['Gap_DRAG_C900'];dp=v['D_phase_costs']
lines+=table(['阶段/角色','C900调用','D900调用','C900逻辑token','D900逻辑token'],[['选句/合并控制',cdiag['phase_call_totals']['coverage_selector'],dp['coverage_selector']['calls'],f"{cdiag['phase_token_totals']['coverage_selector']:,}",f"{dp['coverage_selector']['total_tokens']:,}"],['独立Judge',cdiag['phase_call_totals']['coverage_judge'],0,f"{cdiag['phase_token_totals']['coverage_judge']:,}",'0'],['三轮回答辩论',3600,3600,f"{cdiag['phase_token_totals']['response']:,}",f"{dp['response']['total_tokens']:,}"]])
lines+=['D对C900总token减少1,339,889：控制阶段减少1,384,287，而回答阶段增加44,398。控制阶段的合并和较少检索轮次共同影响成本；不能将全部节省归于省去Judge这一项。D对C900宏EM下降1.50个百分点、F1下降约1.46个百分点，属于成本与质量权衡。','## 配对统计与不确定性','','当前D运行对Original的七个方法比较，在每个数据集内对EM的精确McNemar p值做Holm七项校正；没有跨所有数据集或历次阶段统一校正。F1为10,000次配对百分位bootstrap区间，未多重比较校正。逐阶段对上一阶段的比较另存JSON：每个转换在四数据集内作Holm四项EM校正，同样不是全部阶段的全局校正。全部属于反复使用开发集的探索性比较。','']
main=read(out/'analysis.json')
lines+=table(['数据集','D vs Original ΔEM / ΔF1 (pp)','EM p原始 / Holm7','F1 Δ的95%区间 (pp)','D vs C900 EM p原始 / Holm4','D vs C900 F1 Δ的95%区间 (pp)'],[[d,f"{r['dataset_comparisons'][d]['D900']['vs_Original']['em_pp']:+.2f} / {r['dataset_comparisons'][d]['D900']['vs_Original']['f1_pp']:+.2f}",f"{main['datasets'][d]['Gap_DRAG_D900']['mcnemar']['p_exact_unadjusted']:.4f} / {main['datasets'][d]['Gap_DRAG_D900']['mcnemar']['p_holm_7']:.4f}",f"[{100*main['datasets'][d]['Gap_DRAG_D900']['f1_bootstrap']['ci95'][0]:+.2f}, {100*main['datasets'][d]['Gap_DRAG_D900']['f1_bootstrap']['ci95'][1]:+.2f}]",f"{r['D_vs_C900_secondary'][d]['mcnemar']['p_exact_unadjusted']:.4f} / {r['D_vs_C900_secondary'][d]['mcnemar']['p_holm_4_datasets']:.4f}",f"[{100*r['D_vs_C900_secondary'][d]['f1_bootstrap_unadjusted']['ci95'][0]:+.2f}, {100*r['D_vs_C900_secondary'][d]['f1_bootstrap_unadjusted']['ci95'][1]:+.2f}]"] for d in datasets])
lines+=['宏平均差的区间另用10,000次按数据集分层配对bootstrap，每层重采100题再四层等权平均；未多重比较校正。区间量化本批题的配对变异，不覆盖反复开发、模型重复运行或总体迁移的不确定性。','']
lines+=table(['D900参照','ΔEM (pp)','EM 95%区间 (pp)','ΔF1 (pp)','F1 95%区间 (pp)'],[[labels[n],f"{100*r['D_macro_intervals'][n]['em']['delta']:+.2f}",str([round(100*x,2) for x in r['D_macro_intervals'][n]['em']['ci95_unadjusted_stratified_bootstrap']]),f"{100*r['D_macro_intervals'][n]['f1']['delta']:+.2f}",str([round(100*x,2) for x in r['D_macro_intervals'][n]['f1']['ci95_unadjusted_stratified_bootstrap']])] for n in ('Original','C900')])
lines+=['已检查11类统计/方法学误判；逐项说明见ALL_STAGES_statistical_cautions.json。数据集方向差异、开发集选择、全配置报告、失败分母、多重比较范围和因果解释限制均单列。没有用100条的点估计宣称稳定总体提升。','## 实际物理计算与诊断开销','','下表按相邻请求SQLite的新增已提交键精确统计，并与完整运行的native计数核对。包含受控停止的旧C和解析失效的旧D，不把缓存节省或诊断开销隐藏在方法逻辑token中。','']
lines+=table(['运行','新增生成调用','新增生成token','新增检索请求','状态'],[[p['stage'],f"{p['committed_new_generation_calls']:,}",f"{p['committed_new_generation_tokens']:,}",p.get('committed_new_retrieval_queries',0),p['status']] for p in r['physical_compute']['lineage']])
lines += [f"合计可核对的已提交新增生成{r['physical_compute']['total_committed_new_generation_calls']:,}次、{r['physical_compute']['total_committed_new_generation_tokens']:,} token。受控停止瞬间尚未提交的生成/预填充工作无法从缓存恢复，故全部实际计算开销至少为此数；这里没有把不可观测部分估成0。请求数据库保留服务器，包内提供成本JSON与复算脚本。共享批处理墙钟不能当作单方法部署时延，也没有据此宣称时延优势。",'## 服务器交付与复核','', '阶段报告：'+link('STAGE_A_RESULTS_ZH.md','A')+'；'+link('STAGE_B_RESULTS_ZH.md','B原版')+'；'+link('STAGE_C_RESULTS_ZH.md','C稳定版')+'；'+link('STAGE_D_RESULTS_ZH.md','D修正解析版')+'。',link('ALL_STAGES_analysis.json','全阶段机器可读结果')+'；'+link('ALL_STAGES_previous_stage_paired.json','全部上一阶段配对比较')+'；'+link('ALL_STAGES_physical_compute.json','物理计算明细')+'。',link('STAGE_D_RESULTS_ZH.md','D阶段报告')+'；'+link('STAGE_D_validation.json','D完整核验')+'；'+link('STAGE_D_analysis.json','D对Original配对统计')+'。',link('RERANK_REPRODUCIBILITY_NOTE.md','排序复现性修复说明')+'；'+link('D_SCHEMA_PROTOCOL_NOTE.md','D解析修复说明')+'。','',link('ALL_STAGES_RESULT_BUNDLE.zip','全部阶段与诊断证据总包')+' 包含A/B/C原始交付包、新D完整包、旧C部分诊断和旧D完整诊断包、所有报告/分析JSON、冻结样本/清单、契约、逐题记录、源码快照及复算脚本。外部.sha256用于核验总包，包内ALL_STAGES_BUNDLE_MANIFEST.json列出各内部文件SHA256。','']
(out/'ALL_STAGES_RESULTS_ZH.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
dlines=['# D：合并选句、充分性与缺口控制','',conclusion,'']+passport('retrieval_stage_D_schema_fixed_100x4_20261027')+conditions
for d in datasets:dlines += [f'## {d}（各100题）','']+table(['方法','EM (%)','F1 (%)','100题总token','每题平均token'],[[labels[n],*quality(metrics[d][n])] for n in ('Original','C900','D900')])
dlines+=['## 汇总','']+table(['方法','EM (%)','F1 (%)','400题总token','每题平均token'],[[labels[n],*quality(macro[n])] for n in ('Original','C900','D900')])
dlines+=['D对Original：宏EM -0.75个百分点，F1约-2.69个百分点，token -30.93%；对C900：宏EM -1.50个百分点，F1约-1.46个百分点，token -30.40%。不能称为准确率和成本联合成功。','完整3200条、0错误、原七方法2800条重现、400个最终包和560次逐轮/原始输入预算通过，全部保留九次回答调用，无独立Judge生成。34项测试及28条完整缓存重放通过；真实输出解析与guard核验见validation，控制成本和统计详见全阶段报告。','旧D的400条解析失效记录只作诊断，完整保留，未计入这里的D质量结果。C基类仅加恒等解析钩子，旧方法行为逐题重现。语义充分性仍依赖模型，不能以格式和预算检查担保真实支持。','',link('ALL_STAGES_RESULTS_ZH.md','完整A–D结果、统计限制与成本明细')+'。','']
(out/'STAGE_D_RESULTS_ZH.md').write_text('\n'.join(dlines)+'\n',encoding='utf-8')
exports={'FROZEN_samples100.jsonl':base/'samples100.jsonl','FROZEN_manifest.json':base/'manifest.json','ALL_STAGES_RESULTS_ZH.md':out/'ALL_STAGES_RESULTS_ZH.md','ALL_STAGES_analysis.json':out/'ALL_STAGE_COMPARISON.json','ALL_STAGES_previous_stage_paired.json':out/'previous_stage_paired.json','ALL_STAGES_physical_compute.json':out/'physical_compute_lineage.json','ALL_STAGES_statistical_cautions.json':out/'statistical_cautions.json','STAGE_D_RESULTS_ZH.md':out/'STAGE_D_RESULTS_ZH.md','STAGE_D_analysis.json':out/'analysis.json','STAGE_D_statistics.md':out/'report.md','STAGE_D_summary.json':run/'summary.json','STAGE_D_comparison_contract.json':run/'comparison_contract.json','STAGE_D_validation.json':out/'validation.json','STAGE_D_macro_metrics.json':out/'macro_metrics.json','STAGE_D_vs_C900_paired.json':out/'D_vs_C900_secondary_paired.json','STAGE_D_macro_intervals.json':out/'D_macro_stratified_intervals.json'}
for name,path in exports.items():shutil.copy2(path,delivery/name)
# Every final method grid and both diagnostic versions remain separately identifiable.
dbundle=run/'STAGE_D_RESULT_BUNDLE.zip'
with zipfile.ZipFile(dbundle,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in (run/'records').rglob('*.json'):z.write(p,'records/'+str(p.relative_to(run/'records')))
 for p in delivery.iterdir():z.write(p,'reports/'+p.name)
 for p in (base/'source_stage_D_schema_fixed').rglob('*'):
  if p.is_file():z.write(p,'source_stage_D_schema_fixed/'+str(p.relative_to(base/'source_stage_D_schema_fixed')))
 for name in ('samples100.jsonl','manifest.json','stage_d_schema_fixed_preflight_checks.json','stage_d_schema_fixed_source_sha256.json','stage_d_schema_fixed_launch.json','finalize_stage_d.py','render_stage_d_delivery.py'):z.write(base/name,'research/'+name)
 for name in ('queue_exit_code','preflight.json','run.log','queue.log'):z.write(run/name,'run/'+name)
dbundle.with_suffix('.sha256').write_text(sha(dbundle)+'  '+dbundle.name+'\n')
oldc=Path('experiments/retrieval_stage_C_100x4_20261027');cbundle=oldc/'STAGE_C_DIAGNOSTIC_BUNDLE.zip';oldsource=base/'source_stage_C'
for name,digest in read(oldc/'comparison_contract.json')['source_sha256'].items():assert sha(oldsource/name)==digest
assert len(list((oldc/'records').rglob('*.json')))==1900
with zipfile.ZipFile(cbundle,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in (oldc/'records').rglob('*.json'):z.write(p,'records/'+str(p.relative_to(oldc/'records')))
 for p in oldsource.rglob('*'):
  if p.is_file():z.write(p,'source_stage_C/'+str(p.relative_to(oldsource)))
 for name in ('comparison_contract.json','controlled_stop.json','queue_exit_code','preflight.json'):z.write(oldc/name,name)
 for name in ('stage_c_reference_audit.json','rerank_tie_case.json','rerank_hash_order_diagnosis.json','reranker_reproducibility_fix.json'):z.write(base/name,'reproducibility_fix/'+name)
cbundle.with_suffix('.sha256').write_text(sha(cbundle)+'  '+cbundle.name+'\n')
bundles={
 'STAGE_A_RESULT_BUNDLE.zip':Path('experiments/retrieval_stage_A_100x4_20261027/STAGE_A_RESULT_BUNDLE.zip'),
 'STAGE_B_RESULT_BUNDLE.zip':Path('experiments/retrieval_stage_B_100x4_20261027/STAGE_B_RESULT_BUNDLE.zip'),
 'STAGE_C_RESULT_BUNDLE.zip':Path('experiments/retrieval_stage_C_stable_100x4_20261027/STAGE_C_RESULT_BUNDLE.zip'),
 'STAGE_D_RESULT_BUNDLE.zip':dbundle,'STAGE_C_DIAGNOSTIC_BUNDLE.zip':cbundle,
 'D_SCHEMA_DIAGNOSTIC_BUNDLE.zip':base/'deliverables/D_SCHEMA_DIAGNOSTIC_BUNDLE.zip'}
expected={'STAGE_A_RESULT_BUNDLE.zip':'562e6f28c67288bc4b965b5646aaa74e10e6ee48409b5bbf6a870951746c1cf4','STAGE_B_RESULT_BUNDLE.zip':'49196f9d92fb22329fce1ac52bd4a37de8cae7a1fe475adb26277c37b6585317','STAGE_C_RESULT_BUNDLE.zip':'43c8ebc705d65c526387c6b2dcd4f166df48a4386da28f5ffd0559a47a6b699b','D_SCHEMA_DIAGNOSTIC_BUNDLE.zip':'936174acef270717a17d217358da3a41f43d20f67873528c08c7437c36611e12'}
manifest={'scope':'A-D complete matched pilot; separate invalid/partial diagnostic archives; outer bundle SHA is in adjacent .sha256','files':{}}
for name,p in {**bundles,**{p.name:p for p in delivery.iterdir()}}.items():
 digest=sha(p)
 if name in expected:assert digest==expected[name],name
 manifest['files'][name]={'sha256':digest,'bytes':p.stat().st_size}
(delivery/'ALL_STAGES_BUNDLE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
outer=run/'ALL_STAGES_RESULT_BUNDLE.zip'
with zipfile.ZipFile(outer,'w',zipfile.ZIP_STORED) as z:
 for name,p in bundles.items():z.write(p,'bundles/'+name)
 for p in delivery.iterdir():z.write(p,'reports/'+p.name)
outer.with_suffix('.sha256').write_text(sha(outer)+'  '+outer.name+'\n')
print(json.dumps({'D_bundle':{'path':str(dbundle),'sha256':sha(dbundle),'bytes':dbundle.stat().st_size},'all_bundle':{'path':str(outer),'sha256':sha(outer),'bytes':outer.stat().st_size},'delivery':str(delivery),'files':len(list(delivery.iterdir()))},ensure_ascii=False))
