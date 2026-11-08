# TriviaQA/dev_4756

问题：Who preceded Robert the Bruce as King of Scotland?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | John Balliol |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Edward Bruce |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Robert the Bruce→所问的苏格兰国王身份 | 核心 | 原句明确支持。 E1 [Robert the Bruce] Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329. | 原句明确支持。 E1 [Robert the Bruce] Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329. | 角色锚点明确。 |
| R2 该王位的前任→John Balliol | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | heir to throne/弟弟Edward不是predecessor关系。 |

## C900全部实际保留句

- E1；Robert the Bruce；corpus_index=8709132，sentence_id=0：Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329.
- E2；Robert II of Scotland；corpus_index=3441559，sentence_id=2：Edward Bruce, younger brother of Robert the Bruce, was named heir to the throne but he died without legitimate children on 3 December 1318 in a battle near Dundalk in Ireland.
- E3；Robert II of Scotland；corpus_index=3441559，sentence_id=0：Robert II of Scotland Robert II (2 March 1316 – 19 April 1390) reigned as King of Scots from 1371 to his death as the first monarch of the House of Stewart.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_4756.json`。

## D全部实际保留句

- E1；Robert the Bruce；corpus_index=8709132，sentence_id=0：Robert the Bruce Robert I (11 July 1274 – 7 June 1329), popularly known as Robert the Bruce (Medieval Gaelic: '; modern Scottish Gaelic: '; Norman French: ' or '; Early Scots: ""Robert Brus""; ), was King of Scots from 1306 until his death in 1329.
- E2；Robert II of Scotland；corpus_index=3441559，sentence_id=1：He was the son of Walter Stewart, 6th High Steward of Scotland and of Marjorie Bruce, daughter of the Scottish king Robert the Bruce by his first wife Isabella of Mar.
- E3；Robert II of Scotland；corpus_index=3441559，sentence_id=2：Edward Bruce, younger brother of Robert the Bruce, was named heir to the throne but he died without legitimate children on 3 December 1318 in a battle near Dundalk in Ireland.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_4756.json`。

