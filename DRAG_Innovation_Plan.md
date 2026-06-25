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

建议题目：

> 基于检索冲突感知与自适应辩论的检索增强生成方法

英文暂定：

> Conflict-Aware Retrieval and Adaptive Debate for Retrieval-Augmented Generation

可以使用暂定方法名：

> CA-DRAG: Conflict-Aware and Adaptive Debate-Augmented RAG

该方案仍以 DRAG 为基础，但不再把通用证据抽取或问题复杂度判断作为主要创新。两个核心创新点是：

1. 在 DRAG 的检索辩论中显式识别冲突类型，并根据冲突类型选择不同的查询策略。
2. 在回答辩论中根据答案一致性、证据支持度和答案稳定性动态执行早停、继续辩论、回退检索或验证。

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

因此，论文不能笼统声称“首次提出冲突感知 RAG”。更稳妥的表述是：

> 本文研究如何将细粒度检索冲突诊断嵌入 DRAG 的多智能体检索辩论，并利用冲突类型驱动查询修正与跨阶段控制。

最终投稿前仍需补充完整相关工作检索，确认“冲突类型驱动的 DRAG 查询策略”没有与已有方法高度重合。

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

## 5. 创新点一：Conflict-aware Retrieval Debate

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

## 7. 创新点二：Adaptive Response Debate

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

### 10.1 普通问答数据集

用于验证总体回答效果和效率：

- StrategyQA：二元常识推理，适合验证早停，但不适合单独验证冲突分类；
- NQ、TriviaQA、PopQA：单跳开放域问答；
- HotpotQA、2WikiMultihopQA：多跳证据覆盖和缺失信息检索。

不能只使用 StrategyQA 证明 Conflict-aware Retrieval Debate 有效，因为该数据集没有提供五类检索冲突标签。

### 10.2 冲突压力测试

需要额外构造或采用带冲突标注的测试集。建议对固定问题和语料注入可控冲突：

1. Entity Ambiguity
   - 注入同名错误实体文档。

2. Evidence Insufficiency
   - 移除包含关键答案或关键推理跳的文档。

3. Inter-evidence Contradiction
   - 同时加入支持和反驳同一命题的文档。

4. Temporal Conflict
   - 混合不同时间点的互斥事实，并在问题中指定时间。

5. Semantic Drift
   - 注入与当前查询词面相近、但偏离原始问题意图的文档。

所有注入规则必须固定随机种子，并保存：

- 原始文档集合；
- 注入后的文档集合；
- 冲突标签；
- 冲突文档 ID；
- 期望查询动作；
- 正确答案是否仍可恢复。

若使用自动生成的冲突样本，至少抽样人工检查，避免评估标签本身不可靠。

### 10.3 Baselines

最低建议：

1. Naive RAG
2. Original DRAG
3. Current Adaptive DRAG Prototype
4. DRAG + Conflict Detector，不使用类型策略
5. DRAG + Conflict-aware Retrieval Debate
6. DRAG + Adaptive Response Debate
7. Full CA-DRAG

如果资源允许，再加入公开的 conflict-aware RAG 方法。选择外部 baseline 时必须保证任务、语料和生成模型设置可比。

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

## 11. 消融实验

建议至少完成以下消融：

### 11.1 去掉细粒度冲突类型

```text
Full CA-DRAG
vs
Binary sufficient/insufficient detector
```

验证细粒度类型本身是否有价值。

### 11.2 去掉类型到查询动作映射

```text
Type-specific query policy
vs
Generic Query Expansion/Optimization
```

这是验证创新点一的关键消融。

### 11.3 去掉回答早停

```text
Adaptive rounds
vs
Fixed three response rounds
```

验证成本下降和 problem drift 改善。

### 11.4 去掉证据支持约束

```text
Agreement + evidence support
vs
Agreement only
```

检查简单共识早停是否产生错误共识。

### 11.5 去掉回退检索

```text
STOP/CONTINUE/RETRIEVE/VERIFY
vs
STOP/CONTINUE/VERIFY
```

验证回答冲突反馈到检索阶段是否必要。

### 11.6 去掉振荡验证

```text
Oscillation-triggered verification
vs
Final-round moderator only
```

验证 VERIFY 是否真正提高不稳定样本的正确率。

## 12. 成功标准

不能仅以总体准确率略有提升作为成功标准。建议预先定义：

1. 冲突检测
   - Macro-F1 显著高于随机和通用充分性分类；
   - 每类都有足够测试样本，不能只报告总体准确率。

