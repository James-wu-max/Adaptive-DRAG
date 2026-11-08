# Llama：HotpotQA与2wiki各500题抽样验证

完成日期：2026-11-05（北京时间）。正式1000题、三方法3000条记录全部完成；队列与离线分析退出码均为0。此前31,108题全量DeepSeek提案未启动，已取消。本轮没有其他数据集或外部模型API调用。

## 结论与取舍

NoRelation相对DRAG-Full节省13.6585%逻辑token（总量比0.8634，未校正95%CI [0.8451, 0.8817]），EM增加0.30个百分点，F1下降0.4115个百分点；两项质量检验Holm6校正p均为1。质量提升未证实，token比区间上限也超过预设0.80，故本轮联合准入不通过。

相对DRAG-NoRetDebate，NoRelation的EM增加2.70个百分点、F1增加1.9108个百分点，但Holm6校正p分别为0.1756、0.4254；token增加35.9737%（总量比1.3597，95%CI [1.3436, 1.3763]）。这些点估计不能写成已证明的质量收益。本轮保留NoRelation为工程候选，不据此定版为质量领先方案，也不宣称与Full等效或非劣。

## 样本、暴露与冻结条件

| 数据集 | 项目有标签来源 | 原文件题数 | 历史已见排除 | 可选池 | 正式抽样 |
| --- | --- | --- | --- | --- | --- |
| HotpotQA | 转换后的dev.jsonl | 7405 | 1227 | 6178 | 500 |
| 2wiki | 转换后的dev.jsonl | 12576 | 1210 | 11366 | 500 |

正式1000题均为冻结时记录范围内未见，已见部分为0题。排除历史各后端的DEV/TEST/HOLDOUT1600、诊断、清单、代码题目及可恢复生成缓存，并筛除近重复。不是官方测试或保证预训练未见；未记录的外部/人工暴露仍无法排除。近重复贪心筛查也不是所有可行联合子集上的均匀抽样。抽样seed20261105，执行洗牌seed20261106；没有按标签、难度或输出选题，运行期间未读正式质量分数或据其停跑。

原论文4.1节每集随机500仅作为规模参考：https://arxiv.org/html/2505.18581v1 。当前转换数据、权重、样本及后端适配不构成原论文完整复现。

三方法共用本地Llama-3.1-8B-Instruct、FP16、temperature0、top_p1、seed2024、共同回答输入4096/输出256，固定三轮9次回答。vLLM0.6.6.post1、torch2.5.1+cu121、transformers4.57.6、outlines0.1.11；max_model_len4352、max_num_seqs16、max_num_batched_tokens8192、GPUutil0.70、eager/prefix cache、16任务worker，运行时CPU threads8。同E5/Wiki18资产身份见comparison_contract.json。

Full/NoRet保留原DenseTop3文档输入；Full最多4次检索和9次检索辩论调用，NoRet一次检索且无控制LLM。NoRelation保持Top20局部词面/E5 RRF→Top3、4控制/4检索、8句/900个Llama tokens、控制3800/512，仅普通pick/enough/gap控制使用outlines JSON schema，回答与Full检索辩论无约束。该控制适配与旧DeepSeek JSONOutput契约存在差异；本轮不合并旧后端指标，也不套用旧60.83%节省率。

| 冻结材料 | SHA256 |
| --- | --- |
| sampled_validation_protocol.md | 5ebaad7c0f7bcb12cdb5f9782af0d2c85b79368ccfd8b50491991a8d2844bd6d |
| launch_freeze.json（56文件） | 4f967a4a57f337d5124cd001f0fc8bb8e8faf033be3e6228d9687d18da76f4e9 |
| sample_manifest.json | a79fa3119e494ab5c24d7a745ed313d04f1e17a0077cefef0a2828736837bcab |
| sampled_questions.jsonl | dff1789abe87fd91a9f43e461cf3d38daf9c7e222f5dd7d1f45957e6ec306c3c |
| sampled_labels.jsonl（仅事后离线评分） | 7124364c7bfd416eb142b36e02fc11737b1b088f41d0b06612ebc8d7171045db |
| 冻结NoRelation核心 | f5ad5f5874a6e6e8ff9930a624596f41e7be41ad1079c31a4941df8226658315 |

启动前26项CPU检查通过，最后环境守卫编辑后的9项新检查重跑通过；新Python文件在服务器Python3.10编译，真实Llama tokenizer/outlines处理器CPU检查通过。48个继承文件和8个新文件在正式运行中保持冻结。

## 逐数据集与宏指标

