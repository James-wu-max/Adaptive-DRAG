# StrategyQA/train_1146

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：取回内容主要为孵化保温和中世纪食物消费，缺少食用蛋保存/bloom信息。孵化与食品储存混淆；首轮No后改Yes，孵化灰烬句还重复占位。
- 可并存标记：sufficiency_gap, moderator_regression, duplicate_slots, wrong_entity_attribute

## 问题与标注

问题：Did eggs need to be kept cold in the middle ages?

参考答案（仅离线评分/审阅）：["no"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | No | 1.0 | 1.000000 | 1 | 8851 |
| A | Yes | 0.0 | 0.000000 | 4 | 14686 |
| B | No | 1.0 | 1.000000 | 4 | 13229 |
| C900 | Yes | 0.0 | 0.000000 | 1 | 6779 |
| D | Yes | 0.0 | 0.000000 | 1 | 7125 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 1.0 | 1.000000 |
| 1 | Yes | 0.0 | 0.000000 |
| 2 | Yes | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Women in the Middle Ages，corpus_index=16752613，sentence_id=3：Herring could be more effectively salted, and pork, cheese, and eggs were increasingly consumed throughout Europe, even by the lower classes.
- E2，Incubator (egg)，corpus_index=18626695，sentence_id=2：The common names of the incubator in other terms include the following: The Egyptians had a method of incubating in 400 BC, using a cylindrical building or oven that had a fire at the bottom.
- E3，Incubator (egg)，corpus_index=18626695，sentence_id=3：The eggs that were incubating were placed on an inverted cone that was partially covered in ash.
- E4，Incubator (egg)，corpus_index=17177093，sentence_id=0：Incubator (egg) An incubator is a device simulating avian incubation by keeping eggs warm and in the correct humidity, and if needed to turn them, to hatch them.
- E5，Incubator (egg)，corpus_index=17177093，sentence_id=2：The eggs that were incubating were placed on an inverted cone that was partially covered in ash.
- E6，Incubator (egg)，corpus_index=17177093，sentence_id=3：The eggs were placed in a woven basket that sat on top of the ashes.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=16752613

"Women in the Middle Ages"
diseases as pneumonia, bronchitis, emphysema, and heart diseases. Since the 800s, the invention of a more efficient type of plough—along with three-field replacing two-field crop rotation—allowed medieval peasants to improve their diets through planting, alongside wheat and rye in the fall, oats, barley, and legumes in the spring, including various protein-rich peas. In the same period, rabbits were introduced from the Iberian Peninsula across the Alps to the Carolingian Empire, reaching England in the 12th century. Herring could be more effectively salted, and pork, cheese, and eggs were increasingly consumed throughout Europe, even by the lower classes. As a result,

### 原文2，corpus_index=18626695

"Incubator (egg)"
some other styles can only hold a few eggs. The styles of incubators include the following: Incubator (egg) An incubator is a device simulating avian incubation by keeping eggs warm and in the correct humidity, and if needed to turn them, to hatch them. The common names of the incubator in other terms include the following: The Egyptians had a method of incubating in 400 BC, using a cylindrical building or oven that had a fire at the bottom. The eggs that were incubating were placed on an inverted cone that was partially covered in ash. The eggs were placed

### 原文3，corpus_index=17177093

"Incubator (egg)"
Incubator (egg) An incubator is a device simulating avian incubation by keeping eggs warm and in the correct humidity, and if needed to turn them, to hatch them. The common names of the incubator in other terms include the following: The Egyptians had a method of incubating in 400 BC, using a cylindrical building or oven that had a fire at the bottom. The eggs that were incubating were placed on an inverted cone that was partially covered in ash. The eggs were placed in a woven basket that sat on top of the ashes. The building also had a

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- When eggs are freshly laid, they are covered in a film called a 'bloom.' 
- Eggs with their bloom intact are able to stay at room temperature for one month.
- Pasteurization destroys the bloom on eggs. 
- Pasteurization was introduced in the 1990's.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1146.json`；SHA256 `79c83f3f4ca060a74dd0b1de5f0a8d0c66f5d08b6f1a9d6b37161d751919ae79`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1146.json`；SHA256 `0ce99442734939960c5a0c7ebebf60020f48779a10960d2ec779233c48eaf61e`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1146.json`；SHA256 `a59d591ca71d8b21917ab1b22a1337d93503ef4abcba619cd74c963f71047f44`。
