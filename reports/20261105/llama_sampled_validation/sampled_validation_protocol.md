# NoRelation：Llama两数据集500题抽样验证

## 范围与版本

用户2026-11-05最新要求改用已部署Llama，不做全量，先做1–2数据集、每集500题。本方案取HotpotQA和2wiki各500题，共1000题，同题比较NoRelation、DRAG-Full、DRAG-NoRetDebate，共3000条正式方法记录。此前31,108题全量DeepSeek计划未启动，API费用预算问题已随模型切换作废。本轮不发送DeepSeek请求，不扩大到其他数据集。

原论文4.1节说明每数据集随机抽500题，来源：https://arxiv.org/html/2505.18581v1 。本轮只参考该规模；项目转换数据、抽样seed、当前权重与适配不冒称原论文完整复现。

唯一编排research/20261105/llama_sampled_validation；唯一实验experiments/retrieval_llama_sampled_validation_20261105。NoRelation方法实现沿用model/norelation_controller.py SHA256 f5ad5f5874a6e6e8ff9930a624596f41e7be41ad1079c31a4941df8226658315及当前冻结的提示、候选/守卫/查询/压缩规则。原始回答与原DRAG方法源码保持不变，只新增本地模型适配与编排；launch_freeze.json固定全部源码/数据/配置SHA256。

## 样本冻结

- 仅使用项目提供且有标签的HotpotQA/dev.jsonl（7405条）与2wiki/dev.jsonl（12576条）的未暴露可选池；不是官方测试或保证预训练未见。
- 历史排除包含所有模型后端已用题、旧DEV400/TEST800/其ABL与AUDIT子集、HOLDOUT1600、诊断、选题清单、代码字面题目及可恢复生成缓存。HotpotQA已见1227、剩余6178；2wiki已见1210、剩余11366。
- 规范化NFKC/casefold/标点转空格；近重复为tokenJaccard≥0.90且SequenceMatcher≥0.92，同时排除历史与本批已选近重复。
- sampling seed20261105，固定HotpotQA→2wiki顺序；各池按字符串ID排序、同一Random洗牌，取首500通过者。执行顺序seed20261106另洗牌。未按gold、难度、支持率或输出挑题。
- 完整ID和暴露状态在data/sample_manifest.json。线上只传dataset/id/question/split，正式标签分离存储，3000条输出完整且进程退出0后才离线解析。
- 线上正式问题SHA256 dff1789abe87fd91a9f43e461cf3d38daf9c7e222f5dd7d1f45957e6ec306c3c；样本清单SHA256 a79fa3119e494ab5c24d7a745ed313d04f1e17a0077cefef0a2828736837bcab。

这是500×2抽样，非全量；贪心近重复筛查不是全部可行联合子集上的均匀抽样，也不能排除未记录的外部/人工暴露。

## 本地Llama与一致条件

服务器已有models/Llama-3.1-8B-Instruct，本轮以本地vLLM0.6.6.post1加载；同一权重/Tokenizer/配置及资产manifest，dtype=half、temperature0、top_p1、seed2024，max_model_len4352、max_num_seqs16、max_num_batched_tokens8192、gpu_memory_utilization0.70、enforce_eager=true、prefix_caching=true。HF离线与vLLM遥测禁用，不下载新模型，不构造DeepSeek客户端。

三组均使用冻结原始两辩手+裁判三轮9次回答，每次输出256、共同输入4096；末轮裁判按同一冻结extract_answer与answer_scores评分。不加Adaptive、回答早停、短写或新别名规范化。

- Full：原DenseTop3、最多4检索和3轮共最多9次检索辩论调用，输出256，无约束回答。
- NoRetDebate：原问题DenseTop3一次检索、零控制LLM，9次回答。
- NoRelation：Top20→局部词面/E5 RRF Top3，同E5/Wiki18与索引；4控制/4检索，8句/900个本轮Llama tokens、控制输入3800/输出512；普通pick/enough/gap及基础解析/指针/预算/充分性守卫。显式关系/路径/绑定/覆盖依赖保持移除，独立句子预算模式不变。

