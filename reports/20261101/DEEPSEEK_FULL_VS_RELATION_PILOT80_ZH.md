## Material Passport

- Origin Skill: experiment-agent（academic-research-suite）
- Origin Mode: run / offline comparison
- Origin Date: 2026-11-01T23:59:46+08:00
- Verification Status: ANALYZED（运行、源码、调用与API usage已核验；没有独立TEST结果）
- Version Label: deepseek_matched_v1_20261101

# 原始DRAG结构与Relation-D：DeepSeek API配对结果

**已完成两组160/160条完整问答，错误0、未知usage 0、退出0。两组全部LLM角色均使用官方DeepSeek-Flash。**

相对原始DRAG结构，Relation-D总逻辑token降低 **53.45%**，宏F1从 **71.76%提高至72.25%（+0.49个百分点）**，宏EM从 **63.75%降至62.50%（−1.25个百分点，少答对1题）**。有明显token成本优势，但尚未实现EM/F1同时上升的严格联合目标。

本轮全部API生成（含两次健康检查和格式联调）按实际usage及当天官方空闲价估算 **¥1.8083，约1.81元**；其中PILOT80主体约¥1.6040。这是公开价表估算，不是账户扣费回执，实际账单为准。

## 1. 比较范围

用户选择与上一轮Llama相同的PILOT80：StrategyQA、HotpotQA、TriviaQA、2wiki各20题，每方法80题。只比较DRAG-Full与Relation-D；NoRet/NoGate没有在本轮重跑。DEV400、TEST800及其消融/审计均未运行。

“原始DRAG结构”指本项目已经核对的冻结Original实现，替换LLM为DeepSeek；不是复现论文原模型、原测试规模或论文官方指标。共同评测采用冻结的本项目答案提取与EM/F1脚本。PILOT来自反复使用的DEV400，是开发性比较，不是独立未见测试。

| 方法 | n | 宏EM | 宏F1 | 全部逻辑token | 每题平均token |
|---|---:|---:|---:|---:|---:|
| 原始DRAG结构 | 80 | 63.75% | 71.76% | 1,492,770 | 18,659.62 |
| Relation-D | 80 | 62.50% | 72.25% | 694,864 | 8,685.80 |

原始DRAG严格EM正确51/80，Relation-D为50/80；配对看Relation-D新增正确3题、丢失正确4题。token比率按同批总token之比计算，为0.465486，不取每题比率或数据集比率的简单平均。

## 2. 模型、方法与生成契约

- 官方接口https://api.deepseek.com，实际请求model=deepseek-flash；显式thinking.type=disabled、temperature0，不启用Search/Fetch/tools。
- 本次所有逻辑生成调用的response.model均为deepseek-flash，system_fingerprint均为`bc19ba97cbe016479903222bb1578db6`。这记录了实际服务端身份，但不能强制固定不可变权重版本。文档标示版本为DeepSeek-V4.1-Flash-1017。
- API没有已文档化的模型seed，本次不发送seed；model_seed记录null。样本/统计seed保持20261030，temperature0不保证托管服务跨请求完全确定。
- 两组保留冻结Original的两辩手+裁判三轮、9次回答、原始角色信息不对称，最终取第三轮裁判。回答输出上限256，不早停、不挑轮次、不单独修复某方法答案格式。
- Full保留原始检索辩论，最多3轮，每查询Dense Top3，控制输出256。
- Relation-D保持当前v2关系提示、需求/路径、指针/绑定、合并控制和实际保留证据门槛；稳定Top20候选/RRF到Top3，最多4控制/4检索、全局8句/900token，控制输出512。
- Relation-D控制使用官方response_format=json_object，其余调用保持原始文本模式。该API不提供本地vLLM相同的完整JSON-schema约束，所以不能将本轮与Llama约束解码视为只换模型的严格消融；本轮两方法仍是同一API后端内的受控比较。
- E5-base-v2、完整Wiki18、稳定排序、角色保持的输入处理不变。用官方DeepSeek词表估计并保守留余量，以API usage为实际计数；控制输入3800、其他输入4096。不能把DeepSeek token和Llama token当统一计算单位。

## 3. 逐数据集结果

