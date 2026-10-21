# Adaptive DRAG：原文复现、创新与改进审计

审计日期：2026-10-09。依据下载的原论文、实际代码及保存的逐题实验输出，不将研究计划当作已完成贡献。

## 1. 直接结论

原始 DRAG 在 StrategyQA 与 HotpotQA 各 500 条上的本地结果接近原论文；尚未确认六个数据集全部复现。现有 Adaptive DRAG 的两组 500 条端到端结果均未优于本地原始 DRAG。它减少了调用，但有质量损失。后来的证据控制/PCRR 原型不能用早期 Adaptive 的结果代表，也没有新的 500 条主实验支持其优越性。

## 2. 原论文与本地数值

原论文：[Removal of Hallucination on Hallucination: Debate-Augmented RAG](https://arxiv.org/abs/2505.18581)，ACL 2025，Table 1。下载全文保存在 `research/20261009/drag_arxiv_2505.18581.pdf`。

数值均为百分数；pp 表示百分点。

| 数据/指标 | 论文 DRAG | 本地 Original DRAG | 本地 Adaptive DRAG | Adaptive−本地 Original |
|---|---:|---:|---:|---:|
| StrategyQA EM/Accuracy | 69.20 | 69.80 | 66.20 | −3.60 pp |
| HotpotQA EM | 30.80 | 31.60 | 31.00 | −0.60 pp |
| HotpotQA F1 | 41.74 | 42.8411 | 41.4730 | −1.3682 pp |

Adaptive 相对论文数值：StrategyQA −3.0 pp，HotpotQA EM +0.2 pp，F1 −0.2670 pp。EM 的微小差距不能证明方法提升，特别是本地同样本 Original 更高。

论文采用 Llama-3.1-8B-Instruct、E5-base-v2、December 2018 Wikipedia、每查询 Top-3、最多三轮辩论、每个数据集随机 500 条。本地两种方法保存的配置与这些主要设置一致，seed=2024。配置中的 `llama3-8B-instruct` 是别名，实际模型路径为 `models/Llama-3.1-8B-Instruct`。

本次重新读取逐题输出，确认每个数据集两种方法的 500 个 ID 及顺序完全一致。尚未确认本地抽样 ID 与论文作者抽样 ID 一致，也不能仅凭旧配置路径证明历史模型/索引文件的字节级一致。因此可称“两数据集近似复现”，不可称“全量逐点复现”。

调用成本：StrategyQA 平均 LLM 调用 12.336 → 8.806（−28.62%）；HotpotQA 13.398 → 10.252（−23.48%）。旧 vLLM 输出中的 API tokens/latency=0 是未记录，不能解释为零成本。

StrategyQA 配对比较：Original 正确而 Adaptive 错误 71 条，反向 53 条；McNemar p=0.1265。观测下降不等于已证明统计显著下降，但当然也不支持提升。

审计结果：

- `experiments/strategyqa500_audit_v2_20261009_072347Z/summary.json`
- `experiments/hotpot500_audit_v2_20261009_072347Z/summary.json`

本次发现原分析脚本报告模板写死了“五个方法共享 QueryPool”和“n=20”；已改成通用表述。旧 `_audit_` 目录保留为过程记录，引用时使用 `_audit_v2_`。

## 3. 相比原文新增了什么

| 改动 | 代码 | 创新边界/证据 |
|---|---|---|
| 问题复杂度路由、初答判断 | `model/adaptive_drag.py` | 是相对上游的扩展；复杂度路由并非领域首创。原 DRAG 检索阶段本身已经动态终止。 |
| Evidence Notes：支持/冲突/缺失整理 | `model/adaptive_drag.py`、`model/evidence_controlled_drag.py` | 原型压缩证据，后续版本保留原文并附文档 ID。可审计性增强，但摘要仍可能丢失桥接事实。 |
| 回答阶段早停与多种控制策略 | `model/evidence_controlled_drag.py`、`model/response_control.py` | 原论文回答辩论固定轮数，此处确属新增；尚不优于简单 Fixed-1/Agreement-only。 |
| 保守答案更新 | `model/evidence_controlled_drag.py` | 一致、无冲突、引文有效等条件约束改答。已观察到防止有害翻转，未证明可靠修正错误。 |
| 检索问题五分类及动作 | `model/retrieval_issue.py` | 开发 Macro-F1=0.1076，未通过验证，不应作为已成立贡献。 |
| 前提查询、候选集合选择 PCRR | `scripts/pcrr_core.py`、`scripts/run_pcrr_retrieval_probe.py` | 当前只是检索代理实验，不是严格证明链验证；见第 5 节。 |
| 调用/token/重试统计与实验快照 | `model/usage_tracking_generator.py`、版本化脚本 | 实验基础设施，不宜单独宣称算法创新。 |

已有积极结果有严格条件：StrategyQA gold-facts held-out80，Raw fixed-3 → Raw+Notes fixed-3 为 78.75% → 90.00%；这是提供标准事实的机制实验，不能与上表的开放检索主实验混用。控制器在这些轨迹上与 Fixed-1 同预测但更贵，因此“比 fixed-3 省调用”不足以证明控制器贡献。

## 4. 核实的近期论文及可借鉴部分

### S2G-RAG（2026）

[S2G-RAG: Structured Sufficiency and Gap Judging for Iterative Retrieval-Augmented QA](https://arxiv.org/abs/2604.23783)。2026-04-26 投稿；arXiv 作者页面注明 Accepted to ACL 2026 Main Conference。本次读取了 v1 全文，保存在 `research/20261009/s2g_arxiv_2604.23783v1.html`。ACL 官方网站本次连接失败，接收信息来自作者的 arXiv 页面；不宣称这是截至今日所有顶会中最新的工作。

可借鉴：

1. 缺口用 `category/target/slot/description` 表示，明确缺的是桥接实体、属性、关系还是证据片段，而非生成宽泛主题查询。
2. 充分性只依据当前证据，不允许把模型记忆当作已检索证明。
3. 证据抽取器只输出原文句子索引，再由程序取回句子，减少生成式 Evidence Notes 的改写与遗漏风险。
4. 论文训练了由轨迹蒸馏得到的 S2G-Judge；简单改 prompt 不是完整复现它的训练式控制器。

本项目可先做“结构化缺口 + 原文句子指针”的免训练消融，再决定是否训练 Judge。不能承诺直接迁移其论文收益。

### Question Decomposition for Retrieval-Augmented Generation（2025）

[论文页面](https://arxiv.org/abs/2507.00355)，作者注明 **ACL SRW 2025**，是学生研究研讨会，不能写成 ACL 主会论文。方法为分解问题、分别检索、合并候选、cross-encoder 重排。适合作为多查询候选融合的实现参照。其摘要中的 MRR/F1 提升属于该论文设置，不能挪用为本项目结果。

## 5. 本次已实施的修改

1. 增加 `anchored_title_rrf`：保留原问题前三个不同标题的候选，再按标题融合多查询列表。同一个标题在每个查询中只贡献一次分数，减少重复段落与宽泛子查询淹没原始匹配的风险。最终预算仍为 Top-10。它是受相关检索工作的候选合并/降噪思想启发的工程消融，不是上述论文的完整复现，也不是新的已证实论文贡献。
2. 同时加入 question-only 标题去重、无 anchor 的标题 RRF 对照，避免把去重收益误归因于复杂策略。
3. 修复旧选择器的错误：同标题段落被丢弃时，不再将其覆盖的查询标为已完成。
4. 明确标记 `evidence_verified=False`。旧字段 `covered_premise_indices` 为兼容而保留，但只表示被哪些前提查询召回，**不表示正文蕴含前提**。目前没有可验证完整证明链，不应按方法名称宣称证明成立。
5. 保存完整 `request_hits`，便于离线检查候选池上限和不同融合方式；旧结果只保存最终 Top-K，无法重建完整候选池。
6. 版本化脚本增加 `--source`，可把未跟踪源文件复制到实验目录并记录哈希，避免为保存本次实验而提交用户既有改动。

测试：`tests/test_title_fusion.py` 与 `tests/test_pcrr_core.py` 共 8 项通过。

## 6. 后续端到端验证标准

先看检索是否恢复完整支持标题集合，并检查正文证据，标题命中只是代理指标。随后在冻结的新样本上接入相同 Llama/E5/Wiki18，比较 Original DRAG、Raw+Notes Fixed-1、Agreement-only 与改进版；报告 EM/F1、正确→错误/错误→正确、调用/token/耗时及配对置信区间。

当前 30 条 decision-bridge 数据仍为 `draft_requires_human_review`，已经用于多个开发实验，即使提升也只是开发诊断，不是新的 held-out 测试。新版本只有在这一步有有效信号时才值得扩大端到端实验。不要继续扩大已经失败的五分类 detector 或泛化 verifier。

一个具体风险例子：已有 `dev_2` 的前提规划生成 `science fantasy young adult series` 这类宽泛查询，丢失了原题关于 companion books / enslaved worlds 的关键约束。它可能召回许多主题相近但不能补齐桥接事实的书籍页面。2026-09-08 的 10 条 PCRR 记录中，平均支持标题召回从 0.55 到 0.70，但完整支持标题集合召回仍为 0.40；这正说明“找回更多相关标题”与“足以回答问题”不同。该现象是检索诊断，不能单独解释整个 500 条问答结果下降的因果。
