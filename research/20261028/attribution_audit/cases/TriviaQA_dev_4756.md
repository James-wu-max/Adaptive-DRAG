# TriviaQA/dev_4756

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：前三篇和保留包没有John Balliol为前任的关系，只有Edward Bruce为王位继承人。前两轮凭其他知识答John Balliol，最后把heir当predecessor而改错。
- 可并存标记：sufficiency_gap, moderator_regression, wrong_relation

## 问题与标注

问题：Who preceded Robert the Bruce as King of Scotland?

参考答案（仅离线评分/审阅）：["Toom Tabard", "John of Balliol", "John, King of the Scots", "John Balliol of Scotland", "John, King of Scots", "John, King of Scotland", "JOHN BALLIOL", "John II de Balliol", "John Balliol, King of Scotland", "John Baliol", "John of Scotland", "John Balliol", "John Baliol of Scotland", "John I of Scotland", "Cultural depictions of John Balliol", "John de Balliol", "John de Baliol"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | John Balliol | 1.0 | 1.000000 | 1 | 10938 |
| A | John Balliol | 1.0 | 1.000000 | 3 | 10683 |
| B | John Balliol I of Scotland | 0.0 | 0.888889 | 3 | 9492 |
| C900 | John Balliol | 1.0 | 1.000000 | 3 | 10029 |
| D | Edward Bruce | 0.0 | 0.000000 | 1 | 7891 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | John Balliol | 1.0 | 1.000000 |
| 1 | John Balliol | 1.0 | 1.000000 |
| 2 | Edward Bruce | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Robert the Bruce，corpus_index=8709132，sentence_id=0：Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329.
- E2，Robert II of Scotland，corpus_index=3441559，sentence_id=1：He was the son of Walter Stewart, 6th High Steward of Scotland and of Marjorie Bruce, daughter of the Scottish king Robert the Bruce by his first wife Isabella of Mar.
- E3，Robert II of Scotland，corpus_index=3441559，sentence_id=2：Edward Bruce, younger brother of Robert the Bruce, was named heir to the throne but he died without legitimate children on 3 December 1318 in a battle near Dundalk in Ireland.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=8709132

"Robert the Bruce"
Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329. Robert was one of the most famous warriors of his generation, and eventually led Scotland during the First War of Scottish Independence against England. He fought successfully during his reign to regain Scotland's place as an independent country and is today revered in Scotland as a national hero. Descended from the Anglo-Norman and Gaelic

### 原文2，corpus_index=8709225

"Robert the Bruce"
favourite axe. To this day, the story stands in folklore as a testament of the Scottish people and their culture. Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329. Robert was one of the most famous warriors of his generation, and eventually led Scotland during the First War of Scottish Independence against England. He fought successfully during his reign to regain Scotland's place

### 原文3，corpus_index=3441559

"Robert II of Scotland"
Robert II of Scotland Robert II (2 March 1316 – 19 April 1390) reigned as King of Scots from 1371 to his death as the first monarch of the House of Stewart. He was the son of Walter Stewart, 6th High Steward of Scotland and of Marjorie Bruce, daughter of the Scottish king Robert the Bruce by his first wife Isabella of Mar. Edward Bruce, younger brother of Robert the Bruce, was named heir to the throne but he died without legitimate children on 3 December 1318 in a battle near Dundalk in Ireland. Marjorie by this time had died

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Robert II of Scotland：Despite this, resistance to the English led by William Wallace and Andrew Moray had emerged in the name of King John Balliol.
- Robert the Bruce：In November of the same year, Edward I of England, on behalf of the Guardians of Scotland and following the Great Cause, awarded the vacant Crown of Scotland to his grandfather's first cousin once removed, John Balliol.
- Wars of Scottish Independence：The two leading competitors for the Scottish crown were Robert Bruce, 5th Lord of Annandale (grandfather of the future King Robert the Bruce) and John Balliol, Lord of Galloway.
### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_4756.json`；SHA256 `fdf728f68ad082a549e0fbad5d33681cef859a6cdb54f417b33cde9dc2236714`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_4756.json`；SHA256 `4c6f6bf14c186b12e183ca1955d6fff7c80af1e2f19c478dd44c71f412ae2269`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_4756.json`；SHA256 `ca37d785cc853814929459be4b74d9d784282e375ccf7fd37e8d76824c17218b`。
