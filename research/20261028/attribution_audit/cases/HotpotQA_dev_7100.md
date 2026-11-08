# HotpotQA/dev_7100

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答案称谓、粒度或别名敏感
- 判读信心：medium
- 备注：Musician是比singer更宽的共同职业类别；严格标注只接受singer。Top20确有Collins lead singer句，但前三篇只给Collins musician和Gillan singer，既有细粒度证据不足也有评分粒度敏感。
- 可并存标记：granularity, ranked_passage_gap

## 问题与标注

问题：Edwyn Collins and Ian Gillan both have which profession in common?

参考答案（仅离线评分/审阅）：["singer"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Singer | 1.0 | 1.000000 | 1 | 9909 |
| A | musician | 0.0 | 0.000000 | 2 | 8195 |
| B | musician | 0.0 | 0.000000 | 1 | 5757 |
| C900 | musician | 0.0 | 0.000000 | 2 | 7262 |
| D | Musician | 0.0 | 0.000000 | 1 | 5632 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Musician | 0.0 | 0.000000 |
| 1 | Musician | 0.0 | 0.000000 |
| 2 | Musician | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Edwyn Collins，corpus_index=6191396，sentence_id=5：Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner
- E2，Edwyn Collins，corpus_index=6191378，sentence_id=2：Collins has also worked as an illustrator, television actor, television producer and record producer.
- E3，Ian Gillan，corpus_index=10966926，sentence_id=4：He is the lead singer and lyricist for the rock band Deep Purple.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=6191396

"Edwyn Collins"
his struggles following his 2005 brain haemorrhage. In 2010 he received an honorary master's degree from the Buckinghamshire New University, in recognition of his ""strong influences and contribution to the national and international music industry over the last three decades"". On 21 August 2010 Collins attended the Helmsdale Highland Games as the chieftain, an honour also previously bestowed on his grandfather. Collins is married to Grace Maxwell, who is also his manager. The couple live in Helmsdale and have one son, William. Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner

### 原文2，corpus_index=6191378

"Edwyn Collins"
in 2014. Collins was the co-founder of the indie record label Postcard Records and co-founded a second label, Analogue Enhanced Digital, in 2011. Collins has also worked as an illustrator, television actor, television producer and record producer. He won an Ivor Novello Award, the Ivor Inspiration Award, in 2009. Collins was born in Edinburgh. Collins co-founded the band the Nu-Sonics in 1976 in the Glasgow suburb of Bearsden. The band changed its name to Orange Juice in 1979. Collins and his friend Alan Horne founded the record label Postcard Records that year to release the band's singles. The band's debut

### 原文3，corpus_index=10966926

"Ian Gillan"
in the lyrics to ""MTV"", a track from Deep Purple's 2005 album ""Rapture of the Deep"", when he sang about ""Mr. Grover 'n' Mr Gillian"". Prominent releases. with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter. He is the lead singer and lyricist for the rock band Deep Purple. Initially influenced by Elvis Presley, Gillan started and fronted several local bands in the mid-1960s, and eventually joined Episode Six when their original singer

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Edwyn Collins", "sentence_index": 0, "annotation_text": null}
- {"title": "Edwyn Collins", "sentence_index": 1, "annotation_text": null}
- {"title": "Ian Gillan", "sentence_index": 1, "annotation_text": null}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Edwyn Collins："Edwyn Collins"
in 2014. Collins was the co-founder of the indie record label Postcard Records and co-founded a second label, Analogue Enhanced Digital, in 2011. Collins has also worked as an illustrator, television actor, television producer and record producer. He won an Ivor Novello Award, the Ivor Inspiration Award, in 2009. Collins was born in Edinburgh. Collins co-founded the band the Nu-Sonics in 1976 in the Glasgow suburb of Bearsden. The band changed its name to Orange Juice in 1979. Collins and his friend Alan Horne founded the record label Postcard Records that year to release the band's singles. The band's debut
- Ian Gillan：with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.
- Ian Gillan Band：Ian Gillan Band The Ian Gillan Band were an English jazz-rock fusion band formed by Deep Purple singer Ian Gillan in 1975.
- Ian Gillan：Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.
- Edwyn Collins：Collins was the lead singer for the 1980s post-punk band Orange Juice, which he co-founded.
- Home Again (Edwyn Collins album)：Home Again (Edwyn Collins album) Home Again is the sixth solo album by former Orange Juice singer Edwyn Collins, released 17 September 2007 on Heavenly Records.
### Original实际证据

- Edwyn Collins："Edwyn Collins"
in 2014. Collins was the co-founder of the indie record label Postcard Records and co-founded a second label, Analogue Enhanced Digital, in 2011. Collins has also worked as an illustrator, television actor, television producer and record producer. He won an Ivor Novello Award, the Ivor Inspiration Award, in 2009. Collins was born in Edinburgh. Collins co-founded the band the Nu-Sonics in 1976 in the Glasgow suburb of Bearsden. The band changed its name to Orange Juice in 1979. Collins and his friend Alan Horne founded the record label Postcard Records that year to release the band's singles. The band's debut
- Ian Gillan：with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_7100.json`；SHA256 `b673222d70f40ad9130a7c8cc97434bf8efe8b3347f7b6c8e703d830e4ec3d6d`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_7100.json`；SHA256 `b01424b83f706be3e0ef9687b4347347ec2f5d4bdff6e47f23215d1cb35cd255`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_7100.json`；SHA256 `27d4babc93c480137cd157d503be1ee1b9f02d6afc50e699bedbd19e606914bd`。