2. 检索修复
   - 类型条件策略的证据恢复率高于通用 Query Expansion；
   - Semantic Drift Rate 不高于原始 DRAG。

3. 回答效果
   - 普通数据集性能不显著低于 DRAG；
   - 冲突压力集上明显优于 DRAG。

4. 效率
   - 平均回答辩论轮数和回答阶段调用数低于 DRAG；
   - 加入冲突检测后的总 token 或总延迟仍具有可接受的收益。

5. 稳定性
   - Unsupported Consensus Rate 和 Oscillation Rate 下降。

统计上建议报告至少三个随机种子或 bootstrap 置信区间，避免用 100 条样本上的单次差异作强结论。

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

### 阶段一：建立可靠基线

- 保留原始 DRAG；
- 保留当前 Adaptive DRAG Prototype；
- 统一记录 LLM calls、retriever calls、tokens 和 latency；
- 固定数据、模型、温度、随机种子和检索索引。

验证：

- 原始 DRAG 与当前复现实验可重复；
- 中间结果包含每轮查询和答案历史。

### 阶段二：离线冲突检测

- 定义五类冲突和 `UNKNOWN`；
- 建立带标签的小型压力测试集；
- 先离线评估 Conflict Detector，不立即接入查询循环。

验证：

- 报告每类 F1 和混淆矩阵；
- 人工检查错误案例。

### 阶段三：类型条件检索策略

- 实现显式策略映射；
- 保存冲突前后状态；
- 与通用 Query Expansion 对比。

验证：

- 比较证据恢复率、无效查询率和漂移率。

### 阶段四：回答控制器

- 实现 `STOP/CONTINUE/VERIFY`；
- 加入证据支持约束；
- 加入答案历史和振荡检测。

验证：

- 与固定三轮及 agreement-only 早停对比。

### 阶段五：有限回退检索

- 增加 `RETRIEVE`；
- 最多回退一次；
- 使用未解决命题生成目标查询。

验证：

- 报告回退触发率、修复率和额外成本。

## 15. 论文贡献的稳妥写法

英文建议：

1. We identify that DRAG's retrieval debate assesses retrieval sufficiency but does not explicitly diagnose heterogeneous retrieval conflicts or condition query refinement on conflict types.

2. We introduce a conflict-aware retrieval debate mechanism that produces auditable conflict states and maps entity ambiguity, evidence insufficiency, inter-evidence contradiction, temporal conflict, and semantic drift to type-specific query actions.

3. We design an adaptive response controller that dynamically stops debate, continues reasoning, triggers targeted retrieval, or invokes evidence-grounded verification according to answer agreement, evidence support, and cross-round stability.

中文建议：

1. 本文指出，DRAG 的检索辩论能够判断检索充分性并动态补充查询，但缺少对异构检索冲突的显式诊断，也没有根据冲突类型选择查询修正策略。

2. 本文提出冲突感知检索辩论机制，对实体混淆、证据不足、文档间矛盾、时间冲突和语义漂移进行可审计诊断，并为不同冲突配置针对性的查询动作。

3. 本文提出自适应回答控制器，根据答案一致性、证据支持度和跨轮稳定性，在早停、继续辩论、目标检索和证据验证之间动态选择。

在没有完成完整文献检索和显著性实验之前，不应使用：

- “首次提出冲突感知 RAG”；
- “彻底解决 RAG 冲突”；
- “显著降低成本且提高所有任务性能”；
- “自动保证答案事实正确”。

## 16. 最终建议

该方向比原来的“Evidence Extractor + Complexity Router”主线更聚焦于 DRAG 自身机制：

- 检索阶段的改进是从二元充分性辩论升级为细粒度冲突诊断和类型条件查询；
- 回答阶段的改进直接对应原论文明确承认的固定轮数和 problem drift 局限；
- Evidence Extractor 作为支撑组件，不与已有检索摘要方法争夺主要创新地位；
- 回退检索形成检索与回答之间的闭环，但必须限制次数和预算。

最小可行论文版本建议只实现：

```text
Conflict Detector
  + Type-specific Query Policy
  + Evidence-supported Early Stop
  + Verification on Unstable Answers
```

回答阶段回退检索可以作为完整版本或后续增强。如果实验资源有限，不应同时加入复杂规划器、训练式路由、多模型投票和无限检索反馈，否则模块过多，难以通过消融证明每个部分的价值。
