# 2wiki/dev_8782

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：只保留Loafer及语言信息，混入2015版，没有Pavam/Kamal一侧国籍证据；未闭合两个导演国家比较，前两轮Yes最终No。
- 可并存标记：sufficiency_gap, moderator_regression, one_sided_comparison, entity_version_confusion

## 问题与标注

问题：Are both directors of films Pavam Pavam Rajakumaran and Loafer (2011 Film) from the same country?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 4 | 27517 |
| A | Yes | 1.0 | 1.000000 | 3 | 13206 |
| B | Yes | 1.0 | 1.000000 | 4 | 15609 |
| C900 | Yes | 1.0 | 1.000000 | 4 | 15177 |
| D | No | 0.0 | 0.000000 | 2 | 9823 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Yes | 1.0 | 1.000000 |
| 1 | Yes | 1.0 | 1.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Loafer (2011 film)，corpus_index=10854734，sentence_id=0：Loafer (2011 film) Loafer is a 2011 Oriya film written & directed by Ashok Pati.
- E2，Loafer (2011 film)，corpus_index=10854734，sentence_id=1：Babushan, Archita Sahu, and Buddhaditya Mohanty play the lead roles.
- E3，Loafer (2015 film)，corpus_index=8212405，sentence_id=1：Loafer (2015 film) Lofar is a Telugu film directed by Puri Jagannadh.
- E4，Odia language，corpus_index=14992580，sentence_id=0：Odia language Odia ( ) (formerly romanized as Oriya) is a Classical Indo-Aryan language spoken predominantly by the Odia people in the Indian state of Odisha.
- E5，Loafer (2011 film)，corpus_index=10854734，sentence_id=3：The film is a remake of the Telugu film ""Happy"" starring Allu Arjun & Genelia.
- E6，Loafer (2011 film)，corpus_index=10854734，sentence_id=4：Sanju (Babushan) is an orphan who works as a pizza delivery boy.
- E7，Loafer (2011 film)，corpus_index=10854734，sentence_id=5：Niharika (Archita) is the daughter of a caste-based politician and studies MBBS.
- E8，Loafer (2015 film)，corpus_index=8212405，sentence_id=2：It features Varun Tej and Disha Patani in the lead roles while Revathi and Posani Krishna Murali appear in crucial supporting roles.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=10854734

"Loafer (2011 film)"
Loafer (2011 film) Loafer is a 2011 Oriya film written & directed by Ashok Pati. Babushan, Archita Sahu, and Buddhaditya Mohanty play the lead roles. Sunil Panda produced the film while Goodly Ratha scored the film soundtrack and background score. The film is a remake of the Telugu film ""Happy"" starring Allu Arjun & Genelia. Sanju (Babushan) is an orphan who works as a pizza delivery boy. Niharika (Archita) is the daughter of a caste-based politician and studies MBBS. Sanju and Niharika meet each other in a strange situation and are forced to get married in an unforeseen situation. The

### 原文2，corpus_index=8212405

"Loafer (2015 film)"
guest. Loafer (2015 film) Lofar is a Telugu film directed by Puri Jagannadh. It features Varun Tej and Disha Patani in the lead roles while Revathi and Posani Krishna Murali appear in crucial supporting roles. The film was officially launched on 8 July 2015 in Hyderabad. Earlier makers revealed the first look posters and trailer of the movie.This movie received negative response and was a failure at the box office. The film was released on 17 December 2015 in more than 750 screens across the globe and received mostly negative reviews from critics. It was later dubbed into Hindi under

### 原文3，corpus_index=13792034

"Loafer (2011 film)"
rest of the story is all about how this couple who never had any intention of love find soul mates in each other. ""Loafer"" is a progression on that commitment. This is yet another interesting youthful film, that has it package right. Be it emotions, fights, songs or dances, everything has been calibrated and given in attractive proportions. Loafer (2011 film) Loafer is a 2011 Oriya film written & directed by Ashok Pati. Babushan, Archita Sahu, and Buddhaditya Mohanty play the lead roles. Sunil Panda produced the film while Goodly Ratha scored the film soundtrack and background score. The film

### 原文4，corpus_index=14992580

"Odia language"
Odia language Odia ( ) (formerly romanized as Oriya) is a Classical Indo-Aryan language spoken predominantly by the Odia people in the Indian state of Odisha. It is the official language in Odisha (Orissa) where native speakers make up 75% of the population, and West Bengal. It is also spoken in parts of West Bengal, Jharkhand, Chhattisgarh, and Andhra Pradesh. Odia is one of the many official languages of India; it is the official language of Odisha and the second official language of Jharkhand. The language is also spoken by a sizeable population of at least 1 million people in

