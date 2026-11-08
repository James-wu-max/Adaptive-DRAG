# 2026-11-01 DeepSeek配对实验协议

用户明确要求原论文方法结构与自己的方法都切换DeepSeek；随后选择PILOT80，每数据集20题。本次只比较DRAG-Full与Relation-D两组，总160条完整问答记录。不是论文原模型/数据规模指标复现，而是原始DRAG结构与新检索方法在同一API后端下的比较。

- 官方https://api.deepseek.com，沿用已确认的deepseek-flash（文档版本DeepSeek-V4.1-Flash-1017），每个角色都相同模型；thinking.type=disabled、temperature0、不调用Search/Fetch/tools，不发送未文档化的模型seed。
- 保持冻结Original回答提示、信息不对称和两辩手+裁判三轮九次回答，最终取第三轮裁判。回答256；Full原检索辩论256；Relation-D合并控制512固定。
- Relation-D为当前冻结v2提示/相同计划、映射、指针、预算和关系门槛。仅其控制使用官方response_format=json_object；API不提供本地vLLM的完整JSON-schema约束，因此不宣称与Llama约束解码等价。JSON模式不保证字段/关系正确，空白、截断、重复键都保守留档。
- E5-base-v2、Wiki18、Full DenseTop3、Relation-D稳定Top20/RRF到Top3、最多4控制/4检索、8句/900token保留。使用官方DeepSeek tokenizer及统一角色保持的估计/截断规则；以API usage为权威，控制输入3800、共同输入4096并由FORMAT实测核验。
- 题目是固定pilot80_questions.jsonl，online仅dataset/id/question/split；gold仅完成完整160条后离线评分。DEV400/TEST800/ABL400/AUDIT100本次均不运行。
- 新生成缓存research/20261101/deepseek_comparison/requests.sqlite，run_namespace固定deepseek_matched_v1_20261101，禁止复制旧方法记录或读取旧DeepSeek/Llama生成作为新结果。相同检索身份下只允许复用检索缓存；本轮内部完整请求相同才共享API请求，仍计逻辑usage。
- SDK隐藏重试为0，并发最多8；每次一个HTTP请求，出现终止错误/未知usage立即阻止排队新发送，不循环重试或因答错重试。已知usage照计、未知显式标记，不记0。
- 只加载本地E5/FAISS，资源门槛GPU空闲>=4096MiB、RAM>=90GiB，不加载Llama权重，不干预其他账号。
- 顺序：FORMAT20关系控制512→FORMAT8两组端到端16条→两组PILOT80共160条。先工程核验再完整评分；格式系统性失败则停止留档，不追加提示/预算搜索。
- 别名模型不可固定不可变revision，逐请求保存response.model/system_fingerprint/id/created；temperature0不保证跨请求完全确定。
- token含全部控制/回答prompt与completion、供应商缓存命中；API新增请求、本地命中、供应商缓存、费用与失败分开核算。不把跨tokenizer token数量当统一FLOPs。
- 当前官方价格高峰每百万input miss2元、hit0.04元、output8元，空闲减半；本次周日为空闲时段。保守按高峰、无缓存和最大调用/输出核算，三个阶段理论费用约29.4元以内，实际预计更低；实际账户账单为准，价格快照另存。
- 统计继续seed20261030、10000分层配对bootstrap；D对Full的EM/F1/token单侧方向与Holm family3固定，区间未校正；pilot为重复开发样本，不作独立正式测试结论。NoRet/NoGate本轮未重跑，不用旧版本混作同批对照。
- 结果、原始调用、样本/契约及源码留档到服务器与本地reports/实际日期目录并核对SHA256，旧结果不覆盖。
