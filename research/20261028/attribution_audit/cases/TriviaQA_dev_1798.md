# TriviaQA/dev_1798

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答案称谓、粒度或别名敏感
- 判读信心：medium
- 备注：同一保留句已经写Lady Hamilton baptised as Emy Lyon。首轮Emma Hamilton正确，后改成来源中的Emy Lyon；别名列表接受Emma Lyon但不接受Emy Lyon，含来源姓名变体与回答身份粒度问题。
- 可并存标记：moderator_regression, name_variant

## 问题与标注

问题：Who was born Amy Lyon near Neston in Cheshire, in May 1765?

参考答案（仅离线评分/审阅）：["EMMA, LADY HAMILTON", "Lady Hamilton Emma", "Lady Emma Hamilton", "Lady Hamilton", "Emma Lyon", "Emma Hamilton", "Emma Hart", "Emma, Lady Hamilton"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Emma Lyon | 1.0 | 1.000000 | 3 | 14710 |
| A | There is no information in the given documents that Amy Lyon was born near Neston in Cheshire in May 1765 | 0.0 | 0.095238 | 4 | 12362 |
| B | Emma Lyon, who later became Lady Hamilton | 0.0 | 0.600000 | 4 | 11481 |
| C900 | Amy Lyon | 0.0 | 0.500000 | 4 | 13280 |
| D | Emy Lyon | 0.0 | 0.500000 | 1 | 5192 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Emma Hamilton | 1.0 | 1.000000 |
| 1 | Emy Lyon | 0.0 | 0.500000 |
| 2 | Emy Lyon | 0.0 | 0.500000 |

## D实际保留证据

状态：sufficient

- E1，St Mary's and St Helen's Church, Neston，corpus_index=17150882，sentence_id=6：This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765.
- E2，Agnes Lyon，corpus_index=6413025，sentence_id=0：Agnes Lyon Agnes Lyon (1762–1840) was a Scottish poet of the 18th and 19th century.
- E3，Agnes Lyon，corpus_index=6413025，sentence_id=1：Lyon was the eldest daughter of John Ramsay L'Amy of Dunkenny, Forfarshire.
- E4，Agnes Lyon，corpus_index=6413025，sentence_id=3：She was born in Dundee early in 1762.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=17150882

"St Mary's and St Helen's Church, Neston"
masonry with very little architectural refinement"". The lower part probably includes some re-used Norman material. An additional storey was added to the tower in 1854. The body of the church consists of a six-bay nave with aisles, a two-bay chancel with a north vestry, and a south porch. The aisles are gabled and the nave has a clerestory. The font dates from the 16th century; it is octagonal with quatrefoiled panels. This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765. The only specifically designed memorial within the church is a carved stone

### 原文2，corpus_index=17150884

"St Mary's and St Helen's Church, Neston"
record the baptism in the church in 1761 of Emma Lyon, who was later to become Lady Hamilton. The churchwardens' accounts date from 1701. In the churchyard is a sundial dated 1717 consisting of a red sandstone vase-baluster on a square base. It is listed at Grade II. Close to the church, and also listed at Grade II, is a hearse house built in red sandstone with a slate roof and red ridge tiles. Susan Burney (daughter of the music historian Charles Burney, sister of the novelist Fanny Burney is buried in the churchyard. The churchyard contains the war graves

### 原文3，corpus_index=6413025

"Agnes Lyon"
Agnes Lyon Agnes Lyon (1762–1840) was a Scottish poet of the 18th and 19th century. Lyon was the eldest daughter of John Ramsay L'Amy of Dunkenny, Forfarshire. Her younger brother was James L'Amy of Dunkenny FRSE. She was born in Dundee early in 1762. In 1786 she became the wife of the Rev. Dr. James Lyon of Glamis, Forfarshire, and died 14 September 1840. She was a woman of some talent and fancy, and wrote poetry, filling four manuscript volumes, which she directed at her death to remain unprinted, unless the family needed pecuniary assistance. The poetry was frequently humorous,

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- St Mary's and St Helen's Church, Neston：record the baptism in the church in 1761 of Emma Lyon, who was later to become Lady Hamilton.
- St Mary's and St Helen's Church, Neston：This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765.
- Little Neston：Lord Nelson's mistress, Emma Hamilton,
### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_1798.json`；SHA256 `e8db4d7a1de7a62ae977d0d83fccc4eb1d8b4e9c8ea0f99d05b163ae43e71d7c`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_1798.json`；SHA256 `a5ac541c4b19c7f4e70b4e26054cff55423f87a2f75a230c9a95a321090132ad`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_1798.json`；SHA256 `447f75ae440e382c7ccf08bec3e90e3b7c189a79bcb54490e4b226f8eef378d8`。
