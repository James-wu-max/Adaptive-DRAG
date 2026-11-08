# StrategyQA/train_1828

问题：Would you find a tibia beside parsley on a holiday plate?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | No |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Yes |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 山羊tibia/shankbone→Passover Seder plate | 核心 | 原句明确支持。 E1 [Tibia] In Judaism, the tibia, or shankbone, of a goat is used in the Passover Seder plate. | 原句明确支持。 E1 [Tibia] In Judaism, the tibia, or shankbone, of a goat is used in the Passover Seder plate. | 直接关系。 |
| R2 parsley→同一节日盘上与shankbone共同出现 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 一般食物配菜用途不能证明同一个seder plate。 |

## C900全部实际保留句

- E1；Tibia；corpus_index=6660352，sentence_id=3：In Judaism, the tibia, or shankbone, of a goat is used in the Passover Seder plate.
- E2；Parsley；corpus_index=12689964，sentence_id=3：In central Europe, eastern Europe, and southern Europe, as well as in western Asia, many dishes are served with fresh green, chopped parsley sprinkled on top.
- E3；Tibia；corpus_index=6660332，sentence_id=1：The tibia is found on the medial side of the leg next to the fibula and closer to the median plane or centre-line.
- E4；Plate (dishware)；corpus_index=3623332，sentence_id=0：shapes and designs catered to a wide spectrum of collectors.
- E5；Plate (dishware)；corpus_index=3623332，sentence_id=2：Christmas plates became very popular with many European companies producing them most notably Royal Copenhagen in 1910, and the famous Rosenthal series which began in 1910.
- E6；Plate (dishware)；corpus_index=3623332，sentence_id=3：Plate (dishware) A plate is a broad, concave, but mainly flat vessel on which food can be served.
- E7；Plate (dishware)；corpus_index=3623321，sentence_id=0：Plate (dishware) A plate is a broad, concave, but mainly flat vessel on which food can be served.
- E8；Plate (dishware)；corpus_index=3623321，sentence_id=3：Generally plates are raised round the edges, either by a curving up, or a wider lip or raised portion.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1828.json`。

## D全部实际保留句

- E1；Tibia；corpus_index=6660352，sentence_id=3：In Judaism, the tibia, or shankbone, of a goat is used in the Passover Seder plate.
- E2；Parsley；corpus_index=12689964，sentence_id=2：Green parsley is used frequently as a garnish on potato dishes (boiled or mashed potatoes), on rice dishes (risotto or pilaf), on fish, fried chicken, lamb, goose, and steaks, as well in meat or vegetable stews (including shrimp creole, beef bourguignon, goulash, or chicken paprikash).
- E3；Garnish (food)；corpus_index=11460461，sentence_id=1：Parsley is an example of a traditional garnish; this pungent green herb has small distinctly shaped leaves, firm stems, and is easy to trim into a garnish.
- E4；Garnish (food)；corpus_index=11460461，sentence_id=2：A garnish makes food or drink items more visually appealing.
- E5；Garnish (food)；corpus_index=11460461，sentence_id=3：They may, for example, enhance their color, such as when paprika is sprinkled on a salmon salad.
- E6；Parsley；corpus_index=2553534，sentence_id=3：Curly leaf parsley is often used as a garnish.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1828.json`。

