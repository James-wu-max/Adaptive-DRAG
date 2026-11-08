# 2wiki/dev_7377

问题：Which film has the director born first, Picture Brides or My Brother Jonathan?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | My Brother Jonathan |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | My Brother Jonathan |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Picture Brides→导演Phil Rosen | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 缺第一侧。 |
| R2 My Brother Jonathan→导演Harold French | 核心 | 原句明确支持。 E1 [My Brother Jonathan] My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young. | 原句明确支持。 E1 [My Brother Jonathan] My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young. | 另一侧第一跳明确。 |
| R3 Phil Rosen→1888出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 没有对应目标人物日期。 |
| R4 Harold French→1897出生 | 核心 | 原句明确支持。 E2 [Harold French] Harold French Harold French (23 April 1897 – 19 October 1997) was an English film director, screenwriter and actor. | 保留包未建立。 无可引用的保留句。 | D只保留电影1948而不是导演生日。 |

## C900全部实际保留句

- E1；My Brother Jonathan；corpus_index=10865735，sentence_id=0：My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young.
- E2；Harold French；corpus_index=19090572，sentence_id=0：Harold French Harold French (23 April 1897 – 19 October 1997) was an English film director, screenwriter and actor.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_7377.json`。

## D全部实际保留句

- E1；My Brother Jonathan；corpus_index=10865735，sentence_id=0：My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young.
- E2；My Brother Jonathan；corpus_index=10865735，sentence_id=1：It starred Michael Denison, Dulcie Gray and James Robertson Justice.
- E3；My Brother Jonathan；corpus_index=10865735，sentence_id=2：The story revolves around the life of Jonathan Dakers (Denison), a small town doctor.
- E4；My Brother Jonathan；corpus_index=10865738，sentence_id=2：My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young.
- E5；My Brother Jonathan；corpus_index=10865738，sentence_id=3：It starred Michael Denison, Dulcie Gray and James Robertson Justice.
- E6；My Brother Jonathan；corpus_index=10865738，sentence_id=4：The story revolves around the life of Jonathan Dakers (Denison), a small town doctor.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_7377.json`。

