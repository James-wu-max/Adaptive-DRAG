# StrategyQA/train_500

问题：Do people take laxatives because they enjoy diarrhea?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | No |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Yes |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 laxatives→常规治疗目的是缓解便秘 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 取回原文有用途句，但两个最终包均未保留。 |
| R2 腹泻→药理效果/高剂量副作用，不等于享受该症状的动机 | 核心 | 需列明推理/分类假设。 E2 [Laxative] Sufficiently high doses of laxatives may cause diarrhea. E4 [Laxative] Although patients with eating disorders such as anorexia nervosa and bulimia nervosa frequently abuse laxatives in an attempt to lose weight, laxatives act to speed up the transit of feces through the large intestine, which occurs subsequent to the absorption of nutrients in the small intestine. | 无法明确认定。 E1 [Factitious diarrhea] Factitious diarrhea Factitious diarrhea is a condition in which a person deliberately produces diarrhea, most commonly by surreptitious laxative abuse. E3 [Laxative] Sufficiently high doses of laxatives may cause diarrhea. | C给出副作用与减重动机，仍未完整给常规目的；D的deliberately produces diarrhea不能证明enjoy。 |

## C900全部实际保留句

- E1；Factitious diarrhea；corpus_index=18969817，sentence_id=0：Factitious diarrhea Factitious diarrhea is a condition in which a person deliberately produces diarrhea, most commonly by surreptitious laxative abuse.
- E2；Laxative；corpus_index=6268539，sentence_id=4：Sufficiently high doses of laxatives may cause diarrhea.
- E3；Laxative；corpus_index=14309190，sentence_id=6：Sufficiently high doses of laxatives may cause diarrhea.
- E4；Laxative；corpus_index=6268555，sentence_id=1：Although patients with eating disorders such as anorexia nervosa and bulimia nervosa frequently abuse laxatives in an attempt to lose weight, laxatives act to speed up the transit of feces through the large intestine, which occurs subsequent to the absorption of nutrients in the small intestine.
- E5；Factitious diarrhea；corpus_index=18969817，sentence_id=1：These people tend to have persistent and unexplained watery diarrhea that is high in volume and frequency and, despite extensive evaluation, the cause may remain unknown.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_500.json`。

## D全部实际保留句

- E1；Factitious diarrhea；corpus_index=18969817，sentence_id=0：Factitious diarrhea Factitious diarrhea is a condition in which a person deliberately produces diarrhea, most commonly by surreptitious laxative abuse.
- E2；Laxative；corpus_index=6268539，sentence_id=0：Laxative Laxatives, purgatives, or aperients are substances that loosen stools and increase bowel movements.
- E3；Laxative；corpus_index=6268539，sentence_id=4：Sufficiently high doses of laxatives may cause diarrhea.
- E4；Laxative；corpus_index=14309190，sentence_id=2：Laxative Laxatives, purgatives, or aperients are substances that loosen stools and increase bowel movements.
- E5；Laxative；corpus_index=14309190，sentence_id=6：Sufficiently high doses of laxatives may cause diarrhea.
- E6；Factitious diarrhea；corpus_index=18969817，sentence_id=4：Factitious diarrhea is most often seen in men and sometimes women of high socioeconomic status and many are employed in the medical field.
- E7；Factitious diarrhea；corpus_index=18969817，sentence_id=1：These people tend to have persistent and unexplained watery diarrhea that is high in volume and frequency and, despite extensive evaluation, the cause may remain unknown.
- E8；Factitious diarrhea；corpus_index=18969817，sentence_id=3：Bowel movements are generally about 10 to 20 a day and may be especially associated with nocturnal movements.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_500.json`。

