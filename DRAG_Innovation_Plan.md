# 基于 DRAG 的检索冲突感知与自适应辩论 RAG 方法

## 1. 方案结论

本文建议将原方案从：

```text
Evidence Extractor + Complexity Router + Adaptive Debate
```

调整为：

```text
Conflict-aware Retrieval Debate + Adaptive Response Debate
```

硕士论文建议题目：

> 基于检索冲突感知与自适应辩论的检索增强生成方法

考虑到当前相关工作已经覆盖冲突分类、语义漂移诊断和自适应查询改写，更稳妥的备选题目是：

> 基于证据状态控制与检索问题修复的自适应辩论检索增强生成方法

英文暂定：

> Conflict-Aware Retrieval and Adaptive Debate for Retrieval-Augmented Generation

可以使用暂定方法名：

> CA-DRAG: Conflict-Aware and Adaptive Debate-Augmented RAG

该方案仍以 DRAG 为基础，但不再把通用证据抽取或问题复杂度判断作为主要创新。结合第 19 节的 go/no-go 结果，目前只有两个候选研究点，尚不能写成两个已验证贡献：

1. 主候选：证据门控的答案更新、初始答案保护与难例辩论路由；当前通用 verifier/controller 已被开发实验否决，必须重设计后再验证。
2. 扩展候选：在 DRAG 检索辩论中诊断检索问题并选择查询修复动作；当前五分类检测器已被否决，暂时停止接入。

回答阶段回退检索属于完整版本增强项，不作为硕士论文按时完成的必要条件。只有在前两个模块分别通过独立实验后，才实现一次受预算约束的回答到检索反馈。

证据抽取仍然保留，但其定位调整为支撑冲突识别、答案支持度计算和最终验证的基础组件，不单独作为核心贡献。

## 2. 严格的创新边界

### 2.1 原始 DRAG 已经具备的能力

基础论文：

- Removal of Hallucination on Hallucination: Debate-Augmented RAG
- ACL 2025 Long Paper
- 论文：https://aclanthology.org/2025.acl-long.770/
- 代码：https://github.com/Huenao/Debate-Augmented-RAG

原始 DRAG 已经包含：

1. Retrieval Debate
   - Proponent 判断当前检索是否充分。
   - Opponent 质疑检索充分性。
   - Judge 决定是否结束检索辩论。
   - Opponent 可以执行 Query Optimization 或 Query Expansion。
   - Query Pool 会随着新查询动态更新。
   - 检索阶段已经具有动态提前终止能力。

2. Response Debate
   - 一个 agent 使用检索内容回答。
   - 另一个 agent 主要依赖参数知识回答。
   - 两个 agent 通过多轮对抗修正答案。
   - 最终由 moderator/judge 给出答案。
   - 回答辩论使用预设的固定轮数。

因此，以下表述不能作为本文创新：

- “首次在 RAG 中使用检索辩论。”
- “首次根据检索是否充分动态补充查询。”
- “首次在 DRAG 中使用 Query Optimization 或 Query Expansion。”
- “首次让 DRAG 的检索阶段提前停止。”

原论文已经明确指出：检索阶段具有自适应终止，而回答阶段仍使用固定轮数。论文也将回答阶段的自适应停止列为未来工作。

### 2.2 本文可以主张的改进

原始 DRAG 判断的是“当前检索是否充分”，但没有显式输出：

- 检索失败属于什么类型；
- 哪些文档构成冲突；
- 应针对该冲突采用什么查询动作；
- 冲突是否在后续检索中得到解决。

因此，第一个可辩护的改进是：

> 将 DRAG 的二元充分性判断扩展为细粒度、可审计的冲突诊断，并建立“冲突类型到查询策略”的显式映射。

原始 DRAG 的回答阶段按固定轮数执行，可能增加成本并导致 problem drift。因此，第二个可辩护的改进是：

> 使用证据支持度、答案一致性和跨轮稳定性共同控制回答辩论，并在证据问题无法通过回答辩论解决时回退到检索阶段。

### 2.3 不能过度宣称“冲突感知首创”

冲突证据、上下文与参数知识冲突、事实级冲突建模及 conflict-aware RAG 已有相关研究，例如：

