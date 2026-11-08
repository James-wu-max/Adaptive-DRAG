# StrategyQA/train_500

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：取回原文有关键句，选句遗漏
- 判读信心：high
- 备注：两个已取回Laxative原文均有They are used to treat and prevent constipation，但最终8句未保留用途句，反而重复保留通便定义和高剂量腹泻；首轮No后改Yes。
- 可并存标记：moderator_regression, sufficiency_gap, duplicate_slots

## 问题与标注

问题：Do people take laxatives because they enjoy diarrhea?

参考答案（仅离线评分/审阅）：["no"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | No | 1.0 | 1.000000 | 1 | 9965 |
| A | Yes | 0.0 | 0.000000 | 4 | 14983 |
| B | No | 1.0 | 1.000000 | 4 | 13078 |
| C900 | No | 1.0 | 1.000000 | 4 | 13068 |
| D | Yes | 0.0 | 0.000000 | 1 | 7824 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 1.0 | 1.000000 |
| 1 | Yes | 0.0 | 0.000000 |
| 2 | Yes | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Factitious diarrhea，corpus_index=18969817，sentence_id=0：Factitious diarrhea Factitious diarrhea is a condition in which a person deliberately produces diarrhea, most commonly by surreptitious laxative abuse.
- E2，Laxative，corpus_index=6268539，sentence_id=0：Laxative Laxatives, purgatives, or aperients are substances that loosen stools and increase bowel movements.
- E3，Laxative，corpus_index=6268539，sentence_id=4：Sufficiently high doses of laxatives may cause diarrhea.
- E4，Laxative，corpus_index=14309190，sentence_id=2：Laxative Laxatives, purgatives, or aperients are substances that loosen stools and increase bowel movements.
- E5，Laxative，corpus_index=14309190，sentence_id=6：Sufficiently high doses of laxatives may cause diarrhea.
- E6，Factitious diarrhea，corpus_index=18969817，sentence_id=4：Factitious diarrhea is most often seen in men and sometimes women of high socioeconomic status and many are employed in the medical field.
- E7，Factitious diarrhea，corpus_index=18969817，sentence_id=1：These people tend to have persistent and unexplained watery diarrhea that is high in volume and frequency and, despite extensive evaluation, the cause may remain unknown.
- E8，Factitious diarrhea，corpus_index=18969817，sentence_id=3：Bowel movements are generally about 10 to 20 a day and may be especially associated with nocturnal movements.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=18969817

"Factitious diarrhea"
Factitious diarrhea Factitious diarrhea is a condition in which a person deliberately produces diarrhea, most commonly by surreptitious laxative abuse. These people tend to have persistent and unexplained watery diarrhea that is high in volume and frequency and, despite extensive evaluation, the cause may remain unknown. Many cases may mimic inflammatory bowel disease or malabsorption syndromes. Bowel movements are generally about 10 to 20 a day and may be especially associated with nocturnal movements. Factitious diarrhea is most often seen in men and sometimes women of high socioeconomic status and many are employed in the medical field. Melanosis coli is

### 原文2，corpus_index=6268539

Laxative
Laxative Laxatives, purgatives, or aperients are substances that loosen stools and increase bowel movements. They are used to treat and prevent constipation. Laxatives vary as to how they work and the side effects they may have. Certain stimulant, lubricant and saline laxatives are used to evacuate the colon for rectal and bowel examinations, and may be supplemented by enemas under certain circumstances. Sufficiently high doses of laxatives may cause diarrhea. Some laxatives combine more than one active ingredient. Laxatives may be administered orally or rectally. Bulk-forming laxatives, also known as roughage, are substances, such as fiber in food and hydrophilic

### 原文3，corpus_index=14309190

Laxative
including conditions that are not medically recognized, e.g. mucoid plaque. Laxative Laxatives, purgatives, or aperients are substances that loosen stools and increase bowel movements. They are used to treat and prevent constipation. Laxatives vary as to how they work and the side effects they may have. Certain stimulant, lubricant and saline laxatives are used to evacuate the colon for rectal and bowel examinations, and may be supplemented by enemas under certain circumstances. Sufficiently high doses of laxatives may cause diarrhea. Some laxatives combine more than one active ingredient. Laxatives may be administered orally or rectally. Bulk-forming laxatives, also known as

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- People take laxatives to relieve constipation and associated pain.
- People with eating disorders take laxatives to lose weight.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_500.json`；SHA256 `2d653a99717088fbea860b54dde95c1cb53f72274ac6f13ac991cc1b42a41c52`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_500.json`；SHA256 `f6b4218fd61dc19b5357101176c00aa6103b8a809586889c24a7df05f341ccfa`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_500.json`；SHA256 `5f5e26a628483966314a93ee1d6be9797dad01a3433df7b2e069e7ad7f0b06fa`。
