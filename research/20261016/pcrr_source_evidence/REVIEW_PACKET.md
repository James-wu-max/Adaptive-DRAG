# PCRR 30 题证据复核包

日期：2026-10-16。全部样本仍为 draft_requires_human_review。本文件汇集待核查证据，没有声称完成了人工复核。

参考原句完整匹配只是保守代理，不等同于关系成立。所有标注信息仅用于运行结束后的评估和本复核包，未进入查询生成或文档选择。

原始检索输出：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/pcrr_source_bound_dev30_20261016_081944Z/results.json
完整文档正文：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/pcrr_source_bound_dev30_20261016_081944Z/documents.json

## dev_2

What science fantasy young adult series, told in first person, has a set of companion books narrating the stories of enslaved worlds and alien species?

参考答案（仅评估）：["Animorphs"]
支持标题（待复核）：["The Hork-Bajir Chronicles", "Animorphs"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 2/2 |
| 一次性前提查询＋RRF | 0.500 | False | 2/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 2/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Animorphs", "doc_id": "D6741783", "sentence_id": 0, "missing_relation": "companion books narrating the stories of enslaved worlds and alien species", "query": "Animorphs companion books narrating enslaved worlds and alien species"}
  检查结果：source_pointer_validated
  来源原句：Animorphs Animorphs is a science fantasy series of young adult books written by Katherine Applegate and her husband Michael Grant, writing together under the name K.
- 第 2 轮：{"anchor": "Animorphs", "doc_id": "D6741783", "sentence_id": 0, "missing_relation": "science fantasy young adult series with companion books narrating stories of enslaved worlds and alien species", "query": "Animorphs science fantasy young adult series with companion books narrating stories of enslaved worlds and alien species"}
  检查结果：source_pointer_validated
  来源原句：Animorphs Animorphs is a science fantasy series of young adult books written by Katherine Applegate and her husband Michael Grant, writing together under the name K.

### 检索到的支持页面正文（运行结束后按标注整理）

- The Hork-Bajir Chronicles，corpus_index=4995987

> "The Hork-Bajir Chronicles"
> The Hork-Bajir Chronicles The Hork-Bajir Chronicles is the second companion book to the ""Animorphs"" series, written by K. A. Applegate. With respect to continuity within the series, it takes place before book #23, ""The Pretender"", although the events told in the story occur between the time of ""The Ellimist Chronicles"" and ""The Andalite Chronicles"". The book is introduced by Tobias, who flies to the valley of the free Hork-Bajir, where Jara Hamee tells him the story of how the Yeerks enslaved the Hork-Bajir, and how Aldrea, an Andalite, and her companion, Dak Hamee, a Hork-Bajir, tried to save their world

- Animorphs，corpus_index=6741783

> Animorphs
> Animorphs Animorphs is a science fantasy series of young adult books written by Katherine Applegate and her husband Michael Grant, writing together under the name K. A. Applegate, and published by Scholastic. It is told in first person, with all six main characters taking turns narrating the books through their own perspectives. Horror, war, dehumanization, sanity, morality, innocence, leadership, freedom, and growing up are the core themes of the series. Published between June 1996 and May 2001, the series consisted of 54 books and includes ten companion books, eight of which fit into the series' continuity (the ""Animorphs Chronicles"" and


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_3

Are the Laleli Mosque and Esma Sultan Mansion located in the same neighborhood?

参考答案（仅评估）：["no"]
支持标题（待复核）：["Laleli Mosque", "Esma Sultan Mansion"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 0/2 |
| 一次性前提查询＋RRF | 1.000 | True | 0/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Ortaköy neighborhood", "doc_id": "D4586581", "sentence_id": 0, "missing_relation": "neighborhood of", "query": "Ortaköy neighborhood of Laleli Mosque"}
  检查结果：source_pointer_validated
  来源原句：Esma Sultan Mansion The Esma Sultan Mansion (), a historical yalı () located at Bosphorus in Ortaköy neighborhood of Istanbul, Turkey and named after its original owner Esma Sultan, is used today as a cultural center after being redeveloped.
- 第 2 轮：{"anchor": "Laleli Mosque", "doc_id": "D12269414", "sentence_id": 0, "missing_relation": "neighborhood", "query": "Laleli Mosque neighborhood"}
  检查结果：source_pointer_validated
  来源原句：Laleli Mosque The Laleli Mosque () is an 18th-century Ottoman imperial mosque located in Laleli, Fatih, Istanbul, Turkey.

### 检索到的支持页面正文（运行结束后按标注整理）

- Laleli Mosque，corpus_index=12269414

> "Laleli Mosque"
> Laleli Mosque The Laleli Mosque () is an 18th-century Ottoman imperial mosque located in Laleli, Fatih, Istanbul, Turkey. The Laleli Mosque was built by Sultan Mustafa III from 1760–1763, designed in the baroque style by Ottoman imperial architect Mehmet Tahir Ağa. The complex was destroyed by a fire in 1783 shortly after its completion and was immediately rebuilt. A fire in 1911 destroyed the madrasah, and subsequent road construction work destroyed many other auxiliary structures to the mosque. The mosque was built on a high terrace over a complex of vaulted shops, whose rents were intended to financially support the

- Esma Sultan Mansion，corpus_index=4586581

> "Esma Sultan Mansion"
> Esma Sultan Mansion The Esma Sultan Mansion (), a historical yalı () located at Bosphorus in Ortaköy neighborhood of Istanbul, Turkey and named after its original owner Esma Sultan, is used today as a cultural center after being redeveloped. The three-storey brick building was designed by the renowned architect Sarkis Balyan and finished in 1875 next to Ortaköy Mosque. It was presented to Esma Sultan, the daughter of Ottoman Sultan Abdulaziz, as a wedding gift. The mansion remained in the possession of the Ottoman dynasty until 1915. The building was subsequently used first as a tobacco warehouse and then as


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_8

Who is older, Annie Morton or Terry Richardson?

参考答案（仅评估）：["Terry Richardson"]
支持标题（待复核）：["Annie Morton", "Terry Richardson"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 2/2 |
| 一次性前提查询＋RRF | 1.000 | True | 2/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 2/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Terry Richardson", "doc_id": "D11465172", "sentence_id": 0, "missing_relation": "age", "query": "Terry Richardson age"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Annie Morton，corpus_index=15843174

> "Annie Morton"
> Annie Morton Annie Morton (born October 8, 1970) is an American model born in Pennsylvania. She has appeared on the covers of ""British Vogue"", ""ID"", ""Marie Claire"", and other magazines. She has been photographed by Helmut Newton; Peter Lindbergh; Annie Leibovitz; Richard Avedon; Juergen Teller; Paul Jasmin, Mary Ellen Mark and Terry Richardson, and modeled for Donna Karan, Givenchy, Guerlain, Chanel, ""Harper's Bazaar"", ""Sports Illustrated"" and Victoria's Secret. A long time vegetarian, an advocate for organic lifestyle choices and natural healthcare. She co-founded Tsi-La Organics, a ""Green Luxury"" company that creates and sells vegan, organic perfume and skin care products.

- Terry Richardson，corpus_index=11465172

> "Terry Richardson"
> it was reported that Richardson is under investigation by the NYPD's Special Victims Squad in relation to multiple sexual assault allegations; this investigation is ongoing. Richardson was born in New York City, the son of Norma Kessler, an actress, and Bob Richardson, a fashion photographer who struggled with schizophrenia and drug abuse. Richardson's father was Irish Catholic and his mother is Jewish. Following the divorce of his parents, Richardson moved to Woodstock, New York, with his mother and stepfather, English guitarist Jackie Lomax. Richardson later moved to the Hollywood neighborhood of Los Angeles, where he attended Hollywood High School. He


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_10

What is the name of the fight song of the university whose main campus is in Lawrence, Kansas and whose branch campuses are in the Kansas City metropolitan area?

参考答案（仅评估）：["Kansas Song"]
支持标题（待复核）：["Kansas Song", "University of Kansas"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 0/2 |
| 一次性前提查询＋RRF | 0.500 | False | 0/2 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Kansas State University", "doc_id": "D15083891", "sentence_id": 3, "missing_relation": "official fight song", "query": "Kansas State University official fight song"}
  检查结果：source_pointer_validated
  来源原句：""Alma Mater"" is the name of the official school song of Kansas State University.
- 第 2 轮：{"anchor": "Kansas State University Marching Band", "doc_id": "D15748949", "sentence_id": 0, "missing_relation": "official fight song", "query": "Kansas State University Marching Band official fight song"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Kansas Song：三组最终上下文均未包含此页面。
- University of Kansas，corpus_index=12812326

> "University of Kansas"
> Kansas has had more teams (70) compete in the National Debate Tournament than any other university. Kansas has won the tournament 6 times (1954, 1970, 1976, 1983, 2009 and 2018) and had 15 teams make it to the final four. Kansas trails only Northwestern (15) and Harvard (7) for most tournaments won, and is tied with Dartmouth (6). Kansas also won the Copeland Award in 1981-82 and 2017-18. Notable among a number of songs commonly played and sung at various events such as commencement and convocation, and athletic games are: ""I’m a Jayhawk"", ""Fighting Jayhawk"", ""Kansas Song"", ""Sunflower Song"", ""Crimson


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_13

Are Random House Tower and 888 7th Avenue both used for real estate?

参考答案（仅评估）：["no"]
支持标题（待复核）：["Random House Tower", "888 7th Avenue"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 1.000 | True | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Random House Tower", "doc_id": "D17409261", "sentence_id": 0, "missing_relation": "used for real estate", "query": "Random House Tower and 888 7th Avenue used for real estate"}
  检查结果：source_pointer_validated
  来源原句：Random House Tower The Random House Tower, also known as the Park Imperial Apartments, is a 52-story mixed-use tower in New York City, United States, that is used as the American headquarters of book publisher Penguin Random House and a luxury apartment complex.
- 第 2 轮：{"anchor": "Random House Tower", "doc_id": "D17409261", "sentence_id": 0, "missing_relation": "used for real estate", "query": "Random House Tower used for real estate"}
  检查结果：source_pointer_validated
  来源原句：Random House Tower The Random House Tower, also known as the Park Imperial Apartments, is a 52-story mixed-use tower in New York City, United States, that is used as the American headquarters of book publisher Penguin Random House and a luxury apartment complex.

### 检索到的支持页面正文（运行结束后按标注整理）

- Random House Tower，corpus_index=17409261

> "Random House Tower"
> Random House Tower The Random House Tower, also known as the Park Imperial Apartments, is a 52-story mixed-use tower in New York City, United States, that is used as the American headquarters of book publisher Penguin Random House and a luxury apartment complex. The PRH entrance is on Broadway and goes up to 27 floors, while the apartment complex entrance is on West 56th Street. Separate architects designed each of the sections. Skidmore, Owings & Merrill designed the office portion, which has a steel frame. Ismael Leyva Architects and Adam D. Tihany designed the residential portion, which has a concrete

- 888 7th Avenue，corpus_index=6719358

> "888 7th Avenue"
> 888 7th Avenue 888 7th Avenue is a 628 ft (191m) tall modern-style office skyscraper in Midtown Manhattan which was completed in 1969 and has 46 floors. Emery Roth & Sons designed the building, which is tied with Central Park Place for the 65th tallest building in New York City. It currently carries the Vornado Realty Trust corporate headquarters. Previously known as the Arlen Building, its namesake being the company responsible for its construction, Arlen Realty & Development Corporation. The Red Eye Grill is located in the building at street level. Moed de Armas renovated the Lobby, Elevators & Plaza


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_14

The football manager who recruited David Beckham managed Manchester United during what timeframe?

参考答案（仅评估）：["from 1986 to 2013"]
支持标题（待复核）：["1995–96 Manchester United F.C. season", "Alex Ferguson"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.000 | False | 0/3 |
| 一次性前提查询＋RRF | 0.500 | False | 0/3 |
| 来源绑定逐跳查询＋RRF | 0.000 | False | 0/3 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Eric Harrison", "doc_id": "D20862479", "sentence_id": 1, "missing_relation": "timeframe", "query": "Eric Harrison timeframe Manchester United"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- 1995–96 Manchester United F.C. season：三组最终上下文均未包含此页面。
- Alex Ferguson，corpus_index=4129299

> "Alex Ferguson"
> Alex Ferguson Sir Alexander Chapman Ferguson (born 31 December 1941) is a Scottish former football manager and player who managed Manchester United from 1986 to 2013. He is regarded to be one of the greatest and most successful managers of all time. Ferguson played as a forward for several Scottish clubs, including Dunfermline Athletic and Rangers. While playing for Dunfermline, he was the top goalscorer in the Scottish league in the 1965–66 season. Towards the end of his playing career he also worked as a coach, then started his managerial career with East Stirlingshire and St Mirren. Ferguson then enjoyed


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_16

The Vermont Catamounts men's soccer team currently competes in a conference that was formerly known as what from 1988 to 1996?

参考答案（仅评估）：["the North Atlantic Conference"]
支持标题（待复核）：["Vermont Catamounts men's soccer", "America East Conference"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.000 | False | 0/2 |
| 一次性前提查询＋RRF | 0.000 | False | 0/2 |
| 来源绑定逐跳查询＋RRF | 0.000 | False | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Vermont Catamounts", "doc_id": "D11896524", "sentence_id": 0, "missing_relation": "conference formerly known as", "query": "Vermont Catamounts conference formerly known as 1988 1996"}
  检查结果：source_pointer_validated
  来源原句：Vermont Catamounts The Vermont Catamounts are the varsity intercollegiate athletic programs of the University of Vermont, based in Burlington, Vermont, United States.
- 第 2 轮：{"anchor": "Vermont Catamounts", "doc_id": "D11896524", "sentence_id": 0, "missing_relation": "conference formerly known as", "query": "Vermont Catamounts conference formerly known as 1988 1996"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- Vermont Catamounts men's soccer：三组最终上下文均未包含此页面。
- America East Conference：三组最终上下文均未包含此页面。

### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_22

Aside from the Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?

参考答案（仅评估）：["keyboard function keys"]
支持标题（待复核）：["Apple Remote", "Front Row (software)"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 2/4 |
| 一次性前提查询＋RRF | 0.500 | False | 2/4 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 2/4 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Apple Remote", "doc_id": "D8591730", "sentence_id": 1, "missing_relation": "control the program", "query": "Apple Remote control the program"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Apple Remote，corpus_index=8591730

> "Apple Remote"
> Apple Remote The Apple Remote is a remote control device released in or after October 2005 by Apple Inc. for use with a number of its products which use infrared capabilities. The device was originally designed to interact with the Front Row media program on the iSight iMac G5 and is compatible with some later desktop and portable Macintosh computers. The first three generations of Apple TV used the Apple Remote as their primary control mechanism. It has now been replaced with the Siri Remote in the fourth generation. Prior to the Apple Remote, Apple produced several nameless IR remotes

- Front Row (software)：三组最终上下文均未包含此页面。

### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_24

What was the father of Kasper Schmeichel voted to be by the IFFHS in 1992?

参考答案（仅评估）：["World's Best Goalkeeper"]
支持标题（待复核）：["Kasper Schmeichel", "Peter Schmeichel"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/3 |
| 一次性前提查询＋RRF | 1.000 | True | 1/3 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/3 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Peter Schmeichel", "doc_id": "D16142574", "sentence_id": 0, "missing_relation": "voted to be the World's Best Goalkeeper by the IFFHS in 1992", "query": "Peter Schmeichel voted to be the World's Best Goalkeeper by the IFFHS in 1992"}
  检查结果：source_pointer_validated
  来源原句：Denmark Source: Peter Schmeichel Peter Bolesław Schmeichel, MBE (; born 18 November 1963) is a Danish former professional footballer who played as a goalkeeper, and was voted the IFFHS World's Best Goalkeeper in 1992 and 1993.
- 第 2 轮：{"anchor": "Peter Schmeichel", "doc_id": "D16142574", "sentence_id": 0, "missing_relation": "voted to be the father of Kasper Schmeichel by the IFFHS in 1992", "query": "Peter Schmeichel voted to be the father of Kasper Schmeichel by the IFFHS in 1992"}
  检查结果：source_pointer_validated
  来源原句：Denmark Source: Peter Schmeichel Peter Bolesław Schmeichel, MBE (; born 18 November 1963) is a Danish former professional footballer who played as a goalkeeper, and was voted the IFFHS World's Best Goalkeeper in 1992 and 1993.

### 检索到的支持页面正文（运行结束后按标注整理）

- Kasper Schmeichel，corpus_index=614239

> "Kasper Schmeichel"
> surpassing his father's record. During the Round of 16 match against Croatia, Schmeichel was named Man of the Match after saving a penalty-kick taken by Luka Modrić in extra-time and two penalties during the subsequent shootout, although his opposing counterpart Danijel Subašić saved three penalties in that shootout to eliminate Denmark. Schmeichel is the son of former Denmark international goalkeeper Peter Schmeichel. Having spent most of his childhood living in England due to his father's playing career, Kasper is a native speaker of both Danish and English, the latter of which he speaks with a Northern-English accent. He attended Hulme

- Peter Schmeichel，corpus_index=16142574

> "Peter Schmeichel"
> Denmark Source: Peter Schmeichel Peter Bolesław Schmeichel, MBE (; born 18 November 1963) is a Danish former professional footballer who played as a goalkeeper, and was voted the IFFHS World's Best Goalkeeper in 1992 and 1993. He is best remembered for his most successful years at English club Manchester United, whom he captained in the 1999 UEFA Champions League to complete the Treble, and for winning UEFA Euro 1992 with Denmark. Born in Gladsaxe, Copenhagen, Schmeichel was famous for his intimidating physique (at tall and weighing close to during his playing days), and wore specially made size XXXL football shirts.


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_28

Kaiser Ventures corporation was founded by an American industrialist who became known as the father of modern American shipbuilding?

参考答案（仅评估）：["Henry J. Kaiser"]
支持标题（待复核）：["Kaiser Ventures", "Henry J. Kaiser"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 1/3 |
| 一次性前提查询＋RRF | 0.500 | False | 1/3 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 1/3 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Henry J. Kaiser", "doc_id": "D1040233", "sentence_id": 2, "missing_relation": "who became known as the father of modern American shipbuilding", "query": "Henry J. Kaiser who became known as the father of modern American shipbuilding"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Kaiser Ventures：三组最终上下文均未包含此页面。
- Henry J. Kaiser，corpus_index=1040233

> "Henry J. Kaiser"
> of Fame in The California Museum, Sacramento, California. Henry J. Kaiser Henry John Kaiser (May 9, 1882 – August 24, 1967) was an American industrialist who became known as the father of modern American shipbuilding. He established the Kaiser Shipyards, which built Liberty ships during World War II, after which he formed Kaiser Aluminum and Kaiser Steel. Kaiser organized Kaiser Permanente health care for his workers and their families. He led Kaiser-Frazer followed by Kaiser Motors, automobile companies known for the safety of their designs. Kaiser was involved in large construction projects such as civic centers and dams, and invested


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_32

Which  French ace pilot and adventurer fly L'Oiseau Blanc

参考答案（仅评估）：["Charles Eugène"]
支持标题（待复核）：["L'Oiseau Blanc", "Charles Nungesser"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 1.000 | True | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Charles Nungesser", "doc_id": "D11114275", "sentence_id": 0, "missing_relation": "fly", "query": "Charles Nungesser fly L'Oiseau Blanc"}
  检查结果：source_pointer_validated
  来源原句：Charles Nungesser Charles Eugène Jules Marie Nungesser (15 March 1892 – presumably on or after 8 May 1927) was a French ace pilot and adventurer, best remembered as a rival of Charles Lindbergh.
- 第 2 轮：{"anchor": "Charles Nungesser", "doc_id": "D11114275", "sentence_id": 0, "missing_relation": "fly", "query": "Charles Nungesser fly L'Oiseau Blanc"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- L'Oiseau Blanc，corpus_index=20217109

> "L'Oiseau Blanc"
> L'Oiseau Blanc L'Oiseau Blanc (commonly known in the English-speaking world as The White Bird ) was a French Levasseur PL.8 biplane that disappeared in 1927, during an attempt to make the first non-stop transatlantic flight between Paris and New York City to compete for the Orteig Prize. The aircraft was flown by French World War I aviation heroes Charles Nungesser and François Coli. The aircraft took off from Paris on 8 May 1927 and was last seen over Ireland. Less than two weeks later, Charles Lindbergh successfully made the New York–Paris journey and claimed the prize, flying the ""Spirit of

- Charles Nungesser，corpus_index=11114275

> "Charles Nungesser"
> Charles Nungesser Charles Eugène Jules Marie Nungesser (15 March 1892 – presumably on or after 8 May 1927) was a French ace pilot and adventurer, best remembered as a rival of Charles Lindbergh. Nungesser was a renowned ace in France, ranking third highest in the country with 43 air combat victories during World War I. After the war, Nungesser mysteriously disappeared on an attempt to make the first non-stop transatlantic flight from Paris to New York, flying with wartime comrade François Coli in ""L'Oiseau Blanc"" (The White Bird). Their aircraft took off from Paris on 8 May 1927, was sighted


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_33

Are Freakonomics and In the Realm of the Hackers both American documentaries?

参考答案（仅评估）：["no"]
支持标题（待复核）：["Freakonomics (film)", "In the Realm of the Hackers"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 1/2 |
| 一次性前提查询＋RRF | 0.500 | False | 1/2 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Freakonomics", "doc_id": "D11041120", "sentence_id": 0, "missing_relation": "country of origin", "query": "Freakonomics and In the Realm of the Hackers country of origin"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Freakonomics (film)：三组最终上下文均未包含此页面。
- In the Realm of the Hackers，corpus_index=13837172

> "In the Realm of the Hackers"
> In the Realm of the Hackers In The Realm of the Hackers is a 2003 Australian documentary directed by Kevin Anderson about the prominent hacker community, centered in Melbourne, Australia in the late 1980s until early 1990. The storyline is centered on the Australian teenagers going by the hacker names ""Electron"" and ""Phoenix"", who were members of an elite computer hacking group called 'The Realm' and hacked into some of the most secure computer networks in the world, including those of the US Naval Research Laboratory, Lawrence Livermore National Laboratory, a government lab charged with the security of the US


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_34

Which band, Letters to Cleo or Screaming Trees, had more members?

参考答案（仅评估）：["Letters to Cleo"]
支持标题（待复核）：["Letters to Cleo", "Screaming Trees"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 1.000 | True | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Letters to Cleo", "doc_id": "D3106693", "sentence_id": 1, "missing_relation": "number of members", "query": "Letters to Cleo number of members"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Letters to Cleo，corpus_index=3106693

> "Letters to Cleo"
> Letters to Cleo Letters to Cleo is an alternative rock band from Boston, Massachusetts, best known for the 1994 single, ""Here & Now"", from their full-length debut album, ""Aurora Gory Alice"". The band's members are Kay Hanley, Greg McKenna, Michael Eisenstein, Stacy Jones, Scott Riebling, and later, Tom Polce. The group disbanded in 2000 but reunited for a small tour in 2008. In 2016 the band reunited, and on October 14, 2016, released an EP, titled ""Back to Nebraska"". Guitarist Greg McKenna and singer Kay Hanley formed the band Letters to Cleo in 1990. The band was initially called Rebecca

- Screaming Trees，corpus_index=4157506

> "Screaming Trees"
> 2011 digitally with CD and vinyl versions to come in the following months. Screaming Trees Screaming Trees were an American rock band formed in Ellensburg, Washington in 1985 by vocalist Mark Lanegan, guitarist Gary Lee Conner, bass player Van Conner and drummer Mark Pickerel. Pickerel had been replaced by Barrett Martin by the time the band reached its most successful period. Although widely associated with grunge, the band's sound incorporated hard rock and psychedelic elements. During Screaming Trees' existence the band released seven studio albums, five EPs, and three compilations. Screaming Trees is known as one of the ""Godfathers of


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_35

Alexander Kerensky was defeated and destroyed by the Bolsheviks in the course of a civil war that ended when ?

参考答案（仅评估）：["October 1922"]
支持标题（待复核）：["Socialist Revolutionary Party", "Russian Civil War"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 0/2 |
| 一次性前提查询＋RRF | 0.500 | False | 0/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Alexander Kerensky", "doc_id": "D2459832", "sentence_id": 0, "missing_relation": "when the civil war ended", "query": "Alexander Kerensky was defeated and destroyed by the Bolsheviks in the course of a civil war that ended when the civil war ended"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Socialist Revolutionary Party，corpus_index=6800346

> "Socialist Revolutionary Party"
> nullified as due to a changing political climate, the Bolsheviks disbanded the Constituent Assembly in January 1918. The SRs soon split into pro-Bolshevik and anti-Bolshevik factions. The anti-Bolshevik faction of this party, known as the Right SRs and which remained loyal to the Provisional Government leader Alexander Kerensky, was defeated and destroyed by the Bolsheviks in the course of the Russian Civil War and subsequent persecution. The party's ideology was built upon the philosophical foundation of Russia's Narodnik–populist movement of the 1860s–1870s and its worldview developed primarily by Alexander Herzen and Pyotr Lavrov. After a period of decline and marginalization

- Russian Civil War，corpus_index=1057154

> "Russian Civil War"
> Russian Civil War The Russian Civil War (; 7 November 1917 – 25 October 1922) was a multi-party war in the former Russian Empire immediately after the two Russian Revolutions of 1917, as many factions vied to determine Russia's political future. The two largest combatant groups were the Red Army, fighting for the Bolshevik form of socialism led by Vladimir Lenin, and the loosely allied forces known as the White Army, which included diverse interests favoring political monarchism, economic capitalism and alternative forms of socialism, each with democratic and antidemocratic variants. In addition, rival militant socialists and nonideological Green armies


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_38

Are both Elko Regional Airport and Gerald R. Ford International Airport located in Michigan?

参考答案（仅评估）：["no"]
支持标题（待复核）：["Elko Regional Airport", "Gerald R. Ford International Airport"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 0/2 |
| 一次性前提查询＋RRF | 1.000 | True | 0/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Elko Regional Airport", "doc_id": "D13394772", "sentence_id": 0, "missing_relation": "located in", "query": "Elko Regional Airport located in Michigan"}
  检查结果：source_pointer_validated
  来源原句：Elko Regional Airport Elko Regional Airport , formerly Elko Municipal Airport, is a mile west of downtown Elko, in Elko County, Nevada.
- 第 2 轮：{"anchor": "Elko Regional Airport", "doc_id": "D13394772", "sentence_id": 0, "missing_relation": "located in Michigan", "query": "Elko Regional Airport located in Michigan"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- Elko Regional Airport，corpus_index=13394772

> "Elko Regional Airport"
> Elko Regional Airport Elko Regional Airport , formerly Elko Municipal Airport, is a mile west of downtown Elko, in Elko County, Nevada. The airport was named J.C. Harris Field in 1975 in honor of Jess C. Harris, a sheriff from Elko known as ""The Flying Sheriff"". On April 6, 1926, when it was called Elko Airport, the airfield was the terminus for the first scheduled air mail run in the United States, flown by Varney Air Lines. Varney was a predecessor of United Air Lines. As early as 1931, Elko was a stop on a passenger service flight between New

- Gerald R. Ford International Airport，corpus_index=681375

> "Gerald R. Ford International Airport"
> Gerald R. Ford International Airport Gerald R. Ford International Airport is a commercial airport in Cascade Township approximately southeast of Grand Rapids, Michigan. The facility is owned by the Kent County Board of Commissioners and managed by an independent authority. The Federal Aviation Administration (FAA) National Plan of Integrated Airport Systems for 2017–2021 categorized it as a small hub primary commercial service facility. The facility opened as the Kent County Airport and later became Kent County International Airport; in December 1999 the airport was renamed for Gerald R. Ford, the 40th Vice President and the 38th President of the United


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_40

Which dog's ancestors include Gordon and Irish Setters: the Manchester Terrier or the Scotch Collie?

参考答案（仅评估）：["Scotch Collie"]
支持标题（待复核）：["Manchester Terrier", "Scotch Collie"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 2/2 |
| 一次性前提查询＋RRF | 1.000 | True | 2/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 2/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Gordon and Irish Setters", "doc_id": "D5139494", "sentence_id": 3, "missing_relation": "ancestors", "query": "Gordon and Irish Setters ancestors"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Manchester Terrier，corpus_index=10787244

> "Manchester Terrier"
> Manchester Terrier The Manchester Terrier is a breed of dog of the smooth-haired terrier type. It was first bred in the 19th century to control vermin, notably rats, at which it excelled. So efficient at the task was it that it often appeared in rat-baiting pits until that sport, which had effectively been illegal in the UK since 1835, finally died out at the beginning of the 20th century. The breed is generally healthy, although dogs can be affected by several inheritable genetic disorders. A crash in the number of registered Manchester Terriers following the Second World War has resulted

- Scotch Collie，corpus_index=7215707

> "Scotch Collie"
> Scotch Collie The Scotch Collie is a landrace breed of dog which originated from the highland regions of Scotland. The breed consisted of both the long-haired (now known as Rough) Collie and the short-haired (now known as Smooth) Collie. It is generally believed to have descended from a variety of ancient herding dogs, some dating back to the Roman occupation, which may have included Roman Cattle Dogs, Native Celtic Dogs and Viking Herding Spitzes. Other ancestors include the Gordon and Irish Setters. In Scotland, this dog was referred to as ""cooley"", ""coaly"" and ""colley"" dogs. The name ""Collie"" is thought


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_43

The battle in which Giuseppe Arimondi lost his life secured what for Ethiopia?

参考答案（仅评估）：["sovereignty"]
支持标题（待复核）：["Giuseppe Arimondi", "Battle of Adwa"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 1.000 | True | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Giuseppe Arimondi", "doc_id": "D8188813", "sentence_id": 0, "missing_relation": "secured what for Ethiopia", "query": "Giuseppe Arimondi secured what for Ethiopia"}
  检查结果：source_pointer_validated
  来源原句：Giuseppe Arimondi Giuseppe Edoardo Arimondi, OSML, OMS, OCI (Savigliano, 26 April 1846 – Adwa, 1 March 1896) was an Italian general, mostly known for his role during the First Italo-Ethiopian War.
- 第 2 轮：{"anchor": "Giuseppe Arimondi", "doc_id": "D8188813", "sentence_id": 0, "missing_relation": "secured what for Ethiopia", "query": "Giuseppe Arimondi secured what for Ethiopia"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- Giuseppe Arimondi，corpus_index=8188813

> "Giuseppe Arimondi"
> Giuseppe Arimondi Giuseppe Edoardo Arimondi, OSML, OMS, OCI (Savigliano, 26 April 1846 – Adwa, 1 March 1896) was an Italian general, mostly known for his role during the First Italo-Ethiopian War. He was one of the few European commanders who gained a victory over the Mahdists before Kitchener's Expedition, soundly defeating them at Agordat in 1893. After a long and successful colonial service, he died in combat at Adwa, and was posthumously awarded the Gold Medal of Military Valor. Born in Savigliano on 26 April 1846, Arimondi attended the Royal Military Academy in Modena. After graduating in 1865, he was

- Battle of Adwa，corpus_index=13890670

> "Battle of Adwa"
> Battle of Adwa The Battle of Adwa (Amharic: አድዋ; Amharic translated: Adowa, or sometimes by the Italian name ""Adua"") was fought on 1 March 1896 between the Ethiopian Empire and the Kingdom of Italy near the town of Adwa, Ethiopia, in Tigray. This climactic battle of the First Italo-Ethiopian War, was a decisive defeat for Italy and secured Ethiopian sovereignty for a few decades more. As the 20th century approached, Africa had been carved up among the European powers at the Berlin Conference. The two independent exceptions were the Republic of Liberia on the west coast and Ethiopia, then still


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_44

Alfred Balk served as the secretary of the Committee on the Employment of Minority Groups in the News Media under which United States Vice President?

参考答案（仅评估）：["Nelson Rockefeller"]
支持标题（待复核）：["Alfred Balk", "Nelson Rockefeller"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 1/2 |
| 一次性前提查询＋RRF | 0.500 | False | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Nelson Rockefeller", "doc_id": "D13967119", "sentence_id": 2, "missing_relation": "United States Vice President", "query": "Nelson Rockefeller United States Vice President"}
  检查结果：source_pointer_validated
  来源原句：During a career-long emphasis on media improvement, he served on the Twentieth Century Fund's task force that established a National News Council, consulted for several foundations, served as secretary of New York Governor Nelson Rockefeller's Committee on the Employment of Minority Groups in the News Media, and produced a film, ""That
- 第 2 轮：{"anchor": "Nelson Rockefeller", "doc_id": "D4132398", "sentence_id": 0, "missing_relation": "served as the secretary of the Committee on the Employment of Minority Groups in the News Media under", "query": "Nelson Rockefeller served as the secretary of the Committee on the Employment of Minority Groups in the News Media under which United States Vice President?"}
  检查结果：source_pointer_validated
  来源原句：Nelson Rockefeller Nelson Aldrich Rockefeller (July 8, 1908 – January 26, 1979) was an American businessman and politician who served as the 41st Vice President of the United States from 1974 to 1977, and previously as the 49th Governor of New York from 1959 to 1973.

### 检索到的支持页面正文（运行结束后按标注整理）

- Alfred Balk，corpus_index=13967119

> "Alfred Balk"
> Alfred Balk Alfred Balk (July 24, 1930 – November 25, 2010) was an American reporter, nonfiction author and magazine editor who wrote groundbreaking articles about housing segregation, the Nation of Islam, the environment and Illinois politics. His refusal to identify a confidential source led to a landmark court case. During a career-long emphasis on media improvement, he served on the Twentieth Century Fund's task force that established a National News Council, consulted for several foundations, served as secretary of New York Governor Nelson Rockefeller's Committee on the Employment of Minority Groups in the News Media, and produced a film, ""That

- Nelson Rockefeller，corpus_index=4132398

> "Nelson Rockefeller"
> Nelson Rockefeller Nelson Aldrich Rockefeller (July 8, 1908 – January 26, 1979) was an American businessman and politician who served as the 41st Vice President of the United States from 1974 to 1977, and previously as the 49th Governor of New York from 1959 to 1973. He also served as Assistant Secretary of State for American Republic Affairs for Presidents Franklin D. Roosevelt and Harry S. Truman (1944–1945) as well as Under-Secretary of Health, Education and Welfare under Dwight D. Eisenhower from 1953 to 1954. A member of the wealthy Rockefeller family, he was a noted art collector and served


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_45

A medieval fortress in Dirleton, East Lothian, Scotland borders on the south side of what coastal area?

参考答案（仅评估）：["Yellowcraig"]
支持标题（待复核）：["Yellowcraigs", "Dirleton Castle"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：True

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 1/4 |
| 一次性前提查询＋RRF | 0.500 | False | 1/4 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 4/4 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Dirleton Castle", "doc_id": "D11375883", "sentence_id": 0, "missing_relation": "coastal area", "query": "Dirleton Castle and coastal area"}
  检查结果：source_pointer_validated
  来源原句：Dirleton Castle Dirleton Castle is a medieval fortress in the village of Dirleton, East Lothian, Scotland.
- 第 2 轮：{"anchor": "Dirleton Castle", "doc_id": "D11375883", "sentence_id": 0, "missing_relation": "coastal area", "query": "Dirleton Castle and coastal area"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- Yellowcraigs，corpus_index=20617424

> Yellowcraigs
> Yellowcraigs Yellowcraig, less commonly known as Broad Sands Bay, is a coastal area of forest, beach and grassland in East Lothian, south-east Scotland. Yellowcraig is partly within the Firth of Forth Site of Special Scientific Interest (SSSI). It is bordered to the north by the Firth of Forth, to the south by the village of Dirleton and Dirleton Castle, to the east by the North Berwick West Links golf course, and to the west by the Archerfield Estate and Links golf courses. Access to Yellowcraig is by the A198 coastal route through Dirleton. A visitor car park lies south of

- Dirleton Castle，corpus_index=11375883

> "Dirleton Castle"
> Dirleton Castle Dirleton Castle is a medieval fortress in the village of Dirleton, East Lothian, Scotland. It lies around west of North Berwick, and around east of Edinburgh. The oldest parts of the castle date to the 13th century, and it was abandoned by the end of the 17th century. Begun in around 1240 by John De Vaux, the castle was heavily damaged during the Wars of Scottish Independence, when it was twice taken by the English. In the 14th century, Dirleton was repaired by the Haliburton family, and it was acquired by the Ruthvens in 1505. The Ruthvens were


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_46

Who is the writer of this song that was inspired by words on a tombstone and was the first track on the box set Back to Mono?

参考答案（仅评估）：["Phil Spector"]
支持标题（待复核）：["Back to Mono (1958–1969)", "To Know Him Is to Love Him"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 2/2 |
| 一次性前提查询＋RRF | 0.500 | False | 2/2 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 2/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Bob Dylan", "doc_id": "D17705771", "sentence_id": 1, "missing_relation": "writer of the song inspired by words on a tombstone and first track on the box set Back to Mono", "query": "Bob Dylan song inspired by words on a tombstone and first track on the box set Back to Mono"}
  检查结果：source_pointer_validated
  来源原句：All songs written by Bob Dylan, except where noted: All songs written by Bob Dylan.
- 第 2 轮：{"anchor": "Bob Dylan", "doc_id": "D4257195", "sentence_id": 0, "missing_relation": "song inspired by words on a tombstone and first track on the box set Back to Mono", "query": "Bob Dylan song inspired by words on a tombstone and first track on the box set Back to Mono"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- Back to Mono (1958–1969)，corpus_index=1102050

> "Back to Mono (1958–1969)"
> Back to Mono (1958–1969) Back to Mono (1958–1969) is a box set (4 compact discs or 5 vinyl LPs) compilation of the recorded work of record producer Phil Spector, through the 1960s, released in 1991 by ABKCO as #7118-2. The first track, ""To Know Him Is to Love Him,"" released in 1958, features Spector performing as part of the group the Teddy Bears. Initially a vinyl album-sized package, the box contained a booklet with photographs, complete song lyrics, discographical information, and a reproduction of the essay on Spector by Tom Wolfe, ""The First Tycoon of Teen."" The package also contained

- To Know Him Is to Love Him：三组最终上下文均未包含此页面。

### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_49

Which British first-generation jet-powered medium bomber was used in the South West Pacific theatre of World War II?

参考答案（仅评估）：["English Electric Canberra"]
支持标题（待复核）：["No. 2 Squadron RAAF", "English Electric Canberra"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：True

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 1/2 |
| 一次性前提查询＋RRF | 0.500 | False | 1/2 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "South West Pacific theatre of World War II", "doc_id": "D16914961", "sentence_id": 0, "missing_relation": "first-generation jet-powered medium bomber used in", "query": "South West Pacific theatre of World War II first-generation jet-powered medium bomber"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- No. 2 Squadron RAAF：三组最终上下文均未包含此页面。
- English Electric Canberra，corpus_index=5065394

> "English Electric Canberra"
> English Electric Canberra The English Electric Canberra is a British first-generation jet-powered medium bomber that was manufactured during the 1950s. It was developed by English Electric during the mid-to-late 1940s in response to a 1944 Air Ministry requirement for a successor to the wartime de Havilland Mosquito fast-bomber. Among the performance requirements for the type was the demand for an outstanding high-altitude bombing capability and high speed. These were partly accomplished by making use of newly developed jet propulsion technology. When the Canberra was introduced to service with the Royal Air Force (RAF), the type's first operator, in May 1951,


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_51

In 1991 Euromarché was bought by a chain that operated how any hypermarkets at the end of 2016?

参考答案（仅评估）：["1,462"]
支持标题（待复核）：["Euromarché", "Carrefour"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 1.000 | True | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Carrefour", "doc_id": "D12883293", "sentence_id": 0, "missing_relation": "number of hypermarkets at the end of 2016", "query": "Carrefour number of hypermarkets at the end of 2016"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Euromarché，corpus_index=11134466

> "Euromarché"
> Euromarché Euromarché (""Euromarket"") was a French hypermarket chain. The first store opened in 1968 in Saint-Michel-sur-Orge. In June 1991, the group was rebought by its rival, Carrefour, for 5,2 billion francs. In June 1991, there were 77 Euromarché hypermarkets, 47 DIY stores Bricorama, and 57 cafétérias Eris. Sandra Mackey, author of ""The Saudis: Inside the Desert Kingdom"", said in 1987 that it was ""the French equivalent of K-Mart"". In April 1981, Euromarché opened its first store in Saudi-Arabia in Riyadh, and is the last Euromarché that exists today. Until 2009 there was also an Euromarché store in Fort-de-France in Martinique

- Carrefour，corpus_index=12883293

> Carrefour
> opening more supermarkets and hypermarkets to face the settled competition like the Moroccan hypermarket chain Marjane. Carrefour has 2 hypermarkets and 70 outlets under franchise in Tunisia. Carrefour Brasil (who is the biggest market outside France ) was founded in 1975 and today it is the second major super markets chain of Brazil in competition with Groupe Casino, Walmart and others and now sell more than 25 million products per year. In 2006, Carrefour sold all 16 stores in Korea to E-Land and exited Korea. In the same year it also sold all 11 Czech stores to Tesco in exchange


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_54

Ellie Goulding worked with what other writers on her third studio album, Delirium?

参考答案（仅评估）：["Max Martin, Savan Kotecha and Ilya Salmanzadeh"]
支持标题（待复核）：["Delirium (Ellie Goulding album)", "On My Mind (Ellie Goulding song)"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：True

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 2/4 |
| 一次性前提查询＋RRF | 1.000 | True | 2/4 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 2/4 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Max Martin", "doc_id": "D7333512", "sentence_id": 2, "missing_relation": "co-writer on Delirium", "query": "Max Martin co-writer on Delirium"}
  检查结果：source_pointer_validated
  来源原句：It was written by Goulding, Max Martin, Savan Kotecha and Ilya Salmanzadeh.
- 第 2 轮：{"anchor": "Ellie Goulding", "doc_id": "D13623284", "sentence_id": 1, "missing_relation": "writers on her third studio album, Delirium", "query": "Ellie Goulding writers on her third studio album, Delirium"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Delirium (Ellie Goulding album)，corpus_index=15368286

> "Delirium (Ellie Goulding album)"
> her second album to land within the top 10 and her highest-charting album in the country. In the United States, the album debuted at number three on the ""Billboard"" 200 with 61,000 album-equivalent units (42,000 in pure album sales), earning Goulding her highest-charting album yet. As of February 2016, the album had sold 117,000 copies in the US. Notes Sample credits Credits adapted from the liner notes of the deluxe edition of ""Delirium"". Musicians Technical Artwork Delirium (Ellie Goulding album) Delirium is the third studio album by English singer and songwriter Ellie Goulding, released on 6 November 2015 by Polydor

- On My Mind (Ellie Goulding song)，corpus_index=7333512

> "On My Mind (Ellie Goulding song)"
> On My Mind (Ellie Goulding song) ""On My Mind"" is a song by English singer Ellie Goulding from her third studio album, ""Delirium"" (2015). It was released as the album's lead single on 17 September 2015. It was written by Goulding, Max Martin, Savan Kotecha and Ilya Salmanzadeh. ""On My Mind"" is an electropop and R&B song whose instrumentation consists of scratchy guitars, trap drums, slapped beats and sharp, syncopated electronica. Lyrically, ""On My Mind"" talks about a one-night stand with someone the protagonist should not be with, having a dichotomy between heart and head. Though firmly denied by Goulding,


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_55

Which Australian city founded in 1838 contains a boarding school opened by a Prime Minister of Australia and named after a school in London of the same name.

参考答案（仅评估）：["Marion, South Australia"]
支持标题（待复核）：["Westminster School, Adelaide", "Marion, South Australia"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.500 | False | 2/2 |
| 一次性前提查询＋RRF | 0.500 | False | 2/2 |
| 来源绑定逐跳查询＋RRF | 0.500 | False | 2/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Melbourne", "doc_id": "D20693428", "sentence_id": 2, "missing_relation": "contains a boarding school opened by a Prime Minister of Australia and named after a school in London of the same name", "query": "Melbourne contains a boarding school opened by a Prime Minister of Australia and named after a school in London of the same name"}
  检查结果：source_pointer_validated
  来源原句：In March 1837, It was officially renamed Melbourne in honour of the Prime Minister of the United Kingdom, William Lamb (the Lord Melbourne).
- 第 2 轮：{"anchor": "Melbourne", "doc_id": "D19932942", "sentence_id": 0, "missing_relation": "contains a boarding school opened by a Prime Minister of Australia and named after a school in London of the same name", "query": "Melbourne contains a boarding school opened by a Prime Minister of Australia and named after a school in London of the same name"}
  检查结果：duplicate_query

### 检索到的支持页面正文（运行结束后按标注整理）

- Westminster School, Adelaide，corpus_index=16127398

> "Westminster School, Adelaide"
> Westminster School, Adelaide Westminster School is an independent, Uniting Church, Early Learning to Year 12, coeducational, day and boarding school located at Marion, South Australia, 12 km south of Adelaide. Founded as a Methodist day and boarding school for boys, the school was opened by the Prime Minister Robert Menzies in 1961 and is named after Westminster School in London. The school became co-educational in 1978, and has a current enrolment of around 1150 students. Westminster School was born out of a perceived need by the Methodist Church in South Australia for a day and boarding school in Adelaide to

- Marion, South Australia：三组最终上下文均未包含此页面。

### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_60

What distinction is held by the former NBA player who was a member of the Charlotte Hornets during their 1992-93 season and was head coach for the WNBA team Charlotte Sting?

参考答案（仅评估）：["shortest player ever to play in the National Basketball Association"]
支持标题（待复核）：["1992–93 Charlotte Hornets season", "Muggsy Bogues"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 0.500 | False | 0/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Muggsy Bogues", "doc_id": "D3517051", "sentence_id": 3, "missing_relation": "former NBA player who was a member of the Charlotte Hornets during their 1992-93 season and was head coach for the WNBA team Charlotte Sting", "query": "Muggsy Bogues former NBA player Charlotte Hornets 1992-93 season Charlotte Sting head coach"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- 1992–93 Charlotte Hornets season，corpus_index=17649687

> "1992–93 Charlotte Hornets season"
> season, Kendall Gill was traded to the Seattle SuperSonics. Signed LaMark Baker as a free agent. Signed Lorenzo Williams as a free agent. Elliot Perry signed as an unrestricted free agent with the Portland Trail Blazers. Waived LaMark Baker. Waived Lorenzo Williams. Signed David Wingate as a free agent. Traded J.R. Reid to the San Antonio Spurs for Sidney Green, a 1993 1st round draft pick (Scott Burrell was later selected) and a 1996 2nd round draft pick (Ronnie Henderson was later selected). Waived Tom Hammonds. 1992–93 Charlotte Hornets season The 1992–93 NBA season was the fifth season for the

- Muggsy Bogues，corpus_index=3517051

> "Muggsy Bogues"
> Muggsy Bogues Tyrone Curtis ""Muggsy"" Bogues (born January 9, 1965) is an American retired basketball player. The shortest player ever to play in the National Basketball Association, the Bogues played point guard for four teams during his 14-season career in the NBA. Although best known for his ten seasons with the Charlotte Hornets, Bogues also played for the Washington Bullets, Golden State Warriors, and Toronto Raptors. After his NBA career, he served as head coach of the now-defunct WNBA team Charlotte Sting. Bogues was born in Baltimore, Maryland and grew up in the Lafayette Court housing projects. He was raised


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_70

Which of Tara Strong major voice role in animated series is an American animated television series based on the DC Comics fictional superhero team, the "Teen Titans"?

参考答案（仅评估）：["Teen Titans Go!"]
支持标题（待复核）：["Tara Strong", "Teen Titans Go! (TV series)"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 0.500 | False | 0/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Teen Titans", "doc_id": "D12995326", "sentence_id": 2, "missing_relation": "an American animated television series based on the DC Comics fictional superhero team", "query": "Teen Titans an American animated television series based on the DC Comics fictional superhero team"}
  检查结果：source_pointer_validated
  来源原句：After almost five years since the last rerun in October 2012, the 2003 ""Teen Titans"" returned to Cartoon Network for reruns on August 7, 2017.
- 第 2 轮：{"anchor": "Raven", "doc_id": "D12995326", "sentence_id": 3, "missing_relation": "major voice role in animated series", "query": "Raven an American animated television series based on the DC Comics fictional superhero team the Teen Titans"}
  检查结果：source_pointer_validated
  来源原句：""Teen Titans"" centers around the five main members of the superhero team: Robin (Scott Menville), the intelligent, capable leader of the Teen Titans; Starfire (Hynden Walch), a quirky, curious alien princess from the planet Tamaran; Cyborg (Khary Payton), a half-human/half-robot who is known for his strength and technological prowess; Raven (Tara Strong), a stoic girl from the parallel

### 检索到的支持页面正文（运行结束后按标注整理）

- Tara Strong，corpus_index=8377353

> "Tara Strong"
> Tara Strong Tara Lyn Strong (née Charendoff; born February 12, 1973) is a Canadian–American actress who has done voice work for numerous animations and video games and performed in various live-action productions. Many of her major voice roles include animated series such as ""Rugrats"", ""The Powerpuff Girls"", ""The Fairly OddParents"", ""Drawn Together"", ""Ben 10"", ""Chowder"", ""Teen Titans"" and its spin-off ""Teen Titans Go!"" and """" as well as video games such as ""Mortal Kombat X"", ""Final Fantasy X and X-2"" and the """" series. Her portrayals have garnered nominations in the Annie Awards and Daytime Emmys, and an award from

- Teen Titans Go! (TV series)，corpus_index=5808583

> "Teen Titans Go! (TV series)"
> the film was written by series executive producers and developers Aaron Horvath and Michael Jelenic, and directed by Horvath and fellow producer Peter Rida Michail. The voice cast of the TV series reprise their roles, with Will Arnett and Kristen Bell also starring. Warner Bros. announced that a crossover featuring the Titans from both ""TTG"" and the original 2003 version was in the works. Teen Titans Go! (TV series) Teen Titans Go! is an American animated television series airing in the U.S. on Cartoon Network since April 23, 2013 and based on the DC Comics fictional superhero team. The series


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_72

What color clothing do people of the Netherlands wear during Oranjegekte or to celebrate the national holiday Koningsdag? 

参考答案（仅评估）：["orange"]
支持标题（待复核）：["Oranjegekte", "Koningsdag"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 0/2 |
| 一次性前提查询＋RRF | 1.000 | True | 0/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "orange clothing", "doc_id": "D6056528", "sentence_id": 1, "missing_relation": "color", "query": "orange clothing color"}
  检查结果：source_pointer_validated
  来源原句：It manifests itself in the wearing of orange clothing such as T-shirts, caps and scarfs; lavish attention for sports and sports fans in the media; and the decoration of cars, rooms, houses, shops, and even entire streets in orange, the traditional colour of the Dutch royal family, the House of Orange-Nassau.
- 第 2 轮：{"anchor": "Koningsdag", "doc_id": "D2990846", "sentence_id": 4, "missing_relation": "color of clothing", "query": "Koningsdag and color of clothing"}
  检查结果：source_pointer_validated
  来源原句：Those taking part in ""Koningsdag"" commonly dye their hair orange or wear orange clothing in honour of the House of Orange-Nassau, which rules over the Netherlands.

### 检索到的支持页面正文（运行结束后按标注整理）

- Oranjegekte，corpus_index=6056528

> Oranjegekte
> Oranjegekte Oranjegekte (Orange craze) or Oranjekoorts (Orange fever) is a phenomenon in the Netherlands that occurs during major sporting events, especially international football championships, and during Koningsdag, an annual holiday celebrating the king's birthday. It manifests itself in the wearing of orange clothing such as T-shirts, caps and scarfs; lavish attention for sports and sports fans in the media; and the decoration of cars, rooms, houses, shops, and even entire streets in orange, the traditional colour of the Dutch royal family, the House of Orange-Nassau. ""Oranjegekte"" was initially confined to a few days in the year reserved for celebrations of

- Koningsdag，corpus_index=2990846

> Koningsdag
> Amsterdam, the canals as well) throughout the night, and after all-night partying join the crowds at the ""vrijmarkt"". While King's Day celebrations take place throughout the Netherlands, Amsterdam is a popular destination for many revellers. Often the city's 750.000 residents are joined by up to 1 million visitors. In recent years Amsterdam authorities have taken some measures to try to stem the flow of visitors as the city became too crowded. Those taking part in ""Koningsdag"" commonly dye their hair orange or wear orange clothing in honour of the House of Orange-Nassau, which rules over the Netherlands. Orange-coloured drinks are


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_73

What was the name of the 1996 loose adaptation of William Shakespeare's "Romeo & Juliet" written by James Gunn?

参考答案（仅评估）：["Tromeo and Juliet"]
支持标题（待复核）：["James Gunn", "Tromeo and Juliet"]
参考句覆盖所有支持页面：True
全库可逐字恢复所有参考句：False

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 0.500 | False | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "James Gunn", "doc_id": "D5673870", "sentence_id": 2, "missing_relation": "1996 loose adaptation of William Shakespeare's Romeo & Juliet", "query": "James Gunn 1996 loose adaptation of William Shakespeare's Romeo & Juliet"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- James Gunn，corpus_index=5673870

> "James Gunn"
> and its songs ""Sunday"" and ""Walking Naked"" were featured in the film ""Tromeo and Juliet"". The Icons disbanded in the mid-1990s. Gunn has continued to work in music, composing songs for ""Scooby-Doo"", """", and ""Movie 43"". Gunn began his career in filmmaking with Troma Entertainment in 1995, for which he wrote the independent film ""Tromeo and Juliet"". Working alongside his mentor Lloyd Kaufman, the co-founder of Troma, Gunn learned how to write screenplays, produce films, scout locations, direct actors, distribute films, and create his own poster art. After contributing to several other Troma films, Gunn in 2000 wrote, produced and

- Tromeo and Juliet，corpus_index=19798859

> "Tromeo and Juliet"
> for the purpose of framing it on his wall. The CD soundtrack was released on Oglio Records on May 6, 1997 and included the following tracks: Tromeo and Juliet Tromeo and Juliet is a 1996 American independent transgressive romantic comedy film and a loose adaptation of William Shakespeare's ""Romeo & Juliet"" from Troma Entertainment. The film was directed by Lloyd Kaufman from a screenplay by Kaufman and James Gunn, who also served as associate director. The film is more or less a faithful adaptation of the play except with the addition of extreme amounts of Troma-esque sexuality and violence, as


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_75

What American professional Hawaiian surfer born 18 October 1992 won the Rip Curl Pro Portugal?

参考答案（仅评估）：["John John Florence"]
支持标题（待复核）：["MEO Rip Curl Pro Portugal", "John John Florence"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 1.000 | True | 1/2 |
| 一次性前提查询＋RRF | 1.000 | True | 1/2 |
| 来源绑定逐跳查询＋RRF | 1.000 | True | 1/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "John John Florence", "doc_id": "D10362743", "sentence_id": 1, "missing_relation": "won the Rip Curl Pro Portugal", "query": "John John Florence won the Rip Curl Pro Portugal"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- MEO Rip Curl Pro Portugal，corpus_index=7668314

> "MEO Rip Curl Pro Portugal"
> MEO Rip Curl Pro Portugal MEO Rip Curl Pro Portugal formerly known as ""Moche Rip Curl Pro Portugal"" or ""Rip Curl Pro Portugal"" is a professional surfing competition of the ASP World Tour held every year in October at the Supertubos beach in Peniche, Portugal. The event was first founded in 2009 as ""Rip Curl Search Portugal"". The defending champion is the Brazilian surfer Gabriel Medina who won the event in 2017. In 2016, due to the lack of surfing conditions on Supertubos beach"","" the WSL organization explored other possibilities in the peninsula and moved temporarly to Point Fabril, between

- John John Florence，corpus_index=10362743

> "John John Florence"
> Pro, in Rio de Janeiro, Brazil. On October 25, 2016, Florence won the Meo Rip Curl Pro, in Portugal. With the elimination of surfers, Gabriel Medina at round three and Jordy Smith out at the semifinals, destiny was reached and he clinched the world title. No one has clinched the title in Portugal, since Slater in 2011. After an absolutely dominating 2016 season, John John upped his game again during the 2017 season, alongside his new coach Ross Williams. John John's strong performances all year long made him a clear favorite to take home top honors again. In December 2017,


### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：

## dev_77

Alvaro Mexia had a diplomatic mission with which tribe of indigenous people?

参考答案（仅评估）：["Apalachees"]
支持标题（待复核）：["Alvaro Mexia", "Indigenous peoples of Florida"]
参考句覆盖所有支持页面：False
全库可逐字恢复所有参考句：None

| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |
|---|---:|---|---:|
| 直检＋标题去重 | 0.000 | False | 0/2 |
| 一次性前提查询＋RRF | 0.000 | False | 0/2 |
| 来源绑定逐跳查询＋RRF | 0.000 | False | 0/2 |

### 来源绑定轨迹

- 第 1 轮：{"anchor": "Alvaro Mexia", "doc_id": "D20042376", "sentence_id": 1, "missing_relation": "diplomatic mission with which tribe of indigenous people", "query": "Alvaro Mexia diplomatic mission with which tribe of indigenous people"}
  检查结果：anchor_not_in_sentence

### 检索到的支持页面正文（运行结束后按标注整理）

- Alvaro Mexia：三组最终上下文均未包含此页面。
- Indigenous peoples of Florida：三组最终上下文均未包含此页面。

### 人工复核栏（待填写）

- 必要实体与关系：
- 原文是否支持每个必要前提：
- 桥接实体是否一致：
- 是否存在时间、同名实体或答案粒度冲突：
- 复核人／结论／备注：
