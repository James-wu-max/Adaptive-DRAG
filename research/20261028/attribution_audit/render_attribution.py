"""Render the offline attribution audit and verify unchanged source records."""
from pathlib import Path
from collections import Counter
import datetime,hashlib,json,zipfile
BASE=Path('research/20261028/attribution_audit');ROOT=Path('.').resolve();RUN=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,data):(BASE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def table(headers,rows):return ['| '+' | '.join(headers)+' |','|'+'|'.join('---' for _ in headers)+'|']+['| '+' | '.join(str(x).replace('|','/') for x in row)+' |' for row in rows]+['']
a=read(BASE/'quantitative_analysis.json');e=read(BASE/'quantitative_extra.json');s=read(BASE/'semantic_review.json');dossiers=read(BASE/'review_dossiers.json');dossier_map={(c['dataset'],c['id']):c for c in dossiers};features=read(BASE/'all400_features.json');input_hashes=read(BASE/'input_record_sha256.json');validation=read(RUN/'analysis/validation.json');old_c=read(ROOT/'experiments/retrieval_stage_C_stable_100x4_20261027/analysis/coverage_cost_diagnostics.json')
assert len(s['cases'])==50 and sum(s['primary_bins_Original_regressions'].values())==40
for name,digest in input_hashes.items():assert sha(ROOT/name)==digest,name
assert a['model_calls']==a['retrieval_calls']==0
assert a['paired']['Original->D']['ALL']['lost_correct']-a['paired']['Original->D']['ALL']['gained_correct']==3
assert abs(a['paired']['C900->D']['ALL']['f1_delta_pp']+1.4571588915321683)<1e-10
assert e['C_D_same_initial_selected_top3']==400 and e['C_D_same_first_retained_sentence_set']==51
labels={'evidence_gap':'保留证据缺关键事实/关系','selection_loss':'取回原文有关键句，选句遗漏','answer_reasoning':'证据可支持答案，但回答读错/改错','answer_form':'答案称谓、粒度或别名敏感','uncertain':'证据或问题先验不足，无法唯一定位','gain_partial_evidence':'答对，保留链条仍不完整','gain_direct_evidence':'答对，保留了直接支持','gain_incomplete_evidence':'答对，但仍缺目标证据','lexical_metric_artifact':'词面F1变化不等于语义变化'}
case_dir=BASE/'cases';case_dir.mkdir(exist_ok=True)
for review in s['cases']:
 c=dossier_map[(review['dataset'],review['id'])];lines=['# '+c['dataset']+'/'+c['id'],'','- 队列：'+c['cohort'],'- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。','- 主要可观察问题：'+labels[review['primary_observed_issue']],'- 判读信心：'+review['confidence'],'- 备注：'+review['review_note_zh'],'- 可并存标记：'+', '.join(review['overlapping_flags']),'','## 问题与标注','','问题：'+c['question'],'','参考答案（仅离线评分/审阅）：'+json.dumps(c['golden_answers'],ensure_ascii=False),'']
 lines+=table(['方法','最终答案','EM','F1','检索次数','总token'],[[n,c['methods'][n]['features']['prediction'],c['methods'][n]['features']['em'],f"{c['methods'][n]['features']['f1']:.6f}",c['methods'][n]['features']['retrieval_turns'],c['methods'][n]['features']['tokens']] for n in ('Original','A','B','C900','D')])
 lines+=['## D裁判逐轮输出','']+table(['轮次（0起）','提取后的答案','EM','F1'],[[r['round'],r['answer'],r['em'],f"{r['f1']:.6f}"] for r in c['methods']['D']['features']['rounds']])
 lines+=['## D实际保留证据','','状态：'+c['methods']['D']['features']['status'],'']
 for row in c['D_actual_evidence']:lines += [f"- E{row['evidence_id']}，{row['title']}，corpus_index={row['corpus_index']}，sentence_id={row['sentence_id']}：{row['sentence']}"]
 lines+=['','## D实际取回的前三篇原文（按各次查询累积列出）','']
 for idx,row in enumerate(c['D_selected_raw_passages']):lines += [f"### 原文{idx+1}，corpus_index={row['corpus_index']}",'',row['contents'],'']
 lines+=['## 离线数据集事实/支持标注','','以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。','']
 for fact in c['offline_annotated_facts']:lines += ['- '+fact]
 for fact in c['offline_support']:lines += ['- '+json.dumps(fact,ensure_ascii=False)]
 lines+=['','## D候选池与Original支持片段','','候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。','']
 for n,ss in [('D Top20',c['D_candidate_gold_or_support_snippets']),('Original实际证据',c['Original_gold_or_support_snippets'])]:
  lines += ['### '+n,'']
  for row in ss:lines += ['- '+row['title']+'：'+row['text']]
 lines+=['','## 输入记录及SHA256','']
 for n,row in review['record_references'].items():lines += ['- '+n+'：`'+row['path']+'`；SHA256 `'+row['sha256']+'`。']
 (case_dir/(c['dataset']+'_'+c['id']+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
reg=a['Original_to_D_regression_signals'];bp=a['by_method'];paired=a['paired'];p=paired['Original->D']['ALL'];q=paired['C900->D']['ALL']
lines=['# Adaptive DRAG已有结果归因分析（离线）','','## Material Passport','','- Origin Skill: academic-research-suite / experiment-agent；分析脚本遵循ponytail最小化原则。','- Origin Date: 2026-10-28（北京时间）。','- Verification Status: ANALYZED。3200条既有有效记录重新核对评分、ID、问题、答案与输入SHA256；没有重跑模型。','- 审阅范围：400题×8个有效方法；完整审阅40个Original对/D错案例；另有4个确定性抽取的进步对照、6个额外的大幅F1下降案例，以及1个同证据判断反例，共51个不同问题。','- 审阅者：当前助手，单一、共享上下文、非独立人工标注或盲审；分类为可复核的轨迹判断，不能当作因果效应估计。','- 数据边界：只使用既有有效运行；旧B与稳定B不混用，两个诊断失败版本不纳入方法质量比较。原始结果及报告包未改。','- 计算边界：新增模型生成0次，新增检索0次，无GPU/索引加载、无外部API；元数据中的答案/支持事实仅用于此次离线审阅。','',
'## 结论','','1. 问题不是主要卡在900-token硬预算。D的40个Original退步案例中，最突出的可观察问题是27例缺关键证据/关系、4例原文已有关键句但选句漏掉、5例保留证据仍被回答误读、3例称谓/粒度/别名敏感、1例无法明确定位。它们是本批退步案例的分类，不是全部错误的因果比例。','2. A阶段已经出现质量下降与控制成本增加，B和C900恢复了部分损失；不能把整个链条的失败都归于D或证据压缩。','3. D节省控制成本是真实的，但它没有保持C900的选句不变：400题初始检索前三篇完全相同，349题首轮保留句集合不同。D对C900不是只去掉一次Judge调用的纯成本消融。','4. 18/40个退步案例曾在前两轮裁判输出中EM正确，最后改错；这不等于可以靠固定选首轮恢复18题，D首轮整体EM52.25%，反而低于最终54%。','5. 应停止扩大预算/提示分支。优先解决实际保留证据能否覆盖问题要求的关键关系，再检验选句与停止判断是否一致；不能把格式正确、组未拆散当成事实链已经完整。','',
'## 1. 各阶段变化发生在哪里','','以下每个转换都对同一400题配对。丢题指前一方法EM=1、后一方法EM=0；补题相反。B使用稳定排序版。','']
transitions=[('Original->A','Original','A'),('A->B','A','B'),('B->Cplain','B','Cplain'),('B->C600','B','C600'),('B->C900','B','C900'),('C900->D','C900','D')]
lines+=table(['转换','丢掉原正确题','补回原错误题','ΔEM (pp)','ΔF1 (pp)','token变化'],[[name,paired[name]['ALL']['lost_correct'],paired[name]['ALL']['gained_correct'],f"{paired[name]['ALL']['em_delta_pp']:+.2f}",f"{paired[name]['ALL']['f1_delta_pp']:+.2f}",f"{100*paired[name]['ALL']['tokens_delta']/bp[before]['tokens']:+.2f}%"] for name,before,after in transitions])
lines+=['A对Original的2Wiki变化尤其明显：丢20题、补6题，EM -14个百分点；B对A在2Wiki补17题、丢7题，恢复10个百分点。这些现象发生在C压缩之前。C900对B宏质量和成本均改善，但仍未同时超过Original；D进一步省成本时又牺牲部分质量。','',
'## 2. D对Original：净少3题掩盖了77题互换','']
lines+=table(['数据集','Original对/D错','Original错/D对','净正确题变化','ΔF1 (pp)'],[[d,paired['Original->D'][d]['lost_correct'],paired['Original->D'][d]['gained_correct'],paired['Original->D'][d]['gained_correct']-paired['Original->D'][d]['lost_correct'],f"{paired['Original->D'][d]['f1_delta_pp']:+.2f}"] for d in ('StrategyQA','HotpotQA','TriviaQA','2wiki')])
lines+=['40题退步、37题进步，合计77题交换正误，净差只有3题（宏EM -0.75个百分点）。40个退步案例中18题C900仍然正确、22题在C900已经错误；下面的主要问题分类不代表D单独新增的全部38个C900退步案例。','',
'## 3. 40个退步案例的逐题语义分类','','每题只给一个最突出问题以便汇总，允许附带多个并存标记。因缺少重新运行的受控干预，这些类别不能唯一分解因果责任，也不能直接当作修正后可恢复的题数。','']
lines+=table(['最突出的可观察问题','题数','判定范围'],[[labels[k],s['primary_bins_Original_regressions'].get(k,0),desc] for k,desc in [('evidence_gap','实际保留包缺目标属性/第二跳/比较一侧；不把它统称为已证明的召回失败。'),('selection_loss','实际取回原文已有关键句或第一跳，但选句漏掉；有的同时缺后续第二跳。'),('answer_reasoning','现有保留事实已可支持正确答案，回答发生实体、关系、时间或目标类型误读。'),('answer_form','答案可能指向同一实体或相关层级，严格EM/F1对表述敏感；原分数保留。'),('uncertain','watchmaker/Apple Watch的技能先验与likely表述，无法从日志唯一定位。')]])
lines+=['重叠信号：35/40题最终判充分；其中26题能明确指出保留证据仍有缺口（本助手判读）；31题仅检索一轮；18题前两轮曾EM正确后改错；9题有同标题同文本重复句；6题最终文本表达无法确定。不要将这些重叠数量相加成40题的因果分解。','']
examples=[('StrategyQA','train_500','原文明确写used to treat and prevent constipation，未保留用途句，重复保留通便/腹泻句。','选句遗漏，非900预算截断。'),('TriviaQA','dev_5688','原文After Day retired, Peter Sissons took over被漏掉，保留了Dimbleby在1994接替Sissons。','选错时间关系与关键句。'),('2wiki','dev_962','原文两片分别2006与2012，包只留下2012一侧。','比较所需双边日期未保留。'),('HotpotQA','dev_1941','Top20有Lester Ben Binion，前三篇选到其他Benny片段。','候选取舍丢掉目标属性，随后把Benny猜成Benjamin。'),('2wiki','dev_8838','仅保留电影→Jean-Marie Poiré，无其父亲；控制器判充分后回答却表示无法确认。','第一跳不等于完成二跳。'),('TriviaQA','dev_288','E1明确Spock green-blooded，后来回答Violet。','血液颜色被赋给错误对象，且首轮已答Green。'),('TriviaQA','dev_8713','E1写Roald Dahl为作者，前两轮正确，最终因生日时态细节拒答。','回答阶段过度限定，非作者事实未召回。'),('TriviaQA','dev_3498','The Kingdom of Italy对照Italy，EM0、F1 2/3。','历史国家称谓/别名敏感，不应与错误国家混为一谈。')]
lines+=table(['案例','关键轨迹','解读'],[[f'[{d}/{i}](cases/{d}_{i}.md)',fact,interpret] for d,i,fact,interpret in examples])
lines+=['## 4. 合并控制同时改变了选句和充分性判断','',f"C900和D初始Top3相同{e['C_D_same_initial_selected_top3']}/400；首轮保留句集合相同{e['C_D_same_first_retained_sentence_set']}/400，因此不同349/400。现有比较无法把损失唯一分到选句提示变化还是充分性判断合并。",'D仅检索一轮、C900继续检索的有217题，其中C900对/D错29题、D对/C900错15题。该条件子集净少14题，说明过早结束值得优先核查；这是按结果路径筛出的观察子集，不能当成继续检索的随机化因果收益。','两者首轮保留证据完全相同但D判充分/C900判不充分的有28题。此子集中4题C900对/D错、1题反向，其余相同；这些数量很小，不能宣称某个Judge总体更准。','存在重要反例：HotpotQA/dev_6112首轮同一证据已明确Amy Madigan参演Love Child并因Twice in a Lifetime获提名。C900却仍说缺演员/片名并多查一次；D判充分在事实层面合理，但最后把问题要求的电影答成演员Amy Madigan。详见same_evidence_counterexample.json，不能把所有D错误都归为判充分过于乐观。','D在360题判充分，其中171题最终EM错误；这是充分决定之后的回答错误数量，不是171次已证明的充分性误判。14题触发无法确定/信息不足文本标记，其中6个Original退步案例已逐题核查。','',
'## 5. F1下降并不只是整题正确率变化','','以D对C900为例，F1变化分解如下；贡献按该组F1差值之和除400再乘100计算。','']
lines+=table(['C900/D正误组合','题数','对总F1变化的贡献(pp)'],[[label,q['correctness_cells'][key]['n'],f"{100*q['correctness_cells'][key]['f1_delta_sum']/400:+.4f}"] for key,label in [('11','都EM正确'),('10','C900对/D错'),('01','C900错/D对'),('00','都EM错误')]])
lines+=['正误互换两组的F1贡献合计约+0.06个百分点，而两者都EM错误的146题贡献-1.52个百分点，得到净-1.46个百分点。D对Original的144个都错案例也贡献-1.37个百分点，约占总体-2.69个百分点的一半。','但词面F1并不等同于语义距离，额外六个案例揭示了不同机制：','']
lines+=table(['额外案例','C900 → D','解读'],[[f"[{c['dataset']}/{c['id']}](cases/{c['dataset']}_{c['id']}.md)",f"{c['methods']['C900']['features']['prediction']}（F1 {c['methods']['C900']['features']['f1']:.3f}） → {c['methods']['D']['features']['prediction']}（F1 {c['methods']['D']['features']['f1']:.3f}）",next(x['review_note_zh'] for x in s['cases'] if (x['dataset'],x['id'])==(c['dataset'],c['id']))] for c in dossiers if c['cohort']=='partial_F1_regression'])
lines+=['例如Windows 7→Windows 8是实际版本错误；entertainment industry→film and television industry包含粒度/表述变化；Church of England因与Amish Church别名共享church得到部分分，而Sikhism为0，两者在该题都错误。不能将这几类F1变化一概称为推理能力下降，也不能据此事后改评分宣布成功。','',
'## 6. 硬预算不是当前主要瓶颈；8句与文本完整性另有问题','','C保护600和900最终证据平均约208/207 token，最大均573；两档预算缩短指针仅各2轮。D最终平均218.81、最大467 token，560次选择无预算删句。把下一步设为继续扫600/900/1200等档位，没有当前轨迹证据支持。','D有58/400题存在同标题下规范化文本完全重复的保留句，共70个重复槽，占2075个保留句槽约3.37%；40个退步案例中9题有这种重复。97题用满8句，其中18题同时有重复。C900对应51题、55个重复槽。重复不是全部损失的解释，也有答对的重复案例；它是可独立复核的工程问题。','保留跨chunk的corpus_index/sentence_id不同，并不保证文本事实不同。laxative案例重复定义和副作用、Picture Brides案例重复整组三句，挤占了全局最多8句的容量；900 token未触发不代表句槽分配合理。','句切分还会把St. Basil和A. Kodandarami Reddy拆开；后者留下孤立Kodandarami Reddy.重复片段。Caracal片段的leap higher than后原文数值已经缺失。这些应归为文本完整性/语料可用性问题，不能只靠增大预算或反复检索补救；未据这些例子断言整个语料都缺该事实。','',
'## 7. token具体省在哪里','','控制阶段指全部非response的LLM事件，回答阶段始终九次调用；缓存命中也照计逻辑token。','']
def cost(name):
 ph=bp[name]['phase_costs'];control=sum(v['tokens'] for k,v in ph.items() if k!='response');calls=sum(v['calls'] for k,v in ph.items() if k!='response');return calls,control,ph['response']['tokens']
lines+=table(['方法','控制调用总数','控制token','九次回答token','总token'],[[n,cost(n)[0],f"{cost(n)[1]:,}",f"{cost(n)[2]:,}",f"{bp[n]['tokens']:,}"] for n in ('Original','A','B','C900','D')])
lines+=['A对Original：控制多611,257 token，回答少377,151，净多234,106；查询/判断循环的开销抵消了回答证据缩短。B对A净省39,063并恢复质量；C900对B控制多91,638、回答少319,912，净省228,274。','D对C900：控制少1,384,287，回答反而多44,398，净省1,339,889。相对Original，控制少716,109、回答少657,011，合计少1,373,120（30.93%）。因此成本下降有明确可核对来源，但不能说完全来自少一次Judge，或把物理缓存命中算成方法逻辑token优化。','',
'## 8. 不能直接改成固定首轮早停','','以下仅为对既有输出的事后读取，未构造新评测方法，未减去已发生的token，未改变原始三轮/九次调用约束。','']
lines+=table(['方法','首轮裁判EM%','第二轮裁判EM%','最终裁判EM%'],[[n,*[f"{100*e['round_diagnostics'][n][str(k)]['em']:.2f}" for k in range(3)]] for n in ('Original','A','B','C900','D')])
lines+=['D首轮52.25%低于最终54.00%；Original也从51.50%升到54.75%。即使某些题早期对、后期错，固定选首轮仍会丢掉被后续辩论修复的题。C900首轮较高是当前开发集上的事后观察，不能当成已验证的新策略或绕过三轮约束。','',
'## 9. 进步对照与解释边界','','四个进步案例按每数据集最小SHA256确定选取，不挑展示效果；它们说明方法仍有收益，也揭示答对未必证据完整。','']
lines+=table(['进步对照','判读'],[[f"[{x['dataset']}/{x['id']}](cases/{x['dataset']}_{x['id']}.md)",x['review_note_zh']] for x in s['cases'] if x['cohort']=='D_gain_contrast'])
lines+=['尤其Lois Walden/Dovid Katz一题，D给对最终人名，但保留包没有Dovid生日，末轮生成还自行引入了1950（数据集为1956）。准确率正确不能直接作为证据链和充分性判断正确的标签。','答案词覆盖仅用于17个非二元、且参考答案未直接出现在问题里的退步案例：Top20出现14、实际取回前三篇出现10、保留包出现7。其余14个二元和9个题目直接给出答案实体的比较题均排除该代理统计。即使词出现，也可能只是另一节目中的CBS或无关人物的Francis；这些不是证据召回率或蕴含准确率。','本报告没有新增显著性检验。原D对Original的宏EM分层bootstrap区间为[-5.00,+3.50]个百分点，F1为[-6.79,+1.37]，均包含0且未多重比较校正。重复开发集、结果筛选审阅、单一非盲审阅和不完整辅助标注都限制总体推断。','',
'## 10. 下一步只收敛到一个问题','','优先项：让“证据充分”与实际保留的必要关系一致。比较题需覆盖两对象及所比较属性；组合题需覆盖实体识别、桥接关系与最终属性。依据只能来自问题与真实保留的原文指针，不能把此次离线gold/支持标注送进在线控制。','先把本报告中的关系缺口作为固定回归案例校验这一条契约；暂不新增预算档位、reranker或模型角色。文本重复、缩写断句和来源数值空缺可作独立工程检查，保留其他模块以便定位影响。','若后续要验证一个修正候选，只与Original做新冻结样本的配对比较，事先确定质量要求和停止条件。更保守地补证可能回升token，所有额外控制/检索/回答成本必须照计。当前没有证据支持承诺联合目标一定能达成，也不建议再跑一整套A–D网格。','',
'## 交付与复算','','- quantitative_analysis.json：400题全阶段配对正误、F1贡献、阶段成本及离线代理统计。','- quantitative_extra.json：重复句、题型、同首轮证据比较及既有逐轮输出诊断。','- semantic_review.json：50题语义分类、信心和原始记录SHA256；cases/提供逐题证据和原文。','- same_evidence_counterexample.json：HotpotQA/dev_6112完整同证据反例。','- all400_features.json、input_record_sha256.json：全部样本特征与3200条输入哈希。','- audit_validation.json：无新生成/检索、评分一致、输入未变及11类统计/方法学误判检查。','- ATTRIBUTION_AUDIT_BUNDLE.zip：报告、案例、JSON和标准库复算脚本；不含模型、索引或巨大请求数据库，均留服务器。','',
'复算使用现有记录：先运行prepare_attribution.py，再extend_attribution.py、write_semantic_review.py、render_attribution.py。后三者复用已记录判读；复算不是独立审阅，也不会生成新模型答案。','']
(BASE/'ATTRIBUTION_REPORT_ZH.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
fallacies={
 'coverage':'11/11 checked',
 'Simpson':'按四数据集与标注题型分列，避免把宏平均方向当成所有子组方向。',
 'Ecological':'40题分类仅针对该退步队列，不外推全部错误或未来请求。',
 'Selection_Berkson':'审阅队列按Original对/D错筛选；额外6题按F1损失大小有意选择，非随机总体样本。',
 'Collider':'按两个模型输出共同筛选会形成选择关联；重复句/早停与错误共现不用于估计因果风险。',
 'Base_rate':'判充分后答错不当作充分性判定误判率；二元答案及答案已在问题中的词面覆盖代理剔除。',
 'Regression_to_mean':'只描述既有固定题目，不以最坏题的后续恢复宣称总体改进。',
 'Survivorship':'所有400配对题及3200有效方法记录均保留；旧诊断版本与有效版本区分，原结果未覆盖。',
 'Look_elsewhere':'并列报告全部既有分支，未新增p值；不挑较好案例替代全部40题退步审阅。',
 'Forking_paths':'分类是在审阅过程中形成的探索性单助手判读，非预注册/盲审；进步对照用确定性规则。',
 'Causal':'不同控制器同时改变选句和停止，纯合并效应不可从总分唯一识别；类别不是可恢复因果题数。',
 'Reverse_causality':'未提出观察变量间反向因果结论；下一步仅建议受控验证。'}
status={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ANALYZED','paired_questions':400,'input_records_checked':3200,'input_source_records_unchanged':True,'recorded_scores_recomputed_and_matched':3200,'original_regressions_semantically_reviewed':40,'positive_contrasts_reviewed':4,'additional_F1_examples_reviewed':6,'same_evidence_counterexamples_reviewed':1,'reviewer':'single current assistant, not independent human or blinded review','new_generation_calls':0,'new_retrieval_calls':0,'new_gpu_work':False,'models_or_experiment_source_modified':False,'source_metadata_scope':'offline annotations only','input_record_tree_sha256':a['input_record_tree_sha256'],'statistical_fallacy_scan':fallacies}
write('audit_validation.json',status)
write('ATTRIBUTION_RESULTS.json',{'quantitative':a,'extra':e,'semantic_review':s,'validation':status,'same_evidence_counterexample':read(BASE/'same_evidence_counterexample.json')})
# Verify references, coverage and arithmetic without new experimental calls.
assert len(list(case_dir.glob('*.md')))==50
assert sum(p['correctness_cells'][k]['n'] for k in p['correctness_cells'])==400
assert abs(sum(q['correctness_cells'][k]['f1_delta_sum'] for k in q['correctness_cells'])-q['f1_delta_sum'])<1e-10
files=[p for p in BASE.rglob('*') if p.is_file() and p.suffix not in ('.zip','.sha256') and p.name!='audit_manifest.json']
file_manifest={str(p.relative_to(BASE)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in files};write('audit_manifest.json',{'files':file_manifest,'input_records_remain_in_original_run':True})
archive=BASE/'ATTRIBUTION_AUDIT_BUNDLE.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files+[BASE/'audit_manifest.json']:z.write(p,str(p.relative_to(BASE)))
digest=sha(archive);archive.with_suffix('.sha256').write_text(digest+'  '+archive.name+'\n')
with zipfile.ZipFile(archive) as z:
 for name,meta in file_manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==meta['sha256']
print(json.dumps({'report':str((BASE/'ATTRIBUTION_REPORT_ZH.md').resolve()),'bundle':str(archive.resolve()),'bundle_sha256':digest,'bundle_bytes':archive.stat().st_size,'verified_files':len(file_manifest),'primary_counts':s['primary_bins_Original_regressions'],'validation':status},ensure_ascii=False))
