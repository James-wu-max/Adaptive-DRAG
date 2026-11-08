# 2wiki/dev_11939

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：只取到/保留Dianne婚配Robert Bentley，缺丈夫出生地。Original经过4次查询有Columbiana片段，D一轮即判充分并猜Auburndale。
- 可并存标记：sufficiency_gap, missing_second_hop

## 问题与标注

问题：What is the place of birth of Dianne Bentley's husband?

参考答案（仅离线评分/审阅）：["Columbiana", "Columbiana, Alabama"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Columbiana, Alabama | 1.0 | 1.000000 | 4 | 13598 |
| A | Auburndale, Florida | 0.0 | 0.000000 | 4 | 14422 |
| B | Auburndale, Florida | 0.0 | 0.000000 | 4 | 12784 |
| C900 | Not available | 0.0 | 0.000000 | 1 | 5940 |
| D | Auburndale, Florida | 0.0 | 0.000000 | 1 | 6560 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Auburndale, Florida | 0.0 | 0.000000 |
| 1 | Auburndale, Florida | 0.0 | 0.000000 |
| 2 | Auburndale, Florida | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Dianne Bentley，corpus_index=6102405，sentence_id=0：and served in that role until the finalization of the divorce between Robert Bentley and her on September 29, 2015.
- E2，Dianne Bentley，corpus_index=6102405，sentence_id=2：Bentley was married to then-Governor of Alabama Robert J.
- E3，Dianne Bentley，corpus_index=6102405，sentence_id=3：Bentley until their divorce in September 2015, ending their 50-year marriage.
- E4，Dianne Bentley，corpus_index=6102404，sentence_id=6：She met Bentley there, and the two were married on July 24, 1965.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=6102405

"Dianne Bentley"
and served in that role until the finalization of the divorce between Robert Bentley and her on September 29, 2015. Dianne Bentley Martha Dianne Jones Bentley (born 1944) was the First Lady of Alabama from 2011 until 2015. Bentley was married to then-Governor of Alabama Robert J. Bentley until their divorce in September 2015, ending their 50-year marriage. Bentley filed for divorce in August 2015 due to her husband's infidelity. Following their divorce, the scandal led to Governor Bentley's resignation in April 2017. Born in Montgomery, Alabama, Bentley attended the University of Alabama pursuing a degree in bacteriology. She met

### 原文2，corpus_index=6360943

"David Bentley (businessman)"
David Bentley (businessman) David Bentley is a Canadian businessman from Halifax, Nova Scotia who has been involved in print media since the 1970s. Born in England, Bentley emigrated to Nova Scotia in 1966. Bentley and his wife Diana, along with Patrick and Joyce Sims, founded, The Great Eastern News Company Ltd., in 1974 and started publishing a weekly broadsheet named ""The Bedford-Sackville News"", which focused on the suburban communities of Bedford and Lower Sackville within the Halifax-Dartmouth metropolitan area. The Great Eastern News Company Ltd., was initially published out of Bentley's home but a press was acquired in 1978 and

### 原文3，corpus_index=6102404

"Dianne Bentley"
Dianne Bentley Martha Dianne Jones Bentley (born 1944) was the First Lady of Alabama from 2011 until 2015. Bentley was married to then-Governor of Alabama Robert J. Bentley until their divorce in September 2015, ending their 50-year marriage. Bentley filed for divorce in August 2015 due to her husband's infidelity. Following their divorce, the scandal led to Governor Bentley's resignation in April 2017. Born in Montgomery, Alabama, Bentley attended the University of Alabama pursuing a degree in bacteriology. She met Bentley there, and the two were married on July 24, 1965. Bentley became the First Lady of Alabama in 2011,

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Dianne Bentley", "sentence_index": 1, "annotation_text": "Bentley was married to then-Governor of Alabama Robert J. Bentley until their divorce in September 2015, ending their 50-year marriage."}
- {"title": "Robert J. Bentley", "sentence_index": 3, "annotation_text": "Born in Columbiana, Alabama, Bentley earned his M.D. from the University of Alabama School of Medicine in 1968 and then\nserved in the United States Air Force as a medical officer at Pope Air Force Base in Fayetteville, North Carolina from 1969 to 1975 until leaving the service as a captain."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Dianne Bentley："Dianne Bentley"
and served in that role until the finalization of the divorce between Robert Bentley and her on September 29, 2015. Dianne Bentley Martha Dianne Jones Bentley (born 1944) was the First Lady of Alabama from 2011 until 2015. Bentley was married to then-Governor of Alabama Robert J. Bentley until their divorce in September 2015, ending their 50-year marriage. Bentley filed for divorce in August 2015 due to her husband's infidelity. Following their divorce, the scandal led to Governor Bentley's resignation in April 2017. Born in Montgomery, Alabama, Bentley attended the University of Alabama pursuing a degree in bacteriology. She met
- Robert J. Bentley："Robert J. Bentley"
Statesmanship Award. In August 2015, Dianne Bentley filed to divorce Bentley, saying there had been an ""irretrievable breakdown"" in their marriage and that further attempts at reconciliation were impossible. Records of the divorce case were sealed, per a ruling on August 31, 2015, by County Circuit Judge Elizabeth Hamner. Governor Bentley had appointed Tuscaloosa County Circuit Judge Elizabeth Hamner to the bench and her current position in 2011. The divorce was finalized on September 29, 2015. Robert J. Bentley Robert Julian Bentley (born February 3, 1943) is an American former politician and physician who served as the 53rd Governor of
### Original实际证据

- Robert J. Bentley："Robert J. Bentley"
officer at Pope Air Force Base in Fayetteville, North Carolina from 1969 to 1975 until leaving the service as a Captain. He entered private medical practice and opened a series of dermatology clinics throughout the southern United States. Bentley was elected to the Alabama House of Representatives in 2002 and served a total of two four-year terms from 2003 to 2010. In 2010, Bentley announced his intentions to run for the Republican nomination for governor. Bentley won in a seven-candidate primary and faced Democrat Ron Sparks, the outgoing Alabama Commissioner of Agriculture, in the general election. Bentley received just over
- Robert J. Bentley：Bentley is a native of Columbiana, Alabama, in Shelby County.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_11939.json`；SHA256 `a9e226984c83de0a177e8493263e63fc74c0d1be8ce2ed9e04a46def9b90d948`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_11939.json`；SHA256 `9139d0c2e78aa6261cbe7dc79c2f198537b0c456967e7907228c91537742c8dd`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_11939.json`；SHA256 `cbce35a8993eedef22328bf265c3c269e061661097455b40ea6cad79656ba84a`。
