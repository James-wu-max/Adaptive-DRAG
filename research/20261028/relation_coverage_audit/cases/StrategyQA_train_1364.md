# StrategyQA/train_1364

问题：Can oysters be used in guitar manufacturing?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | No |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | No |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 oyster→可产生供加工的nacre/mother-of-pearl | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | D中cultured by seeds into oysters为残缺指代，未建立明确材料桥接。 |
| R2 mother-of-pearl→用于吉他部件 | 核心 | 原句明确支持。 E2 [Pickguard] Expensive guitars may have luxury pickguards made from exotic woods, furs, skins, gems, precious metals, Mother of Pearl and abalone pearl. | 原句明确支持。 E2 [Pickguard] Expensive guitars may have luxury pickguards made from exotic woods, furs, skins, gems, precious metals, Mother of Pearl and abalone pearl. | Pickguard原句明确。 |

## C900全部实际保留句

- E1；Pickguard；corpus_index=5375370，sentence_id=0：materials can include acrylic glass, glass, plywood, fabrics, metal, and mother-of-pearl/pearloid varieties.
- E2；Pickguard；corpus_index=5375370，sentence_id=1：Expensive guitars may have luxury pickguards made from exotic woods, furs, skins, gems, precious metals, Mother of Pearl and abalone pearl.
- E3；Pickguard；corpus_index=5375370，sentence_id=2：The pickguard is a very common site for an autograph, since the signed pickguard can easily be detached and moved to another guitar or sold separately as a piece of memorabilia.
- E4；Guitar manufacturing；corpus_index=16171255，sentence_id=0：in their guitar designs.
- E5；Guitar manufacturing；corpus_index=16171255，sentence_id=1：Manufacturers such as Rainsong have built their businesses around carbon fiber bodied guitars.
- E6；Guitar manufacturing；corpus_index=16171255，sentence_id=2：Rainsong in particular uses carbon fiber in the tops, backs, sides, necks, headstocks, and fret boards of their guitars, offering intricate patterns of the fiber on select models.
- E7；Guitar manufacturing；corpus_index=16171255，sentence_id=3：While handcrafting guitars is still a popular method of guitar manufacturing for luthiers and large manufacturer custom shops, the major players in the guitar industry are shifting to computer controlled mass production of guitars.
- E8；Guitar manufacturing；corpus_index=16171255，sentence_id=5：Most manufacturers use some form of geometric modeling

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1364.json`。

## D全部实际保留句

- E1；Molluscs in culture；corpus_index=13631636，sentence_id=0：are cultured by inserting either ""seeds"" or beads into oysters.
- E2；Pickguard；corpus_index=5375370，sentence_id=1：Expensive guitars may have luxury pickguards made from exotic woods, furs, skins, gems, precious metals, Mother of Pearl and abalone pearl.
- E3；Oyster；corpus_index=14967117，sentence_id=1：Ruello found 11.5% of all mussels failed to open during cooking, but when forced open, 100% were ""both adequately cooked and safe to eat."" Oysters can be eaten on the half shell, raw, smoked, boiled, baked, fried, roasted, stewed, canned, pickled, steamed, or broiled, or used in a variety of drinks.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1364.json`。

