# StrategyQA/train_2203

问题：Would a caracal be defeated by Javier Sotomayor in a high jump competition?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Yes |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Yes |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Javier Sotomayor→高跳2.45m | 核心 | 原句明确支持。 E4 [Javier Sotomayor] The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet. | 原句明确支持。 E5 [Javier Sotomayor] The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet. | 数值直接给出。 |
| R2 caracal→可与2.45m比较的跳高数值 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | leap higher than之后数值已在原文丢失，不能从空白得出12feet。 |

## C900全部实际保留句

- E1；Javier Sotomayor；corpus_index=11074180，sentence_id=0：Javier Sotomayor Javier Sotomayor Sanabria (; born October 13, 1967) is a Cuban former track and field athlete, who specialized in the high jump and is the current world record holder.
- E2；Caracal；corpus_index=1526220，sentence_id=4：The powerful hind legs allow it to leap more than in the air to catch birds on the wing.
- E3；Caracal；corpus_index=1526220，sentence_id=7：It stalks its prey until it is within , following which it can launch into a sprint.
- E4；Javier Sotomayor；corpus_index=11074180，sentence_id=1：The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_2203.json`。

## D全部实际保留句

- E1；High jump；corpus_index=8623526，sentence_id=3：Javier Sotomayor (Cuba) is the current men's record holder with a jump of set in 1993 – the longest standing record in the history of the men's high jump.
- E2；Caracal；corpus_index=1526220，sentence_id=4：The powerful hind legs allow it to leap more than in the air to catch birds on the wing.
- E3；Caracal；corpus_index=20644292，sentence_id=2：It can leap higher than and catch birds in midair.
- E4；Javier Sotomayor；corpus_index=11074180，sentence_id=0：Javier Sotomayor Javier Sotomayor Sanabria (; born October 13, 1967) is a Cuban former track and field athlete, who specialized in the high jump and is the current world record holder.
- E5；Javier Sotomayor；corpus_index=11074180，sentence_id=1：The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet.
- E6；Javier Sotomayor；corpus_index=11870654，sentence_id=4：He then thrilled the crowd by having the bar raised 10 cm to a new world record of 2.45, but

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_2203.json`。

