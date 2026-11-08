# 2wiki/dev_6093

问题：Which film has the director born earlier, Local Hero (Film) or Sex-Business: Made In Pasing?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Sex-Business: Made in Pasing |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Local Hero |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Local Hero→导演Bill Forsyth | 核心 | 保留包未建立。 无可引用的保留句。 | 原句明确支持。 E2 [Local Hero] Local Hero Local Hero is a 1983 Scottish comedy-drama film written and directed by Bill Forsyth and starring Peter Riegert, Denis Lawson, Fulton Mackay, and Burt Lancaster. | C最终重选后丢第一侧。 |
| R2 Sex-Business Made in Pasing→导演Hans-Jürgen Syberberg | 核心 | 原句明确支持。 E2 [Sex-Business: Made in Pasing] Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg. | 原句明确支持。 E1 [Sex-Business: Made in Pasing] Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg. | 电影导演链接明确。 |
| R3 Bill Forsyth→1946出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 缺该导演出生属性。 |
| R4 Hans-Jürgen Syberberg→1935出生 | 核心 | 原句明确支持。 E1 [Hans-Jürgen Syberberg] Hans-Jürgen Syberberg Hans-Jürgen Syberberg (born 8 December 1935) is a German film director, whose best known film is his lengthy feature """". | 保留包未建立。 无可引用的保留句。 | D给电影1970年份不能代替导演生日。 |

## C900全部实际保留句

- E1；Hans-Jürgen Syberberg；corpus_index=3411406，sentence_id=0：Hans-Jürgen Syberberg Hans-Jürgen Syberberg (born 8 December 1935) is a German film director, whose best known film is his lengthy feature """".
- E2；Sex-Business: Made in Pasing；corpus_index=20172249，sentence_id=1：Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_6093.json`。

## D全部实际保留句

- E1；Sex-Business: Made in Pasing；corpus_index=20172248，sentence_id=0：Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg.
- E2；Local Hero；corpus_index=2209239，sentence_id=0：Local Hero Local Hero is a 1983 Scottish comedy-drama film written and directed by Bill Forsyth and starring Peter Riegert, Denis Lawson, Fulton Mackay, and Burt Lancaster.
- E3；Local Hero；corpus_index=2209239，sentence_id=2：For his work on the film, Forsyth won the 1984 BAFTA Award for Best Direction.
- E4；Sex-Business: Made in Pasing；corpus_index=20172249，sentence_id=1：Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg.
- E5；Sex-Business: Made in Pasing；corpus_index=20172249，sentence_id=3：The film was shot in July 1970 in Pasing, Oberaudorf.
- E6；Sex-Business: Made in Pasing；corpus_index=20172249，sentence_id=5：The film premiered on 3 January 1970 at the Occam Studio für Filmkunst in Munich.
- E7；Sex-Business: Made in Pasing；corpus_index=20172249，sentence_id=7：It received the Filmband in Silber, the second-place prize, for Best Documentary Feature Film at the Deutscher Filmpreis 1970.
- E8；Sex-Business: Made in Pasing；corpus_index=20172249，sentence_id=8：The Münchner Anstalt

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_6093.json`。