| 范围 | 方法 | 题数 | EM % | F1 % | 逻辑总token | 平均token/题 |
| --- | --- | --- | --- | --- | --- | --- |
| HotpotQA | NoRelation | 500 | 37.60 | 46.6420 | 5,011,146 | 10,022.292 |
| HotpotQA | DRAG-Full | 500 | 35.80 | 46.1059 | 5,720,890 | 11,441.780 |
| HotpotQA | DRAG-NoRetDebate | 500 | 34.20 | 44.5869 | 3,720,498 | 7,440.996 |
| 2wiki | NoRelation | 500 | 31.60 | 39.8767 | 5,311,916 | 10,623.832 |
| 2wiki | DRAG-Full | 500 | 32.80 | 41.2358 | 6,235,189 | 12,470.378 |
| 2wiki | DRAG-NoRetDebate | 500 | 29.60 | 38.1103 | 3,871,459 | 7,742.918 |
| 宏平均/总量 | NoRelation | 1000 | 34.60 | 43.2594 | 10,323,062 | 10,323.062 |
| 宏平均/总量 | DRAG-Full | 1000 | 34.30 | 43.6709 | 11,956,079 | 11,956.079 |
| 宏平均/总量 | DRAG-NoRetDebate | 1000 | 31.90 | 41.3486 | 7,591,957 | 7,591.957 |

宏EM/F1对两数据集等权；各500题时与1000题总体均值一致。token总量相加、比率取总和之比，不平均逐题比率。九次回答均计入成本，包含本次内部缓存复用的逻辑usage。
预测采用冻结extract_answer；两集均以冻结answer_scores的HotpotQA归一化口径，对离线golden_answers计算EM/F1，不冒称独立运行了各数据集的官方评测程序。

## 预设配对统计

两比较NoRelation−Full、NoRelation−NoRet，各EM/F1/token三个双侧检验，唯一新Holm6、alpha0.05。EM精确McNemar；F1/token配对符号翻转10000次；冻结paired_test正反单侧p取min(1, 2min(p正,p反))，seed20261030。按数据集分层配对bootstrap10000次给未校正95%CI，同seed。表中质量差单位为百分点，token为NoRelation/对照总量比。

| 宏比较 | 指标 | 点估计 | 未校正95%CI | 原始双侧p | Holm6 p |
| --- | --- | --- | --- | --- | --- |
| NoRelation − DRAG-Full | EM | 0.3000 | [-2.2000, 3.0000] | 0.87988511 | 1 |
| NoRelation − DRAG-Full | F1 | -0.4115 | [-2.9505, 2.1469] | 0.74972503 | 1 |
| NoRelation − DRAG-Full | token比 | 0.8634 | [0.8451, 0.8817] | 0.00019998 | 0.00119988 |
| NoRelation − DRAG-NoRetDebate | EM | 2.7000 | [0.2000, 5.2000] | 0.043902385 | 0.17560954 |
| NoRelation − DRAG-NoRetDebate | F1 | 1.9108 | [-0.5807, 4.3921] | 0.14178582 | 0.42535746 |
| NoRelation − DRAG-NoRetDebate | token比 | 1.3597 | [1.3436, 1.3763] | 0.00019998 | 0.00119988 |

| 描述性比较 | 数据集 | EM差及95%CI（百分点） | F1差及95%CI（百分点） | token比及95%CI |
| --- | --- | --- | --- | --- |
| NoRelation − DRAG-Full | HotpotQA | +1.80 [-1.6000, 5.2000] | +0.5362 [-2.8253, 3.9362] | 0.8759 [0.8519, 0.8999] |
| NoRelation − DRAG-Full | 2wiki | -1.20 [-5.0000, 2.6000] | -1.3591 [-5.2377, 2.4596] | 0.8519 [0.8240, 0.8797] |
| NoRelation − DRAG-NoRetDebate | HotpotQA | +3.40 [0.0000, 6.8050] | +2.0551 [-1.3003, 5.5345] | 1.3469 [1.3241, 1.3704] |
| NoRelation − DRAG-NoRetDebate | 2wiki | +2.00 [-1.6000, 5.6000] | +1.7665 [-1.9399, 5.3975] | 1.3721 [1.3491, 1.3954] |

逐数据集区间仅作描述，没有另挑子集显著性。NoRet比较EM的未校正区间虽未跨0，仍须服从预设Holm6结论；质量均未通过校正。样本500条不保证显著，不显著不证明等效；本轮未预设非劣界限。

## 逻辑调用、物理生成与墙钟

| 方法 | 阶段 | 逻辑调用 | 输入token | 输出token | 总token |
| --- | --- | --- | --- | --- | --- |
| NoRelation | norelation_controller | 3,204 | 4,636,394 | 106,621 | 4,743,015 |
| NoRelation | response | 9,000 | 4,719,091 | 860,956 | 5,580,047 |
| DRAG-Full | retrieval_debate | 4,428 | 3,555,290 | 428,537 | 3,983,827 |
| DRAG-Full | response | 9,000 | 7,127,476 | 844,776 | 7,972,252 |
| DRAG-NoRetDebate | response | 9,000 | 6,738,932 | 853,025 | 7,591,957 |

