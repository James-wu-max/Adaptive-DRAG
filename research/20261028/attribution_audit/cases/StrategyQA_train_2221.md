# StrategyQA/train_2221

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：证据可支持答案，但回答读错/改错
- 判读信心：high
- 备注：E1明确Earth Day为April 22，E3说明春分/秋分。裁判首轮No，后两轮改Yes；保留证据并未支持夏季。
- 可并存标记：moderator_regression

## 问题与标注

问题：Is Earth Day celebrated in summer?

参考答案（仅离线评分/审阅）：["no"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | No | 1.0 | 1.000000 | 1 | 8905 |
| A | No | 1.0 | 1.000000 | 4 | 11462 |
| B | No | 1.0 | 1.000000 | 4 | 11806 |
| C900 | No | 1.0 | 1.000000 | 4 | 12323 |
| D | Yes | 0.0 | 0.000000 | 1 | 5280 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 1.0 | 1.000000 |
| 1 | Yes | 0.0 | 0.000000 |
| 2 | Yes | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Earth Day，corpus_index=13357705，sentence_id=0：Earth Day Earth Day is an annual event celebrated on April 22.
- E2，Earth Day，corpus_index=13357705，sentence_id=2：First celebrated in 1970, Earth Day now includes events in more than 193 countries, which are now coordinated globally by the Earth Day Network.
- E3，Earth Day，corpus_index=8723240，sentence_id=1：The equinoctial Earth Day is celebrated on the March equinox (around March 20) to mark the precise moment of astronomical spring in the Northern Hemisphere, and of astronomical autumn in the Southern Hemisphere.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=13357705

"Earth Day"
Earth Day Earth Day is an annual event celebrated on April 22. Worldwide, various events are held to demonstrate support for environmental protection. First celebrated in 1970, Earth Day now includes events in more than 193 countries, which are now coordinated globally by the Earth Day Network. On Earth Day 2016, the landmark Paris Agreement was signed by the United States, China, and some 120 other countries. This signing satisfied a key requirement for the entry into force of the historic draft climate protection treaty adopted by consensus of the 195 nations present at the 2015 United Nations Climate Change

### 原文2，corpus_index=14163268

"Earth Day"
artists not specific to Earth Day that are under copyright or new lyrics adapted to children's songs. Earth Day Earth Day is an annual event celebrated on April 22. Worldwide, various events are held to demonstrate support for environmental protection. First celebrated in 1970, Earth Day now includes events in more than 193 countries, which are now coordinated globally by the Earth Day Network. On Earth Day 2016, the landmark Paris Agreement was signed by the United States, China, and some 120 other countries. This signing satisfied a key requirement for the entry into force of the historic draft climate

### 原文3，corpus_index=8723240

"Earth Day"
Dutch Elm Disease. The equinoctial Earth Day is celebrated on the March equinox (around March 20) to mark the precise moment of astronomical spring in the Northern Hemisphere, and of astronomical autumn in the Southern Hemisphere. An equinox in astronomy is that point in time (not a whole day) when the Sun is directly above the Earth's equator, occurring around March 20 and September 23 each year. In most cultures, the equinoxes and solstices are considered to start or separate the seasons. John McConnell first introduced the idea of a global holiday called ""Earth Day"" at the 1969 UNESCO Conference

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- Earth Day is celebrated on April 22.
- Summer runs from about June 20 to September 20.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_2221.json`；SHA256 `1bf3f03f34177ae85dbde9321c6c5d2ba1c5954ff69e815a2de64b961d829fef`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_2221.json`；SHA256 `7d39743167f789707262b0884cac1b74fbc82f62ad767289cc7cd0831a7933d3`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_2221.json`；SHA256 `dab0f8981b135f1a9883b3b4d218700c19b112cd974574a913bf99a798bd752e`。