### 原文5，corpus_index=10974733

Ormuri
remain in Kaniguram). In Logar most original Ormuri nouns and adjectives have a simple stem ending in a consonant and a few nouns end in unstressed (or rarely stressed) -""a"" or -""i"". Whereas in Kaniguram, the stem usually ends in a consonant, but both nouns and adjectives may end in -""a"" or -""i"". ""Log."" will represent examples from the Ormuri dialect of Logar and ""Kan."" will be used to signify the Kaniguram dialect of Ormuri Ormuri Ormuri (Persian: زبان ارموری also known as ""Oormuri, Urmuri, Ormur, Ormui, Bargista, Baraks, and Baraki"") is a language spoken in Waziristan. It is primarily

### 原文6，corpus_index=11898672

"Paniya language"
Paniya language Paniya is one of the Dravidian languages of India. It is spoken by the Paniya people, a scheduled tribe with a majority of its speakers in the state of Kerala. The language is also known as Pania, Paniyan and Panyah. It belongs to the Dravidian family of languages. According to the 1981 Census, there were 63,827 speakers of Paniya which includes 56,952 in Kerala, 6,393 in Tamil Nadu, 482 in Karnataka. Most of its speakers are found in the Wayanad, Kozhikode, Kannur and Malappuram districts of Kerala, and to the west of the Nilgiri Hills in Tamil Nadu.

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Pavam Pavam Rajakumaran", "sentence_index": 0, "annotation_text": "Pavam Pavam Rajakumaran is a 1990 Malayalam film directed by Kamal and written by Sreenivasan."}
- {"title": "Loafer (2011 film)", "sentence_index": 0, "annotation_text": "Loafer is a 2011 Oriya film written& directed by Ashok Pati. Babushan, Archita Sahu, and Buddhaditya Mohanty play the lead roles."}
- {"title": "Kamal (director)", "sentence_index": 0, "annotation_text": "Kamal( born Kamaluddin Mohammed Majeed) is an Indian film director, screenwriter, and producer who works in Malayalam cinema."}
- {"title": "Ashok Pati", "sentence_index": 0, "annotation_text": "Ashok Pati is an Indian Odia and Bengali screenplay, story writer, actor and Director."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Loafer (2011 film)："Loafer (2011 film)"
Loafer (2011 film) Loafer is a 2011 Oriya film written & directed by Ashok Pati. Babushan, Archita Sahu, and Buddhaditya Mohanty play the lead roles. Sunil Panda produced the film while Goodly Ratha scored the film soundtrack and background score. The film is a remake of the Telugu film ""Happy"" starring Allu Arjun & Genelia. Sanju (Babushan) is an orphan who works as a pizza delivery boy. Niharika (Archita) is the daughter of a caste-based politician and studies MBBS. Sanju and Niharika meet each other in a strange situation and are forced to get married in an unforeseen situation. The
- Pavam Pavam Rajakumaran："Pavam Pavam Rajakumaran"
Pavam Pavam Rajakumaran Pavam Pavam Rajakumaran is a 1990 Malayalam film directed by Kamal and written by Sreenivasan. The film is based on the short story ‘kottu baakki’ by SK Pottekkad. This film stars Sreenivasan, Rekha, Siddique, Kottayam Santha, Jagadish and Maniyanpilla Raju. Jayaram appears in an extended guest role in the film which was a huge hit at the box office. The sub-plots of the movie was used in the 1991 Tamil movie ""Gopura Vasalile"". The film is about 4 parallel college teachers- Gopalakrishnan, Aravindhan,Sujanapalan and Gangan who reside in the same rented house. Gopalakrishnan is a miser and
### Original实际证据

- Loafer (2011 film)："Loafer (2011 film)"
Loafer (2011 film) Loafer is a 2011 Oriya film written & directed by Ashok Pati. Babushan, Archita Sahu, and Buddhaditya Mohanty play the lead roles. Sunil Panda produced the film while Goodly Ratha scored the film soundtrack and background score. The film is a remake of the Telugu film ""Happy"" starring Allu Arjun & Genelia. Sanju (Babushan) is an orphan who works as a pizza delivery boy. Niharika (Archita) is the daughter of a caste-based politician and studies MBBS. Sanju and Niharika meet each other in a strange situation and are forced to get married in an unforeseen situation. The

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_8782.json`；SHA256 `5a7f107d3fce35fd1d650d37ed9187701868abf7e5d700da1082bbff296d3756`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_8782.json`；SHA256 `54853d3241db766bce8bc40ba63025ca3dc6432ff900246ee48896a7818ad324`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_8782.json`；SHA256 `fc21d6c655eb21e495f713017d0d1fff5df96064aa67b808b43eac32b988eba9`。
