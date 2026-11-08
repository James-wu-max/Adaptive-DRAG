# TriviaQA/dev_6771

问题："Which peak has a name derived from the Greek meaning ""I burn""?"

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | None of the given peaks in the original documents have a name derived from the Greek meaning "I burn" |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Lykaion |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 所求山峰名称→希腊词源I burn | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | Olympus/Mytikas的nose词源和希腊境内山峰不是所求词源。 |

## C900全部实际保留句

- E1；Mount Olympus；corpus_index=10089628，sentence_id=0：Mount Olympus Mount Olympus (; ""Olympos"", for Modern Greek also transliterated ""Olimbos"", or ) is the highest mountain in Greece.
- E2；Mount Olympus；corpus_index=10089628，sentence_id=3：The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to .
- E3；Mount Lykaion；corpus_index=3335667，sentence_id=2：Lykaion has two peaks: ""Stefani"" to the north and St.
- E4；Mount Lykaion；corpus_index=3335667，sentence_id=3：Ilias (, ""Agios Īlías"") to the south where the altar of Zeus is located.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_6771.json`。

## D全部实际保留句

- E1；Mount Olympus；corpus_index=10089628，sentence_id=0：Mount Olympus Mount Olympus (; ""Olympos"", for Modern Greek also transliterated ""Olimbos"", or ) is the highest mountain in Greece.
- E2；Mount Olympus；corpus_index=10089628，sentence_id=2：Mount Olympus has 52 peaks, deep gorges, and exceptional biodiversity.
- E3；Mount Olympus；corpus_index=10089628，sentence_id=3：The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to .
- E4；Mount Olympus；corpus_index=10089628，sentence_id=5：Olympus is notable in Greek mythology as the home of the Greek gods, on Mytikas peak.
- E5；Mount Olympus；corpus_index=10089670，sentence_id=5：The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to .
- E6；Mount Lykaion；corpus_index=3335667，sentence_id=1：Mount Lykaion Mount Lykaion (, ""Lýkaion Óros""; ) is a mountain in Arcadia, Greece.
- E7；Mount Lykaion；corpus_index=3335667，sentence_id=2：Lykaion has two peaks: ""Stefani"" to the north and St.
- E8；Mount Lykaion；corpus_index=3335667，sentence_id=3：Ilias (, ""Agios Īlías"") to the south where the altar of Zeus is located.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_6771.json`。

