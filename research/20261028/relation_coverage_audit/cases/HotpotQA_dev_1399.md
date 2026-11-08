# HotpotQA/dev_1399

问题：Was Pocahontas made before Born in China?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 实体/限定/先验存在歧义 | 实体/限定/先验存在歧义 | False | Yes |
| D | 实体/限定/先验存在歧义 | 实体/限定/先验存在歧义 | True | No |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Pocahontas→题目所指具体电影版本 | 核心 | 无法明确认定。 E2 [Pocahontas (1994 film)] Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions. | 无法明确认定。 E2 [Pocahontas (1994 film)] Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions. | 基准指1995版，包中是1994版和历史人物，问题未显式写版本。 |
| R2 所取Pocahontas版本→上映/制作年份 | 核心 | 需列明推理/分类假设。 E2 [Pocahontas (1994 film)] Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions. | 原句明确支持。 E4 [Pocahontas (1994 film)] It was distributed by GoodTimes Home Video and originally released on October 19, 1994. | C从1994片名推断；D明确1994发行。该年份只对1994版本成立。 |
| R3 Born in China→2016年 | 核心 | 原句明确支持。 E1 [Born in China] Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan. | 原句明确支持。 E1 [Born in China] Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan. E5 [Born in China] A co-production between Disneynature and Shanghai Media Group, the film was released in China on August 12, 2016 and in the United States on April 21, 2017, one day before Earth Day. | 另一比较端年份明确；不能消除Pocahontas实体歧义。 |

## C900全部实际保留句

- E1；Born in China；corpus_index=15078875，sentence_id=0：Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan.
- E2；Pocahontas (1994 film)；corpus_index=17320185，sentence_id=0：Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions.
- E3；Pocahontas；corpus_index=20475385，sentence_id=0：Thomas Rolfe, who was born in January 1615.
- E4；Pocahontas；corpus_index=20475385，sentence_id=1：The following year, Thomas' parents travelled to London.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_1399.json`。

## D全部实际保留句

- E1；Born in China；corpus_index=15078875，sentence_id=0：Born in China Born in China (我們誕生在中國) is a 2016 nature documentary film directed by Lu Chuan.
- E2；Pocahontas (1994 film)；corpus_index=17320185，sentence_id=0：Pocahontas (1994 film) Pocahontas is a 45-minute direct-to-video animated film produced by Jetlag Productions.
- E3；Pocahontas；corpus_index=20475385，sentence_id=0：Thomas Rolfe, who was born in January 1615.
- E4；Pocahontas (1994 film)；corpus_index=17320185，sentence_id=1：It was distributed by GoodTimes Home Video and originally released on October 19, 1994.
- E5；Born in China；corpus_index=15078875，sentence_id=1：A co-production between Disneynature and Shanghai Media Group, the film was released in China on August 12, 2016 and in the United States on April 21, 2017, one day before Earth Day.
- E6；Pocahontas (1994 film)；corpus_index=17320185，sentence_id=2：The film was produced by Mark Taylor and directed by Toshiyuki Hiruma.
- E7；Pocahontas；corpus_index=20475385，sentence_id=1：The following year, Thomas' parents travelled to London.
- E8；Pocahontas；corpus_index=20475385，sentence_id=5：In 1907, Pocahontas became the first Native American to be honored on a US stamp.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_1399.json`。

