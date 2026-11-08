# StrategyQA/train_2055

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：medium
- 备注：没有取回/保留题目所需的多个圣人颂歌实例；raw Christmas carol中St. Basil被句切分成to St.和后续部分，保留包只留下前半句。前两轮Yes最终No。
- 可并存标记：sufficiency_gap, moderator_regression, abbreviation_fragment

## 问题与标注

问题：Are multiple Christmas Carol's named after Saints?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 2 | 16055 |
| A | No | 0.0 | 0.000000 | 3 | 10848 |
| B | Yes | 1.0 | 1.000000 | 4 | 14066 |
| C900 | Yes | 1.0 | 1.000000 | 4 | 14964 |
| D | No | 0.0 | 0.000000 | 1 | 7238 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Yes | 1.0 | 1.000000 |
| 1 | Yes | 1.0 | 1.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Christmas carol，corpus_index=3470691，sentence_id=0：Eve and Epiphany Eve, and sing the corresponding folk carols, called the ""Kálanda"" or Kalanta Xristougenon (Κάλαντα, the word deriving from the Roman calends).
- E2，Christmas carol，corpus_index=3470691，sentence_id=1：There are separate carols for each of the three great feasts, referring respectively to the Nativity, to St.
- E3，Christmas carol，corpus_index=1028619，sentence_id=0：Christmas carol A Christmas carol (also called a noël, from the French word meaning ""Christmas"") is a carol (song or hymn) whose lyrics are on the theme of Christmas, and which is traditionally sung on Christmas itself or during the surrounding holiday season.
- E4，Christmas carol，corpus_index=1028619，sentence_id=2：The first known Christmas hymns may be traced to 4th-century Rome.
- E5，Christmas carol，corpus_index=1028619，sentence_id=3：Latin hymns such as ""Veni redemptor gentium"", written by Ambrose, Archbishop of Milan, were austere statements of the theological doctrine of the Incarnation in opposition to Arianism.
- E6，Christmas carol，corpus_index=1028619，sentence_id=4：""Corde natus ex Parentis""

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=3470691

"Christmas carol"
Eve and Epiphany Eve, and sing the corresponding folk carols, called the ""Kálanda"" or Kalanta Xristougenon (Κάλαντα, the word deriving from the Roman calends). There are separate carols for each of the three great feasts, referring respectively to the Nativity, to St. Basil and the New Year, and to the Baptism of Jesus in the River Jordan, along with wishes for the household. In addition to the carols for the winter festive season, there are also the springtime or Lenten carols, commonly called the ""Carols of Lazarus"", sung on the Saturday before Palm Sunday as a harbinger of the Resurrection

### 原文2，corpus_index=1028619

"Christmas carol"
Christmas carol A Christmas carol (also called a noël, from the French word meaning ""Christmas"") is a carol (song or hymn) whose lyrics are on the theme of Christmas, and which is traditionally sung on Christmas itself or during the surrounding holiday season. Christmas carols may be regarded as a subset of the broader category of Christmas music. The first known Christmas hymns may be traced to 4th-century Rome. Latin hymns such as ""Veni redemptor gentium"", written by Ambrose, Archbishop of Milan, were austere statements of the theological doctrine of the Incarnation in opposition to Arianism. ""Corde natus ex Parentis""

### 原文3，corpus_index=6178404

"Christmas carol"
plural ""nadales"") are a popular group of songs, usually requiring a chorus, that are song from Advent until Epiphany. Their written versions starts in the 15th century. In the past were usually being song by shepherds and their families in market squares and in front of churches. The ""Nadala"" origins are uncertain but usually cited to be related with the Montseny and Pedraforca mountains in Catalonia (by the counties of Osona and Girona). As quite a few have references to mythological events and powers, some authors claim that they contain part of the religion that was present in the territory

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- The Christmas Carol Good King Wenceslas is based on the Bohemian king Wenceslaus I.
- Wenceslaus I was named a Saint in the Catholic Church and has a feast day of September 28.
- Jolly Old Saint Nicholas is a Christmas Carol named after an early Christian bishop who became a Saint.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_2055.json`；SHA256 `140e7f37d43fdeb544569560962b4c981e360e84e4d285271da25517b7085967`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_2055.json`；SHA256 `645143708edbd24388d619ba0fa95a14d7a3fbebfd4fb0d4863d8aecc06e0eb7`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_2055.json`；SHA256 `4b7b6bf03b57fe2da72258d81a166e515634c3098eef88d30f78c7c0346c5e02`。