总token为每行20题全部调用累计，输入/输出两列为每题累计均值；单次输入上限与每题多次调用累计不同。

| 数据集 | 方法 | n | EM | F1 | 总逻辑token | 每题token | 每题输入 | 每题输出 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| StrategyQA | 原始DRAG结构 | 20 | 80.00% | 80.00% | 426,653 | 21,332.65 | 20,114.95 | 1,217.70 |
| StrategyQA | Relation-D | 20 | 80.00% | 80.00% | 186,676 | 9,333.80 | 8,556.15 | 777.65 |
| HotpotQA | 原始DRAG结构 | 20 | 45.00% | 59.09% | 348,394 | 17,419.70 | 16,222.20 | 1,197.50 |
| HotpotQA | Relation-D | 20 | 50.00% | 70.36% | 164,549 | 8,227.45 | 7,412.75 | 814.70 |
| TriviaQA | 原始DRAG结构 | 20 | 70.00% | 80.00% | 312,952 | 15,647.60 | 14,470.10 | 1,177.50 |
| TriviaQA | Relation-D | 20 | 75.00% | 81.67% | 155,160 | 7,758.00 | 6,965.40 | 792.60 |
| 2wiki | 原始DRAG结构 | 20 | 60.00% | 67.94% | 404,771 | 20,238.55 | 18,903.15 | 1,335.40 |
| 2wiki | Relation-D | 20 | 45.00% | 56.96% | 188,479 | 9,423.95 | 8,484.45 | 939.50 |

StrategyQA质量点估计持平；HotpotQA和TriviaQA的EM/F1均提高；2wiki的严格EM下降15个百分点、F1下降约10.98个百分点，主导宏EM净下降。各数据集都展示，未挑选有利子集或逐数据集换预算。

## 4. 成本节省来自哪里

| 方法 | 检索控制输入 | 检索控制输出 | 回答输入 | 回答输出 | 控制调用 | 回答调用 |
|---|---:|---:|---:|---:|---:|---:|
| 原始DRAG结构 | 552,847 | 43,543 | 841,361 | 55,019 | 531 | 720 |
| Relation-D | 312,512 | 18,116 | 315,863 | 48,373 | 198 | 720 |

Full控制为两代理及裁判的原始检索辩论；Relation-D为单次合并控制，不另发独立Judge请求。两组均为720次回答，完整160题共1,440次回答，未靠省略辩论降本。

Full控制共596,390 token，Relation-D为330,628，少265,762；Full回答共896,380 token，Relation-D为364,236，少532,144。两项合计少 **797,906 token**。回答输入压缩贡献更大，控制合并/减少调用也有贡献。

Full共有531次检索控制（177轮裁判），Relation-D为198次。原始检索裁判177次输出均为合法代理名：136次Opponent Agent 0、41次Proponent Agent 0；与源码分支匹配，未发现旧D那类字段接口故障。不能将优势归因于基线接口失效。

## 5. 严格指标与答案表述：7个不同案例全部保留

以下涵盖全部7个EM不同配对，按评分结果选择，不是随机审计；先按问题写明关键关系，再查看实际保留证据。由单助手非盲复核，无双标，不用来改主分数或估计全体80题语义正确率。

6对答案在常见语义上的核心结论基本相同，但额外解释、地点限定或TV/television缩写影响了固定严格评分；另1对有明确事实差异。不能因此只给新方法扩别名或重评分，也不能把全部F1变化都归因于这7例：其他EM相同但F1不同的题目未在此逐一语义审计。

