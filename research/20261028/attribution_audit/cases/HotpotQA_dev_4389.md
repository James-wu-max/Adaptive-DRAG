# HotpotQA/dev_4389

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：最终包只含BWI服务和Palmetto，缺少flagship归属关系。Top20有Acela相关片段，保留内容不足以把Palmetto确定为Amtrak旗舰。
- 可并存标记：sufficiency_gap, ranked_passage_gap

## 问题与标注

问题：What service is an Amtrak flagship that includes BWI Rail Station as one of its Amtrak intercity services?

参考答案（仅离线评分/审阅）：["Acela Express"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Acela Express | 1.0 | 1.000000 | 1 | 9398 |
| A | Northeast Regional | 0.0 | 0.000000 | 4 | 14598 |
| B | Acela Express | 1.0 | 1.000000 | 3 | 12084 |
| C900 | Acela Express | 1.0 | 1.000000 | 4 | 13986 |
| D | The Palmetto | 0.0 | 0.000000 | 1 | 5946 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | The Palmetto | 0.0 | 0.000000 |
| 1 | The Palmetto | 0.0 | 0.000000 |
| 2 | The Palmetto | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，BWI Rail Station，corpus_index=8426247，sentence_id=1：It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains.
- E2，BWI Rail Station，corpus_index=8426251，sentence_id=0：""Palmetto"", as well as the MARC Penn Line commuter rail service, stop at the station.
- E3，BWI Rail Station，corpus_index=8426248，sentence_id=1：It is Amtrak's sixth-busiest station in the Mid-Atlantic region (behind New York Penn, Washington, Philadelphia, Baltimore Penn and Albany-Rensselaer) and the 12th busiest nationwide.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=8426247

"BWI Rail Station"
BWI Rail Station BWI Airport station is a train station located in Anne Arundel County, Maryland near Baltimore–Washington International Thurgood Marshall Airport. It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains. Located just over a mile from the airport's terminal, the station was the first intercity rail station in the U.S. built to service an airport. A free shuttle bus runs between the station and the airport terminal every 6 minutes from 5 am to 1 am and every 25 minutes from 1 am to 5 am. Although Penn Station is reckoned as

### 原文2，corpus_index=8426251

"BWI Rail Station"
""Palmetto"", as well as the MARC Penn Line commuter rail service, stop at the station. Amtrak long distance trains, as well as some ""Northeast Regional"" and ""Acela Express"" trains, bypass the station. BWI Rail Station BWI Airport station is a train station located in Anne Arundel County, Maryland near Baltimore–Washington International Thurgood Marshall Airport. It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains. Located just over a mile from the airport's terminal, the station was the first intercity rail station in the U.S. built to service an airport. A free shuttle bus runs

### 原文3，corpus_index=8426248

"BWI Rail Station"
the Baltimore area's main intercity station, BWI Airport is a major station in its own right. It is Amtrak's sixth-busiest station in the Mid-Atlantic region (behind New York Penn, Washington, Philadelphia, Baltimore Penn and Albany-Rensselaer) and the 12th busiest nationwide. First proposed in 1964 by Charles Adler, a Baltimore-based inventor of traffic and aircraft safety devices, the station was dedicated on October 23, 1980coincidentally, mere hours after Adler's deathand opened for Amtrak intercity and Conrail commuter trains three days later. The station's building houses a ticketing desk, waiting room, and a concessions area. The adjacent parking garage is used by

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "BWI Rail Station", "sentence_index": 1, "annotation_text": " It is served by Amtrak intercity services (frequent \"Northeast Regional\" and \"Acela Express\" trains plus the daily \"Vermonter\" and \"Palmetto\") and MARC Penn Line regional rail service."}
- {"title": "Acela Express", "sentence_index": 0, "annotation_text": null}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- BWI Rail Station："BWI Rail Station"
BWI Rail Station BWI Airport station is a train station located in Anne Arundel County, Maryland near Baltimore–Washington International Thurgood Marshall Airport. It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains. Located just over a mile from the airport's terminal, the station was the first intercity rail station in the U.S. built to service an airport. A free shuttle bus runs between the station and the airport terminal every 6 minutes from 5 am to 1 am and every 25 minutes from 1 am to 5 am. Although Penn Station is reckoned as
- BWI Rail Station：Amtrak long distance trains, as well as some ""Northeast Regional"" and ""Acela Express"" trains, bypass the station.
- BWI Rail Station：Amtrak's ""Northeast Regional"", ""Acela Express"", ""Vermonter"", and
- Baltimore–Washington International Airport：The station is served by Amtrak Northeast Corridor trains, including the partially high-speed Acela Express, and the MARC Penn Line.
- Baltimore：Amtrak's ""Acela Express"", ""Palmetto"", ""Carolinian"", ""Silver Star"", ""Silver Meteor"", ""Vermonter"", ""Crescent"", and ""Northeast Regional"" trains are the scheduled passenger train services that stop in the city.
### Original实际证据

- BWI Rail Station："BWI Rail Station"
BWI Rail Station BWI Airport station is a train station located in Anne Arundel County, Maryland near Baltimore–Washington International Thurgood Marshall Airport. It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains. Located just over a mile from the airport's terminal, the station was the first intercity rail station in the U.S. built to service an airport. A free shuttle bus runs between the station and the airport terminal every 6 minutes from 5 am to 1 am and every 25 minutes from 1 am to 5 am. Although Penn Station is reckoned as
- BWI Rail Station：Amtrak long distance trains, as well as some ""Northeast Regional"" and ""Acela Express"" trains, bypass the station.
- BWI Rail Station：Amtrak's ""Northeast Regional"", ""Acela Express"", ""Vermonter"", and

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_4389.json`；SHA256 `b184e67894b7e6e6fd2f51f69d8a1468fb6b95a1b4edc7d32bf2bbb136fcea72`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_4389.json`；SHA256 `3479a7ea66ced396bca015549bc47cda40e9d98e180ae70bb6bb1f1479c22dcf`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_4389.json`；SHA256 `a6734bf16ddf959c511c3bebdc64b187653ca9afb8b7f91be0e5ad761dfcfaef`。
