# StrategyQA/train_1828

- 队列：D_gain_contrast
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答对，保留链条仍不完整
- 判读信心：medium
- 备注：E1直接支持山羊胫骨用于逾越节盘，其余提供欧芹配菜信息；首轮No经辩论转Yes。未直接保留欧芹在seder plate上的专门事实，正确结果不等于完整的标注事实链。
- 可并存标记：debate_recovery

## 问题与标注

问题：Would you find a tibia beside parsley on a holiday plate?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | No | 0.0 | 0.000000 | 3 | 13193 |
| A | No | 0.0 | 0.000000 | 4 | 16452 |
| B | Yes | 1.0 | 1.000000 | 4 | 14606 |
| C900 | No | 0.0 | 0.000000 | 4 | 13443 |
| D | Yes | 1.0 | 1.000000 | 2 | 8910 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 0.0 | 0.000000 |
| 1 | Yes | 1.0 | 1.000000 |
| 2 | Yes | 1.0 | 1.000000 |

## D实际保留证据

状态：sufficient

- E1，Tibia，corpus_index=6660352，sentence_id=3：In Judaism, the tibia, or shankbone, of a goat is used in the Passover Seder plate.
- E2，Parsley，corpus_index=12689964，sentence_id=2：Green parsley is used frequently as a garnish on potato dishes (boiled or mashed potatoes), on rice dishes (risotto or pilaf), on fish, fried chicken, lamb, goose, and steaks, as well in meat or vegetable stews (including shrimp creole, beef bourguignon, goulash, or chicken paprikash).
- E3，Garnish (food)，corpus_index=11460461，sentence_id=1：Parsley is an example of a traditional garnish; this pungent green herb has small distinctly shaped leaves, firm stems, and is easy to trim into a garnish.
- E4，Garnish (food)，corpus_index=11460461，sentence_id=2：A garnish makes food or drink items more visually appealing.
- E5，Garnish (food)，corpus_index=11460461，sentence_id=3：They may, for example, enhance their color, such as when paprika is sprinkled on a salmon salad.
- E6，Parsley，corpus_index=2553534，sentence_id=3：Curly leaf parsley is often used as a garnish.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=6660352

Tibia
taking an axial force during walking that is up to 4.7 bodyweight. Its bending moment in the sagittal plane in the late stance phase is up to 71.6 bodyweight times millimetre. Fractures of the tibia can be divided into those that only involve the tibia; bumper fracture, Segond fracture, Gosselin fracture, toddler's fracture, and those including both the tibia and fibula; trimalleolar fracture, bimalleolar fracture, Pott's fracture. In Judaism, the tibia, or shankbone, of a goat is used in the Passover Seder plate. The structure of the tibia in most other tetrapods is essentially similar to that in humans. The

### 原文2，corpus_index=2553534

Parsley
Parsley Parsley or garden parsley (Petroselinum crispum) is a species of flowering plant in the family Apiaceae, native to the central Mediterranean region (southern Italy, Greece, Portugal, Spain, Malta, Morocco, Algeria, and Tunisia), naturalized elsewhere in Europe, and widely cultivated as a herb, a spice, and a vegetable. Where it grows as a biennial, in the first year, it forms a rosette of tripinnate leaves long with numerous leaflets, and a taproot used as a food store over the winter. Parsley is widely used in European, Middle Eastern, and American cooking. Curly leaf parsley is often used as a garnish.

### 原文3，corpus_index=12689964

Parsley
Parsley is widely used in Middle Eastern, European, Brazilian, and American cooking. Curly leaf parsley is used often as a garnish. Green parsley is used frequently as a garnish on potato dishes (boiled or mashed potatoes), on rice dishes (risotto or pilaf), on fish, fried chicken, lamb, goose, and steaks, as well in meat or vegetable stews (including shrimp creole, beef bourguignon, goulash, or chicken paprikash). In central Europe, eastern Europe, and southern Europe, as well as in western Asia, many dishes are served with fresh green, chopped parsley sprinkled on top. In southern and central Europe, parsley is part

### 原文4，corpus_index=11460461

"Garnish (food)"
be eaten, though for some it is fine to do so. Parsley is an example of a traditional garnish; this pungent green herb has small distinctly shaped leaves, firm stems, and is easy to trim into a garnish. A garnish makes food or drink items more visually appealing. They may, for example, enhance their color, such as when paprika is sprinkled on a salmon salad. They may provide a color contrast, for example when chives are sprinkled on potatoes. They may make a cocktail more visually appealing, such as when a cocktail umbrella is added to an exotic drink, or

### 原文5，corpus_index=11460460

"Garnish (food)"
Garnish (food) A garnish is an item or substance used as a decoration or embellishment accompanying a prepared food dish or drink. In many cases, it may give added or contrasting flavor. Some garnishes are selected mainly to augment the visual impact of the plate, while others are selected specifically for the flavor they may impart. This is in contrast to a condiment, a prepared sauce added to another food item primarily for its flavor. A food item which is served with garnish may be described as being garni, the French term for 'garnished.' Many garnishes are not intended to

### 原文6，corpus_index=11460462

"Garnish (food)"
when a Mai Tai is topped with any number of tropical fruit pieces. Sushi may be garnished with ""baran"", a type of plastic grass or leaf. Sometimes a garnish and a condiment will be used together to finish the presentation of a dish; for example, an entrée could be topped with a sauce, as the condiment, along with a sprig of parsley as a garnish. A garnish may be so readily identified with a specific dish that the dish may appear incomplete without the garnish. Examples include a banana split sundae with cherries on top or buffalo wings served with

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- The tibia of a goat is eaten during Passover, a Jewish holiday
- Parsley is served on a Passover seder plate beside the goat shank 

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1828.json`；SHA256 `99162e4d9584b301f5debfa766b5ed48683151a017dafae21df57a73a5bc2571`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1828.json`；SHA256 `ab5eeb8df7b348ebd284959fa6874de4b5753bc2c274d155ada4b5689693db83`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1828.json`；SHA256 `dd96b47032192e0f31bbf37fa0f7fbd1ff09223a596de9a91d257057f66faa20`。
