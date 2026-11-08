# 2wiki/dev_10133

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：包没有Mary→Charles→Francis的完整父系链；把Antoinette条目的Her paternal grandparents John VIII用于Mary，跨人物指代错配。raw Antoinette虽出现Francis，但它并非Charles父亲链的直接证明。
- 可并存标记：sufficiency_gap, wrong_entity_attribute, missing_second_hop

## 问题与标注

问题：Who is Mary Of Bourbon's paternal grandfather?

参考答案（仅离线评分/审阅）：["Francis, Count of Vendôme", "Francis"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Francis, Count of Vendôme | 1.0 | 1.000000 | 1 | 9817 |
| A | John VIII, Count of Vendôme | 0.0 | 0.666667 | 4 | 16089 |
| B | John VIII, Count of Vendôme | 0.0 | 0.666667 | 4 | 13050 |
| C900 | Louis, Count of Vendôme | 0.0 | 0.750000 | 3 | 13398 |
| D | John VIII, Count of Vendôme | 0.0 | 0.666667 | 1 | 7106 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | John VIII, Count of Vendôme | 0.0 | 0.666667 |
| 1 | John VIII, Count of Vendôme | 0.0 | 0.666667 |
| 2 | John VIII, Count of Vendôme | 0.0 | 0.666667 |

## D实际保留证据

状态：sufficient

- E1，Mary of Bourbon，corpus_index=20411685，sentence_id=0：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon.
- E2，Mary of Bourbon，corpus_index=20411695，sentence_id=3：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René,
- E3，Antoinette de Bourbon，corpus_index=9412927，sentence_id=2：Through her eldest daughter, Mary of Guise, Queen consort of King James V of Scotland, she was the maternal grandmother of Mary, Queen of Scots.
- E4，Antoinette de Bourbon，corpus_index=9412927，sentence_id=5：Her paternal grandparents were John VIII, Count of Vendôme

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=20411685

"Mary of Bourbon"
Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon. Mary was the subject of marriage negotiations of James V of Scotland. He visited her in France, but subsequently married Madeleine of Valois. Mary died two years later. A marriage to a French princess for the Scottish king had been an expectation since the Franco-Scottish alliance by the Treaty of Rouen of 1517. The Treaty itself was primarily concerned with mutual military support. As James V

### 原文2，corpus_index=20411695

"Mary of Bourbon"
James's trip to St Quentin from Dieppe. Adam Abell's contemporary chronicle is the earliest source;""In ane dissimilit vestement he com to the duik of Vendôme fathir of the lady that he suld haif marreit. He wes knawin thare be his picture."" After James V married Madeleine, and Dunbar Castle and its guns were handed over, James Aikenhead, who was described as the King's Great Butler, was made its Captain. Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René,

### 原文3，corpus_index=9412927

"Antoinette de Bourbon"
Antoinette de Bourbon Antoinette de Bourbon (25 December 1493 – 22 January 1583) was a French noblewoman of the House of Bourbon. She was the wife of Claude of Lorraine, Duke of Guise. Through her eldest daughter, Mary of Guise, Queen consort of King James V of Scotland, she was the maternal grandmother of Mary, Queen of Scots. Antoinette de Bourbon was born on 25 December 1493 at the Chateau de Ham, in the Somme department, Picardy, France. She was the child of Francis, Count of Vendôme and Marie de Luxembourg. Her paternal grandparents were John VIII, Count of Vendôme

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Mary of Bourbon", "sentence_index": 0, "annotation_text": "Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme, and Françoise d'Alençon, daughter of René, Duke of Alençon."}
- {"title": "Charles, Duke of Vendôme", "sentence_index": 0, "annotation_text": "Charles de Bourbon (2 June 1489 – 25 March 1537) was a French \"prince du sang\" and military commander at the court of Francis I of France."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Mary of Bourbon："Mary of Bourbon"
Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon. Mary was the subject of marriage negotiations of James V of Scotland. He visited her in France, but subsequently married Madeleine of Valois. Mary died two years later. A marriage to a French princess for the Scottish king had been an expectation since the Franco-Scottish alliance by the Treaty of Rouen of 1517. The Treaty itself was primarily concerned with mutual military support. As James V
- Antoinette de Bourbon：She was the child of Francis, Count of Vendôme and Marie de Luxembourg.
- Mary of Bourbon：Quentin in Picardy in September 1536, but then went south to meet Francis I.
### Original实际证据

- Mary of Bourbon："Mary of Bourbon"
Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon. Mary was the subject of marriage negotiations of James V of Scotland. He visited her in France, but subsequently married Madeleine of Valois. Mary died two years later. A marriage to a French princess for the Scottish king had been an expectation since the Franco-Scottish alliance by the Treaty of Rouen of 1517. The Treaty itself was primarily concerned with mutual military support. As James V
- Antoinette de Bourbon：She was the child of Francis, Count of Vendôme and Marie de Luxembourg.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_10133.json`；SHA256 `7f4288287b4fd1657f5869f863a624b58f707ed26085938872ff43961e70b59c`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_10133.json`；SHA256 `bb71c71e40478be30802971e6f37dc6dee09437dabc37c729639c76cc74eaac4`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_10133.json`；SHA256 `be5da9337658ae75b5fe7e3c30efa660b9cb4120f54c067233a7918731eb4a17`。
