# 2wiki/dev_12410

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：初始片段为This Little Light及A Lil Light，两个问题专辑的日期都不在包中；仍判充分，次轮曾给正确题名但最终拒答。
- 可并存标记：sufficiency_gap, moderator_regression, entity_mismatch, abstention_after_sufficient

## 问题与标注

问题：Which album was released first, A Little Light Left or The Best Of Celly Cel?

参考答案（仅离线评分/审阅）：["The Best Of Celly Cel", "The Best of Celly Cel"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | The Best Of Celly Cel | 1.0 | 1.000000 | 3 | 15225 |
| A | A Lil' Light | 0.0 | 0.000000 | 4 | 14580 |
| B | April 6, 2018 | 0.0 | 0.000000 | 4 | 15443 |
| C900 | We cannot determine which album was released first, A Little Light Left or The Best Of Celly Cel, as the release date of The Best Of Celly Cel is not provided | 0.0 | 0.258065 | 4 | 14107 |
| D | We cannot determine which album was released first without more information | 0.0 | 0.000000 | 1 | 7449 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | A Lil' Light | 0.0 | 0.000000 |
| 1 | The Best Of Celly Cel | 1.0 | 1.000000 |
| 2 | We cannot determine which album was released first without more information | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，This Little Light，corpus_index=15678519，sentence_id=0：This Little Light ""This Little Light"" is a song by the British hip-hop act LZ7 and is based around a sample of the 20th century gospel track ""This Little Light of Mine"".
- E2，This Little Light，corpus_index=11055363，sentence_id=2：""This Little Light"" is based around ""This Little Light of Mine"", a gospel song written by American composer Harry Loes in the early 20th century.
- E3，This Little Light，corpus_index=11055363，sentence_id=3：It first appeared on LZ7's EP ""Gasoline"", which was released in the UK in August 2008.
- E4，A Lil' Light，corpus_index=6583335，sentence_id=0：A Lil' Light A Lil' Light is a studio album by American rapper Dudley Perkins.
- E5，A Lil' Light，corpus_index=6583335，sentence_id=1：It was released via Stones Throw Records on July 15, 2003.
- E6，A Lil' Light，corpus_index=6583335，sentence_id=2：The album is entirely produced by Madlib.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=15678519

"This Little Light"
This Little Light ""This Little Light"" is a song by the British hip-hop act LZ7 and is based around a sample of the 20th century gospel track ""This Little Light of Mine"". It originally featured on the group's 2008 EP ""Gasoline"", before being remixed in 2010 for inclusion on their second studio album, ""Light"". This remix was released as LZ7's first official single on 26 September 2010, and was sold by independent label Fierce! exclusively as a digital download. The track was downloaded over 11,000 times in the UK, which gave it a chart peak of Number 26 on the

### 原文2，corpus_index=11055363

"This Little Light"
handing out glowing lightbulbs from an ice cream van. The second music video, used to promote the 2010 single release, shows three examples of people being generous and the band performing in front of a tower block estate. ""This Little Light"" is based around ""This Little Light of Mine"", a gospel song written by American composer Harry Loes in the early 20th century. It first appeared on LZ7's EP ""Gasoline"", which was released in the UK in August 2008. It was then remixed in 2010 for inclusion as track one on the band's second studio album, ""Light"", and was used

### 原文3，corpus_index=6583335

"A Lil' Light"
A Lil' Light A Lil' Light is a studio album by American rapper Dudley Perkins. It was released via Stones Throw Records on July 15, 2003. The album is entirely produced by Madlib. Eric K. Arnold of ""East Bay Express"" gave the album a favorable review, saying: ""Producer Madlib's touch is evident in the album's schizophrenic mix of voices, weird arrangements, and esoteric musical elements, but there's no denying the emotional quotient that's missing from above-ground rap is alive and well here."" David Morris of ""PopMatters"" said: ""Aside from how enjoyable it is in and of itself, ""A Lil' Light""

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "A Little Light Left", "sentence_index": 0, "annotation_text": "A Little Light Left is the seventh studio album by Out of the Grey, released on December 4, 2015."}
- {"title": "The Best of Celly Cel", "sentence_index": 1, "annotation_text": "The album was released in 1999 and was Celly Cel's last project for Jive Records."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_12410.json`；SHA256 `a73560d3475714aeee9a215f94d68309ed9258fe3199d7804ffcc02ce36a1369`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_12410.json`；SHA256 `b5ff93bd70e3b539f2805a288f1cb2a54d299f74d5360019778a849771f3320c`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_12410.json`；SHA256 `5283f7d725541571b3453d425c636579e2cb54a8b2ef00db1fbbeacea869b77b`。