| 方法 | 逻辑LLM总调用 | 逻辑检索调用 |
| --- | --- | --- |
| NoRelation | 12204 | 3163 |
| DRAG-Full | 13428 | 1569 |
| DRAG-NoRetDebate | 9000 | 1000 |

NoRelation控制阶段为4,743,015 token，高于Full检索辩论的3,983,827；其相对Full的净节省主要来自回答阶段输入压缩。该阶段分解不构成单独因果消融。

| 阶段 | 物理成功生成调用 | 物理已知输入token | 物理已知输出token | 物理已知总token | 物理检索查询 |
| --- | --- | --- | --- | --- | --- |
| FORMAT4（不计正式质量） | 108 | 85589 | 9974 | 95563 | 22 |
| 正式1000题 | 26960 | 22004632 | 2374015 | 24378647 | 4674 |

独立空缓存namespace llama_norelation_500x2_v1_20261105，无旧生成或方法记录导入；仅本次完全相同请求共享。正式逻辑token合计29,871,098，物理成功token24,378,647；物理请求按唯一key核验，与运行汇总一致。未知用量为0；若未知存在应保留None，不能当0。模型初始化计算不包含在生成token内。

| 阶段 | 秒 | 小时 |
| --- | --- | --- |
| 本地模型/检索运行时初始化 | 278.989 | 0.0775 |
| FORMAT4共享墙钟 | 235.342 | 0.0654 |
| 正式共享墙钟 | 23571.280 | 6.5476 |

上述阶段墙钟之和24085.611秒；不是包含排队与交付的端到端计时，也不是GPU利用小时。三方法共享运行和缓存，不能据此比较独立单方法速度。模型API费用0元；本地GPU/CPU、存储和电力未计价，不能称整体零成本。

## 工程诊断、失败与限制

| 方法 | 正式完成/分母 | 工程错误 | 未知用量调用 | 空最终预测 | 空回答输出 |
| --- | --- | --- | --- | --- | --- |
| NoRelation | 1000/1000 | 0 | 0 | 0 | 0 |
| DRAG-Full | 1000/1000 | 0 | 0 | 0 | 0 |
| DRAG-NoRetDebate | 1000/1000 | 0 | 0 | 0 | 0 |

| 方法 | 回答输出达length上限/9000 | 控制输出达length上限 | 输入截断调用 |
| --- | --- | --- | --- |
| NoRelation | 528 | 0 | 0 |
| DRAG-Full | 599 | 124 | 0 |
| DRAG-NoRetDebate | 589 | 0 | 0 |

NoRelation控制JSON解析失败0，候选裁剪调用0，基础守卫触发调用339；空最终证据包54/1000（5.4%），均保留在评分分母并完成9次回答。停止原因：MAX_CONTROL_CALLS 398、NO_NEW_QUERY 305、NO_NEW_EVIDENCE 187、SUFFICIENT 110，总计1000。Full检索辩论调用分布3次680题、6次164题、9次156题；这是原检索流程停止规则，三组回答始终固定9次。

FORMAT4使用4道旧见题共12条记录，只做工程检查，未评分，不合并正式质量；全部工程通过。正式没有模型重试、质量触发停跑、换样本、追加题或新回答自适应规则。格式通过不能证明证据语义充分；本轮未新增语义证据审计或人工标注，不存在人工确认。两数据集与单次冻结抽样限制了外推范围，缺乏显著反向差异也不证明质量或支持率等效。
原始运行summary中的quality_not_evaluated=true保留原样，表示生成阶段没有计算质量；本报告质量统计在全部正式输出且退出0后独立离线完成。

## 交付与复核

核心文件：sampled_validation_protocol.md、sample_manifest.json、predictions_and_calls/实际目录、paired_results.csv、本报告。附statistics.json、paired_matrix.json、sampled_questions.jsonl、离线sampled_labels.jsonl、配置/冻结/CPU记录、run_receipts及原始predictions_and_calls.zip。source/保留56份执行快照；predictions_and_calls_sha256.json是原始记录规范SHA清单。

CSV由bundled @oai/artifact-tool author，1000行×55列，全部单元格数值/文本精确回读；再用CSV解析器逐格核验并核对宏统计。3073个原始文件逐个校验SHA256，ZIP路径验证限定在报告目录后展开；原始ZIP和旧统计未修改。最终delivery_sha256.json列出交付文件及哈希，服务器与本地逐文件一致；原ZIP单列SHA c0e3c706d5a12be498cdfa355210911a37958a6f299900210db998583de309ac。

服务器目录：/public/home/25wumingwei/ADRAG/Adaptive DRAG/reports/20261105/llama_sampled_validation；本地目录：D:/Codex/server-10.10.100.99/reports/20261105/llama_sampled_validation。
