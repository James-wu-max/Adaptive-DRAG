# 2wiki/dev_2683

问题：Which film has the director born first, Priyaragalu or Heaven'S Soldiers?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Priyaragalu |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Heaven'S Soldiers |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Priyaragalu→导演A.Kodandarami Reddy | 核心 | 保留包未建立。 无可引用的保留句。 | 原句明确支持。 E7 [Priyaragalu] Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A. E8 [Priyaragalu] Kodandarami Reddy. | D同corpus的连续片段7/8可还原名字，不能用无关Priyadarshan替代。 |
| R2 Heaven Soldiers→导演Min Joon-ki | 核心 | 原句明确支持。 E2 [Heaven's Soldiers] Heaven's Soldiers Heaven's Soldiers () is a 2005 South Korean period action-comedy film directed by Min Joon-ki. | 保留包未建立。 无可引用的保留句。 | D最终保留包丢此比较侧。 |
| R3 A.Kodandarami Reddy→1950出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | Priyadarshan的1957是另一人。 |
| R4 Min Joon-ki→1968出生 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 未保留导演生日。 |

## C900全部实际保留句

- E1；Priyadarshan；corpus_index=12892234，sentence_id=0：Priyadarshan Priyadarshan (born Priyadarshan Soman Nair; 30 January 1957) is an Indian film director, producer, and screenwriter.
- E2；Heaven's Soldiers；corpus_index=17968570，sentence_id=0：Heaven's Soldiers Heaven's Soldiers () is a 2005 South Korean period action-comedy film directed by Min Joon-ki.
- E3；Heaven's Soldiers；corpus_index=17968570，sentence_id=1：It combines elements of several genres such as war films, time travel and historical drama.
- E4；Heaven's Soldiers；corpus_index=17968570，sentence_id=2：The film begins with high-level military leaders from both North and South Korea discussing the surrender of a North Korean 50 Mt nuclear warhead () in a secret underground development bunker near the DMZ.
- E5；Heaven's Soldiers；corpus_index=17968570，sentence_id=3：The warhead was secretly jointly-designed, but international pressure has forced North and South Korea to hand over the device and close the facility.
- E6；Heaven's Soldiers；corpus_index=17968570，sentence_id=4：North Korean officer Major Kang Min-gil (Kim Seung-woo), displeased with the
- E7；Heaven's Soldiers；corpus_index=5121335，sentence_id=0：by his side as his staff officers.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_2683.json`。

## D全部实际保留句

- E1；Priyaragalu；corpus_index=15495381，sentence_id=1：Kodandarami Reddy.
- E2；Priyadarshan；corpus_index=12892234，sentence_id=0：Priyadarshan Priyadarshan (born Priyadarshan Soman Nair; 30 January 1957) is an Indian film director, producer, and screenwriter.
- E3；Priyadarshan；corpus_index=12892234，sentence_id=1：In a career spanning over three decades, he has directed more than 95 films in various Indian languages, predominantly in Malayalam and Hindi, while also having done six films in Tamil and two in Telugu.
- E4；Priyadarshan；corpus_index=12892234，sentence_id=2：Priyadarshan began his career in Malayalam cinema in the early 1980s and was active throughout the 1980s and 1990s.
- E5；Priyadarshan；corpus_index=12892234，sentence_id=3：Towards 2000s, he moved to Bollywood (Hindi cinema) and was active throughout the decade.
- E6；Priyadarshan；corpus_index=12892234，sentence_id=4：He has done about 26 films in Hindi alone, the highest number of films done
- E7；Priyaragalu；corpus_index=15495384，sentence_id=7：Priyaragalu Priyaragalu is 1997 Telugu romantic musical drama film, produced by Sunkara Madhu Murali under the Melody Theaters banner and directed by A.
- E8；Priyaragalu；corpus_index=15495384，sentence_id=8：Kodandarami Reddy.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_2683.json`。

