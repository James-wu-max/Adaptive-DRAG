# TriviaQA/dev_1167

- 队列：partial_F1_regression
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：词面F1变化不等于语义变化
- 判读信心：high
- 备注：C答Church of England与Amish别名Amish Church共享church得到F1 0.4，但两者仍为不同宗教；D答Sikhism同样错误，F1变0不意味着可按该差值量化语义恶化。
- 可并存标记：query_topic_mismatch

## 问题与标注

问题：Which religion calls outsiders ‘The English’?

参考答案（仅离线评分/审阅）：["Amish", "Amish cuisine", "The Ahmish", "Amisch", "The Amish", "Amish Church", "Amish Christian", "Amish faith", "Amische", "Amish country", "Ahmish", "Omish", "Amish food", "Amish people", "Amish church", "Christian - Amish"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Sikhism | 0.0 | 0.000000 | 1 | 9389 |
| A | Not Sikhism | 0.0 | 0.000000 | 1 | 6730 |
| B | The Church of England | 0.0 | 0.400000 | 4 | 14160 |
| C900 | The Church of England | 0.0 | 0.400000 | 4 | 13117 |
| D | Sikhism | 0.0 | 0.000000 | 1 | 7054 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Sikhism | 0.0 | 0.000000 |
| 1 | Sikhism | 0.0 | 0.000000 |
| 2 | Sikhism | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，English people，corpus_index=15928954，sentence_id=0：MORI on behalf of The Catholic Agency For Overseas Development found the population of England and Wales to be 47.0% affiliated with the Church of England, which is also the state church, 9.6% with the Roman Catholic Church and 8.7% were other Christians, mainly Free church Protestants and Eastern Orthodox Christians.
- E2，English people，corpus_index=162908，sentence_id=1：The first people to be called 'English' were the Anglo-Saxons, a group of closely related Germanic tribes that began migrating to eastern and southern Great Britain, from southern Denmark and northern Germany, in the 5th century AD, after the Romans had withdrawn from Britain.
- E3，English people，corpus_index=162908，sentence_id=2：The Anglo-Saxons gave their name to England (""Engla land"", meaning ""Land of the Angles"") and to the English.
- E4，English people，corpus_index=162908，sentence_id=3：The Anglo-Saxons arrived in a land that was already populated by people commonly referred to as the
- E5，English people，corpus_index=15928951，sentence_id=4：The established religion of the realm is the Church

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=15928954

"English people"
MORI on behalf of The Catholic Agency For Overseas Development found the population of England and Wales to be 47.0% affiliated with the Church of England, which is also the state church, 9.6% with the Roman Catholic Church and 8.7% were other Christians, mainly Free church Protestants and Eastern Orthodox Christians. 4.8% were Muslim, 3.4% were members of other religions, 5.3% were Agnostics, 6.8% were Atheists and 15.0% were not sure about their religious affiliation or refused to answer to the question. Language: Diaspora: Sanfins, Nuno: ""England and its people"" (1973) and ""England's Evolution""(2003) English people The English people are

### 原文2，corpus_index=162908

"English people"
the Britons in England, hold to the view that there was significant displacement of the indigenous population after the Germanic migrations. The first people to be called 'English' were the Anglo-Saxons, a group of closely related Germanic tribes that began migrating to eastern and southern Great Britain, from southern Denmark and northern Germany, in the 5th century AD, after the Romans had withdrawn from Britain. The Anglo-Saxons gave their name to England (""Engla land"", meaning ""Land of the Angles"") and to the English. The Anglo-Saxons arrived in a land that was already populated by people commonly referred to as the

### 原文3，corpus_index=15928951

"English people"
traditionally speak the English language, a member of the West Germanic language family, first spoken in early medieval England. It is closely related to the Frisian languages, but its vocabulary has been significantly influenced by other Germanic languages, particularly Norse (a North Germanic language), as well as by Latin and French. The three largest recognisable dialect groups in England are Southern English dialects, Midlands English dialects and Northern English dialects. Those in the north generally pronounce such words with a short vowel whereas those in the south use a long vowel. The established religion of the realm is the Church

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_1167.json`；SHA256 `3af19a8c032b414aca21ad52eddc9dab55193617eb0470547de827d4881e30d2`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_1167.json`；SHA256 `4752f790b1e64f39ddeba62af474e9b18a0dba3b2ae042cd1d1cd7cfdf0f0586`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_1167.json`；SHA256 `a0eb8f37a597876a73ee41b647afda4be2e90750187492d80e31e45993ae238e`。
