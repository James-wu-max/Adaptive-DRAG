# 2wiki/dev_11435

- 队列：D_gain_contrast
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答对，但仍缺目标证据
- 判读信心：high
- 备注：D包内是Lois与无关Tsvia Walden，没有Dovid Katz生日；最终答案正确，但末轮论证自行引入未在证据中的1950（数据集为1956）。C900则继续检索补Dovid 1956；此为正确答案但证据不完整的反例。
- 可并存标记：sufficiency_gap, entity_mismatch

## 问题与标注

问题：Who was born first, Lois Walden or Dovid Katz?

参考答案（仅离线评分/审阅）：["Lois Walden"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | There is not enough information to answer the question | 0.0 | 0.000000 | 1 | 9436 |
| A | Lois Walden | 1.0 | 1.000000 | 4 | 13877 |
| B | We cannot determine who was born first | 0.0 | 0.000000 | 2 | 7785 |
| C900 | Lois Walden | 1.0 | 1.000000 | 4 | 13271 |
| D | Lois Walden | 1.0 | 1.000000 | 1 | 6655 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Lois Walden | 1.0 | 1.000000 |
| 1 | Lois Walden | 1.0 | 1.000000 |
| 2 | Lois Walden | 1.0 | 1.000000 |

## D实际保留证据

状态：sufficient

- E1，Lois Walden，corpus_index=8575812，sentence_id=0：Lois Walden Lois Walden (born February 8, 1946) is an American author, singer, songwriter, actor, record producer, performer & teaching artist for The Acting Company.
- E2，Tsvia Walden，corpus_index=161606，sentence_id=0：Tsvia Walden Tsvia Walden (; born October 20, 1946) is an Israeli psycholinguist.
- E3，Tsvia Walden，corpus_index=161606，sentence_id=4：Walden was born in 1946 to Sonia and Shimon Peres.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=8575812

"Lois Walden"
Lois Walden Lois Walden (born February 8, 1946) is an American author, singer, songwriter, actor, record producer, performer & teaching artist for The Acting Company. She is the author of two novels: ""One More Stop"", a 2102 finalist for the Lambda Literary Award for Lesbian Debut Fiction and Waterstones New Voices finalist, and ""Afterworld"" published in 2013 in the UK and in May 2014 in the US by Arcadia Books. Walden is also a teaching artist for The Acting Company in New York, and devotes part of each year working in inner city schools, and other artistically deprived populations, educating

### 原文2，corpus_index=17351623

"Tami Katz-Freiman"
of Distance, a catalogue essay for Desert Cliché: Israel Now – Local Images, Bass Museum, Miami Beach Meta-Sex 94: Identity, Body and Sexuality, a catalogue essay for Meta-Sex 94, Museum of Art, Ein Harod Antipathos: Black Humor, Irony and Cynicism in Contemporary Israeli Art, a catalogue essay for Antipathos, The Israel Museum, Jerusalem “Hastily the World Hastens to Pass Away…”, a catalogue essay for Postscripts: “End”- Representations in Contemporary Israeli Art, The Genia Schreiber University Art Gallery, Tel Aviv University Tami Katz-Freiman Tami Katz-Freiman (born 1955, Israel), former Chief Curator of the Haifa Museum of Art, is an art historian,

### 原文3，corpus_index=161606

"Tsvia Walden"
Tsvia Walden Tsvia Walden (; born October 20, 1946) is an Israeli psycholinguist. She is a professor at the Ben Gurion University of the Negev and previously a senior lecturer at Beit Berl Academic College and Ben-Gurion University. Walden specializes in social constructionism through language, language and gender, language acquisition, literacy, digital literacy and research of Jewish texts. She is the creator and presenter of a filmed lecture series about language instruction and language acquisition. Walden was born in 1946 to Sonia and Shimon Peres. She earned her doctoral degree in Psycholinguistics at Harvard University in 1981 and a B.A.

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Lois Walden", "sentence_index": 0, "annotation_text": "Lois Walden( born February 8, 1946) is an American author, singer, songwriter, actor, record producer, performer& teaching artist for The Acting Company."}
- {"title": "Dovid Katz", "sentence_index": 0, "annotation_text": "Dovid Katz( Yiddish:, also, Hirshe- Dovid Kats, born 9 May 1956) is an American- born, Vilnius- based scholar, author and educator, specializing in Yiddish language and literature, Lithuanian Jewish culture, and the Holocaust in Eastern Europe."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Lois Walden："Lois Walden"
Lois Walden Lois Walden (born February 8, 1946) is an American author, singer, songwriter, actor, record producer, performer & teaching artist for The Acting Company. She is the author of two novels: ""One More Stop"", a 2102 finalist for the Lambda Literary Award for Lesbian Debut Fiction and Waterstones New Voices finalist, and ""Afterworld"" published in 2013 in the UK and in May 2014 in the US by Arcadia Books. Walden is also a teaching artist for The Acting Company in New York, and devotes part of each year working in inner city schools, and other artistically deprived populations, educating
- Dovid Katz："Dovid Katz"
a list of his books, of some articles by topic, a record of recent work, and a more comprehensive bibliography. Born in the New York City borough of Brooklyn into the Litvak (Lithuanian Jewish) family of the award-winning Yiddish and English poet Menke Katz, Dovid Katz attended the Brooklyn day schools Hebrew Institute of Boro Park, East Midwood Jewish Day School, and then, Yeshivah of Flatbush High School, where he led a student protest calling for the inclusion of Yiddish in American Hebrew day school curricula, and founded and edited the Yiddish-English student journal ""Aleichem Sholem"" (1972-1974). He majored in
### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_11435.json`；SHA256 `6a21d62e309fe128568ca067ad119915b8c417482cce2f0b46a59484be64869b`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_11435.json`；SHA256 `8b6482daa3e9786db9d369b4d7bc15facf03fd2bcd3418686a8caf079e97cbf2`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_11435.json`；SHA256 `b6c75a59d8db08e95bdc5ab0e00800918164d4bb263397355c12385bdbe11484`。
