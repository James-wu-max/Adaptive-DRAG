# ECAD-RAG 实验记录

B0 表示官方 DRAG 代码的本地基线，B1 按研究者指定，以 DRAG 原论文为准。两者目前共用经上游核对的 Original_DRAG，用独立进程、独立空缓存检查重复性。检索端按论文附录 A.2 由裁判选择胜方；回答端保留发布代码的三轮实现、首轮反方仅看问题及每轮裁判。原文公式 13 描述最终仲裁，发布代码的裁判还收到原始检索材料。本实验采用发布实现，不额外发明 B1 的 Prompt。论文 Table 1 的 HotpotQA EM 30.80、F1 41.74 是文献参照。小规模开发样本用于验证工程和同条件对比。

从项目根目录运行。配置、起点提交、依赖版本和已归档资产摘要见 baseline.json。原始样本来自既有 HotpotQA dev 冻结列表，本次按既有顺序取前 32 题，前 4 题用于小样。只把问题和现场检索文本提供给推理流程。每次以新目录保存预测、查询、逐角色输入输出、耗时和检索文档；各次运行的 requests.sqlite 可按检索事件 key 取回已从最终池删除的原文。

    bash research/ecad_rag/baseline.sh 4 B0
    bash research/ecad_rag/baseline.sh 32 B1
    ~/anaconda3/envs/drag/bin/python research/ecad_rag/score_baseline.py experiments/<运行目录>

逐题核验预测、返回文档及 token，比较 B0/B1 重叠题的行为。QA 使用共同的 EM 与 token F1。首跳文档 P@3/R@3 按不同金标标题计算；最终池支持事实召回要求标题匹配且规范化后的原句完整出现，是保守的字面召回代理。延迟为单并发下逐题端到端耗时，排除初始化，P95 使用最近秩。错误运行保留 manifest 和日志。

B2 用原版 DRAG 的检索正方、反方、裁判和查询解析器。每次检索后，已有的 S2G-inspired 选句器按原句编号抽取证据，已有的充分性 Judge 在本次返回的选句上判断充分性并给出结构化 Gap。上次 Gap 进入下次选句；其裁决在 B2 不改变查询和停止条件。只有最终活动查询的选句进入原三轮回答辩论。字段 ECAD_Evidence_Trace 记录每次检索的来源、原句、Gap 和子目标，ECAD_Response_Context 记录实际传给回答阶段的材料。逐次保留选句器和 Judge 的原始输出。offline_support_dev32.jsonl 仅用于离线核验抽取指针与支持句召回；Gap 语义 P/R/F1 需要独立的缺口标注。

    bash research/ecad_rag/baseline.sh 4 B2
    bash research/ecad_rag/baseline.sh 32 B2

B3 保留 B2 的原句抽取、Gap 判断和固定三轮回答。检索端给每条主张分配 ID，要求状态判断引用活动查询中的原句。相反来源可并存；声称已解决的缺口必须关联到有正向证据的主张。程序验证反方提出的操作、目标和作用域，拦截重复检索与删除唯一引文的请求，并要求裁判明确选择一方。查询池收敛且各必要主张均有支持、没有开放缺口时方可标为 SUFFICIENT。达到预算或结构输出始终无效则保留 UNRESOLVED。这个判定反映模型与程序的证据判断，实际正确性由离线分析检验。

B3 先用同样的四题对照 B2；只有来源、裁判及账本检查通过才扩大到 32 题。同一阶段的通过率和缺失逐字支持句的 PASS 单独记录。后者是严格的文字匹配代理，语义 False-PASS Rate 需要独立充分性标注。