| 数据集/ID | Full预测 | Relation-D预测 | 诊断 |
|---|---|---|---|
| TriviaQA/dev_1798 | Emma, Lady Hamilton (born Amy/Emy Lyon) | Emma, Lady Hamilton | Full加上born Amy/Emy Lyon的括注，D给出Emma, Lady Hamilton；核心人物相同，严格EM/F1因附加词不同。D所选洗礼句存在1761/1765文字差异，不能据得分直接宣称全部限定得到验证。 |
| 2wiki/dev_8782 | Yes | Yes, both directors are from India | Full为Yes，D为Yes, both directors are from India，核心布尔结论相同，严格2wiki评分按完整字符串。D包保留两部电影的导演，但国籍句属于Ram，未支撑Kamal和Ashok Pati；路径还把两侧链写成替代OR，比较需求不完整。 |
| 2wiki/dev_6819 | Burhanpur | Burhanpur, Deccan (present-day Madhya Pradesh) | D链条正确保留Murad Bakhsh—Mumtaz Mahal—Burhanpur；D答案附加Deccan/现今Madhya Pradesh，Full只答Burhanpur。主要是答案粒度/附加限定造成严格EM和F1差异。 |
| HotpotQA/dev_5634 | Yes, Splash (1984) was released before Tangled (2010) | Yes | Full为带1984/2010解释的Yes，D只答Yes；同一布尔结论。D证据覆盖两片年份，但充分性来自规划不确定回退。 |
| HotpotQA/dev_556 | No, they are not in the same family | No | Full为No, they are not in the same family，D为No；语义均否。实际两植物科名Urticaceae/Cucurbitaceae都保留，但计划将两侧视为OR路径，不能把门槛程序通过当需求分解正确。 |
| 2wiki/dev_982 | Sophia of Rheineck | Joan de Meschines | 应建立Ada—配偶—配偶母亲关系。D冻结计划却是Ada—mother及其逆关系，检索围绕自身家族展开，最后答Joan de Meschines而非Sophia of Rheineck；Joan不在最终证据包中。 |
| HotpotQA/dev_3845 | a television series | a TV series | D的TV series与Full的television series是通常同义表述，严格别名表未展开TV。D包有2004电影直接基于2000电视剧的原句，也混入无关1958同名歌曲。 |

最明确的关系问题是Ada的mother-in-law：Relation-D把要求规划为“mother”和其逆关系，没有建立配偶—配偶母亲桥接，最终答Joan de Meschines，固定gold为Sophia of Rheineck。JSON合法、实体词面在问题中，也不能保证需求分解正确。

另两类风险仍在：国籍比较题的两侧链被写成OR路径，且额外国籍句属于不相关Ram；植物科比较也用了单侧OR路径，尽管实际两科事实都保留、最终核心否定结论正确。不能把最终答案或程序充分标记直接当作证据关系完整的证明。

## 6. 工程完整性与机制状态

73项CPU检查、实际普通/JSON API健康检查通过。FORMAT20为20/20、端到端FORMAT8为两组16/16，随后完成PILOT160/160。三个阶段全部ID/问题/哈希、源码快照、调用参数、token求和与预算核验通过。

请求缓存是新目录和新run_namespace，逐请求重算缓存键与记录一致；未使用旧DeepSeek或Llama生成结果，也没有复制旧方法记录。只允许相同E5/索引/查询/TopK的旧检索缓存。本轮内部相同完整请求可共享，缓存命中仍计全部逻辑token。

所有调用都显式关闭思考、模型一致、无工具调用；JSON只作用于Relation-D控制，所有回答及Full控制无JSON约束。API实际prompt_tokens比含保守余量的估计低56—108 token，未超3800/4096；本次两组无输入截断。

输出达到上限的次数：Full检索辩论3、Full回答9；Relation-D控制0、回答4。共同输出策略保留，不隐藏截断。Relation-D没有解析失败、没有空最终证据包、没有非法指针/预算删句被接受为充分。

Relation-D规划不确定11/80；42题最终标充分，其中34由激活门槛接受、8来自规划不确定后基础回退。控制198次，门槛否决58次，确定性重组成功0次。最终证据包平均172.5 token、最大408，远未达到900上限。本轮未做NoGate消融，不能孤立主张58次否决各自改善了答案。

## 7. 配对统计与限制

按数据集分层、问题配对bootstrap 10,000次，seed20261030；EM为单侧精确McNemar，F1/token为配对符号翻转。预定方向为质量提高、token降低；三个检验作为一个Holm family。区间未作多重校正。

