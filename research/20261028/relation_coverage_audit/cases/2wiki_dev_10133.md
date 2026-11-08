# 2wiki/dev_10133

问题：Who is Mary Of Bourbon's paternal grandfather?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Louis, Count of Vendôme |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | John VIII, Count of Vendôme |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Mary of Bourbon→父亲Charles Duke of Vendôme | 核心 | 原句明确支持。 E1 [Mary of Bourbon] Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon. | 原句明确支持。 E1 [Mary of Bourbon] Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon. | 第一跳明确。 |
| R2 Charles本人→父亲Francis Count of Vendôme | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | Antoinette的Her paternal grandparents和John VIII的父亲不能移给Charles/Mary。 |

## C900全部实际保留句

- E1；Mary of Bourbon；corpus_index=20411685，sentence_id=0：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon.
- E2；Antoinette de Bourbon；corpus_index=9412927，sentence_id=5：Her paternal grandparents were John VIII, Count of Vendôme
- E3；John VIII, Count of Vendôme；corpus_index=20977262，sentence_id=3：John VIII, Count of Vendôme John VIII de Bourbon (1425 - 6 January 1477) was Count of Vendôme from 1466 until his death.
- E4；John VIII, Count of Vendôme；corpus_index=20977262，sentence_id=4：A member of the House of Bourbon, he was the son and successor of Louis, Count of Vendôme.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_10133.json`。

## D全部实际保留句

- E1；Mary of Bourbon；corpus_index=20411685，sentence_id=0：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon.
- E2；Mary of Bourbon；corpus_index=20411695，sentence_id=3：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René,
- E3；Antoinette de Bourbon；corpus_index=9412927，sentence_id=2：Through her eldest daughter, Mary of Guise, Queen consort of King James V of Scotland, she was the maternal grandmother of Mary, Queen of Scots.
- E4；Antoinette de Bourbon；corpus_index=9412927，sentence_id=5：Her paternal grandparents were John VIII, Count of Vendôme

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_10133.json`。

