# TriviaQA/dev_1167

问题：Which religion calls outsiders ‘The English’?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | The Church of England |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Sikhism |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 某宗教→将外部人称作The English | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | England人口宗教比例或国教不是这种内部称谓关系。 |

## C900全部实际保留句

- E1；English people；corpus_index=15928954，sentence_id=0：MORI on behalf of The Catholic Agency For Overseas Development found the population of England and Wales to be 47.0% affiliated with the Church of England, which is also the state church, 9.6% with the Roman Catholic Church and 8.7% were other Christians, mainly Free church Protestants and Eastern Orthodox Christians.
- E2；Religion in England；corpus_index=8644470，sentence_id=0：Religion in England The Church of England is the established state church in England, whose Supreme Governor is the Monarch.
- E3；Church of England；corpus_index=40946，sentence_id=1：The Archbishop of Canterbury is the most senior cleric, although the monarch is the supreme governor.
- E4；Church of England；corpus_index=40946，sentence_id=2：The Church of England is also the mother church of the international Anglican Communion.
- E5；English people；corpus_index=162908，sentence_id=3：The Anglo-Saxons arrived in a land that was already populated by people commonly referred to as the
- E6；Religion in England；corpus_index=15788978，sentence_id=3：Religion in England The Church of England is the established state church in England, whose Supreme Governor is the Monarch.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_1167.json`。

## D全部实际保留句

- E1；English people；corpus_index=15928954，sentence_id=0：MORI on behalf of The Catholic Agency For Overseas Development found the population of England and Wales to be 47.0% affiliated with the Church of England, which is also the state church, 9.6% with the Roman Catholic Church and 8.7% were other Christians, mainly Free church Protestants and Eastern Orthodox Christians.
- E2；English people；corpus_index=162908，sentence_id=1：The first people to be called 'English' were the Anglo-Saxons, a group of closely related Germanic tribes that began migrating to eastern and southern Great Britain, from southern Denmark and northern Germany, in the 5th century AD, after the Romans had withdrawn from Britain.
- E3；English people；corpus_index=162908，sentence_id=2：The Anglo-Saxons gave their name to England (""Engla land"", meaning ""Land of the Angles"") and to the English.
- E4；English people；corpus_index=162908，sentence_id=3：The Anglo-Saxons arrived in a land that was already populated by people commonly referred to as the
- E5；English people；corpus_index=15928951，sentence_id=4：The established religion of the realm is the Church

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_1167.json`。

