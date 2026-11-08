# TriviaQA/dev_1380

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：取回/保留内容仅有通用berries定义和strawberry例举，没有德语Earth Berry对应strawberry的关系。答案词出现不等于词源证据完整。
- 可并存标记：sufficiency_gap, lexical_presence_not_relation

## 问题与标注

问题：Germans called it the Earth Berry, what do we call it?

参考答案（仅离线评分/审阅）：["Fragaria ananassa", "Pineapple strawberry", "Fragaria x ananassa", "Fragaria × ananassa", "Culture of strawberry", "Fragaria xananassa", "Gariguette", "Garden strawberries", "Garden strawberry", "Strawberry", "🍓", "Strawberries", "Ananas strawberry", "Strawberrys", "Garden Strawberry", "Strawberry juice", "Strawbarry", "Fragaria ×ananassa"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Strawberry | 1.0 | 1.000000 | 1 | 10055 |
| A | Tomato | 0.0 | 0.000000 | 4 | 13400 |
| B | Tomato | 0.0 | 0.000000 | 4 | 14747 |
| C900 | Tomato | 0.0 | 0.000000 | 4 | 13984 |
| D | Tomato | 0.0 | 0.000000 | 1 | 7292 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Tomato | 0.0 | 0.000000 |
| 1 | Tomato | 0.0 | 0.000000 |
| 2 | Tomato | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Berry，corpus_index=513116，sentence_id=0：1800s, English breeders of strawberry made varieties of ""F.
- E2，Berry，corpus_index=513116，sentence_id=2：A form of the word ""berry"" is found in all the Germanic languages; for example, Old English ""berie"" compares with Old Saxon and Old High German ""beri"", and Old Norse ""ber"".
- E3，Berry，corpus_index=513116，sentence_id=4：In Old English, the word was mainly applied to grapes, but has since grown to its current definition.
- E4，Berry，corpus_index=513116，sentence_id=5：In botanical terminology, a berry is a simple fruit with seeds and
- E5，Berry，corpus_index=513119，sentence_id=0：even though their most commonly used names do not include the word ""berry"".
- E6，Berry，corpus_index=513119，sentence_id=3：Blackberries, raspberries, and strawberries are kinds of aggregate fruit; they contain seeds from different ovaries of a single flower.
- E7，Berry，corpus_index=513119，sentence_id=4：In aggregate fruits like blackberries, the individual ""fruitlets"" making up the fruit can be clearly seen.
- E8，Billardiera scandens，corpus_index=336950，sentence_id=0：had been eating the berries since the foundation of the settlement in 1788.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=513116

Berry
1800s, English breeders of strawberry made varieties of ""F. ananassa"" which were important in strawberry breeding in Europe, and hundreds of cultivars have since been produced through the breeding of strawberries. A form of the word ""berry"" is found in all the Germanic languages; for example, Old English ""berie"" compares with Old Saxon and Old High German ""beri"", and Old Norse ""ber"". These forms point to the Proto Germanic ""*bazją"". In Old English, the word was mainly applied to grapes, but has since grown to its current definition. In botanical terminology, a berry is a simple fruit with seeds and

### 原文2，corpus_index=513119

Berry
even though their most commonly used names do not include the word ""berry"". Botanical berries not commonly known as berries include bananas, tomatoes, grapes, eggplants (aubergines), persimmons, watermelons, and pumpkins. There are several different kinds of fruits which are commonly called berries, but are not botanical berries. Blackberries, raspberries, and strawberries are kinds of aggregate fruit; they contain seeds from different ovaries of a single flower. In aggregate fruits like blackberries, the individual ""fruitlets"" making up the fruit can be clearly seen. The fruits of blackthorn may be called ""sloe berries"", but botanically are small stone fruits or drupes, like

### 原文3，corpus_index=336950

"Billardiera scandens"
had been eating the berries since the foundation of the settlement in 1788. He also noted in 1889 that it was commonly referred to as ""Apple Berry"" and that ""The berries are acid and pleasant when fully ripe. From their shape children call them ""dumplings."" When unripe, a small quantity of the juice produces very disagreeable and persistent heartburn."" Apple berry is a popular choice in Australian gardens, especially those favouring indigenous plants as a rambling yet non-dominant shrub, especially beneath eucalypts and between other native species. The species is also grown in gardens around the world and is easily

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Berry：1800s, English breeders of strawberry made varieties of ""F.
- Berry：Blackberries, raspberries, and strawberries are kinds of aggregate fruit; they contain seeds from different ovaries of a single flower.
- Berry：Common examples are strawberries, raspberries, blueberries, blackberries, red currants, white currants and blackcurrants.
- Berry：Common examples are strawberries, raspberries, blueberries, blackberries, red currants, white currants and blackcurrants.
- Berry：The most widely cultivated berry of modern times, however, is the strawberry, which is produced globally at twice the amount of all other berry crops combined.
- Ertebølle culture：Of the berries that have been found are raspberry (""Rubus idaeus""), dewberry (""Rubus caesius""), wild strawberry, and the somewhat less palatable dogwood (""Cornus sanguinea""), hawthorn (""Crataegus monogyna"" and ""C.
- Beerenberg Farm：The first Beerenberg strawberries
- Strasberry：Since 2013 a hybrid, self-pollinating version of this strawberry has been marketed under the new trade name Framberry.
### Original实际证据

- Berry：1800s, English breeders of strawberry made varieties of ""F.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_1380.json`；SHA256 `451abb340fc8e462f146fde58e555d76f892e11e32f14d589c2ce6a4fd16bdf8`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_1380.json`；SHA256 `6378dfd1a7c52c3e7deecf243afcd11c2922f96a08bdbe37bf8f675c2d0617d6`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_1380.json`；SHA256 `3ca0d66b1bef9d2bc4ee7cf5af2e83220738c0f192b026e4f57cc4d5895b812d`。
