# 2wiki/dev_115

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：Top20有Peter Matthiessen leukemia句，但前三篇是Alex人物和同名小说；包仅建立父亲身份，缺死因且仍判充分，最终拒答。
- 可并存标记：sufficiency_gap, ranked_passage_gap, missing_second_hop, abstention_after_sufficient

## 问题与标注

问题：What is the cause of death of Alex Matthiessen's father?

参考答案（仅离线评分/审阅）：["Leukemia", "Leukemia NOS", "Leukemia, NOS", "LEUKEMIA, MALIGNANT", "Blood (Leukemia)", "Leukemias", "Leukemias, General", "Leukemia, Disease", "leukaemia", "leukemia"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | leukemia | 1.0 | 1.000000 | 1 | 7566 |
| A | leukemia for more than a year | 0.0 | 0.333333 | 3 | 8345 |
| B | leukemia | 1.0 | 1.000000 | 4 | 11826 |
| C900 | Not mentioned in the given documents | 0.0 | 0.000000 | 4 | 11634 |
| D | There is no information available about Alex Matthiessen's father | 0.0 | 0.000000 | 1 | 5166 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | There is not enough information to determine the cause of death of Alex Matthiessen's father | 0.0 | 0.000000 |
| 1 | There is not enough information to determine the cause of death of Alex Matthiessen's father | 0.0 | 0.000000 |
| 2 | There is no information available about Alex Matthiessen's father | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Alex Matthiessen，corpus_index=2764331，sentence_id=1：He is the son of author and naturalist Peter Matthiessen.
- E2，Alex (Verhœven series)，corpus_index=14046052，sentence_id=4：Trarieux jumps off the bridge to his death instead of surrendering.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=2764331

"Alex Matthiessen"
Alex Matthiessen Alex Matthiessen (born July 3, 1964) is an environmentalist and lives in New York City. He is the son of author and naturalist Peter Matthiessen. Mr. Matthiessen graduated from the University of California at Santa Cruz in 1988 with a BA in Biology and Environmental Studies, and earned his Masters of Public Administration from the John F. Kennedy School of Government at Harvard University in 1995. Matthiessen began his activist career in 1990 as the grassroots program director for the Rainforest Action Network in San Francisco. In this capacity, he organized and managed an international network of affiliate

### 原文2，corpus_index=2764336

"Alex Matthiessen"
an environmental consulting firm, Matthiessen Strategies, based in New York City, with clients in New York, Massachusetts, and Vancouver. Alex Matthiessen Alex Matthiessen (born July 3, 1964) is an environmentalist and lives in New York City. He is the son of author and naturalist Peter Matthiessen. Mr. Matthiessen graduated from the University of California at Santa Cruz in 1988 with a BA in Biology and Environmental Studies, and earned his Masters of Public Administration from the John F. Kennedy School of Government at Harvard University in 1995. Matthiessen began his activist career in 1990 as the grassroots program director for

### 原文3，corpus_index=14046052

"Alex (Verhœven series)"
leaves it hanging off the ground in a defunct mill. He supplies her with dog food and water and abandons her, to return briefly, to click her snaps on his phone. The van is traced to belong to 53 year old John-Pierre Trarieux. Upon recognizing the ambush set up by the police at his home, Trarieux makes a narrow escape and drives off to downtown Paris only to be cornered on a bridge. Trarieux jumps off the bridge to his death instead of surrendering. Verhœven finds Alex's pictures on his phone and another picture (in print) of Trariuex's son Pascal

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Alex Matthiessen", "sentence_index": 1, "annotation_text": "He is the son of author and naturalist Peter Matthiessen."}
- {"title": "Peter Matthiessen", "sentence_index": 8, "annotation_text": "Matthiessen was treated for acute leukemia for more than a year."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Alex Matthiessen："Alex Matthiessen"
Alex Matthiessen Alex Matthiessen (born July 3, 1964) is an environmentalist and lives in New York City. He is the son of author and naturalist Peter Matthiessen. Mr. Matthiessen graduated from the University of California at Santa Cruz in 1988 with a BA in Biology and Environmental Studies, and earned his Masters of Public Administration from the John F. Kennedy School of Government at Harvard University in 1995. Matthiessen began his activist career in 1990 as the grassroots program director for the Rainforest Action Network in San Francisco. In this capacity, he organized and managed an international network of affiliate
- Peter Matthiessen：leukemia for more than a year.
### Original实际证据

- Alex Matthiessen："Alex Matthiessen"
Alex Matthiessen Alex Matthiessen (born July 3, 1964) is an environmentalist and lives in New York City. He is the son of author and naturalist Peter Matthiessen. Mr. Matthiessen graduated from the University of California at Santa Cruz in 1988 with a BA in Biology and Environmental Studies, and earned his Masters of Public Administration from the John F. Kennedy School of Government at Harvard University in 1995. Matthiessen began his activist career in 1990 as the grassroots program director for the Rainforest Action Network in San Francisco. In this capacity, he organized and managed an international network of affiliate
- Peter Matthiessen：leukemia for more than a year.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_115.json`；SHA256 `86e25ff5f36930fe4547d275f13eb1a6a76285362ac897208c48449aa5c689c6`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_115.json`；SHA256 `58ae9d7fa64bf5a55b3eac5437ab7c71c44efa42197f26c2226cef0ef19f03cc`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_115.json`；SHA256 `25d734ecf2f41f4effe75245d231caee4b0d456ce43f8526776bf49e45f14776`。
