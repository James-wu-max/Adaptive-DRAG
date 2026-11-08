# TriviaQA/dev_1380

问题：Germans called it the Earth Berry, what do we call it?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Tomato |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Tomato |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 德语Earth Berry称呼→strawberry这一果实 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 泛指berries、德语berry词根或strawberry例举均未建立该等价关系。 |

## C900全部实际保留句

- E1；Berry；corpus_index=513116，sentence_id=2：A form of the word ""berry"" is found in all the Germanic languages; for example, Old English ""berie"" compares with Old Saxon and Old High German ""beri"", and Old Norse ""ber"".
- E2；Berry；corpus_index=513116，sentence_id=3：These forms point to the Proto Germanic ""*bazją"".
- E3；Berry；corpus_index=513116，sentence_id=4：In Old English, the word was mainly applied to grapes, but has since grown to its current definition.
- E4；Berry；corpus_index=513116，sentence_id=5：In botanical terminology, a berry is a simple fruit with seeds and
- E5；Billardiera scandens；corpus_index=336950，sentence_id=0：had been eating the berries since the foundation of the settlement in 1788.
- E6；Billardiera scandens；corpus_index=336950，sentence_id=1：He also noted in 1889 that it was commonly referred to as ""Apple Berry"" and that ""The berries are acid and pleasant when fully ripe.
- E7；Billardiera scandens；corpus_index=336950，sentence_id=2：From their shape children call them ""dumplings."" When unripe, a small quantity of the juice produces very disagreeable and persistent heartburn."" Apple berry is a popular choice in Australian gardens, especially those favouring indigenous plants as a rambling yet non-dominant shrub, especially beneath eucalypts and between other native species.
- E8；Billardiera scandens；corpus_index=336950，sentence_id=3：The species is also grown in gardens around the world and is easily

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_1380.json`。

## D全部实际保留句

- E1；Berry；corpus_index=513116，sentence_id=0：1800s, English breeders of strawberry made varieties of ""F.
- E2；Berry；corpus_index=513116，sentence_id=2：A form of the word ""berry"" is found in all the Germanic languages; for example, Old English ""berie"" compares with Old Saxon and Old High German ""beri"", and Old Norse ""ber"".
- E3；Berry；corpus_index=513116，sentence_id=4：In Old English, the word was mainly applied to grapes, but has since grown to its current definition.
- E4；Berry；corpus_index=513116，sentence_id=5：In botanical terminology, a berry is a simple fruit with seeds and
- E5；Berry；corpus_index=513119，sentence_id=0：even though their most commonly used names do not include the word ""berry"".
- E6；Berry；corpus_index=513119，sentence_id=3：Blackberries, raspberries, and strawberries are kinds of aggregate fruit; they contain seeds from different ovaries of a single flower.
- E7；Berry；corpus_index=513119，sentence_id=4：In aggregate fruits like blackberries, the individual ""fruitlets"" making up the fruit can be clearly seen.
- E8；Billardiera scandens；corpus_index=336950，sentence_id=0：had been eating the berries since the foundation of the settlement in 1788.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_1380.json`。

