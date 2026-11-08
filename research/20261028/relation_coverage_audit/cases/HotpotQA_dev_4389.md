# HotpotQA/dev_4389

问题：What service is an Amtrak flagship that includes BWI Rail Station as one of its Amtrak intercity services?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Acela Express |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | The Palmetto |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 BWI Rail Station→由Acela Express服务 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | Northeast Corridor或Palmetto不能替代具体Acela关系。 |
| R2 Acela Express→Amtrak旗舰服务 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 两个最终包都没有旗舰归属。 |

## C900全部实际保留句

- E1；BWI Rail Station；corpus_index=8426247，sentence_id=0：BWI Rail Station BWI Airport station is a train station located in Anne Arundel County, Maryland near Baltimore–Washington International Thurgood Marshall Airport.
- E2；BWI Rail Station；corpus_index=8426247，sentence_id=1：It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains.
- E3；BWI Rail Station；corpus_index=8426251，sentence_id=3：It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains.
- E4；Amtrak；corpus_index=16321640，sentence_id=0：Amtrak The National Railroad Passenger Corporation, doing business as Amtrak, is a passenger railroad service that provides medium- and long-distance intercity service in the contiguous United States and to nine Canadian cities.
- E5；Amtrak；corpus_index=498170，sentence_id=0：to its inter-city services, Amtrak also operates commuter services for three state agencies including MARC in Maryland, Shore Line East in Connecticut, and Metrolink in California.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_4389.json`。

## D全部实际保留句

- E1；BWI Rail Station；corpus_index=8426247，sentence_id=1：It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains.
- E2；BWI Rail Station；corpus_index=8426251，sentence_id=0：""Palmetto"", as well as the MARC Penn Line commuter rail service, stop at the station.
- E3；BWI Rail Station；corpus_index=8426248，sentence_id=1：It is Amtrak's sixth-busiest station in the Mid-Atlantic region (behind New York Penn, Washington, Philadelphia, Baltimore Penn and Albany-Rensselaer) and the 12th busiest nationwide.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_4389.json`。

