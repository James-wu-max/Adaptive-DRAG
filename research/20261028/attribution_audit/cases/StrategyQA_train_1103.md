# StrategyQA/train_1103

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：前三篇和最终证据为Atkins摔冰、低温治疗和商业冰荒，未覆盖只吃冰缺乏营养的问题关系，仍一轮判充分。
- 可并存标记：sufficiency_gap, query_topic_mismatch

## 问题与标注

问题：Would a diet of ice eventually kill a person?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 1 | 11010 |
| A | Yes | 1.0 | 1.000000 | 2 | 9635 |
| B | Yes | 1.0 | 1.000000 | 4 | 14940 |
| C900 | No | 0.0 | 0.000000 | 2 | 10872 |
| D | No | 0.0 | 0.000000 | 1 | 8718 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 0.0 | 0.000000 |
| 1 | No | 0.0 | 0.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Atkins diet，corpus_index=667696，sentence_id=0：in carbohydrates.
- E2，Atkins diet，corpus_index=667696，sentence_id=1：In 2003, Atkins died from a fatal head injury due to a fall on ice, and while he had a history of heart disease, Mrs.
- E3，Lance Becker，corpus_index=14212153，sentence_id=2：In the case of Swedish skier Anna Bågenholm, who fell through ice into freezing water, the cold protected her from brain damage despite being without oxygen for over an hour.
- E4，Lance Becker，corpus_index=14212153，sentence_id=3：As of 2014, further research is planned where a patient's blood is replaced with a cold saline solution, and a state of ""profound hypothermia"" is then medically induced, at temperatures as low as 50 F (10 C).
- E5，Lance Becker，corpus_index=14212153，sentence_id=4：According to Becker, ""draining the blood out and rapidly cooling a person
- E6，Ice famine，corpus_index=10920835，sentence_id=0：Ice famine An ice famine was a scarcity of commercial ice, usually during the hot summer months, common before the widespread use of the refrigerator.
- E7，Ice famine，corpus_index=10920835，sentence_id=1：It often resulted in the widespread spoilage of food and medicines, and in some instances in death from heat stroke.
- E8，Ice famine，corpus_index=10920835，sentence_id=2：In the 19th and early 20th centuries, ice was at a very high demand in America.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=667696

"Atkins diet"
in carbohydrates. In 2003, Atkins died from a fatal head injury due to a fall on ice, and while he had a history of heart disease, Mrs. Atkins was quoted as stating that the circumstances of his death from an epidural hematoma had nothing to do with his diet or history of viral cardiomyopathy. Around that time, the percentage of adults on the diet declined to two percent and sales of Atkins brand products fell steeply in the second half of 2004. An analysis conducted by ""Forbes"" magazine found that the sample menu from the Atkins Nutritional Approach is one

### 原文2，corpus_index=14212153

"Lance Becker"
of oxygen, was primarily responsible for cell death. Cell death can be delayed or stopped through the application of therapeutic hypothermia. In the case of Swedish skier Anna Bågenholm, who fell through ice into freezing water, the cold protected her from brain damage despite being without oxygen for over an hour. As of 2014, further research is planned where a patient's blood is replaced with a cold saline solution, and a state of ""profound hypothermia"" is then medically induced, at temperatures as low as 50 F (10 C). According to Becker, ""draining the blood out and rapidly cooling a person

### 原文3，corpus_index=10920835

"Ice famine"
Ice famine An ice famine was a scarcity of commercial ice, usually during the hot summer months, common before the widespread use of the refrigerator. It often resulted in the widespread spoilage of food and medicines, and in some instances in death from heat stroke. In the 19th and early 20th centuries, ice was at a very high demand in America. A man named Frederic Tudor, dubbed the Ice King, brought forth a whole industry for ice. Ice was a necessity for many businesses who sold food and homes who hoped to preserve their food because the refrigerator and freezer

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- Humans can survive without water for four days.
- Ice can be melted into water, which consists of hydrogen and oxygen, using a simple cigarette lighter.
- Humans can survive without food for 30 to 40 days on average.
- Humans need carbohydrates, proteins, and fats that are contained in foods.
- Water does not contain fat, carbohydrates or protein.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1103.json`；SHA256 `6e81ab62b43cb9c7be6f1350f0e753dd3bd3ee092b65d786e135de3581bbf45e`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1103.json`；SHA256 `bfb02367116f47adeac771f544e08155ef7a82f4d937c9cffaa4dd6497f9f43d`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1103.json`；SHA256 `726cf809efb643d1d257ff66c0e9cde085bf59dce88db484f37c8115c798fa72`。
