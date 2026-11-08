# 2wiki/dev_7055

- 队列：partial_F1_regression
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：仅建立Isabella与Edmund婚配关系，没有其出生地Kings Langley；D回答England比C的Kings Langley Palace更粗，混入妻子/婚礼地点不能补第二跳。
- 可并存标记：sufficiency_gap, missing_second_hop, granularity

## 问题与标注

问题：Where was the husband of Isabella Of Castile, Duchess Of York born?

参考答案（仅离线评分/审阅）：["Kings Langley", "Kings Langley, Hertfordshire"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Langley, now Kings Langley in Buckinghamshire | 0.0 | 0.500000 | 1 | 10842 |
| A | Langley, now Kings Langley in Hertfordshire | 0.0 | 0.666667 | 1 | 6236 |
| B | Kings Langley Palace in Hertfordshire | 0.0 | 0.750000 | 4 | 14861 |
| C900 | Kings Langley Palace in Hertfordshire | 0.0 | 0.750000 | 3 | 10427 |
| D | England | 0.0 | 0.000000 | 1 | 6836 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Burgos, Spain | 0.0 | 0.000000 |
| 1 | England | 0.0 | 0.000000 |
| 2 | England | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Isabella of Castile, Duchess of York，corpus_index=10072487，sentence_id=2：She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York.
- E2，Isabella of Castile, Duchess of York，corpus_index=3658680，sentence_id=2：Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=10072487

"Isabella of Castile, Duchess of York"
Isabella of Castile, Duchess of York Isabella of Castile, Duchess of York (1355 – 23 December 1392) was the daughter of King Peter and his mistress María de Padilla (d. 1361). She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York. Isabella was the youngest of the three daughters of King Peter of Castile by his favourite mistress, María de Padilla (d.1361). On 21 September 1371 Edward III's fourth son, John of Gaunt, 1st Duke of Lancaster, married Isabella's

### 原文2，corpus_index=3658683

"Isabella of Castile, Duchess of York"
Edmund of Langley, 1st Duke of York, had three children: Isabella is depicted, ahistorically, as living in late December 1399 at the time of the Epiphany Rising in Act V of Shakespeare's ""Richard II"". Isabella of Castile, Duchess of York Isabella of Castile, Duchess of York (1355 – 23 December 1392) was the daughter of King Peter and his mistress María de Padilla (d. 1361). She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York. Isabella was the youngest

### 原文3，corpus_index=3658680

"Isabella of Castile, Duchess of York"
elder sister, Constance (d. 1394), who after the death of their father in 1369 claimed the throne of Castile. Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile. According to Pugh, Isabella and Edmund of Langley were 'an ill-matched pair'. As a result of her indiscretions, including an affair

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Isabella of Castile, Duchess of York", "sentence_index": 1, "annotation_text": "She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York."}
- {"title": "Edmund of Langley, 1st Duke of York", "sentence_index": 1, "annotation_text": "Like many medieval English princes, Edmund gained his nickname from his birthplace: Kings Langley Palace in Hertfordshire."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Isabella of Castile, Duchess of York："Isabella of Castile, Duchess of York"
Isabella of Castile, Duchess of York Isabella of Castile, Duchess of York (1355 – 23 December 1392) was the daughter of King Peter and his mistress María de Padilla (d. 1361). She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York. Isabella was the youngest of the three daughters of King Peter of Castile by his favourite mistress, María de Padilla (d.1361). On 21 September 1371 Edward III's fourth son, John of Gaunt, 1st Duke of Lancaster, married Isabella's
- Edward of Norwich, 2nd Duke of York：1373, likely at Langley, now Kings Langley in Hertfordshire.
- Isabella of Castile, Duchess of York：Isabella died 23 December 1392, aged about 37, and was buried 14 January 1393 at the church of the Dominicans at Kings Langley.
- Edmund of Langley, 1st Duke of York："Edmund of Langley, 1st Duke of York"
his eldest son, Edward. He was the last of his siblings to die, and lived the longest out of all of them. Langley's first wife, Isabella, was a daughter of King Peter of Castile and María de Padilla. She was also the sister of the Infanta Constance of Castile, the second wife of Langley's brother John of Gaunt. They had two sons and a daughter: After Isabella's death in 1392, Langley married his cousin Joan Holland, whose great-grandfather Edmund of Woodstock, 1st Earl of Kent, was the half-brother of Langley's grandfather Edward II; she and Langley were thus both descended
- Anne de Mortimer：She was buried at Kings Langley, Hertfordshire, once the site of Kings Langley Palace, perhaps in the conventual
### Original实际证据

- Isabella of Castile, Duchess of York："Isabella of Castile, Duchess of York"
Isabella of Castile, Duchess of York Isabella of Castile, Duchess of York (1355 – 23 December 1392) was the daughter of King Peter and his mistress María de Padilla (d. 1361). She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York. Isabella was the youngest of the three daughters of King Peter of Castile by his favourite mistress, María de Padilla (d.1361). On 21 September 1371 Edward III's fourth son, John of Gaunt, 1st Duke of Lancaster, married Isabella's
- Edward of Norwich, 2nd Duke of York：1373, likely at Langley, now Kings Langley in Hertfordshire.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_7055.json`；SHA256 `0c439201ed35b416be9de026404aab434cd1f1ff99ecff353bef48531f40dbe4`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_7055.json`；SHA256 `ccaf92231bbbe471c85ab882ff6544c539412ca4b26a221b2435acb3b35d9647`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_7055.json`；SHA256 `84aabe9b0ea4b77dafd687fc25d0ab6a9f0c1be67465d312fb62005b28259157`。
