# DRAG 后续创新方向审查

日期：2026-09-02

## 结论

可以继续做，但不应把“多智能体辩论、查询分解、BM25 融合、证据充分性判断”本身当作创新。这些方向都已有代表性工作：

- [Question Decomposition for Retrieval-Augmented Generation](https://arxiv.org/abs/2507.00355)：查询分解、合并候选池与重排用于多跳 RAG；
- [S2G-RAG: Structured Sufficiency and Gap Judging for Iterative Retrieval-Augmented QA](https://arxiv.org/abs/2604.23783)：结构化证据缺口判断驱动迭代检索；
- [Adaptive-RAG: Learning to Adapt Retrieval-Augmented Large Language Models through Question Complexity](https://aclanthology.org/2024.naacl-long.389/)：按问题复杂度动态选择检索策略。

最有希望的主方向是把问题改写为：**可验证最小证明链驱动的检索修复与保守答案更新**。

## 推荐主方向：最小证明链驱动的检索修复

暂定名称：**Proof-Carrying Retrieval Repair (PCRR)**。

### 方法核心

不让 LLM 泛泛地产生“缺失证据”，而是执行以下流程：

1. 针对初始答案构造最小前提链：`p1 -> p2 -> ... -> answer`；
2. 为每个前提生成索引可检索的实体—关系查询，而非过度泛化的自然语言缺口；
3. 从 Dense、全语料 BM25 和多查询候选中选择一组文档，使其覆盖的前提最多、链路最完整、冗余最少；
4. 输出可检查证明：`前提 -> 具体引文 -> 文档 -> 生成该文档的查询`；
5. 仅当新证据构成完整替代证明链，且能反驳旧答案链的关键前提时，才允许改答；否则保留初始答案或拒答。

### 为什么适合当前项目

当前实验已经给出很明确的动机：

- 最新 5 条 Dense Top-50 候选池的 gold-title recall 只有 `0.4`；候选内 BM25 重排无法弥补初始召回缺口；
- `missing_premises` 经常过粗或分解不合适；即使使用 Full Wiki18，当前门控仍未得到任何完整覆盖的样本；
- “检索后直接改答”在 10 条开发试验中从 `0.60` 降至 `0.50`，没有修正错误，且发生 1 条正确变错；
- 覆盖门控能阻止错误改答，但尚不能带来正确更新。

因此，真正的问题不是“是否再多辩论一轮”，而是“新检索结果能否组成足以支撑或推翻答案的最小证明链”。

### 创新边界

不应写成“首次使用查询分解”或“首次验证证据充分性”。较准确的贡献表述是：

> 在固定检索库中，以可验证的最小多跳证明链完整性作为检索、文档集合选择和答案更新的统一控制变量，并以反事实答案稳定性限制有害改答。

近期 SURE-RAG 已将覆盖、关系强度、冲突和检索不确定性聚合为可审计的选择性回答信号；实体证据对齐和反事实稳定性也已有研究。因此你的差异必须落在“检索到的文档是否构成完整证明链”以及“是否足以触发答案改变”，而不是增加一个泛化 verifier。

- [SURE-RAG: Sufficiency and Uncertainty-Aware Evidence Verification for Selective RAG](https://arxiv.org/abs/2605.03534)
- [Evidence-Aligned Entity Verification for Hallucination Detection in RAG](https://aclanthology.org/2026.findings-acl.1477/)

## 推荐实验设计

### 阶段 A：先验证检索，不跑生成

1. 人工复核并冻结 decision-bridge 样本：支持标题、最小必要前提、支持引文和样本 ID；
2. 将开发集与冻结测试集分离；当前所有样本仍为 `draft_requires_human_review`，不能作为正式 benchmark；
3. 在完全相同的问题上比较：
   - Question-only E5；
   - 现有多跳查询 + RRF；
   - Dense 与**全语料** BM25 候选并集后重排；
   - PCRR 的前提查询与证明链集合选择；
4. gold 标注仅在检索结束后用于评分，不得进入查询、重排或文档选择。

### 阶段 B：采用正确的检索指标

主要报告：

- 原子前提覆盖率；
- 完整证明链 Recall@K；
- 任一支持标题命中率；
- 候选池 gold-title recall；
- 每题检索轮数、查询数、文档数和延迟；
- 冗余/干扰文档比例。

当前的 BM25 试验只是对固定 Dense Top-50 候选重排，不是全语料 BM25，不能据此否定混合检索。

### 阶段 C：只有检索通过才接回回答

比较 `Fixed-1`、`Agreement-only` 与 PCRR 门控改答。除 EM/F1 外，必须报告：

- 错误变正确与正确变错误的配对数量；
- 首轮答案和最终答案的差异；
- 每条改答所附的完整证明链；
- LLM 调用、token、延迟与失败重试。

### 必做消融

1. 去掉索引感知前提查询；
2. 去掉证明链集合覆盖选择，仅按单文档相关性排序；
3. 去掉反事实答案更新门槛；
4. 只用 Dense、只用 BM25、Dense+BM25 融合；
5. 不同候选池规模下的结果。

## 两个可行但不宜单独作为主创新的方向

### 1. 索引感知的可检索性校准

从多个候选前提表述中选择最可能被当前 E5/BM25 索引找回的表述。它非常适合作为 PCRR 的核心模块，但单独看更像工程优化，难成为完整论文主贡献。

### 2. 检索修复评测集

构建人工复核的“前提缺口—可检索查询—证据链”数据集，测量系统是否真的找回缺失桥接事实，而不是只看最终 EM。相比现有受控合成五分类压力集，这会更有研究价值；但构建成本较高，适合作为方法贡献的配套评测资产。

## 不建议继续作为主线的方向

- 五类检索问题分类加对应动作：当前 Macro-F1 仅 `0.1076`，不应继续扩大；
- 当前 verifier/controller：已被 Fixed-1 在质量—成本上支配；
- `INSUFFICIENT -> 检索 -> 直接改答`：已出现正确变错；
- 仅靠候选内 BM25 重排：不能解决候选池缺少桥接证据的问题；
- 将“冲突检测”本身包装为主创新：已有关于不完美检索与知识冲突的成熟研究，例如 [Astute RAG](https://aclanthology.org/2025.acl-long.1476/)。

## 可采用的论文叙事

不建议写成“提出更复杂的 Adaptive DRAG”。更稳妥的表述是：

> 现有自适应 RAG 容易把主题相关性误判为证据充分性。本文提出以可检验最小证明链为单位的检索修复和保守答案更新，使每次检索扩展与答案变更均具备可审计的证据依据。

## 与项目现有材料的对应关系

- [当前实验审查与严格结论](DRAG_Innovation_Plan.md)
- [Full Wiki18 执行顺序与停止规则](SERVER_FULL_WIKI18_RUNBOOK.md)
- [最新候选内 BM25 诊断](experiments/decision_bridge_hotpotqa_v1/dense50_body_bm25_rerank_probe_20260901/summary.json)
- [实验版本管理说明](EXPERIMENT_VERSIONING.md)
