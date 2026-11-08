# StrategyQA/train_1364

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：medium
- 备注：保留了吉他使用Mother of Pearl的句子，但没有保留牡蛎产生nacre/mother-of-pearl的直接桥接事实；3轮检索后stalled。前两轮裁判Yes最终No，不能唯一归因为早停。
- 可并存标记：moderator_regression, missing_bridge

## 问题与标注

问题：Can oysters be used in guitar manufacturing?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 1 | 9554 |
| A | No | 0.0 | 0.000000 | 4 | 12489 |
| B | No | 0.0 | 0.000000 | 4 | 13519 |
| C900 | No | 0.0 | 0.000000 | 2 | 9051 |
| D | No | 0.0 | 0.000000 | 3 | 10294 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Yes | 1.0 | 1.000000 |
| 1 | Yes | 1.0 | 1.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：stalled

- E1，Molluscs in culture，corpus_index=13631636，sentence_id=0：are cultured by inserting either ""seeds"" or beads into oysters.
- E2，Pickguard，corpus_index=5375370，sentence_id=1：Expensive guitars may have luxury pickguards made from exotic woods, furs, skins, gems, precious metals, Mother of Pearl and abalone pearl.
- E3，Oyster，corpus_index=14967117，sentence_id=1：Ruello found 11.5% of all mussels failed to open during cooking, but when forced open, 100% were ""both adequately cooked and safe to eat."" Oysters can be eaten on the half shell, raw, smoked, boiled, baked, fried, roasted, stewed, canned, pickled, steamed, or broiled, or used in a variety of drinks.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=5375370

Pickguard
materials can include acrylic glass, glass, plywood, fabrics, metal, and mother-of-pearl/pearloid varieties. Expensive guitars may have luxury pickguards made from exotic woods, furs, skins, gems, precious metals, Mother of Pearl and abalone pearl. The pickguard is a very common site for an autograph, since the signed pickguard can easily be detached and moved to another guitar or sold separately as a piece of memorabilia. Pickguards come in various designs and shapes but designers usually try to match a headstock and pickguard design. Both can be used to incorporate logos, branding and/or elements of the manufacturer's/customer's style. Aggressive strumming with a

### 原文2，corpus_index=16171255

"Guitar manufacturing"
in their guitar designs. Manufacturers such as Rainsong have built their businesses around carbon fiber bodied guitars. Rainsong in particular uses carbon fiber in the tops, backs, sides, necks, headstocks, and fret boards of their guitars, offering intricate patterns of the fiber on select models. While handcrafting guitars is still a popular method of guitar manufacturing for luthiers and large manufacturer custom shops, the major players in the guitar industry are shifting to computer controlled mass production of guitars. This approach maintains the quality of their instruments while increasing efficiency and productivity. Most manufacturers use some form of geometric modeling

### 原文3，corpus_index=13631636

"Molluscs in culture"
are cultured by inserting either ""seeds"" or beads into oysters. The ""seed"" method uses grains of ground shell from freshwater mussels, and overharvesting for this purpose has endangered several freshwater mussel species in the southeastern United States. The pearl industry is so important in some areas, significant sums of money are spent on monitoring the health of farmed molluscs. Seashells including the sacred chank or shankha ""Turbinella pyrum""; ""Triton's trumpet"" ""Charonia tritonis""; and the Queen Conch ""Strombus gigas"" have been used as musical instruments around the world. Seashells have been made into craft items such as Sailor's Valentines in the

### 原文4，corpus_index=14967117

Oyster
according to at least one marine biologist, Nick Ruello, this advice may have arisen from an old, poorly researched cookbook's advice regarding mussels, which has now become an assumed truism for all shellfish. Ruello found 11.5% of all mussels failed to open during cooking, but when forced open, 100% were ""both adequately cooked and safe to eat."" Oysters can be eaten on the half shell, raw, smoked, boiled, baked, fried, roasted, stewed, canned, pickled, steamed, or broiled, or used in a variety of drinks. Eating can be as simple as opening the shell and eating the contents, including juice. Butter

### 原文5，corpus_index=14967081

Oyster
Oyster Oyster is the common name for a number of different families of salt-water bivalve molluscs that live in marine or brackish habitats. In some species the valves are highly calcified, and many are somewhat irregular in shape. Many, but not all, oysters are in the superfamily Ostreoidea. Some kinds of oysters are commonly consumed by humans, cooked or raw, and are regarded as a delicacy. Some kinds of pearl oysters are harvested for the pearl produced within the mantle. Windowpane oysters are harvested for their translucent shells, which are used to make various kinds of decorative objects. First attested

### 原文6，corpus_index=7656248

Oyster
skin lesion, as when shucking an oyster. Oyster Oyster is the common name for a number of different families of salt-water bivalve molluscs that live in marine or brackish habitats. In some species the valves are highly calcified, and many are somewhat irregular in shape. Many, but not all, oysters are in the superfamily Ostreoidea. Some kinds of oysters are commonly consumed by humans, cooked or raw, and are regarded as a delicacy. Some kinds of pearl oysters are harvested for the pearl produced within the mantle. Windowpane oysters are harvested for their translucent shells, which are used to make

### 原文7，corpus_index=323228

"Guitar manufacturing"
Guitar manufacturing Guitar manufacturing is the use of machines, tools, and labor in the production of electric and acoustic guitars. This phrase may be in reference to handcrafting guitars using traditional methods or assembly line production in large quantities using modern methods. Guitar manufacturing can also be broken into several categories such as body manufacturing and neck manufacturing, among others. Guitar manufacturing includes the production of alto, classical, tenor, and bass tuned guitars (with classical being the most widely used tuning). A luthier is a person who has learned the craft of making string instruments including guitars, generally on a

### 原文8，corpus_index=16171260

"Guitar manufacturing"
manufacturing: """"Buy or invent machines for dangerous or repetitive operations requiring great accuracy and employ a highly skilled worker when the human touch or the musician’s ear is required."""" Guitar manufacturing Guitar manufacturing is the use of machines, tools, and labor in the production of electric and acoustic guitars. This phrase may be in reference to handcrafting guitars using traditional methods or assembly line production in large quantities using modern methods. Guitar manufacturing can also be broken into several categories such as body manufacturing and neck manufacturing, among others. Guitar manufacturing includes the production of alto, classical, tenor, and bass

### 原文9，corpus_index=16171257

"Guitar manufacturing"
can be created by combining these 2D features. This representation gives the ability to see the final product before any material is cut. A popular choice for a CAM (Computer Aided Manufacturing) software suite is MasterCAM. It is also used by Taylor Guitars. The CAM software takes the 3D model created in the CAD system and uses a Computer Numerical Control (CNC) machine (typically a vertical machining center) to cut out the 2D pieces from, in the example above, a sheet of aluminum. This process can eliminate waste as well as decrease machining time and machine down time. The pieces

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- Oysters produce nacre
- Nacre is also known as mother of pearl
- Mother of pearl is commonly used as an inlay on guitar fretboards, headstocks, and soundboards

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1364.json`；SHA256 `2d5f083eaf051e41790d639e9873722f2b952c6afacfa409a760032808849ffa`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1364.json`；SHA256 `7272d16c0c546546b2aca24644a07b0709cc4ede0f3d84ea22436bb8aa8b391d`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1364.json`；SHA256 `b5c03be821ac21b98ca3d86578ab7dafe524dd2e8343ac0a22927d6f22790c41`。
