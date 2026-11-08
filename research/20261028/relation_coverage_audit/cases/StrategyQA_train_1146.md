# StrategyQA/train_1146

问题：Did eggs need to be kept cold in the middle ages?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Yes |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Yes |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 未清洗鲜蛋的保护层→常温保存能力 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 包中均是孵化或食物消费，不是食用蛋保存。 |
| R2 中世纪食用蛋处理条件→是否移除该保护 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 没有时代处理条件的证据；孵化炉不能补该关系。 |

## C900全部实际保留句

- E1；Women in the Middle Ages；corpus_index=16752613，sentence_id=0：diseases as pneumonia, bronchitis, emphysema, and heart diseases.
- E2；Women in the Middle Ages；corpus_index=16752613，sentence_id=3：Herring could be more effectively salted, and pork, cheese, and eggs were increasingly consumed throughout Europe, even by the lower classes.
- E3；Incubator (egg)；corpus_index=18626695，sentence_id=2：The common names of the incubator in other terms include the following: The Egyptians had a method of incubating in 400 BC, using a cylindrical building or oven that had a fire at the bottom.
- E4；Incubator (egg)；corpus_index=18626695，sentence_id=3：The eggs that were incubating were placed on an inverted cone that was partially covered in ash.
- E5；Incubator (egg)；corpus_index=18626695，sentence_id=4：The eggs were placed
- E6；Incubator (egg)；corpus_index=17177093，sentence_id=0：Incubator (egg) An incubator is a device simulating avian incubation by keeping eggs warm and in the correct humidity, and if needed to turn them, to hatch them.
- E7；Incubator (egg)；corpus_index=17177093，sentence_id=1：The common names of the incubator in other terms include the following: The Egyptians had a method of incubating in 400 BC, using a cylindrical building or oven that had a fire at the bottom.
- E8；Incubator (egg)；corpus_index=17177093，sentence_id=2：The eggs that were incubating were placed on an inverted cone that was partially covered in ash.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1146.json`。

## D全部实际保留句

- E1；Women in the Middle Ages；corpus_index=16752613，sentence_id=3：Herring could be more effectively salted, and pork, cheese, and eggs were increasingly consumed throughout Europe, even by the lower classes.
- E2；Incubator (egg)；corpus_index=18626695，sentence_id=2：The common names of the incubator in other terms include the following: The Egyptians had a method of incubating in 400 BC, using a cylindrical building or oven that had a fire at the bottom.
- E3；Incubator (egg)；corpus_index=18626695，sentence_id=3：The eggs that were incubating were placed on an inverted cone that was partially covered in ash.
- E4；Incubator (egg)；corpus_index=17177093，sentence_id=0：Incubator (egg) An incubator is a device simulating avian incubation by keeping eggs warm and in the correct humidity, and if needed to turn them, to hatch them.
- E5；Incubator (egg)；corpus_index=17177093，sentence_id=2：The eggs that were incubating were placed on an inverted cone that was partially covered in ash.
- E6；Incubator (egg)；corpus_index=17177093，sentence_id=3：The eggs were placed in a woven basket that sat on top of the ashes.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1146.json`。