- [Tug-of-War between Knowledge: Exploring and Resolving Knowledge Conflicts in Retrieval-Augmented Language Models](https://aclanthology.org/2024.lrec-main.1466/), LREC-COLING 2024
- [FaithfulRAG: Fact-Level Conflict Modeling for Context-Faithful Retrieval-Augmented Generation](https://aclanthology.org/2025.acl-long.1062/), ACL 2025
- [Retrieval-Augmented Generation with Conflicting Evidence](https://openreview.net/forum?id=z1MHB2m3V9), COLM 2025
- [Rethinking All Evidence: Enhancing Trustworthy Retrieval-Augmented Generation via Conflict-Driven Summarization](https://arxiv.org/abs/2507.01281), 2025
- [DRAGged into Conflicts: Detecting and Addressing Conflicting Sources in Search-Augmented LLMs](https://arxiv.org/abs/2506.08500), 2025：已经提出冲突分类和类型对应的回答行为；
- [ReflectiveRAG: Rethinking Adaptivity in Retrieval-Augmented Generation](https://aclanthology.org/2026.eacl-industry.27/), EACL 2026：已经根据证据充分性执行自适应查询改写；
- [Classifying and Addressing the Diversity of Errors in Retrieval-Augmented Generation Systems](https://aclanthology.org/2026.eacl-long.147/), EACL 2026：已经覆盖 missed retrieval、low relevance 和 semantic drift 等错误类型；
- [Improving Retrieval-Augmented Generation without Taxonomy-based Error Categorization](https://aclanthology.org/2026.acl-short.14/), ACL 2026：直接从错误响应预测修复动作，说明本文必须与 Direct Action Prediction 比较；
- [Debate Only When Necessary: Adaptive Multiagent Collaboration for Efficient LLM Reasoning](https://arxiv.org/abs/2504.05047), 2025：已经研究自适应触发辩论和错误答案传播。

因此，论文不能笼统声称“首次提出冲突感知 RAG”。更稳妥的表述是：

> 本文研究如何将细粒度检索冲突诊断嵌入 DRAG 的多智能体检索辩论，并利用冲突类型驱动查询修正与跨阶段控制。

因此，细粒度分类、自适应查询改写和回答早停都不能单独作为首创。本文更可辩护的交叉点是：在 DRAG 中使用可审计证据状态联合控制回答辩论和目标查询修复，并显式测量正确答案翻转、Unsupported Consensus 和冲突解决前后变化。

## 3. 问题定义

给定问题 \(q\)，检索器根据查询 \(x_t\) 返回文档集合 \(D_t\)。原始 DRAG 通过辩论判断 \(D_t\) 是否足以回答 \(q\)，不足时生成新查询。

本文进一步定义检索状态：

```text
z_t = ConflictDetector(q, x_t, D_t, H_t)
```

其中：

- \(H_t\) 是历史查询、文档和冲突状态；
- \(z_t\) 是结构化冲突诊断；
- 冲突诊断决定下一步查询动作 \(a_t\)；
- 新查询由策略函数生成：

```text
x_(t+1) = QueryPolicy(q, x_t, D_t, H_t, z_t)
```

回答阶段在每轮得到候选答案、证据支持度和稳定性状态，并选择以下动作之一：

```text
STOP | CONTINUE | RETRIEVE | VERIFY
```

本文的核心不是单纯增加一个分类 prompt，而是验证：

1. 细粒度冲突诊断是否比 DRAG 的通用充分性辩论更有效地修复检索；
2. 基于回答状态的动态控制是否能降低成本并减少 problem drift；
3. 检索与回答之间的有限反馈是否能解决“回答争议来自证据缺失”的问题。

## 4. 总体流程

### 4.1 原始 DRAG

```text
Question
  -> Retrieval Debate
  -> Dynamic Query Pool
  -> Response Debate with Fixed Rounds
  -> Final Answer
```

### 4.2 CA-DRAG

```text
Question
  -> Initial Retrieval
  -> Conflict Diagnosis
  -> Conflict-conditioned Retrieval Debate
       -> type-specific query action
       -> retrieve and update query pool
       -> check whether conflict is resolved
  -> Structured Evidence Notes
  -> Initial Answers
  -> Adaptive Response Controller
       -> STOP: agreement and strong evidence
       -> CONTINUE: disagreement but evidence is adequate
       -> RETRIEVE: disagreement caused by missing/unresolved evidence
       -> VERIFY: unstable answers or unresolved conflict
  -> Final Answer
```

为避免无限循环，建议最多允许一次从回答阶段回退到检索阶段。超过预算后必须进入 VERIFY 或输出保守答案。

## 5. 扩展创新候选：Conflict-aware Retrieval Debate

### 5.1 目标

将原始 DRAG 的通用“检索充分/不充分”判断改为可解释的冲突诊断：

- 当前问题是什么；
- 冲突由哪些文档触发；
- 缺失或冲突的事实是什么；
- 下一步最合适的查询动作是什么；
- 新检索是否真正缓解了冲突。

### 5.2 冲突类型

建议使用一个主类型和可选次类型，而不是强制单标签。实际检索错误可能同时包含实体混淆和语义漂移。

术语上需要保持严谨：

- `INTER_EVIDENCE_CONTRADICTION` 和 `TEMPORAL_CONFLICT` 属于事实或时间上的冲突；
- `ENTITY_AMBIGUITY`、`EVIDENCE_INSUFFICIENCY` 和 `SEMANTIC_DRIFT` 更准确地说是检索失败模式；
- 本文使用 `retrieval conflict state` 作为覆盖这些异常状态的操作性总称，而不是声称所有类型都是逻辑矛盾。

正式论文的技术定义可统一使用 `retrieval issue type`，只在方法名称和宏观叙述中保留 Conflict-aware，以降低术语争议。

#### A. `NONE`

当前证据相关、覆盖充分，且没有未解决的高风险冲突。

动作：

- 结束检索辩论；
- 进入回答阶段。

#### B. `ENTITY_AMBIGUITY`

检索结果命中了同名实体、近似实体或错误实体类型。

例子：

- 问题指向乐队 Guns N' Roses，文档却主要讨论同名电影；
- 问题询问人物，检索结果混入同名地点或作品。

动作：

- 加入实体类型、领域、关系或上下文限定；
- 使用实体别名和消歧属性重写查询；
- 删除或降权明确指向错误实体的查询结果。

#### C. `EVIDENCE_INSUFFICIENCY`

文档相关但缺少回答所需的关键事实或推理跳。

动作：

- 识别缺失信息；
- 对缺失事实执行 Query Expansion；
- 多跳问题按缺失子问题进行分解检索；
- 保留已有相关证据，不应无条件替换原查询。

#### D. `INTER_EVIDENCE_CONTRADICTION`

多个检索文档对同一可验证事实给出互不相容的陈述。

动作：

- 生成针对冲突命题的验证查询；
- 检索独立来源或更权威来源；
- 保留支持方和反对方的文档标识；
- 不应简单使用文档数量多数表决。

#### E. `TEMPORAL_CONFLICT`

文档描述不同时间点的事实，而问题带有显式或隐式时间约束。

动作：

- 从问题中抽取目标时间或截止时间；
- 查询中加入年份、时间范围、current/as of 等限定；
- 优先检索带有明确发布日期或事件时间的材料；
- 将“旧事实”和“新事实”分别记录，避免直接覆盖。

#### F. `SEMANTIC_DRIFT`

后续查询或检索结果逐渐偏离原始问题意图，虽然词面仍然相似。

动作：

- 重新提取原问题中的核心实体、关系和约束；
- 将新查询与原问题约束同时输入；
- 拒绝只与上一轮查询相关、但与原问题不相关的扩展；
- 必要时回退到最后一个未漂移的查询状态。

### 5.3 结构化输出

建议 Conflict Detector 输出严格 JSON：

```json
{
  "primary_type": "ENTITY_AMBIGUITY",
  "secondary_types": ["SEMANTIC_DRIFT"],
  "severity": "high",
  "confidence": 0.87,
  "evidence_doc_ids": ["D1", "D3"],
  "conflicting_claims": [
    {
      "claim": "target entity is a film",
      "doc_ids": ["D1"]
    }
  ],
  "missing_information": "facts about the band member",
  "recommended_action": "ENTITY_DISAMBIGUATION",
  "reason": "retrieved documents mainly refer to a film with the same name"
}
```

解析失败、置信度过低或类型未知时，必须采用保守回退：

```text
primary_type = UNKNOWN
recommended_action = GENERIC_EXPANSION
continue_retrieval_debate = true
```

不要在解析失败时默认判定证据充分。

### 5.4 类型到查询动作的映射

| 冲突类型 | 主要查询动作 | Query Pool 操作 |
| --- | --- | --- |
| `NONE` | 不生成新查询 | 保留并结束检索 |
| `ENTITY_AMBIGUITY` | 实体限定和消歧重写 | 替换错误实体查询，保留可用证据 |
| `EVIDENCE_INSUFFICIENCY` | 缺失事实扩展或子问题检索 | 追加查询 |
| `INTER_EVIDENCE_CONTRADICTION` | 冲突命题验证和独立来源检索 | 追加查询并标记冲突文档 |
| `TEMPORAL_CONFLICT` | 时间限定查询 | 追加或替换无时间约束的查询 |
| `SEMANTIC_DRIFT` | 原始意图约束重写 | 回退并替换漂移查询 |
| `UNKNOWN` | 保守通用扩展 | 追加查询，禁止提前结束 |

该映射必须在代码中显式实现，不能只依靠一个自由生成 prompt 隐式决定。

### 5.5 冲突是否解决

每次新检索后需要再次诊断，但应避免让同一个模型仅凭自己的上一轮输出宣布成功。

最低要求：

- 比较冲突前后的相关证据覆盖；
- 检查原冲突文档是否仍是唯一证据；
- 检查缺失信息是否被新文档覆盖；
- 保存 `conflict_before` 和 `conflict_after`。

可以定义：

```text
resolved =
  no high-severity unresolved conflict
  AND required evidence coverage >= threshold
```

只要仍存在高风险冲突，就不应因为 agent 表面同意而提前结束检索。

## 6. 支撑组件：Structured Evidence Notes

Evidence Extractor 不再作为独立创新点，而是把检索结果转换为控制器可使用的结构化状态。

建议输出：

```json
{
  "supporting_evidence": [
    {
      "doc_id": "D2",
      "claim": "claim supported by the document",
      "source_time": "2024-05-01",
      "relevance": "high"
    }
  ],
  "refuting_evidence": [
    {
      "doc_id": "D4",
      "claim": "incompatible claim",
      "source_time": "2021-03-10"
    }
  ],
  "missing_information": ["missing fact or reasoning hop"],
  "unresolved_conflicts": ["D2 vs D4 on claim X"],
  "coverage": "complete"
}
```

严格要求：

- 每条证据必须保留 `doc_id`；
- 不得生成检索文档中不存在的事实；
- 时间冲突必须保留来源时间；
- `coverage` 不能仅由语言模型主观置信度决定；
- 原文片段应保留在中间结果中，便于人工审计。

## 7. 主创新候选：Adaptive Response Debate

### 7.1 目标

回答阶段不再固定执行三轮，而是根据当前状态选择：

```text
STOP | CONTINUE | RETRIEVE | VERIFY
```

该设计不能只依赖“两个 agent 答案一致”。两个 agent 可能在错误证据上形成错误共识。

### 7.2 每轮状态

第 \(r\) 轮后记录：

- `agent_answers`：各 agent 的规范化答案；
- `answer_agreement`：答案是否一致；
- `evidence_support`：答案是否被具体证据支持；
- `unresolved_conflict`：是否仍有高风险冲突；
- `answer_history`：每轮 moderator 或候选答案；
- `answer_flip_count`：答案跨轮变化次数；
- `remaining_budget`：剩余回答轮数、检索次数和 LLM 调用预算。

### 7.3 STOP

建议仅在同时满足以下条件时提前停止：

```text
agent answers agree
AND final answer is supported by cited evidence
AND no high-severity unresolved conflict
AND answer is stable
```

对 StrategyQA 等二元任务，答案一致容易出现，必须结合证据支持度，不能仅凭 Yes/No 相同就停止。

证据支持阈值必须在开发集上预先校准，并在所有对比方法中固定。不能观察测试集结果后再调整阈值。

### 7.4 CONTINUE

适用条件：

- agent 答案不同；
- 当前证据覆盖基本充分；
- 分歧主要来自推理过程；
- 尚未达到最大回答轮数。

下一轮应要求 agent 针对对方的具体证据和推理进行反驳，而不是重复完整回答。

### 7.5 RETRIEVE

适用条件：

- 答案冲突；
- 证据覆盖不足；
- 存在未解决的实体、事实或时间冲突；
- 新检索有明确目标。

回退时必须将未解决状态传给检索阶段：

```json
{
  "trigger": "ANSWER_DISAGREEMENT_WITH_MISSING_EVIDENCE",
  "missing_information": "specific missing fact",
  "unresolved_claim": "claim to verify",
  "previous_conflict_type": "EVIDENCE_INSUFFICIENCY"
}
```

建议最多回退一次。否则系统可能在 retrieval-response 之间无限循环，并使调用成本失控。

### 7.6 VERIFY

适用条件：

- moderator 答案在多轮中反复变化；
- agent 形成共识但证据支持不足；
- 达到最大轮数后仍存在冲突；
- 冲突检测器和回答 agent 对证据状态判断不一致。

Verification Judge 应看到：

- 原始问题；
- 结构化证据及其 `doc_id`；
- 未解决冲突；
- 每轮答案历史；
- 每个答案引用的证据。

Judge 输出：

```json
{
  "final_answer": "answer",
  "supported": true,
  "supporting_doc_ids": ["D2"],
  "unresolved": false,
  "abstain": false,
  "reason": "short evidence-grounded reason"
}
```

如果仍无充分证据，开放域任务应允许输出“不确定/证据不足”；若数据集要求强制答案，则需要同时记录 `forced_answer=true`，避免把猜测当作可靠结论。

### 7.7 答案振荡检测

不能将一次答案变化直接判定为异常。建议至少满足以下一种情况才触发振荡：

- 三轮答案呈 `A -> B -> A`；
- 连续两轮 moderator 答案不同且证据集合未变化；
- agent 共识方向反复变化。

对于最多三轮的实验，简单规则足够，不需要额外训练振荡检测模型。

## 8. 控制器伪代码

```text
query_pool = retrieve(question)
conflict = diagnose(question, query_pool)

while conflict is unresolved and retrieval_budget remains:
    action = map_conflict_to_action(conflict)
    new_query = generate_query(question, query_pool, conflict, action)
    query_pool = update_query_pool(query_pool, new_query)
    conflict = diagnose(question, query_pool)

evidence = extract_structured_evidence(question, query_pool, conflict)
state = initialize_response_state()

while response_budget remains:
    answers = run_response_agents(question, evidence, state)
    state = update_state(state, answers, evidence, conflict)
    action = response_controller(state)

    if action == STOP:
        return state.supported_answer

    if action == RETRIEVE and feedback_budget remains:
        query_pool = targeted_retrieval(state.unresolved_claim)
        conflict = diagnose(question, query_pool)
        evidence = extract_structured_evidence(question, query_pool, conflict)
        continue

    if action == VERIFY:
        return verification_judge(question, evidence, state)

return verification_judge(question, evidence, state)
```

## 9. 与当前仓库实现的差距

当前 `model/adaptive_drag.py` 是前一版原型，已经实现：

- `single-hop / multi-hop / uncertain` 问题复杂度路由；
- 可选跳过 Retrieval Debate；
- Evidence Notes；
- Initial Answer Judge；
- 基于两个 agent 答案一致的回答早停；
- LLM 和 Retriever 调用计数。

当前实现尚未包含本文新方案的关键部分：

- 五类检索冲突识别；
- 主类型、次类型、严重度和文档级冲突定位；
- 冲突类型到查询策略的显式映射；
- 冲突前后状态及解决率记录；
- 回答阶段 `STOP/CONTINUE/RETRIEVE/VERIFY` 控制器；
- 回答阶段回退检索；
- 答案振荡检测；
- 有证据约束的 Verification Judge。

因此，本文档描述的是下一版目标方法，不能将当前实验结果直接标记为完整 CA-DRAG 的结果。当前结果只能作为：

```text
Adaptive DRAG prototype
```

或：

```text
Complexity Routing + Evidence Extraction + Agreement Early Stop
```

的实验结果。

## 10. 实验设计

### 10.1 硕士论文研究问题

整篇论文围绕四个研究问题组织，后续每一张主结果表都应明确回答其中一个问题：

1. `RQ1`：在统一生成模型、检索器、语料和评测脚本下，能否可靠复现原始 DRAG 相对 Naive RAG 和 MAD-RAG 的收益？
2. `RQ2`：证据支持的自适应回答控制，能否在不显著降低 EM/F1 的前提下减少回答轮数、token 和正确答案翻转？
3. `RQ3`：类型条件查询修复，是否比原始 DRAG 的通用 Query Expansion/Optimization 更容易恢复缺失证据并降低语义漂移？
4. `RQ4`：组合后的方法能否在普通问答集上保持性能，并在检索问题或冲突压力集上优于 DRAG？

实验顺序必须按 `RQ1 -> RQ2 -> RQ3 -> RQ4` 推进。原始 DRAG 尚未可靠复现前，不进入完整 CA-DRAG 主实验。

### 10.2 数据集与实验层级

#### A. 基线复现和普通问答

硕士论文最低需要覆盖三种任务形态：

| 数据集 | 作用 | 优先级 |
| --- | --- | --- |
| StrategyQA | 二元推理、回答早停、错误共识和效率分析 | 必做 |
| HotpotQA | 多跳检索、证据覆盖、缺失推理跳和答案格式 | 必做 |
| NQ 或 TriviaQA 二选一 | 单跳开放域问答，检验方法不是只对二元或多跳任务有效 | 推荐必做 |
| 2WikiMultihopQA | 第二个多跳数据集，用于增强结论外部有效性 | 资源允许时做 |
| PopQA | 长尾知识补充实验 | 资源允许时做 |

“全量复现”分三级执行，避免一开始耗尽 API 预算：

1. `Smoke`：每个数据集固定 100 条，仅检查程序、输出格式和调用统计。
2. `Development`：固定 300 条，用于 prompt、阈值和控制器开发，不作为最终论文主结果。
3. `Final`：使用官方完整 dev/test；若成本不可承受，预先固定不少于 500 条的 held-out 子集，并对所有方法使用完全相同的样本 ID。

优先完成 StrategyQA、HotpotQA 和一个单跳数据集的 `Final`。不要求为了形式完整而强行复现原论文全部六个数据集；如果只使用固定子集，论文中必须称为“受预算约束的复现”，不能写成完整复现。

最终实验统一使用本项目的 2018 Wikipedia 语料 `wiki18_100w.jsonl` 及其配套 full E5 index，所有方法共享同一语料快照、索引和检索参数。数据集自带 facts/supporting titles 只能用于标注、证据覆盖审计或机制上限实验，不能在正式端到端主表中替换 2018 语料。当前 2 万和 20 万随机子语料只用于开发与故障定位，不能作为论文最终主表，因为其 gold evidence coverage 过低。若数据集支持标题因 Wikipedia 版本差异无法在 2018 语料中恢复，必须报告覆盖率并从相应证据增强子实验中剔除，不能静默补入其他年份语料。

#### B. 检索问题和冲突压力测试

使用两类数据：

1. 自然冲突数据
   - 优先采用已有的 `CONFLICTS` 或 `ConfRAG` 等带真实冲突文档的数据；
   - 用于检验冲突识别、证据支持和回答行为，不强制所有样本都可执行查询修复。

2. 可控注入数据
   - 从 HotpotQA、NQ/TriviaQA 的 gold evidence 出发，保证正确答案在基础语料中可恢复；
   - 每种类型先构造 30--50 条开发样本，方向成立后扩展到每类至少 100 条最终样本；
   - 注入 `ENTITY_AMBIGUITY`、`EVIDENCE_INSUFFICIENCY`、`INTER_EVIDENCE_CONTRADICTION`、`TEMPORAL_CONFLICT` 和 `SEMANTIC_DRIFT`。

所有注入样本必须保存：

- 原始文档集合和注入后文档集合；
- 问题、gold answer 和 gold evidence；
- 主类型、可选次类型、冲突文档 ID；
- 期望查询动作和允许的等价动作；
- 修复后正确证据是否可恢复；
- 随机种子和生成脚本版本。

至少双人复核最终压力集中的一部分样本；如果只能单人标注，必须二次盲审并报告修改比例。

### 10.3 基线选择

基线分成“必须比较”“关键消融”和“资源允许”三组。论文主表不需要无上限堆方法，但必须覆盖普通 RAG、迭代检索、多智能体辩论和直接上游方法。

#### A. 必须比较的外部和上游基线

| 基线 | 必要性 | 主要比较问题 |
| --- | --- | --- |
| Naive RAG | 最基本下界 | 多智能体和控制器是否值得额外成本 |
| MAD-RAG | 回答辩论基线 | 收益来自辩论本身还是检索辩论 |
| IRCoT | 迭代检索推理基线 | 类型查询修复是否优于通用多步检索 |
| Original DRAG | 最直接上游方法 | 本文所有改进的主要对照 |
| Current Adaptive DRAG Prototype | 历史原型 | 证明新控制器确实修复旧版错误共识和压缩问题 |

如果 IRCoT 在当前 DeepSeek API 或统一语料设置下无法公平运行，可替换为仓库中能够稳定复现的 `FLARE`、`Iter-RetGen` 或 `Ret-Robust` 之一，但必须说明替换原因。Self-RAG 使用专用训练模型时不能直接和统一 DeepSeek 生成器做严格成本对比，只能作为参考结果。

#### B. 必须完成的内部方法和关键消融

| 编号 | 方法 | 回答的问题 |
| --- | --- | --- |
| B0 | Original DRAG | 统一基准 |
| B1 | DRAG + Raw Documents + Evidence Notes | 排除 Evidence Notes 有损替代原文的影响 |
| B2 | DRAG + Evidence-supported Response Controller | 单独验证主创新 |
| B3 | B2 去掉 evidence support，仅 agreement early stop | 验证证据约束是否必要 |
| B4 | B2 去掉 initial-answer preservation/verifier | 验证是否减少正确答案翻转 |
| B5 | DRAG + Binary Sufficiency + Generic Expansion | 类型策略的弱基线 |
| B6 | DRAG + Direct Action Prediction，不输出五类标签 | 检验是否真的需要显式分类 |
| B7 | DRAG + Type-conditioned Query Policy | 单独验证扩展创新 |
| B8 | Full Method | 验证两个创新组合后的总体效果 |

`B6` 非常重要。如果直接预测 `KEEP/EXPAND/CONSTRAIN/VERIFY/ROLLBACK` 与五类分类策略效果相同，则不应把冲突分类作为核心贡献。

#### C. 资源允许时的外部冲突基线

- Taxonomy-aware prompting：把 gold 或预测冲突类型直接提供给生成器；
- 公开 conflict-aware RAG 方法中代码、数据和任务设置最接近的一种；
- Generic LLM critic + query rewrite：不使用本文结构化状态的通用 agentic RAG 修复基线。

外部冲突基线只在数据和评测协议兼容时加入，不为了数量强行复现不可比方法。

### 10.4 主要指标

回答质量：

- EM
- F1
- Accuracy

检索质量：

- Recall@k
- Answer Recall
- Gold Evidence Recall
- 新查询带来的证据恢复率

冲突检测：

- Macro-F1
- 每类 Precision/Recall/F1
- `UNKNOWN` 比例
- 严重度或置信度校准误差

策略有效性：

- Query Action Accuracy
- Conflict Resolution Rate
- Conflict Resolution Gain
- 无效查询率
- Semantic Drift Rate

回答稳定性：

- Unsupported Consensus Rate
- Answer Flip Count
- Oscillation Rate
- Verification Resolution Accuracy

效率：

- Average LLM Calls
- Average Retriever Calls
- Average Input/Output Tokens
- Average Debate Rounds
- Retrieval Feedback Rate
- Verification Rate
- Average Latency

仅统计 LLM 调用次数不足以证明效率提升，因为 Conflict Detector 和 Verification Judge 会新增调用。必须同时报告 token 和总延迟。

### 10.5 统一实验协议

在重新运行任何主实验前，先完成以下基础工作：

1. 统一后处理
   - 所有方法使用同一个 dataset-level answer parser；
   - StrategyQA 统一解析 Yes/No；
   - HotpotQA 等开放问答使用官方风格 normalization、EM 和 token F1；生成端输出最短充分答案跨度，实体优先证据中的规范名称，问题已给出单位时不重复单位；
   - 修复后用同一脚本重算历史结果，避免方法间格式处理不公平。

2. 固定开发集和最终评测集
   - prompt、阈值和停止规则只能在 train 或 development 子集上调整；
   - 最终 held-out 样本在方案确定前冻结，不根据其错误案例继续改 prompt；
   - 所有方法使用相同样本 ID 和顺序。

3. 为每次运行保存 `run manifest`
   - git commit；
   - prompt 版本或 hash；
   - 生成模型名称、API 日期和 generation parameters；
   - corpus 文件 hash、文档数、index `ntotal`；
   - dataset 文件 hash、样本 ID、随机种子；
   - 完整命令、依赖版本和开始/结束时间。

4. 保留可审计中间结果
   - 原始检索文档及全局唯一 `doc_id`；
   - Evidence Notes 中每条 claim 对应的原文 span；
   - 每轮 agent answer、moderator answer、controller state 和 action；
   - 每次调用的输入/输出 token、延迟和异常重试次数。

当前两个名义配置相同的 2 万文档 Adaptive DRAG 运行分别得到 0.47 和 0.77，说明只保存 YAML 参数不足以复现实验。后续没有 commit 和 prompt hash 的运行不得进入论文主表。

### 10.6 接下来实际要运行的实验

按以下表格执行，不要直接从旧 Prototype 跳到 Full Method：

| 顺序 | 实验 | 数据 | 方法 | 进入下一阶段的条件 |
| --- | --- | --- | --- | --- |
| E0 | 复现管线 smoke test | 三个普通 QA 数据集各 100 条 | Naive RAG、MAD-RAG、IRCoT、DRAG | 输出可解析、调用统计完整、相同样本可重复运行 |
| E1 | 原始 DRAG 基线复现 | StrategyQA、HotpotQA、NQ/TriviaQA | Naive RAG、MAD-RAG、IRCoT、DRAG | DRAG 结果稳定，差异可由 paired bootstrap 解释 |
| E2 | 回答控制器消融 | 同 E1，先 300 条开发集 | B0--B4 | 减少 correct-to-wrong flip，质量达到非劣，token 有下降 |
| E3 | 离线检索问题诊断 | 压力集 | Binary、Direct Action、Five-type Detector | Macro-F1、混淆矩阵和人工错误分析达到预设标准 |
| E4 | 查询修复策略 | 压力集 | B5--B7 | B7 的 evidence recovery 明显高于 B5，且优于或补充 B6 |
| E5 | 完整方法主实验 | 普通 QA + 压力集 | 必须基线 + B2、B7、B8 | 普通集不显著退化，压力集提高，成本可接受 |
| E6 | 最终稳健性实验 | 最终 held-out | 最强基线与最终方法 | 三个种子或 bootstrap CI、错误案例和成本分析完整 |

其中 `E2` 是当前最高优先级，因为已有实验直接显示回答辩论会把正确初始答案翻转为错误答案。`E3/E4` 在 `E2` 完成后离线进行，不必等待完整回答到检索闭环。

## 11. 消融实验

硕士论文至少完成以下六组消融。前四组验证主创新，后两组验证扩展创新。

### 11.1 Raw Documents 与 Evidence Notes

```text
Raw Documents only
vs
Evidence Notes only
vs
Raw Documents + Evidence Notes with doc_id/span
```

验证旧原型的性能下降是否来自有损证据压缩。最终方法不得让自由文本 Evidence Notes 完全替代原始文档。

### 11.2 回答轮数控制

```text
Fixed three response rounds
vs
Agreement-only early stop
vs
Evidence-supported adaptive stop
```

验证自适应控制是否同时降低成本和 problem drift。

### 11.3 初始答案保护

```text
No initial-answer preservation
vs
Verify when final answer differs from initial answer
```

重点报告：`initial correct -> final wrong`、`initial wrong -> final correct` 和净修复数。

### 11.4 去掉证据支持与稳定性约束

```text
Agreement + evidence support + stability
vs
Agreement only
```

检查简单共识是否产生 Unsupported Consensus，验证稳定性状态是否具有额外价值。

### 11.5 检索诊断和动作选择

```text
Binary sufficient/insufficient + Generic Expansion
vs
Direct Action Prediction
vs
Five-type Detector + Type-specific Query Policy
```

这是验证扩展创新的核心消融。如果 Five-type 方法不优于 Direct Action，则将类型标签降为解释性分析工具。

### 11.6 去掉回答到检索反馈

```text
STOP/CONTINUE/RETRIEVE/VERIFY
vs
STOP/CONTINUE/VERIFY
```

只在前五组实验成立后执行。验证一次目标检索反馈是否能修复证据缺失，以及额外 token 和延迟是否值得。

## 12. 成功标准

不能仅以总体准确率略有提升作为成功标准。以下阈值作为实验前的 go/no-go 规则，避免观察最终结果后再修改判断标准。

1. 基线复现
   - 同一 commit、prompt、样本和索引重复运行后，主要指标差异落在预先报告的置信区间内；
   - Original DRAG 的中间轨迹、调用数和最终答案均能被完整保存；
   - full-corpus 至少完成 StrategyQA、HotpotQA 和一个单跳数据集的最终评测。

2. 回答控制器
   - 相对 DRAG 的 EM/F1 达到非劣，并且质量—成本权衡不能被 `Fixed-1` 或 `Agreement-only` 支配；建议最终实验预设非劣界值为 `1.0 percentage point`，开发小样本不做非劣宣称；
   - `initial correct -> final wrong` 数量相对旧 Prototype 至少下降 30%，目标下降 50%；
   - 平均回答阶段 token 或延迟至少下降 10%，或在质量提升时形成明确 Pareto 优势；
   - Unsupported Consensus Rate 明显下降。

3. 检索问题检测
   - 五类开发集 Macro-F1 建议达到 0.70 以上，且不存在样本充足但 F1 接近随机的类别；
   - 必须同时报告每类 Precision/Recall/F1、混淆矩阵和 `UNKNOWN` 比例；
   - 若类型高度混淆，应合并为更少的动作导向状态，不为保持“五类”而强行分类。

4. 查询修复
   - 类型条件策略相对 Generic Expansion 的 Gold Evidence Recall 或 Evidence Recovery 至少提高 5 个百分点，且 paired bootstrap 置信区间不跨 0；
   - 无效查询率和 Semantic Drift Rate 不高于 Original DRAG；
   - 必须与 Direct Action Prediction 比较。若二者无显著差异，删除“细粒度分类带来性能收益”的主张。

5. 完整方法
   - 普通 QA 上不显著低于 DRAG；
   - 检索问题或冲突压力集上明显优于 DRAG；
   - 报告加入 detector、verifier 和反馈检索后的端到端 token、调用数和延迟；
   - 如果完整组合不如单独的回答控制器，硕士论文可以只保留主创新，不必强行保留闭环。

统计上最终主表使用至少三个随机种子，或在同一固定样本上报告 paired bootstrap 95% CI；二元正确率同时报告 paired McNemar 检验。100 条单次运行只能作为开发结果。

## 13. 风险与应对

### 风险一：冲突类型相互重叠

实体混淆可能同时导致语义漂移，时间冲突也可能表现为文档矛盾。

应对：

- 使用主类型和次类型；
- 为标注者提供可操作定义；
- 报告混淆矩阵；
- 允许 `UNKNOWN`，不要强制错误分类。

### 风险二：新增检测器抵消早停节省

如果每轮检索和回答都新增独立 LLM Judge，总成本可能高于 DRAG。

应对：

- 合并 Evidence Extractor 与 Conflict Detector；
- 复用 DRAG 已有 retrieval judge 的调用；
- 仅在状态不确定时调用 Verification Judge；
- 报告端到端成本，而不是只报告回答辩论轮数。

### 风险三：错误共识

两个 agent 可能都受同一错误证据影响。

应对：

- 早停必须要求答案一致和证据支持；
- 保留一个弱依赖检索内容的 agent；
- 高风险冲突未解决时禁止早停。

### 风险四：回退检索造成循环

应对：

- 最多允许一次回答到检索回退；
- 设置总调用预算；
- 重复查询不再执行；
- 预算耗尽时进入 VERIFY。

### 风险五：合成冲突与真实冲突不一致

应对：

- 同时使用自然冲突样本和可控注入样本；
- 对合成样本进行人工抽检；
- 分开报告自然集和合成集结果。

### 风险六：时间冲突难以验证

应对：

- 问题必须提供明确时间点或截止时间；
- 文档保留来源时间；
- 不使用无法确定发布时间的文本评估时间冲突。

## 14. 分阶段实现计划

### 阶段零：冻结实验协议

- 统一所有方法的答案后处理；
- 增加 run manifest、prompt hash、token 和 latency 记录；
- 固定 development 与 held-out 样本；
- 修复 baseline prompt 和方法间评测口径不一致的问题；
- 给历史 0.47 与 0.77 运行标记为不同 prompt 版本，不再混为同一方法结果。

完成标志：同一方法可以从保存的命令和 manifest 重新运行，结果文件能追溯到唯一 commit。

### 阶段一：原始 DRAG 基线复现

- 先在 100 条样本上运行 Naive RAG、MAD-RAG、IRCoT、Original DRAG；
- 再在 full corpus 上完成 StrategyQA、HotpotQA、NQ/TriviaQA 的开发和最终运行；
- 保存每轮查询、检索文档、agent 输出和 moderator 输出；
- 对比原论文趋势，但不要求在不同生成模型下逐点复现原论文绝对数值。

完成标志：得到可信的 Original DRAG 主基线表，并能解释与原论文数值差异来自模型、语料、样本或实现中的哪一项。

### 阶段二：主创新——证据支持的回答控制器

- 回答阶段同时输入 raw documents 和带 `doc_id/span` 的 Evidence Notes；
- 实现 `STOP/CONTINUE/VERIFY`；
- STOP 同时要求答案一致、证据支持、无高风险未解决状态和答案稳定；
- 当辩论最终答案不同于初始答案时触发 verifier；
- 先不实现回答到检索回退。

完成标志：完成 B0--B4 消融，正确答案翻转下降，普通 QA 达到非劣且 token/延迟下降。

当前状态（2026-07-16）：原通用 controller/verifier 未通过第 19 节的开发 go/no-go。该阶段不能标记完成；下一版本必须从 `Fixed-1`、`Agreement-only` 和保存的 Fixed-3 轨迹出发，研究证据门控答案更新或难例路由，而不是继续扩大当前 verifier。

### 阶段三：扩展创新——离线检索问题诊断

- 构建带标签的小型压力测试集；
- 同时实现 Binary Detector、Direct Action Prediction 和 Five-type Detector；
- 不立即接入 DRAG 查询循环；
- 报告每类 F1、混淆矩阵、`UNKNOWN` 和人工错误案例。

完成标志：Five-type Detector 达到预设 Macro-F1；否则合并类别或直接采用动作导向状态。

当前状态（2026-07-16）：Five-type Detector Macro-F1 为 0.1076，低于 Direct Action 的 0.4244，已触发停止规则。阶段三暂停；不得直接进入阶段四，除非重设计方法在新的冻结、人工复核压力集上超过 Direct Action。

### 阶段四：类型条件查询修复

- 显式实现类型到查询动作映射；
- 保留 `issue_before`、执行动作、新查询、新证据和 `issue_after`；
- 与 Original DRAG、Generic Expansion 和 Direct Action Prediction 对比；
- 核心指标是证据恢复率，不是只看最终 EM/F1。

完成标志：类型策略在压力集上显著优于 Generic Expansion，并说明相对 Direct Action 的额外价值。

### 阶段五：完整方法与可选回退检索

- 组合回答控制器和查询修复策略；
- 只有回答控制器发现明确未解决 claim 时才允许 `RETRIEVE`；
- 最多回退一次，禁止重复查询；
- 达到预算后进入 VERIFY。

完成标志：普通 QA 不显著退化、压力集提高，并完整报告反馈触发率、修复率和额外成本。

### 阶段六：论文最终实验

- 冻结代码、prompt 和阈值；
- 运行最终 held-out，禁止继续根据错误案例改方法；
- 输出主结果、消融、效率、显著性、检索覆盖和错误分析五组表；
- 至少分析成功修复、错误共识、错误检索动作、无法恢复证据四类案例。

若按 10--12 周安排，可参考：阶段零至一 3 周，阶段二 2 周，阶段三至四 3 周，阶段五 1 周，最终实验和论文整理 2--3 周。若时间不足，优先保证阶段零、一、二和最终实验，阶段五可以删除。

## 15. 论文贡献的稳妥写法

英文建议：

1. We identify that DRAG's fixed-round response debate can introduce unnecessary computation and overturn initially correct answers when agreement is not grounded in auditable evidence.

2. We design an evidence-state response controller that dynamically stops debate, continues reasoning, or invokes verification according to answer agreement, claim-level evidence support, and cross-round stability.

3. We further investigate an action-oriented retrieval repair mechanism that maps diagnosed retrieval issues to constrained query actions and measures whether missing or conflicting evidence is actually recovered.

中文建议：

1. 本文指出，DRAG 的固定轮回答辩论不仅增加计算开销，还可能在缺少可审计证据约束时形成错误共识并推翻正确初始答案。

2. 本文提出证据状态驱动的回答控制器，根据答案一致性、claim 级证据支持和跨轮稳定性，在停止、继续辩论和证据验证之间动态选择。

3. 本文进一步研究动作导向的检索问题修复机制，将可诊断的检索问题映射到受约束查询动作，并显式评估缺失或冲突证据是否得到恢复。

在没有完成完整文献检索和显著性实验之前，不应使用：

- “首次提出冲突感知 RAG”；
- “彻底解决 RAG 冲突”；
- “显著降低成本且提高所有任务性能”；
- “自动保证答案事实正确”。

## 16. 最终建议

对于硕士论文，该方向可以继续，但论文不能建立在当前 2 万或 20 万文档 Prototype 的 0.77 单次结果上。正确顺序是先完成可靠的 Original DRAG 基线，再验证主创新，最后决定是否保留检索问题分类和跨阶段反馈。

论文主线候选建议收缩为：

- 主候选：证据门控的答案更新、初始答案保护和难例辩论路由，必须证明不被 Fixed-1/Agreement-only 支配；
- 扩展候选：动作导向的检索问题诊断与查询修复，当前 Five-type 版本暂停；
- Evidence Notes 只作为带 `doc_id/span` 的控制状态，不能有损替代 raw documents；
- 一次回答到检索反馈作为可选完整版本，不是毕业的必要条件。

硕士论文最小可行版本建议实现：

```text
Reliable Original DRAG Reproduction
  + Raw Documents with Auditable Evidence Notes
  + Agreement/Hard-case Response Routing
  + Evidence-gated Initial-answer Preservation
  + Verifier only after an independent go/no-go test
```

该最小版本只有在严格优于 `Fixed-1` 或 `Agreement-only` 的质量—成本权衡后，才足以形成一篇结构完整的硕士论文。不能因为相对 `Fixed-3` 节省调用，就默认自适应控制器贡献已经成立。

只有在最小版本达到成功标准后，再加入：

```text
Retrieval Issue Detector
  + Direct Action / Type-specific Query Policy Comparison
  + One-shot Targeted Retrieval Feedback
```

如果类型条件策略不能显著提高证据恢复率，应主动删除该模块，把五类标签降为错误分析工具；这不会破坏硕士论文主线。相反，强行保留无效模块会使论文贡献不清、消融失去解释力。

最终论文建议至少包含以下结果：

1. Original DRAG 可靠复现表；
2. 最终方法与 Naive RAG、MAD-RAG、IRCoT、Original DRAG 的主结果表；
3. Raw docs、证据支持早停、初始答案保护、检索策略的消融表；
4. LLM calls、retriever calls、tokens、latency 的效率表；
5. Evidence Recall、Unsupported Consensus、Answer Flip 的过程指标表；
6. paired bootstrap/McNemar 显著性与成功/失败案例分析。

不应同时加入复杂规划器、训练式路由、多模型投票和无限检索反馈。硕士论文的评价重点是问题定义清楚、实验可复现、对照公平、结论由证据支持，而不是模块数量。

## 17. 当前可行性实验进展

### 17.1 实验定位

在本地无法运行 full E5 index 的条件下，已先完成回答阶段可行性验证：

- 复用已保存的 `QueryStage_QueryPool`，不调用 E5；
- 使用 StrategyQA `metadata.facts` 构造 evidence-complete oracle 条件；
- 前 20 条用于协议 smoke test；
- 剩余 80 条作为零 ID 重叠的 held-out；
- 比较 Raw 固定三轮、Raw + Evidence Notes 固定三轮和证据支持控制器。

该实验只验证回答控制机制，不验证端到端检索性能。

### 17.2 Held-out 80 条结果

| 方法 | Accuracy | Avg calls | Avg tokens | Initial correct -> final wrong |
| --- | ---: | ---: | ---: | ---: |
| Raw fixed 3 rounds | 0.7875 | 9.00 | 6,747 | 8 |
| Raw + Notes fixed 3 rounds | 0.9000 | 10.00 | 8,934 | 2 |
| Evidence-supported controller | 0.9125 | 5.30 | 4,544 | 0 |

配对结果：

- Raw + Notes 相对 Raw：`+11.25 pp`，McNemar `p=0.0225`；
- Controller 相对 Raw：`+12.5 pp`，McNemar `p=0.0213`；
- Controller 相对 Raw + Notes：`+1.25 pp`，McNemar `p=1.0`，bootstrap 95% CI 为 `[-2.5 pp, +6.25 pp]`。

Controller 相对 Raw + Notes：

- calls 下降 47.0%；
- tokens 下降 49.1%；
- summed API latency 下降 43.1%；
- 正确初始答案被后续辩论翻错从 2 条下降为 0 条。

### 17.3 当前可以支持的结论

1. 在 evidence-complete oracle 条件下，可审计 Evidence Notes 相对纯 Raw debate 提高了回答质量。
2. 自适应控制器与 Raw + Notes 固定三轮的观察质量相近，同时大幅减少调用、token 和有害答案翻转；但第 19 节补充的 `Fixed-1` 对照表明，这一比较尚不足以证明控制器本身有效。
3. 固定三轮并非总是必要：80 条中 79 条在第一轮结束，只有 1 条使用第二轮，没有样本需要第三轮。
4. STOP 仍可能保留错误初始答案；当前有 1 条 Controller-only loss，需要继续校准支持度和停止条件。

### 17.4 当前不能支持的结论

- 不能声称提高了端到端 RAG 性能，因为 gold facts 被作为 oracle evidence 加入；
- 不能声称 Controller 严格优于 Raw + Notes，因为二者质量差异不显著；
- 不能按 `1 pp` 非劣界值声称非劣，因为当前置信区间下界为 `-2.5 pp`；
- 不能证明五类检索问题策略有效，因为本实验没有执行查询修复。

### 17.5 下一门槛

1. 冻结 v2 controller prompt，不再使用这 100 条样本调参；
2. HotpotQA 的 `wiki18` 标题匹配证据增强实验已完成，结果见第 18 节；该实验不能称为官方 oracle，因为标题和答案覆盖不保证关系证据完整；
3. 完成 Original DRAG 的标准检索复现后，再运行端到端 Controller vs DRAG；
4. 五类检索问题检测仍按离线压力集单独验证，不与回答控制器实验混合。

详细运行记录见：

```text
output/cached_response_ablation/strategyqa_goldfacts_heldout80_v2/
```

## 18. HotpotQA + 2018 Wikipedia 证据增强验证

### 18.1 实验口径与证据覆盖

为保持与原项目一致，本实验没有引入 HotpotQA 官方 2017 原始段落，而是使用 `wiki18_100w.jsonl`：

- 从 100 条已有 HotpotQA DRAG 缓存样本提取 200 个去重 supporting titles；
- 在 2018 Wikipedia 语料中恢复到 177/200 个标题；
- 78/100 条样本的全部 supporting titles 均有匹配；
- 使用其中 64 条同时满足“标题完整匹配”且“答案文本出现（Yes/No 例外）”的样本；
- 前 10 条用于协议 smoke/development，剩余 54 条为冻结 prompt 后的 held-out；
- 比较 `Raw fixed3`、`Raw + Notes fixed3` 和 `Controller`，报告官方风格 EM、token F1、调用数和 token。

该条件应称为 `wiki18 title-matched evidence enrichment`，不能称为 evidence-complete oracle。`dev_2615` 的支持标题和答案文本虽然均覆盖，但缺少“当前副队长”关系证据，证明标题/答案覆盖只是必要条件，不是证据充分性的充分条件。

### 18.2 Held-out 54 条结果

| 方法 | EM | F1 | Avg calls | Avg tokens | Initial correct -> final wrong |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw fixed 3 rounds | 0.7407 | 0.8472 | 9.00 | 15,252 | 1 |
| Raw + Notes fixed 3 rounds | 0.7593 | 0.8533 | 10.00 | 19,033 | 0 |
| Evidence-supported controller | 0.7593 | 0.8533 | 5.56 | 9,838 | 0 |

配对统计：

- Raw + Notes 相对 Raw：EM `+1.85 pp`，bootstrap 95% CI `[-3.70 pp, +9.26 pp]`，McNemar `p=1.0`；F1 `+0.62 pp`，95% CI `[-4.94 pp, +6.17 pp]`。
- Controller 相对 Raw + Notes：54/54 最终预测完全一致，EM/F1 差值均为 0；calls 下降 44.4%，tokens 下降 48.3%，summed API latency 下降 37.6%。
- Controller 行为：28 次 STOP、26 次 VERIFY、0 次最终 CONTINUE；53/54 在第一轮结束，1/54 使用第二轮，无样本使用第三轮。

实际付费运行（包括完整固定三轮对照轨迹）共 1,107 个成功 API 调用、8 次超时重试、1,853,279 prompt tokens、107,160 completion tokens、1,960,439 total tokens。Controller 的成本是部署时反事实成本；实验实际仍支付了固定三轮对照的后续调用。

### 18.3 收益、失败和可支持结论

Evidence Notes 相对 Raw 只有 3 条 EM 不一致案例：

- 改善 `dev_3449`：`19th -> 19th-century`；
- 改善 `dev_5027`：`34 -> 34 days`；
- 损失 `dev_2615`：`Ben Stokes -> None of the above`，原因是 2018 匹配段落中缺少目标关系，Evidence Notes 为空，verifier 也无法从缺失证据中恢复答案。

因此当前结果支持：

1. 自适应控制器在开放答案、多跳、2018 语料证据增强条件下完整保持了 Raw + Notes 固定三轮的观察质量，同时将回答阶段调用和 token 近乎减半；该结论只针对 `Fixed-3` 对照；
2. 固定三轮回答辩论在该条件下基本不必要；但第 19 节的 `Fixed-1` 对照显示，当前控制器尚未证明具有超过最简单停止策略的独立价值；
3. Evidence Notes 在 HotpotQA 上只表现为小幅、非显著的净质量变化，其质量增益不是跨数据集稳定结论；
4. 控制器只能管理已有证据和回答轨迹，不能补偿关系证据缺失；检索覆盖/查询修复必须作为独立扩展验证。

当前不能声称：

- 不能声称 HotpotQA EM/F1 显著提高；
- 不能把该结果写成 full-index 端到端 RAG 结果；
- 不能把标题匹配证据增强写成 official oracle/evidence-complete；
- 不能据此证明五类检索问题策略有效。

详细记录见：

```text
output/cached_response_ablation/hotpotqa_wiki18_titlematch_heldout54_v2/
```

### 18.4 下一实验门槛

1. `wiki18_20w` 同样本回答策略审计已完成，结果见第 19 节；
2. full E5 可运行后，在相同 `wiki18_100w` 语料、样本 ID 和生成配置上完成最终端到端主表；
3. 针对 `dev_2615` 类“标题/答案出现但关系缺失”样本，单独验证 Evidence Sufficiency detector 和查询修复，不再把证据覆盖简化为 answer-in-context；
4. 在 full-index 配对实验真正超过 Fixed-1/Agreement-only 之前，不能把“证据支持的自适应回答控制实现质量-成本 Pareto 改善”写成已成立贡献；Evidence Notes 仍只是控制状态，而不是独立稳定增益模块。

## 19. 立即工作完成后的严格 Go/No-go 审计

### 19.1 补齐 Fixed-1 后，原效率结论发生变化

利用已经付费保存的完整轨迹，零新增 API 调用重建 `Fixed-1/2/3`、`Agreement-only`、`Controller-no-verifier` 和完整 Controller。

| 数据条件 | 方法 | EM | F1 | Avg calls | Avg tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| StrategyQA gold-facts held-out 80 | Raw + Notes Fixed-1 | 0.9125 | 0.9125 | 4.00 | 3,417 |
| StrategyQA gold-facts held-out 80 | Controller | 0.9125 | 0.9125 | 5.30 | 4,544 |
| HotpotQA Wiki18 title-match held-out 54 | Raw + Notes Fixed-1 | 0.7593 | 0.8533 | 4.00 | 7,707 |
| HotpotQA Wiki18 title-match held-out 54 | Controller | 0.7593 | 0.8533 | 5.56 | 9,838 |

两组中 Controller 与 Raw + Notes Fixed-1 的最终预测均完全一致，但 Controller 分别多用 1.30 和 1.56 次平均调用。因此：

> 当前 Controller 相对 Fixed-3 的成本下降是真实的，但它被 Fixed-1 严格支配，不能再把“相对固定三轮省成本”直接写成主创新已经成立。

该结论不否定研究问题，而是否定当前证据强度。后续任何控制器都必须同时与 `Fixed-1` 和 `Agreement-only` 比较。

### 19.2 Wiki18-20w 同样本正式实现审计

五个新回答策略使用完全相同的 20 条 StrategyQA 样本和从 Original DRAG 保存的同一份 `QueryStage_QueryPool`；所有新策略的记录检索调用均为 0，因此可隔离回答阶段。`wiki18_20w` 只用于开发，不进入最终论文主表。

| 方法 | Accuracy | Avg response LLM calls | Verifier uses | 备注 |
| --- | ---: | ---: | ---: | --- |
| Fixed-1 | 0.50 | 4.00 | 0 | 最便宜强基线 |
| Fixed-3 | 0.55 | 10.00 | 0 | 完整三轮轨迹 |
| Agreement-only | 0.55 | 4.75 | 0 | 与 Fixed-3 20/20 同预测 |
| Controller-no-verifier | 0.55 | 5.00 | 0 | 与 Agreement-only 20/20 同预测 |
| Full Controller | 0.45 | 5.90 | 18 | verifier 造成净损失 |

严格配对变化：

- Fixed-1 到 Fixed-3/Agreement-only：只修改 `train_1703`，由错误 `Yes` 恢复为正确 `No`；
- Fixed-3 与 Agreement-only：预测完全一致，Agreement-only 平均少 5.25 次回答调用；
- Agreement-only 与 no-verifier Controller：预测完全一致，但后者每条多一次 LLM controller 调用；
- no-verifier 到完整 Controller：`train_744` 和 `train_893` 均由正确 `Yes` 被 verifier 改为错误 `No`，没有任何反向恢复；准确率净下降 10 pp，精确 McNemar `p=0.5`。样本很小，不能据此声称显著退化，但足以触发预先设定的开发停止规则。

历史同语料前 20 条仅供上下文：Naive RAG `0.35`、Original DRAG `0.55`、旧 Adaptive DRAG `0.60`。这些历史运行的回答提示和实现不同，不能作为新策略之间的严格主对照。

正式结论：

1. **当前 verifier：No-go。** 不再扩大样本或进入 full-index 最终运行；
2. **当前 LLM controller prompt：No-go。** 在本组样本上与 Agreement-only 同质量却多一次调用；
3. **Agreement-only：保留为强基线，不冒充创新。** 它证明动态停止有潜在效率价值，但规则本身过于简单，不能单独支撑论文贡献；
4. **主创新候选需要改写为证据门控的答案更新/初始答案保护或难例路由，并先从 Fixed-3 保存轨迹离线重建，避免继续付费试错。**

详细报告：

```text
output/deepseek-chat/Evidence-Controlled DRAG/wiki18_20w_strategyqa20_development/report.md
```

### 19.3 检索问题压力集结论

已从 HotpotQA 的 Wiki18 标题匹配证据中选择 5 个基础问题，构建 30 条平衡开发压力样本，每类 5 条：`NONE`、实体歧义、证据不足、证据矛盾、时间冲突、语义漂移。`NONE` 和语义漂移使用真实 Wiki18 段落；歧义、矛盾、时间样本包含显式标记的受控合成扰动。因此该集合只能用于协议开发，不能作为最终自然冲突基准。

| 方法 | Accuracy | Macro-F1 | Action accuracy |
| --- | ---: | ---: | ---: |
| Binary sufficiency | 0.7000 | 0.5076 | — |
| Direct action | 0.4333 | 0.4244 | 0.4333 |
| Five-type detector | 0.2000 | 0.1076 | 0.3667 |

Five-type detector 对实体歧义、证据矛盾、时间冲突和语义漂移的 F1 均为 0，大量预测塌缩到 `EVIDENCE_INSUFFICIENCY`。Direct Action 也没有识别任何 `CONSTRAIN` 样本，并漏掉 9/10 个 `VERIFY` 样本。Binary detector 虽然对 issue 类召回较高，但 5 个干净 `NONE` 只正确放行 1 个。

因此：

1. **当前 Five-type Detector：No-go，不接入 DRAG 检索循环；**
2. **Direct Action 只保留为必须比较的开发基线，不是可部署模块；**
3. 显式 `issue -> action` 接口和保守 `UNKNOWN -> EXPAND` 回退可以保留，但分类 prompt 不再扩大付费实验；
4. 只有新检测器在新冻结、人工复核的压力集上超过 Direct Action，才恢复类型条件查询修复实验。

本次诊断实际使用 90 个成功 API 调用、2 次重试、122,991 prompt tokens、10,648 completion tokens，共 133,639 tokens。详细报告：

```text
output/retrieval_issue_diagnostics/wiki18_hotpot_dev30_v1/report.md
```

### 19.4 当前到底有几个创新点

按严格论文标准，当前有两个**候选研究点**，但还没有两个已经被实验验证的贡献：

1. 主候选：证据门控的回答更新、初始答案保护与难例辩论路由；当前通用 verifier/controller 实现已被开发实验否决，需要重设计后再验证；
2. 扩展候选：检索问题诊断驱动的查询动作；当前五分类实现已被否决，暂不纳入硕士论文最小版本。

Evidence Notes、稳定 ID、严格 JSON、调用/token/翻转记录属于支撑机制和实验基础设施，不应拆成独立创新点。Agreement-only 是必要强基线，也不应包装为创新。

所以目前最准确的判断是：

> 方向仍可继续，但“当前版本已经足以立足”这一说法不成立。服务器全量实验的首要任务是寻找超过 Fixed-1/Agreement-only 的证据门控更新规则；如果找不到，应及时收缩或更换主创新，而不是全量运行已被小样本否决的模块。

## 20. 有服务器后的执行顺序

完整命令、资产校验、硬件门槛、分阶段停止规则和最终基线表见：

```text
SERVER_FULL_WIKI18_RUNBOOK.md
```

立即执行顺序：

1. 校验 2018 Wikipedia corpus 与 E5 full index 的文件、行数和向量数；
2. 运行 full-index Original DRAG 10 条 smoke test，确认内存、QueryPool、token 记录和失败恢复；
3. StrategyQA 100 条只运行一次 live Original DRAG，冻结样本与 QueryPool；
4. 在同一缓存上比较 Fixed-1、Fixed-3、Agreement-only、Controller-no-verifier；
5. 先做配对质量、调用、实际 provider tokens 和答案翻转分析，再决定是否进入 HotpotQA/300 条；
6. 当前 verifier 和 Five-type Detector 不运行 100/300/500 条；
7. 最终 500 条主表只包含通过 100 与 300 条开发门槛的修订方法。

正式实现现在会为 DRAG 和 Evidence-Controlled DRAG 保存每条样本的成功 API 调用数、prompt/completion/total tokens、成功调用延迟和逐调用 usage 事件。全量付费前必须先通过单元测试和 10 条 smoke test，不能在 token 字段缺失时继续扩大运行。

## 21. 本地 Llama 开发验证（2026-08-30）

所有结果均使用本地 `Llama-3.1-8B-Instruct`、已保存的 StrategyQA QueryPool，且仅为开发诊断；不能与原论文的 500 条主表直接比较。

### 21.1 短 JSON 回答控制

在前一次 5 条试验中，长自由文本使所有样本进入二轮、平均 7 次调用且准确率为 0.60。将 Evidence Notes、双方回答和仲裁器统一为“答案字段优先”的短 JSON 后，在未重叠的 10 条样本上得到：Fixed-1 `0.60`、证据门控 `0.60`、平均调用 `4.3`、二轮触发 `1/10`、允许更新 `0/10`。

短 JSON 消除了由截断和 `Unknown` 引起的大量伪分歧，成本明显下降；但 10 条中模型首轮输出 9 个 `No`，4 个金标为 `Yes` 的题全部答为 `No`。它把 `INSUFFICIENT` 当作回答 `No` 的理由，双方会在这个偏置上达成一致。因此“仅在角色分歧时路由”的规则不足以发现需要补证据的题。

结果：

```text
output/llama_concise_dev10_20260830/summary.json
```

### 21.2 一次定向补检索

在同一 10 条上，仅当首轮仲裁 JSON 的 `status == INSUFFICIENT` 时，使用问题和其 `missing_premises` 在本地 Wiki18-20w E5 索引检索 Top-3，并由 Llama 单次复答。路由不使用金标；金标只用于最后计算 accuracy。

| 方法 | Accuracy | 触发补检索 | 错误修正 | 正确变错 |
| --- | ---: | ---: | ---: | ---: |
| 首轮 Fixed-1 | 0.60 | — | — | — |
| 一次定向补检索后直接复答 | 0.50 | 5/10 | 0 | 1 |

两个需要修正的 `Yes` 样本（Ohio University president / Stone Cold Steve Austin）均未在 20w Top-3 中找回缺失事实，因此仍为 `No`。相反，`Can a believer in agnosticism become pope?` 在检索到相关但不充分的天主教页面后从正确 `No` 变为错误 `Yes`。这表明当前版本同时存在**查询覆盖不足**和**检索后过度改答**，不能扩大到 100/300/500 条，也不能把“一次定向补检索”写为已验证贡献。

结果：

```text
output/llama_targeted_retrieval_dev10_20260830/summary.json
```

### 21.3 下一步收缩

停止扩大当前的“`INSUFFICIENT` -> 检索 -> 直接改答”管线。只保留一个可检验主假设：**新检索必须直接覆盖模型声明的缺失前提，且只有覆盖通过时才允许改写初始答案。** 后续实验先在冻结的 20w 开发集报告：(1) missing-premise 的 Top-k 覆盖率，(2) 覆盖通过后答案翻转的精度，(3) 与 Fixed-1 的配对净改善；三项中任一未达标，都不进入 full-index 或全量主表。

### 21.4 每前提覆盖门控复验

实现 `scripts/run_coverage_gated_retrieval.py` 后，在同一冻结 10 条上重跑。协议为：仅 `status == INSUFFICIENT` 路由；忽略 `Q1-D2` 一类无语义文档 ID；每个自然语言缺失前提由 Llama 独立生成一个短查询，在 Wiki18-20w E5 Top-3 中检索；覆盖审计必须返回能在新文档中逐字验证的引文；所有前提均覆盖且复答引用有效新文档时，才允许替换 Fixed-1。

| 方法 | Accuracy | 路由样本 | 自然语言缺失前提 | 逐前提覆盖率 | 允许更新 | 正确变错 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed-1 | 0.60 | — | — | — | — | — |
| 每前提覆盖门控 | 0.60 | 4/10 | 10 | 0.00 | 0 | 0 |

4 个被路由问题的 10 个缺失前提均未由 Top-3 直接覆盖。例如，Ohio University president 查询只返回 Pat DeWine / University of Michigan；mule deer 查询返回 antelope jackrabbit；Stone Cold Steve Austin 查询只返回主题曲条目。审计器均输出有效的 `{"covered": false}`，因此零更新不是 JSON 截断或引用校验误杀造成的。此前“多前提单 JSON”版本会发生截断，不能用于覆盖率结论；本节的逐前提版本是有效诊断。

严格结论：该门控已证明能阻止弱相关证据造成的错误翻转，但尚未带来正确翻转，不能声称质量改进。下一轮不应扩大回答策略实验，而应先提升并单独测量检索覆盖：冻结 20--30 个带人工缺失前提标注的问题，比较当前 E5、实体/关系约束查询和 rerank 后的 Top-k 覆盖率。只有覆盖率先通过门槛，才把门控接回回答阶段；full Wiki18 的测试也应先做这类少量 query-only 诊断，而不是完整 100/500 条回答运行。

结果：

```text
output/llama_coverage_gated_v2_dev10_20260830/summary.json
```

### 21.5 Full Wiki18 小样本覆盖复验

为区分“20w 语料太小”和“查询/门控无效”，复用第 21.4 节冻结的 10 个前提查询，在本地 full Wiki18 E5 索引（21,015,324 向量，61 GB）上执行检索。语料按命中行流式读取，不运行完整 100/500 条回答；仍只在所有前提均通过精确引文覆盖时允许复答。

| 索引 | 缺失前提 | Top-3 覆盖率 | 全前提覆盖问题 | 允许更新 | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wiki18-20w | 10 | 0.00 | 0/4 | 0 | 0.60 |
| Full Wiki18 | 10 | 0.10 | 0/4 | 0 | 0.60 |

full index 找回了明显更相关的页面：`Mule deer`、`Jesus`、`Agnosticism`。其中 agnosticism 定义由精确引文覆盖；但 Pope 任职要求/教义兼容性仍未覆盖，故该题不允许改答。其余样本也没有完成全部必要前提覆盖。没有发生正确变错，说明保护门控在 full index 下仍有效。

结论：**索引规模确实是 20w 失败的原因之一，但不是唯一原因。** 当前 `missing_premises` 常把“物理能力”写得过粗，或把一个最小推理链拆成多个不必要/不适合检索的条件；例如 mule deer 页面已被找回，但无法单独证明 Stone Cold Steve Austin 对其使用终结技的可行性。因此下一创新焦点应从泛化的 “evidence insufficiency” 改为**问题条件化的最小必要前提分解**，再比较 full-index Top-k 覆盖率。覆盖率未先提升前，仍不进入完整回答主表。

结果：

```text
output/llama_fullindex_coverage_dev10_20260830/summary.json
```

### 21.6 问题条件化最小前提分解（full-index v3）

将第 21.5 节的模型自报 `missing_premises` 替换为只根据问题生成的最小事实链；每个事实直接作为自然语言 E5 查询，覆盖审计采用 `YES|doc_id|exact_quote` / `NO` 单行协议，避免 SQL 式伪查询和 JSON 引文转义导致的解析失败。仍使用 full Wiki18 Top-3、同一冻结 10 条、相同的全链覆盖才改答规则。

| 方法 | 路由问题 | 最小前提 | 可验证覆盖 | 全链覆盖问题 | 允许更新 | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 原始自报前提 + full index | 4 | 10 | 1/10 (10%) | 0 | 0 | 0.60 |
| 最小前提 v3 + full index | 5 | 10 | 5/10 (50%) | 0 | 0 | 0.60 |

增益是真实的：full index 分别找回了 Stone Cold Steve Austin、mule deer、Jesus、jockstrap/sportswear 等可引用页面。没有正确答案被错误改写，说明覆盖门控仍安全。

但它没有产生质量增益，原因不是 Debate 未执行，而是剩余未覆盖项全是决策桥：Ohio University 与 Ohio State 的实体消歧、摔角动作能否用于动物、Imam Reza 与 Reza Shah 的关系、Pope 的资格约束、Nine Inch Nails 内容与受测年龄的关系。另发现分解器会把未知值编造成事实（`Imam Reza Shah had 0 disciples`），这是不可接受的前提规划行为。

**Debate gate 决策：No-go，暂不训练或接入。** 当前开发轨迹中没有“全前提覆盖、Fixed-1 错误、Debate 可正确修复”的可靠正例；已有 controller 审计也显示它对 Fixed-1 无质量增益而增加调用。在此条件下训练 gate 只会学习“不 Debate”，不能构成有意义创新。

下一版前提规划必须满足：

1. 仅提出待验证关系，禁止填入未知数值、答案或未证实属性；
2. 每个前提必须显式包含问题实体、关系和决定性限制，区分 `Imam Reza` 与 `Reza Shah` 等实体；
3. 对实体标题做精确约束或 rerank，避免 Ohio University/Ohio State 等近邻混淆；
4. 先在人工核验的 20--30 个问题上报告“决策桥 Top-k 覆盖率”。只有出现足够的全链覆盖与安全正向翻转后，才以“覆盖已充分但关系冲突/推理复杂”为条件训练 Debate gate。

结果：

```text
output/llama_minimal_premise_full_v3_dev10_20260830/summary.json
```

### 21.7 答案中立前提与实体标题重排，以及 Debate 标签审计

在同一 10 条冻结集上实现 `scripts/run_entity_constrained_full_probe.py`：规划器只输出“问题中出现的实体 + 待验证关系”，拒绝模型填入未知数值；full E5 先取 Top-30，再用实体在文档标题中的精确匹配和词覆盖重排到 Top-3；覆盖审计仅接受带短逐字引文的 `YES|doc_id|quote`。v2 还拒绝 `is`、`has` 等泛关系，并要求引文命中关系实义词。

最终 v2 的结果为：10 条、5 个路由问题、10 条答案中立关系、覆盖率 `0.00`、全链覆盖 `0`、允许更新 `0`、Fixed-1 与新方法准确率均为 `0.60`。这不是标题重排失败：Stone Cold Steve Austin、Mule deer、Jesus、Nine Inch Nails、Pope 等目标页均被排入 Top-3；失败在于关系规划仍不构成可判定的决策桥，例如 `current president ... holds office at`、`number of Imams Reza Shah believed in` 和 `pope has qualification requirements`。部分模型 `YES` 引文也只支持词面相关，而不支持完整关系，已被严格校验拒绝。

因此，当前“答案中立 LLM 前提规划 + 标题重排”也是 **No-go**：它避免了编造数值，但没有产生完整、可检索、可判定的关系链。后续不应继续在 prompt 上迭代；需要人工核验 20--30 个问题的决策桥标注，作为前提规划与 rerank 的真实开发目标。该人工步骤不能由模型自动替代或宣称完成。

同时对已保存的 StrategyQA gold-facts held-out 80 条完整多轮轨迹执行零新增调用的 Debate 标签审计：

| 方法 | EM | 平均 calls | 相对 Evidence Notes Fixed-1 的正确修复 | 相对 Evidence Notes Fixed-1 的正确变错 |
| --- | ---: | ---: | ---: | ---: |
| Evidence Notes Fixed-1 | 0.9125 | 4.00 | — | — |
| Evidence Notes Fixed-3 Debate | 0.9000 | 10.00 | 1 | 2 |

**学习 Debate gate：No-go。** 80 条中只有 1 个“Debate 修复 Fixed-1”的正例、2 个损害例；当前标签既极端稀缺又呈负净收益，训练模型只会学习“不 Debate”。只有在人工决策桥集和改善后的检索/推理链产生足够安全正例后，才恢复该路线。

结果：

```text
output/llama_entity_constrained_v2_full_dev10_20260830/summary.json
output/cached_response_ablation/strategyqa_goldfacts_heldout80_v2/debate_label_audit/round_baseline_summary.json
```