NoRelation控制单独启用vLLM/outlines JSON schema约束（controller_schema.json，空白规则[ ]?），只约束原有字段形状/类型/8句上限，不替模型补事实、不强制语义充分；所有回答和Full检索辩论均无约束。相对DeepSeek的JSONOutput，这是模型后端适配差异，需单独披露，不能说两后端生成契约完全相同。不同Tokenizer token不可直接合并，不把旧60.83%节省当本轮已知结果。

## 工程准入与运行纪律

先对旧FORMAT8中的HotpotQA2题、2wiki2题做FORMAT4，共12条完整三组记录，与正式1000题分离。仅检查完成状态、NoRelation JSON/schema/指针/预算和每题9回答，不读取或计算EM/F1。CPU及真实Llama tokenizer约束处理器检查通过后固定配置；FORMAT4工程通过后直接完成两数据集各500，不按中途质量停止、改参数或追加题。

独立空缓存research/20261105/llama_sampled_validation/requests.sqlite，namespace=llama_norelation_500x2_v1_20261105。不导入任何旧DeepSeek或旧Llama生成，也不复用旧方法记录；本次内部完全相同请求可共享，全部逻辑usage仍计。FORMAT4生成成本单列，不并正式方法指标。

GPU空闲至少36000MiB、RAM可用90GiB才加载；同一等待器每5秒检查。仅退出75且未初始化、无模型记录允许继续等待；模型/工程错误不自动重试、不降低精度、不干预其他账号。单正式子进程含加载/FORMAT/正式最多24小时，仅超时终止自有进程。

模型加载失败与推理失败分开记录；若请求用量未知，保留unknown和已知小计，不将未知写0。JSON格式/充分性失败若由原方法正常处理则仍完成9回答，保留在分母中；未处理的引擎错误暂停新发送并留档。正式网格不完整时不伪造全样本质量结果，未运行部分明示。旧Llama Relation-D试验的NoRet点支配停止规则不用于本次新NoRelation500题验证。

外部模型API调用和费用为0；本地GPU/CPU计算未计价，不能称整体成本为0。记录实际token、物理生成/检索、初始化/FORMAT/正式共享墙钟；共享墙钟不作单方法独立速度。无额外付费健康检查或模型调参搜索。

## 统计方案与取舍

正式1000同题，HotpotQA与2wiki各500、宏平均两集等权。两组主比较NoRelation−Full、NoRelation−NoRet，每组EM/F1/token三个双侧检验，共唯一Holm6，alpha0.05。EM精确双侧McNemar；F1/token符号翻转10000次；复用冻结paired_test正反单侧p取2min封顶1构造双侧p，seed20261030。与旧DeepSeek/Llama试验的任何家族均分开。

报告各数据集与宏EM/F1、配对差及未校正95%按数据集分层配对bootstrap区间（10000次、seed20261030）、总及平均token、分阶段输入输出/调用/失败。成本比为总和之比，不平均逐题比率。逐数据集区间描述性、不挑子集p、不变更主家族。500条不是显著性保证，不显著不等于等效；本轮不做未预设边界的非劣检验。

若NoRelation相对Full的EM/F1均为正且对应Holm6<0.05，同时总token比95%上限≤0.80，才称本轮联合准入；相对NoRet的质量两项若通过，明确报告相应成本代价。否则保持NoRelation为工程候选、科学质量结论不确定，不硬称优于Full/不劣于Full，不因结果不利换方法、改样本或自动研究回答早停。

交付sampled_validation_protocol.md、sample_manifest.json、predictions_and_calls/、paired_results.csv、sampled_validation_report.md及必要统计/版本/哈希。服务器与本地D:/Codex/server-10.10.100.99/reports/实际完成北京时间日期/llama_sampled_validation保存、核对SHA256。普通资源等待/健康运行保持安静，仅完整阶段、重大失败、需操作或最终交付通知。
