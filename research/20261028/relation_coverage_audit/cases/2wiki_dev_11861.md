# 2wiki/dev_11861

问题：Which film has the director who was born first, Raiders Of Red Gap or A Day Of Fury?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Raiders Of Red Gap |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | A Day of Fury |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Raiders of Red Gap→导演Sam Newfield | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | Myrna演员或Eric Red/Brett Ratner不能替代目标导演。 |
| R2 A Day of Fury→导演Harmon Jones | 核心 | 原句明确支持。 E4 [A Day of Fury] A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney. | 原句明确支持。 E1 [A Day of Fury] A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney. | 另一影片第一跳明确。 |
| R3 Sam Newfield→1899出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 缺一侧目标生日。 |
| R4 Harmon Jones→1911出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 电影1956年份不是导演出生日期。 |

## C900全部实际保留句

- E1；Brett Ratner；corpus_index=4068806，sentence_id=0：Brett Ratner Brett Ratner (born March 28, 1969) is an American director and producer.
- E2；Eric Red；corpus_index=15618446，sentence_id=0：Eric Red Eric Red (born Eric Joseph Durdaller; February 16, 1961) is an American screenwriter and director, best known for writing the horror films ""The Hitcher"" and ""Near Dark"", as well as writing and directing ""Cohen and Tate"".
- E3；Myrna Dell；corpus_index=17033632，sentence_id=1：Born under the name Marilyn Adele Dunlap she changed her name to Myrna Dell upon entering show business as a dancer making her debut in ""A Night at Earl Carroll's"" followed by turns in ""Ziegfeld Girl"" (1941), ""Raiders of Red Gap"" (1943), ""Up in Arms"" (1943), and ""Show Business"" (1944).
- E4；A Day of Fury；corpus_index=11200145，sentence_id=0：A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney.
- E5；A Day of Fury；corpus_index=11200145，sentence_id=1：A gunslinger named Jagade happens upon a stranger in trouble on the trail and saves his life.
- E6；A Day of Fury；corpus_index=11200145，sentence_id=2：Jagade immediately regrets it upon learning the man is Alan Burnett, who is now only a U.S.
- E7；A Day of Fury；corpus_index=11200145，sentence_id=3：Marshal but on his way to the town of West End to marry Jagade's former sweetheart that very day.
- E8；A Day of Fury；corpus_index=11200145，sentence_id=4：Jagade gets to town first and disrupts the proceedings.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_11861.json`。

## D全部实际保留句

- E1；A Day of Fury；corpus_index=11200145，sentence_id=0：A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney.
- E2；A Day of Fury；corpus_index=11200145，sentence_id=1：A gunslinger named Jagade happens upon a stranger in trouble on the trail and saves his life.
- E3；A Day of Fury；corpus_index=11200145，sentence_id=2：Jagade immediately regrets it upon learning the man is Alan Burnett, who is now only a U.S.
- E4；A Day of Fury；corpus_index=11200145，sentence_id=3：Marshal but on his way to the town of West End to marry Jagade's former sweetheart that very day.
- E5；A Day of Fury；corpus_index=11200147，sentence_id=6：A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_11861.json`。

