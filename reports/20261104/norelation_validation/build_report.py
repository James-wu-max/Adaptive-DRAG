"""Render the completed offline results; never alter predictions or human fields."""
from pathlib import Path
import json

B = Path(__file__).resolve().parent
r = json.loads((B / 'analysis_results_v2.json').read_text(encoding='utf-8'))
p = r['paired']; ci = p['ci95_unadjusted_stratified_bootstrap']
ds = ('StrategyQA', 'HotpotQA', 'TriviaQA', '2wiki')
methods = ('Relation-D-NoGate', 'NoRelation')
lines = ['# NoRelation DEV400对照与门槛审计 v2', '',
'完成日期：2026-11-04（北京时间）。NoRelation400题实验、离线统计、全部400对工程核查及差异题AI复核已完成。用户已明确延期人审，真实人工确认 **0/30，不阻塞本轮交付**。', '',
'## 结论与下一轮候选', '',
'在用户原有“质量提升且降低token”的目标下，下一轮主候选改为 **NoGate**，NoRelation保留为较省token的对照。此前数值交付仅按成本暂选NoRelation；本次逐题AI复核发现，NoRelation的部分标签命中没有补齐证据链，并出现父系第二跳遗漏、目标疾病换向、同名来源串用等具体问题，因此暂不为额外9.97%的token节省放弃现有关系表示。此为下一轮的研究取舍建议，不是已证明NoGate质量显著优于NoRelation。', '',
'NoGate宏EM/F1点估计分别高0.50/1.06个百分点，95%配对区间均跨0，尚不能确定优势是否稳定；NoRelation也没有证明质量等效或非劣。两组仍保留9次回答。当前NoGate相对原Full的总token点比率约0.432（仅引用已有同批总量），已经保留较大节省，新增NoRelation的节省主要来自更短普通控制表示。', '',
'本轮不改任何已有方法，不修known_support、不加Adaptive、不运行TEST、不改变评分。暂不选择单点修订版：目前有多种候选问题，尚未通过受控修订验证其中一个的净效果。人审依用户要求延期，不能把AI复核填成人类确认。', '',
'## 逐数据集结果', '',
'两方法严格配对同一DEV400：StrategyQA、HotpotQA、TriviaQA、2wiki各100题。百分比为EM/F1；token为输入与输出之和，缓存命中同样计逻辑token。', '',
'| 数据集 | 方法 | n | EM % | F1 % | 总token | 平均token/题 | 输入token | 输出token | LLM调用 | 检索次数 |',
'|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for d in ds:
    for m in methods:
        g=r['groups'][m][d]
        lines.append(f"| {d} | {m} | {g['n']} | {100*g['em']:.2f} | {100*g['f1']:.2f} | {g['total_tokens']:,} | {g['total_tokens']/g['n']:,.2f} | {g['prompt_tokens']:,} | {g['completion_tokens']:,} | {g['llm_calls']:,} | {g['retrieval_calls']:,} |")
for m in methods:
    gs=[r['groups'][m][d] for d in ds]
    vals={k:sum(g[k] for g in gs) for k in ('n','total_tokens','prompt_tokens','completion_tokens','llm_calls','retrieval_calls')}
    lines.append(f"| 宏EM/F1；其他为总计 | {m} | 400 | {sum(g['em'] for g in gs)*25:.2f} | {sum(g['f1'] for g in gs)*25:.2f} | {vals['total_tokens']:,} | {vals['total_tokens']/400:,.2f} | {vals['prompt_tokens']:,} | {vals['completion_tokens']:,} | {vals['llm_calls']:,} | {vals['retrieval_calls']:,} |")
lines += ['', '## 配对统计（新增探索性比较）', '',
'统一方向：质量为 **NoGate−NoRelation**，成本为 **NoGate总token/NoRelation总token**。按StrategyQA/HotpotQA/TriviaQA/2wiki顺序，seed=20261030，分层配对bootstrap 10,000次，95%区间未校正。EM用精确单侧McNemar；F1和token用配对符号翻转10,000次。检验方向为NoGate质量更高/token更低。三个新增检验仅在本次探索性family3内作Holm校正，保留此前Holm6和NoGate对NoRet的探索性family3原结果。', '',
'| 指标 | 点估计 | 未校正95%配对区间 | 单侧原始p | 本次探索性Holm p |',
'|---|---:|---:|---:|---:|',
f"| 宏EM差（百分点） | {100*p['delta_macro_em']:+.2f} | [{100*ci['em_delta'][0]:.2f}, {100*ci['em_delta'][1]:.2f}] | {p['p_one_sided_unadjusted']['em']:.6f} | {p['p_holm_family3']['em']:.6f} |",
f"| 宏F1差（百分点） | {100*p['delta_macro_f1']:+.4f} | [{100*ci['f1_delta'][0]:.4f}, {100*ci['f1_delta'][1]:.4f}] | {p['p_one_sided_unadjusted']['f1']:.6f} | {p['p_holm_family3']['f1']:.6f} |",
f"| 总token比率 | {p['total_token_ratio']:.6f} | [{ci['token_ratio'][0]:.6f}, {ci['token_ratio'][1]:.6f}] | 1.000000 | 1.000000 |", '',
'NoGate相对NoRelation有14题由EM错变对、12题由对变错，净2题；这些是计分变化，不自动等同事实修复。相反方向看，NoRelation比NoGate节省9.967%的token；按比率区间倒数变换，节省区间约8.08%–11.85%。表中token的p=1只是在预定“NoGate更省”方向没有支持；比率区间整体大于1，清楚反映本批NoGate成本更高。质量不显著不代表等效；本轮DEV已被多次查看，仅作探索。', '',
'逐数据集点差：StrategyQA为EM/F1各+1.00个百分点；HotpotQA为+3.00/+4.16；TriviaQA为−2.00/−0.39；2wiki为0.00/−0.52。没有另对各数据集挑选显著性结论。', '',
'## 分阶段逻辑成本与新增物理费用', '',
'| 方法 | 阶段 | 调用 | 输入token | 输出token | 总token |',
'|---|---|---:|---:|---:|---:|']
for m in methods:
    for phase in ('control','answer'):
        v=r['phase_costs'][m][phase]
        lines.append(f"| {m} | {'控制' if phase=='control' else '原始回答'} | {v['calls']:,} | {v['prompt_tokens']:,} | {v['completion_tokens']:,} | {v['total_tokens']:,} |")
lines += ['',
'333,491 token差中，控制阶段占325,496（约97.6%），回答阶段占7,995。控制次数874对872几乎相同，主要节省来自控制输入/输出长度，而不是减少9次回答。', '',
f"NoRelation新增物理HTTP请求3,232次，已知usage为2,506,370 token，未知usage为0；其余1,240次逻辑调用命中本地生成缓存。新增物理检索319次。按每条供应商created时间换算北京时间以及既定官方高峰/空闲费率，新增API已知费用小计 **{r['new_NoRelation_physical_ledger']['known_fee_total_CNY']:.6f}元**。这是usage估算，不是供应商账单；本地E5/FAISS计算未定价。旧NoGate、旧失败调用、旧费用均不并入此数，本地缓存命中不重复收费。共享墙钟485.02秒不作为单方法部署速度结论。", '',
'| NoRelation新增物理阶段 | HTTP请求 | 已知token | 估算API费用（元） |',
'|---|---:|---:|---:|',
'| 控制 | 854 | 1,136,988 | 1.98126816 |',
'| 回答 | 2,378 | 1,369,382 | 2.85097920 |', '',
'控制阶段18次、回答阶段1222次逻辑调用为本地缓存命中，其中控制只可能复用本次相同普通控制输入，不复用旧关系控制响应。逐阶段物理账本见physical_cost_breakdown.json。', '',
'## 配置一致性与必要依赖变化', '',
'官方deepseek-flash、thinking disabled、temperature=0、seed=null，SDK隐藏重试0，HTTP并发8；E5/Wiki18，Dense Top20→局部词面/E5 RRF Top3；候选36句/每段12句；控制输入3800、回答输入4096；最多4控制/4检索，控制输出512且仅控制使用JSON Output；最终8句/900token；原始两辩手+裁判三轮共9次回答、各输出256，末轮裁判为预测。', '',
'NoRelation保留普通选句、充分性判断、target/slot缺口查询、pool/search及基础解析/指针/空包/预算守卫。移除need、paths、bind、cover、state、冻结关系计划、实体绑定、known_support、关系门槛及其程序依赖。因此控制提示/schema必须相应改变；回答提示和回答代码未改变。这是关系表示及其依赖的联合消融，不能把结果归因于单一字段。', '',
'| 检查项目 | 本轮记录与含义 |',
'|---|---|',
'| 源码、数据与旧结果 | 48份执行源码（42旧+6新）及406份参考/数据哈希均匹配；400对问题/ID/问题哈希一致，每数据集100题 |',
'| 原始回答与API参数 | 两组每题均9回答；模型、思考开关、输出上限、JSON作用范围逐调用核验 |',
'| 首轮候选 | 400/400题Dense Top20原始候选和实际可见句ID均相同；两组首轮共6635句；本轮两组所有控制均未触发输入候选裁剪 |',
'| 预算保护变化 | NoGate按覆盖关系组并保留无有效组时的整体保护回退；NoRelation用同一预算函数的独立句子模式，按pick顺序装入，不保关系组；预算删除时仍禁止接受充分。本批两组实际预算删除均为0 |',
'| 无进展变化 | NoGate允许绑定/known支持变化算作进展；NoRelation只按新增保留句ID重置。停止原因差异见下表，不能孤立归因于这一项 |',
'| 格式与基础守卫 | 两组控制JSON解析失败均0；基础守卫控制17对5；NoGate为空包11、超8句指针6，NoRelation为空包5；两组最终空包均2题，仍计分母 |',
'| 回答输出上限 | NoGate21次、NoRelation40次回答触达length；控制均0次。保留原上限，不因质量重试，原始输出可复查 |',
'| 托管模型与时差 | 新物理响应均deepseek-flash，fingerprint为bc19ba97cbe016479903222bb1578db6；相同指纹与temperature0不保证严格确定性 |',
'| 版本字段 | comparison_contract.protocol_sha256沿用基础协议，backend_amendment_sha256指向本轮NoRelation协议；launch_freeze同时固定两者，不把继承字段误认为本轮专属协议 |', '',
'| 停止原因 | NoGate题数 | NoRelation题数 |',
'|---|---:|---:|',
'| SUFFICIENT | 263 | 221 |',
'| NO_NEW_EVIDENCE | 38 | 73 |',
'| NO_NEW_QUERY | 60 | 84 |',
'| MAX_CONTROL_CALLS | 39 | 22 |', '',
'停止并不代表证据充分，记录中的模型自报充分也不是独立机制真值。生成缓存仅导入旧NoGate400使用过的确切请求；逻辑usage全计，控制提示不同不能复用关系控制响应。记录中含旧缓存供应商时间，NoGate逻辑响应时间为2026-11-02至11-03，NoRelation逻辑响应时间为11-02至11-04；新物理请求均为本次。时差和托管模型输出波动是因果解释限制。通用评估器的stop_baseline、dominated_by_NoRetDebate与joint_goal默认字段不适用于本对照，不作为结论。', '',
'## known_support状态契约核查', '',
'已对原始Relation-D400与NoGate400的全部控制日志离线回放。只有gate_active且模型enough=true、前置门槛失败，才有gate_veto；后置重组后的missing优先确定chosen_gap。必须先经过SUFFICIENT、解析失败、4控制、连续无进展等早停，实际到路由阶段后，`gate_veto and chosen_gap and known.get(chosen_gap)`才强制where=pool。显式where=pool和重组restored也可能独立导致池内重选。', '',
'D共有1049次控制：条件为真182次，其中58次先早停，真正执行并改变路由124次；另有23次显式pool、1次重组pool，共148次预期pool。NoGate874次控制中该强制执行为0，20次pool均来自模型显式请求。NoGate禁用gate，因此不能把它的无query解释为known_support强制。', '',
'真实日志例：2wiki/dev_10622第2控制从search被强制改为pool；第4控制虽然条件仍真，但MAX_CONTROL_CALLS先发生，不能记为实际强制。HotpotQA/dev_4181第3控制由重组转pool，非gate_veto强制。NoGate的2wiki/dev_21第3控制是显式pool。`known`只缓存声称的支持指针，不保证语义正确。', '',
'本轮仅记录建议：未来若修订，优先区分“历史有指针”与“当前保留证据真正支持”，再评估是否应强制pool；尚未证明统一移除该路由会更好，本轮没有实施。完整逐控制结果见state_contract_checks.json。', '',
'## 真实人工终审与案例', '',
'用户最新明确要求先不做人审，由助手逐题核查并完成统计。gate_audit_human_reviewed.csv保持原30题AI初审与抽样依据，human_confirmed均false、审阅者/时间/人工分类/依据为空；该文件保留待确认标记，但人审已延期，不再作为本轮交付条件。新增gate_audit_ai_reviewed.csv单列30题AI二次复核，未冒充人类或独立盲审。', '',
'原样本由5题D/NoGate评分变化的全量题，加上87题“评分未变但成本增加”中的固定随机25题组成，seed=20261103。对照首次干预前的原句、触发关系与最终增删证据，AI二次复核仍为有效修复3（含1题部分修复）、正确否决未修复9、错误否决16、观察到损害1、非否决重组1。有效修复限证据改善，不等于新增计分正确；错误否决可仅针对触发边，不能宣称整题其他缺口也已充分。定向样本未经真人终审，不能估计400题总体比例。', '',
'优先5题材料在human_review_priority5.md，完整原句、前后证据和AI意见分别列出：', '',
'| ID | AI初审需人核对的重点（非人类结论） |',
'|---|---|',
'| dev_10150 | Italy与Italy (the Kingdom of Naples)；是否只是特异性/祖先信息差异，而非父亲国家事实修复 |',
'| dev_6759 | Queen Mathilde与Queen Paola；答案事实改善，但是否仍缺Philippe–Mathilde配偶原句 |',
'| dev_7100 | singer与singer (musician)；计分改变是否主要来自措辞 |',
'| dev_3498 | Italy与Kingdom of Italy；新增Dodecanese支持是否只部分修复，且时间/其他关系仍缺失 |',
'| dev_8548 | Daisy Outdoor Products与附加(Daisy)；是否仅表述改变引起F1变化 |', '',
'新增NoRelation对照中的日志例也提示“计分变化≠事实变化”：HotpotQA/dev_1627两者同为Yes，NoGate附加both airports are in the United States导致既有精确评分失分，NoRelation仅输出Yes得分；不修改既有规范化。StrategyQA/train_1416两者都保留Cable-Satellite原句，NoGate另有通信卫星/轨道原句却答No，NoRelation答Yes；更多关系证据仍不保证正确回答。StrategyQA/train_926两者都有Cadet Lieutenant相关句，但NoGate答Yes、NoRelation答No；需区分选句与回答解释，不能凭EM净增称为关系链修复。以上均为AI日志诊断，未充作人类终审。', '',
'## 文件、run_id与复现', '',
'- 新run_id：experiments/norelation_dev400_20261104/norelation_records。原始记录：records/NoRelation/{dataset}_{id}.json；每条保存messages、原始输出、供应商模型/指纹/id/created/usage、本地缓存标志、检索Top20及证据/控制轨迹。',
'- 只读NoGate run_id：experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400；记录在records/Relation-D-NoGate/。逐题CSV含两端绝对日志路径和SHA256。',
f"- 启动冻结SHA256：{r['freeze_sha256']}。源码在norelation_records/source/；协议与冻结、CPU、状态契约和离线脚本位于norelation_records/provenance/。",
f"- 旧Holm6结果SHA256：{r['old_Holm6_result_sha256']}，与冻结值一致；原六项校正值和此前探索性三项均未改变。",
'- nogate_vs_norelation.csv：400题、60列，含预测/EM/F1/分阶段usage/差值/候选/预算变化/日志哈希；analysis_results_v2.json保存精确统计、成本和工程检查。',
'- gate_audit_human_reviewed.csv：30题AI记录与独立人工确认列；human_review_priority5.md为优先材料。人工确认可后续增补，不作为模型输入，不重跑预测或评分。',
'- norelation_records/为本地原始记录及源码目录；norelation_records.zip为同内容传输包；逐文件norelation_records_sha256.json和delivery_sha256.json用于本地/服务器核验。无API密钥、凭据、模型权重或完整语料。', '',
'服务器项目根：/public/home/25wumingwei/ADRAG/Adaptive DRAG。服务器报告：reports/20261104/norelation_validation/；本地报告：D:/Codex/server-10.10.100.99/reports/20261104/norelation_validation/。', '',
'实验、离线数值与本轮AI逐题核查交付完成；真实人工终审按用户要求延期，不阻塞交付。未运行NoRelation TEST、额外消融或独立AUDIT，不报告其指标。', '',
'## 本次400对核查与56道预测差异题AI复核', '',
'norelation_pair_checks.csv保留全部400题：重新调用冻结的原有答案抽取与评分函数，核对原始记录哈希、问题/ID、逐调用usage与分阶段求和、9次回答/三角色三轮、API参数与JSON作用范围、输入/输出上限、可见句指针、8句/900token、原句SHA256与检索文档char_span。400对均通过，没有改预测或规范化。初次检查曾将原始pred与抽取后的prediction直接相比而误报句尾句点差异；按同一冻结extract_answer核查后通过，不是数据修复。', '',
'两方法实际共有1222个生成请求key，其响应文本没有同key异输出；124题最终句子文本集合相同。相同文本集合仍可能有重复段、顺序、文档编号或实际回答输入差异，所以不能把相同集合下的不同答案直接归为同请求模型随机波动。例dev_2810去掉一个重复父亲段后Doc3变Doc2，实际prompt已经不同。', '',
'56题最终预测不同，全部逐题对照最终原句并记录于norelation_ai_review.csv和AI_case_review.md。其中40题EM/F1改变：22题计分差主要由表述/别名引起，17题涉及内容或范围变化，1题有问题/标签粒度歧义；另外16题预测不同但EM/F1相同，分别为10题表述/别名、6题内容/范围。其余344题预测相同，完成工程核查，未声称对它们完成独立语义真值审定。两套30题门槛审计与56题新对照存在重叠ID，不能相加当作86个独立样本。', '',
'在26题EM有变化的题中，表述主导类为NoGate得分领先5题、NoRelation领先7题；内容/范围类为NoGate领先9题、NoRelation领先5题。这只是AI诊断分类，不是新的“语义EM”、重评分或检验，不修改宏EM/F1与原Holm口径。', '',
'可定位的证据差异：dev_1941的Lester Ben Binion全名、dev_11700的John II父Albert II、dev_3494的站立高压腿部Varicose veins原句均在NoGate最终包中而NoRelation未保留。反向也有改善：dev_1101和dev_154的NoRelation换成正确同名实体，虽然表述长短使EM/F1没有对应反映；dev_4121依已有Leroy Sané—Manchester City原句改对球队，但gold仅Premier League club，双方仍为0分。', '',
'必须保留的限制：dev_5746的Gloucester来自同名足球运动员Dave Bird而非已证实节目创作者；dev_11904只换到目标Margaret与其母亲，仍缺外祖母第二跳；dev_982补丈夫Floris III但没有Sophia母亲原句；dev_7517把Barnsley所属区行政中心当县行政中心，均不能仅因命中gold称作完整事实修复。', '',
'问题/标签疑点也逐题记录：dev_5801题问生平任一年但gold是1599–1641区间；dev_4971原句直接称Mutnofret为Thutmose II之母，而gold是Hatshepsut；dev_3498的1942限定与保留语料的Ethiopia1936–1941/1942主权信息冲突。它们仅列为诊断疑点，未改标签、分母或评分，也没有声称已外部裁决全部事实。', '',
'审核性质：单AI助手、非盲、复用既有日志；非人类确认、非独立双人审阅。Verification Status: ANALYZED（离线核对，不是重跑托管模型的独立复现）。所有新增分类只用于诊断，不能替代预先定义的质量指标。统计解释检查覆盖11/11项，见statistical_interpretation_checks.json；本轮人审延期状态见review_amendment_20261104.md。']
(B / 'analysis_report_v2.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
(B / 'human_review_simple.md').write_text('''# 你需要输入什么

用户已要求本轮延期人审，无需现在填写。下面仅保留为将来审阅参考，当前交付不等待这些输入。

不用写代码，也不用计算分数。你只需看每题两种方法的答案和证据原句，给出自己的判断。

先看 [优先5题材料](human_review_priority5.md)，按题回复即可：

`题目ID｜事实改对了 / 只是换说法 / 证据不足｜一句理由`

如果发现AI判断不对，直接写你的看法；不要求同意AI。
拿不准就写“证据不足”，无需猜测。可以一次只回复一题。

仅作格式示例（不是任何真实题目的结论）：

`题目ID｜只是换说法｜两个答案都指同一个人，括号只是补充说明。`

收到你的逐题判断后，我会代填CSV中的人工确认列；在这之前全部保留“待人工确认”。你不必操作CSV。统计实验已继续完成，不受人审进度影响。
''', encoding='utf-8')
print('Wrote analysis_report_v2.md and human_review_simple.md; human CSV untouched.')
