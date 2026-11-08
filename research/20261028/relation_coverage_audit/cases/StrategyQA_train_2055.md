# StrategyQA/train_2055

问题：Are multiple Christmas Carol's named after Saints?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Yes |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | No |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 至少一首圣诞颂歌→以一位圣人命名 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | C是written by Saint，不是named after Saint；D只保留to St.残句。 |
| R2 第二首不同圣诞颂歌→以圣人命名 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 未给出第二个命名实例，不能仅凭multiple/saint关键词算覆盖。 |

## C900全部实际保留句

- E1；Christmas carol；corpus_index=8699720，sentence_id=0：Christmas carol is """"Tu scendi dalle stelle"""", written in 1732 by Saint Alphonsus Maria de' Liguori.
- E2；Christmas carol；corpus_index=3470691，sentence_id=1：There are separate carols for each of the three great feasts, referring respectively to the Nativity, to St.
- E3；Alphonsus Liguori；corpus_index=4305584，sentence_id=0：in 1839 by Pope Gregory XVI and proclaimed a Doctor of the Church by Pope Pius IX in 1871.
- E4；Alphonsus Liguori；corpus_index=4305584，sentence_id=1：One of the most widely read Catholic authors, he is the patron saint of confessors.
- E5；Alphonsus Liguori；corpus_index=4305584，sentence_id=2：He was born in Marianella, near Naples, then part of the Kingdom of Naples, on 27 September 1696.
- E6；Alphonsus Liguori；corpus_index=4305584，sentence_id=4：Two days after he was born, he was baptized at the Church of Our Lady the Virgin as Alphonsus Mary Anthony John Cosmas Damian Michael Gaspard de' Liguori.
- E7；Alphonsus Liguori；corpus_index=4305583，sentence_id=2：In 1762 he was appointed Bishop of Sant'Agata dei Goti.
- E8；Christmas carol；corpus_index=1028619，sentence_id=0：Christmas carol A Christmas carol (also called a noël, from the French word meaning ""Christmas"") is a carol (song or hymn) whose lyrics are on the theme of Christmas, and which is traditionally sung on Christmas itself or during the surrounding holiday season.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_2055.json`。

## D全部实际保留句

- E1；Christmas carol；corpus_index=3470691，sentence_id=0：Eve and Epiphany Eve, and sing the corresponding folk carols, called the ""Kálanda"" or Kalanta Xristougenon (Κάλαντα, the word deriving from the Roman calends).
- E2；Christmas carol；corpus_index=3470691，sentence_id=1：There are separate carols for each of the three great feasts, referring respectively to the Nativity, to St.
- E3；Christmas carol；corpus_index=1028619，sentence_id=0：Christmas carol A Christmas carol (also called a noël, from the French word meaning ""Christmas"") is a carol (song or hymn) whose lyrics are on the theme of Christmas, and which is traditionally sung on Christmas itself or during the surrounding holiday season.
- E4；Christmas carol；corpus_index=1028619，sentence_id=2：The first known Christmas hymns may be traced to 4th-century Rome.
- E5；Christmas carol；corpus_index=1028619，sentence_id=3：Latin hymns such as ""Veni redemptor gentium"", written by Ambrose, Archbishop of Milan, were austere statements of the theological doctrine of the Incarnation in opposition to Arianism.
- E6；Christmas carol；corpus_index=1028619，sentence_id=4：""Corde natus ex Parentis""

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_2055.json`。