| 指标（D−Full或D/Full） | 点估计 | 未校正95%区间 | 单侧原始p | Holm p |
|---|---:|---:|---:|---:|
| Δ宏EM(pp) | -1.2500 | [-7.5000, +5.0000] | 0.773438 | 0.848315 |
| Δ宏F1(pp) | +0.4896 | [-4.2522, +4.9735] | 0.424158 | 0.848315 |
| 总token比率 | +0.4655 | [+0.4327, +0.5043] | 0.000100 | 0.000300 |

EM/F1区间均跨0，无法据本批证明稳定质量提升或等效；“未显著下降”也不能证明无损。token下降方向证据更强，但token检验针对任何下降，不是正式的总体20%降幅检验。PILOT是重复开发样本，以上均为探索性结果，不能替代独立TEST。

本轮不存在NoRet/NoGate同批数据。公开分析JSON将通用评估器的NoRet支配默认False改为null/未评估，仅修正缺失对照的元数据，EM/F1/token未变。配对统计沿用冻结paired_test，仅把NumPy标量转普通标量序列化；重复计算输出SHA256一致。

## 8. API实际新增请求与费用估算

全部请求均处于2026-11-01星期日，官方规定为空闲时段。每百万token：输入缓存命中¥0.02、未命中¥1、输出¥4；本轮未调用额外收费Search/Fetch。

| 阶段 | 全部逻辑token | 物理新增生成请求 | 物理新增token | 费用估算 |
|---|---:|---:|---:|---:|
| deepseek_v1_format512 | 90,305 | 50 | 82,098 | ¥0.078650 |
| deepseek_v1_format8 | 208,660 | 187 | 175,446 | ¥0.125526 |
| deepseek_v1_pilot80 | 2,187,634 | 2066 | 2,146,868 | ¥1.604005 |
| 两次健康检查 | 62 | 2 | 62 | ¥0.000080 |

含健康检查共 **2,305次新增生成HTTP请求、2,404,474新增token**。其中输入供应商缓存命中1,147,220、未命中1,081,233、输出176,021，费用合计约 **¥1.808261（1.81元）**。本地请求缓存命中不再发送HTTP，供应商上下文缓存命中仍有usage并按价表计费。

本轮正式阶段全部逻辑token为2,486,599，另有62健康检查token。逻辑成本包含本地命中，实际费用仅按物理发送且收到usage的请求计算，不能将两者混作账单。未知usage和缓存分区缺失均为0。

费用基于API usage和公开价表估算，账户优惠/最终账单可能不同；不是钱包扣费回执。不含未计量的本地E5/FAISS、CPU/GPU、电力成本，不能写成全部计算免费。PILOT成批耗时约342.8秒，含并发和缓存，不当作单方法时延，也不与旧Llama四组320条总时间直接比。

## 9. 结论与交付范围

**在这批开发样本上，Relation-D体现了明显token优势；宏F1小幅增加、宏EM少1题，严格联合目标未完全达成。** 结果受答案表述敏感性和复杂关系规划错误共同影响，不能仅靠更换模型就宣称问题解决。

本次按用户选择只完成PILOT80两方法对比，没有自动扩大到DEV400/TEST，也没有新增方法/预算搜索或修改评分。若另开后续研究，可先统一预先冻结的全方法答案规范化和关键关系需求检查；本轮不实施后验改分。

报告、必要JSON、原始196条阶段记录（20+16+160）、逐次API参数/输出/usage、样本/离线PILOT标签、契约和冻结源码包保存在服务器及本地reports/20261101。旧Llama及10月30日DeepSeek诊断完整保留，未合并本轮统计。

主文件DEEPSEEK_FULL_VS_RELATION_PILOT80_ZH.md；完整包DEEPSEEK_PAIR80_RESULT_BUNDLE.zip；SHA256清单DEEPSEEK_PAIR80_SHA256.json。请求SQLite留在服务器，包内有完整调用日志但不含Key、.env或未开放测试标签。

## 官方资料

- [模型与价格](https://api-docs.deepseek.com/zh-cn/quick_start/pricing)
- [Chat Completion参数](https://api-docs.deepseek.com/api/create-chat-completion)
- [JSON Output及其限制](https://api-docs.deepseek.com/guides/json_mode)

本地已保存本次抓取文本、UTC时间和内容哈希；价格以2026-11-01抓取版本为依据。
