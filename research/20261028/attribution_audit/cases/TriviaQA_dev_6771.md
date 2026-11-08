# TriviaQA/dev_6771

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：前三篇是Olympus/Lykaion，缺Greek I burn→Etna的词源关系。把Greek词源问题转成希腊境内山峰，不能因候选里出现Mount Etna标题就称答案已受支持。
- 可并存标记：sufficiency_gap, ranked_passage_gap, duplicate_slots

## 问题与标注

问题："Which peak has a name derived from the Greek meaning ""I burn""?"

参考答案（仅离线评分/审阅）：["Mongibeddu", "Mount etna", "Mt. Aetna", "Mount Etna/ Mt Etna", "Monte Etna", "Valle del Bove", "Mount Edna", "Mount Etna", "MOUNT ETNA", "Mt. Etna", "Mt Etna", "Mongibello"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Mount Etna | 1.0 | 1.000000 | 1 | 12464 |
| A | Mount Etna | 1.0 | 1.000000 | 4 | 14298 |
| B | None of the above | 0.0 | 0.000000 | 2 | 10374 |
| C900 | None of the given peaks in the original documents have a name derived from the Greek meaning "I burn" | 0.0 | 0.000000 | 2 | 8744 |
| D | Lykaion | 0.0 | 0.000000 | 1 | 7784 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Mount Erebus | 0.0 | 0.500000 |
| 1 | Lykaion | 0.0 | 0.000000 |
| 2 | Lykaion | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Mount Olympus，corpus_index=10089628，sentence_id=0：Mount Olympus Mount Olympus (; ""Olympos"", for Modern Greek also transliterated ""Olimbos"", or ) is the highest mountain in Greece.
- E2，Mount Olympus，corpus_index=10089628，sentence_id=2：Mount Olympus has 52 peaks, deep gorges, and exceptional biodiversity.
- E3，Mount Olympus，corpus_index=10089628，sentence_id=3：The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to .
- E4，Mount Olympus，corpus_index=10089628，sentence_id=5：Olympus is notable in Greek mythology as the home of the Greek gods, on Mytikas peak.
- E5，Mount Olympus，corpus_index=10089670，sentence_id=5：The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to .
- E6，Mount Lykaion，corpus_index=3335667，sentence_id=1：Mount Lykaion Mount Lykaion (, ""Lýkaion Óros""; ) is a mountain in Arcadia, Greece.
- E7，Mount Lykaion，corpus_index=3335667，sentence_id=2：Lykaion has two peaks: ""Stefani"" to the north and St.
- E8，Mount Lykaion，corpus_index=3335667，sentence_id=3：Ilias (, ""Agios Īlías"") to the south where the altar of Zeus is located.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=10089628

"Mount Olympus"
Mount Olympus Mount Olympus (; ""Olympos"", for Modern Greek also transliterated ""Olimbos"", or ) is the highest mountain in Greece. It is located in the Olympus Range on the border between Thessaly and Macedonia, between the regional units of Pieria and Larissa, about southwest from Thessaloniki. Mount Olympus has 52 peaks, deep gorges, and exceptional biodiversity. The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to . It is one of the highest peaks in Europe in terms of topographic prominence. Olympus is notable in Greek mythology as the home of the Greek gods, on Mytikas peak. Mount Olympus is

### 原文2，corpus_index=10089670

"Mount Olympus"
of the coin. Above the scene is written, in Greek, ""National Park Olympus"". Mount Olympus Mount Olympus (; ""Olympos"", for Modern Greek also transliterated ""Olimbos"", or ) is the highest mountain in Greece. It is located in the Olympus Range on the border between Thessaly and Macedonia, between the regional units of Pieria and Larissa, about southwest from Thessaloniki. Mount Olympus has 52 peaks, deep gorges, and exceptional biodiversity. The highest peak, Mytikas (Μύτικας ""Mýtikas""), meaning ""nose"", rises to . It is one of the highest peaks in Europe in terms of topographic prominence. Olympus is notable in Greek mythology

### 原文3，corpus_index=3335667

"Mount Lykaion"
would be cooked with sacrificed animal meat and those who consumed the human portion would become a wolf for 9 years. Mount Lykaion Mount Lykaion (, ""Lýkaion Óros""; ) is a mountain in Arcadia, Greece. Lykaion has two peaks: ""Stefani"" to the north and St. Ilias (, ""Agios Īlías"") to the south where the altar of Zeus is located. The northern peak is higher, 1,421 m, than the southern, 1,382 m (). Mount Lykaion was sacred to Zeus Lykaios, who was said to have been born and brought up on it, and was the home of Pelasgus and his son

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Mount Etna："Mount Etna"
### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_6771.json`；SHA256 `bd74b4133825fca06404d46921345a8319e9b0729f670022806799115f5b7715`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_6771.json`；SHA256 `fd78f34b130353219b18565c1da6d61bfa24106098463cdea0b37b43e020036d`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_6771.json`；SHA256 `30383198619a98e26b970981f222a6e7334cc1d2a4abef2aed469ec76f642608`。
