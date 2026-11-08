# NoRelation与NoGate逐题AI复核

本轮按用户指示延期人审。此文件为单助手、非盲AI复核，不是人类确认；不修改原始预测、计分或任何既有Holm结果。

400题均完成原句与哈希、固定评分、调用/token/预算核验；其中56题预测不同全部对照原句复核，40题评分变化、16题评分不变。其余344题预测相同，仅声明工程核验，不冒称完成独立语义真值判定。

## StrategyQA / train_1416

Does the name C-SPAN refer to a form of telecommunications that utilizes outer space?

NoGate：No（EM=0.0, F1=0.000000）
NoRelation：Yes（EM=1.0, F1=1.000000）

AI分类：内容/范围变化；环节：回答推理。
共同原句明确Cable-Satellite；NoGate还保留通信卫星与轨道解释却答No。NoRelation答Yes符合标签，主要是既有证据的回答解释变化，非新增太空关系证据。

双方共同原句：

- [1] C-SPAN：C-SPAN Cable-Satellite Public Affairs Network (C-SPAN; ) is an American cable and satellite television network that was created in 1979 by the cable television industry as a public service.
- [7] C-SPAN：Additionally, C-SPAN simulcasts NASA Space Shuttle mission launches and landings live, using video footage and audio sourced from NASA TV.

仅NoGate保留：

- [22] Communications satellite：Communications satellite A communications satellite is an artificial satellite that relays and amplifies radio telecommunications signals via a transponder; it creates a communication channel between a source transmitter and a receiver at different locations on Earth.
- [16] Satellite：Satellite In the context of spaceflight, a satellite is an artificial object which has been intentionally placed into orbit.

仅NoRelation保留：

- [3] C-SPAN：The C-SPAN network includes three television channels (C-SPAN, C-SPAN2 and C-SPAN3), one radio station (WCSP-FM) and a group of websites that provide streaming media and archives of C-SPAN programs.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/StrategyQA_train_1416.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/StrategyQA_train_1416.json

## StrategyQA / train_926

Can children become lieutenants?

NoGate：Yes（EM=1.0, F1=1.000000）
NoRelation：No（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：年龄与角色范围。
两者均有Cadet Second Lieutenants和21岁Senior Member句；NoRelation删去儿童定义后答No。儿童、学员军衔与成年正式军衔的范围仍须区分，不能仅按标签认定链已充分。

双方共同原句：

- [1] Boys' Brigade：the rank of Lieutenant only when having completed additional formal training in youth leadership.
- [5] Boys' Brigade：An older boy can gain promotion from Private to become a Non-Commissioned Officer (NCO).
- [12] Cadet grades and insignia of the Civil Air Patrol：Upon completing this award, cadets are eligible for direct promotion to Second Lieutenant as a Senior Member once they turn 21.
- [13] Cadet grades and insignia of the Civil Air Patrol：Cadet Second Lieutenants are to be referred to as ""Lieutenant"" (or ""Sir/Ma'am"") by other cadets and ""Cadet"" or ""Lieutenant"" by Senior Members.
- [14] Cadet grades and insignia of the Civil Air Patrol：The grade of Cadet First Lieutenant (C/1st Lt) is the second cadet officer grade of the Civil Air Patrol cadet program.

仅NoGate保留：

- [6] Children in the military：Children in the military Children in the military are children (defined by the Convention on the Rights of the Child as persons under the age of 18) who are associated with military organisations, such as state armed forces and non-state armed groups.
- [2] Boys' Brigade：To avoid unnecessary leader hierarchy, all qualified officers are Lieutenants.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/StrategyQA_train_926.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/StrategyQA_train_926.json

## StrategyQA / train_2203

Would a caracal be defeated by Javier Sotomayor in a high jump competition?

NoGate：No（EM=1.0, F1=1.000000）
NoRelation：Yes（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：比较量缺失。
共同证据只有Sotomayor的2.45m；Caracal句的跳跃数值在原语料已缺失。NoGate答中No、NoRelation答Yes，但双方都未形成可核实数值比较链。

双方共同原句：

- [1] Javier Sotomayor：Javier Sotomayor Javier Sotomayor Sanabria (; born October 13, 1967) is a Cuban former track and field athlete, who specialized in the high jump and is the current world record holder.
- [2] Javier Sotomayor：The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet.
- [23] Caracal：It can leap higher than and catch birds in midair.
- [31] Caracal：The powerful hind legs allow it to leap more than in the air to catch birds on the wing.

仅NoGate保留：

（无）

仅NoRelation保留：

- [30] Caracal：Its speed and agility make it an efficient hunter, able to take down prey two to three times its size.
- [32] Caracal：It can even twist and change its direction mid-air.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/StrategyQA_train_2203.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/StrategyQA_train_2203.json

## HotpotQA / dev_1941

What is the first name of Jack Benny Binion's father?

NoGate：Lester（EM=1.0, F1=1.000000）
NoRelation：Benny（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：检索与选句。
NoGate新增Benny Binion全文名Lester Ben Binion（句23），NoRelation只保留父亲称Benny的句子并停止。这里存在可定位的名字展开证据差异，NoGate更完整。

双方共同原句：

- [2] Jack Binion：Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada.
- [11] Jack Binion：Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada.

仅NoGate保留：

- [23] Benny Binion：Benny Binion Lester Ben Binion (November 20, 1904 – December 25, 1989) was an American gambling icon and mob boss.
- [26] Benny Binion：His father, a horse trader, let him accompany him on trips.

仅NoRelation保留：

- [1] Jack Binion：Jack Binion Jack Benny Binion (born February 21, 1937 in Dallas, Texas) is an American businessman.
- [18] Benny Binion：Binion and his wife, Teddy Jane, had five children: two sons, Jack and Ted, and three daughters, Barbara, Brenda and Becky.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_1941.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_1941.json

## HotpotQA / dev_5402

"It Girl" is musically classified in the middle of what terminology describing the speed or pace of a given piece?

NoGate：tempo（EM=1.0, F1=1.000000）
NoRelation：mid-tempo（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：答案层级。
共同原句定义tempo为speed or pace，并称It Girl为mid-tempo。NoGate回答概念tempo，NoRelation回答其具体修饰mid-tempo；属于答题层级偏差，不当成完全同义表述。

双方共同原句：

- [1] Tempo：Music dictionaries: Examples of musical scores: Tempo In musical terminology, tempo (""time"" in Italian) is the speed or pace of a given piece.
- [7] It Girl (Jason Derulo song)：My music has always been a representation of who I am and I guess I speak differently, my demeanour is different."" ""It Girl"" is a mid-tempo pop and R&B love song, built on a finger-clicking beat.

仅NoGate保留：

（无）

仅NoRelation保留：

- [8] It Girl (Jason Derulo song)：The song is set in common time with a moderate tempo of 95 beats per minute.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_5402.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_5402.json

## HotpotQA / dev_1101

Are Wolfgang Becker and Paul Andrew Williams both film directors?

NoGate：Yes（EM=1.0, F1=1.000000）
NoRelation：Yes, both Wolfgang Becker and Paul Andrew Williams are film directors（EM=0.0, F1=0.166667）

AI分类：表述/别名主导；环节：表述与实体消歧。
两者核心均Yes，NoRelation附加解释导致EM/F1下降；但它保留的是正确Paul Andrew Williams原句，NoGate使用同名Paul Williams。表述失分掩盖了NoRelation的实体证据改善。

双方共同原句：

- [4] Wolfgang Becker：Wolfgang Becker Wolfgang Becker (born 22 June 1954) is a German film director and writer.

仅NoGate保留：

- [1] Paul Williams (director)：Paul Williams (director) Paul Williams (born 1943, New York City), often credited as an actor as P.W.
- [2] Paul Williams (director)：Williams, is a director, writer, producer and actor best known for directing a series of films in the late-1960s to early-1970s exploring counterculture life: ""Out of It"" (1969), ""The Revolutionary"" (1970) and """" (1972).

仅NoRelation保留：

- [17] Paul Andrew Williams：Paul Andrew Williams Paul Andrew Williams is a British film writer and director, born in Portsmouth, England in 1973.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_1101.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_1101.json

## HotpotQA / dev_2420

What land elevation does Khunyang Chhish and Ismoil Somoni Peak have in common?

NoGate：They do not share an identical summit elevation; what they have in common is that both are above 7,000 m (both are seven-thousanders)（EM=0.0, F1=0.000000）
NoRelation：They share no identical elevation; both are seven-thousanders, meaning both rise above 7,000 meters（EM=0.0, F1=0.000000）

AI分类：表述/别名主导；环节：相同核心解释。
两答案同为无相同海拔、均7000m以上；共同语料缺高度数值，gold的mountain也提示问题层级差异。表述换写未改变这项证据缺口。

双方共同原句：

- [1] Ismoil Somoni Peak：Ismoil Somoni Peak Ismoil Somoni Peak (Tajik: Қуллаи Исмоили Сомонӣ, ""Qulla-i Ismō‘il-i Sōmōnî/Qullaji Ismojili Somonī""; ; ) is the highest mountain in Tajikistan.
- [7] Ismoil Somoni Peak：Ismoil Somoni Peak Ismoil Somoni Peak (Tajik: Қуллаи Исмоили Сомонӣ, ""Qulla-i Ismō‘il-i Sōmōnî/Qullaji Ismojili Somonī""; ; ) is the highest mountain in Tajikistan.
- [14] Khunyang Chhish：Its height, also sometimes given as , is ranked 21st in the world and 8th in Pakistan.

仅NoGate保留：

- [12] Khunyang Chhish：Khunyang Chhish Khunyang Chhish or Kunyang Chhish ()is the second-highest mountain in the Hispar Muztagh, a subrange of the Karakoram mountains of Pakistan.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_2420.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_2420.json

## HotpotQA / dev_1627

Are San Antonio International Airport and Yakutat Airport in the same country?

NoGate：Yes, both airports are in the United States（EM=0.0, F1=0.250000）
NoRelation：Yes（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：回答表述。
共同证据定位Yakutat与San Antonio；NoGate的Yes附加United States解释，NoRelation只答Yes。计分差主要由冗长解释引起，不是相反事实判断。

双方共同原句：

- [1] Yakutat Airport：Yakutat Airport Yakutat Airport is a state owned, public use airport located three nautical miles (6 km) southeast of the central business district of Yakutat, a city and borough in the U.S.
- [19] San Antonio International Airport：San Antonio International Airport San Antonio International Airport is an international airport in San Antonio, Texas, that serves the Greater San Antonio metropolitan area.

仅NoGate保留：

（无）

仅NoRelation保留：

- [2] Yakutat Airport：state of Alaska which has no road access to the outside world.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_1627.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_1627.json

## HotpotQA / dev_3171

Theme Park Inc is a video game that created what sequel in North America in 1999?

NoGate：SimTheme Park（EM=0.0, F1=0.400000）
NoRelation：Sim Theme Park（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：名称空格。
共同句9已写Sim Theme Park；SimTheme Park与Sim Theme Park指同一游戏，主要是空格使既有评分不同。

双方共同原句：

- [2] Theme Park Inc：(known as SimCoaster in the United States and Australia and Theme Park Manager in Germany) is a construction and management simulation video game.
- [3] Theme Park Inc：It is the sequel to ""Theme Park World"" (1999).
- [9] Theme Park World：Theme Park World Theme Park World, also known as Theme Park 2, and in North America as Sim Theme Park, is a 1999 construction and management simulation game developed by Bullfrog Productions and released by Electronic Arts.

仅NoGate保留：

（无）

仅NoRelation保留：

- [1] Theme Park Inc：Theme Park Inc Theme Park Inc.
- [16] Theme Park (video game)：""Theme Hospital"" is Bullfrog's thematic successor to the game, and two direct sequels followed: ""Theme Park World"" (known as ""Sim Theme Park"" in some territories) and ""Theme Park Inc"" (also known as ""SimCoaster"").

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_3171.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_3171.json

## HotpotQA / dev_2360

What is the nickname of a professional German footballer as well as the name of a children's book?

NoGate：Balu（EM=0.0, F1=0.000000）
NoRelation：Balu (Baloo)（EM=0.0, F1=0.000000）

AI分类：表述/别名主导；环节：昵称别名。
共同句明确Balu为Baloo的德语版，括号不改变核心昵称；两者均未找到gold BFG所指人物，别名变化没有修复目标对象。

双方共同原句：

- [10] Raimond Aumann：Raimond Aumann Raimond Aumann (born 12 October 1963 in Augsburg (District Oberhausen), West Germany) is a retired German footballer.
- [11] Raimond Aumann：His nickname is Balu (Germanized version of Baloo the bear in the Jungle Book).
- [3] The Wild Soccer Bunch：The Wild Soccer Bunch The Wild Soccer Bunch is a series of fourteen children's novels written by the German author Joachim Masannek, who was inspired to write the series during his years as a youth soccer coach.

仅NoGate保留：

- [4] The Wild Soccer Bunch：The books, originally written in German and published under the title Die Wilden Fußballkerle, chronicle the adventures of a fictional youth soccer team

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_2360.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_2360.json

## HotpotQA / dev_4121

Who does the current PFA Young Player of the Year currently play for?

NoGate：Chelsea（EM=0.0, F1=0.000000）
NoRelation：Manchester City（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：已有证据的回答纠错。
共同原句明确current holder LeroySané在2017–18为ManchesterCity效力；NoGate还多有Sané句却答Chelsea。NoRelation答ManchesterCity更贴原句，gold仅PremierLeagueclub使两者EM/F1都0。

双方共同原句：

- [2] PFA Young Player of the Year：The current holder is Leroy Sané, who won the award for his performances throughout the 2017–18 campaign for Manchester City.

仅NoGate保留：

- [13] Leroy Sané：Leroy Sané Leroy Aziz Sané (, ; born 11 January 1996) is a German professional footballer who plays as a winger and as an attacking midfielder for club Manchester City and the German national team.
- [25] Leroy Sané：On 2 August 2016, Sané joined Premier League club Manchester City, signing a five-year contract for a reported £37 million transfer fee, with performance-related add-ons potentially making the fee £46.5 million.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_4121.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_4121.json

## HotpotQA / dev_4389

What service is an Amtrak flagship that includes BWI Rail Station as one of its Amtrak intercity services?

NoGate：Acela（EM=0.0, F1=0.666667）
NoRelation：Acela Express（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：名称完整度。
Acela与Acela Express的称谓完整度影响评分；新句26是重命名计划，并未直接补齐flagship且服务BWI的全部关系，不能把名称命中当作全链修复。

双方共同原句：

- [2] BWI Rail Station：It is served by Amtrak Northeast Corridor intercity trains and MARC Penn Line regional rail trains.
- [7] BWI Rail Station：""Palmetto"", as well as the MARC Penn Line commuter rail service, stop at the station.
- [8] BWI Rail Station：Amtrak long distance trains, as well as some ""Northeast Regional"" and ""Acela Express"" trains, bypass the station.

仅NoGate保留：

- [20] Northeast Corridor：The corridor is used by many Amtrak trains, including the high-speed ""Acela Express"", intercity trains, and several long-distance trains.
- [25] Northeast Corridor：Amtrak operates intercity ""Northeast Regional"" and ""Keystone Service"" trains at up to , as well as North America's only high-speed train, the ""Acela

仅NoRelation保留：

- [19] Amtrak：Amtrak The National Railroad Passenger Corporation, doing business as Amtrak, is a passenger railroad service that provides medium- and long-distance intercity service in the contiguous United States and to nine Canadian cities.
- [26] Acela Express：Amtrak originally intended for this move to be part of a rebranding of the majority of their Northeast services, forming three levels: ""Acela Express"", ""Acela Regional"", and ""Acela Commuter"".

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_4389.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_4389.json

## HotpotQA / dev_6973

 "Collateral Damage" is an episode of the television series "Millennium" and features the host of a late night talk show that airs how often?

NoGate：five nights a week (nightly on weeknights)（EM=0.0, F1=0.444444）
NoRelation：five nights a week（EM=0.0, F1=0.666667）

AI分类：表述/别名主导；环节：同错答案的冗长度。
两者核心都答five nights a week，gold为seven；增加或删去括号改变F1。共同资料指向Art Bell，仍混入NBC Late Night，NoRelation没有修复节目对象/频率。

双方共同原句：

- [19] Collateral Damage (Millennium)：Collateral Damage (Millennium) ""Collateral Damage"" is the eleventh episode of the third season of the crime-thriller television series ""Millennium"".
- [24] Collateral Damage (Millennium)：""Collateral Damage"" featured guest appearances by O'Quinn, Jacinda Barrett, James Marsters, and radio host Art Bell as himself.
- [1] Late Night (TV series)：Late Night (TV series) Late Night is an American late-night talk and variety show airing on NBC since 1982.
- [2] Late Night (TV series)：Four men have hosted ""Late Night"": David Letterman (1982–93), Conan O'Brien (1993–2009), Jimmy Fallon (2009–14), and Seth Meyers (2014–present).

仅NoGate保留：

- [32] Collateral Damage (Millennium)：""Coast to Coast AM"" radio show featured in the episode also served as an inspiration, and its host Art Bell agreed to appear as himself.

仅NoRelation保留：

- [35] Collateral Damage (Millennium)：Bell's radio show ""Coast to Coast AM"" was among Perry's inspirations for the script.
- [5] Late Night (TV series)：The show replaced ""The Tomorrow Show"", hosted by Tom Snyder (and later co-hosted by Rona Barrett), on Mondays through Thursdays.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_6973.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_6973.json

## HotpotQA / dev_752

Are David O. Russell and Tony Gatlif from the same country?

NoGate：No（EM=1.0, F1=1.000000）
NoRelation：No, they are not from the same country（EM=0.0, F1=0.250000）

AI分类：表述/别名主导；环节：否答解释。
核心同为No，NoRelation补充not from the same country使评分下降；它另增加Russell出生与家族句，不能把这项失分解释为事实倒退。

双方共同原句：

- [7] Tony Gatlif：Tony Gatlif Tony Gatlif (born as Michel Dahmani on 10 September 1948 in Algiers) is a French film director of Romani ethnicity who also works as a screenwriter, composer, actor, and producer.
- [11] Tony Gatlif：Tony Gatlif Tony Gatlif (born as Michel Dahmani on 10 September 1948 in Algiers) is a French film director of Romani ethnicity who also works as a screenwriter, composer, actor, and producer.

仅NoGate保留：

（无）

仅NoRelation保留：

- [26] David O. Russell：Russell was born in Manhattan, to Maria (née Muzio) and Bernard (Markovski) Russell.
- [28] David O. Russell：His father was from a Russian Jewish family and his mother was Italian American (of Lucanian descent).
- [8] Tony Gatlif：Gatlif was born in Algeria of Pied noir ancestry.
- [9] Tony Gatlif：After his childhood there, Gatlif arrived in France in 1960 following the Algerian War of Independence.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_752.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_752.json

## HotpotQA / dev_6314

The Trans-Tasman Challenge winning car was based off which second generation North american Ford compact car?

NoGate：The second generation North American Ford Falcon（EM=0.0, F1=0.500000）
NoRelation：Ford Escort（EM=0.0, F1=0.500000）

AI分类：内容/范围变化；环节：平台关系选句。
共同句指获胜车Mustang；NoGate句34明确基于second-generation NorthAmerican FordFalcon，NoRelation转入Escort材料而答Escort。两者F1同为0.5掩盖了可定位的关系退化。

双方共同原句：

- [31] 2016 Touring Car Masters：The Trans-Tasman Challenge featured over 50 cars from both championships with Glenn Seton winning the round in his Ford Mustang.

仅NoGate保留：

- [33] Ford Mustang：Ford Mustang The Ford Mustang is an American car manufactured by Ford.
- [34] Ford Mustang：It was originally based on the platform of the second generation North American Ford Falcon, a compact car.
- [40] Ford Mustang：It was originally based on the platform of the second generation North American Ford Falcon, a compact car.

仅NoRelation保留：

- [9] Ford Escort (North America)：For 1991, the North American Escort switched to a Mazda-derived platform and essentially became a twin of the Ford Laser, a compact car sold in Asia and Oceania that has always shared a platform and some powertrain options with the Mazda 323, and whose progenitor was
- [7] Ford Escort (North America)：The Escort was Ford's first front-wheel-drive car built in North America, a design popularized by the Honda Civic and the Volkswagen Rabbit.
- [6] Ford Escort (North America)：car in its second year in the United States and during most of that decade.
- [8] Ford Escort (North America)：It also effectively replaced the smaller Ford Fiesta, which was imported from Europe from 1978 to 1980.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_6314.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_6314.json

## HotpotQA / dev_4750

What team is coached by former head college coach Connie Yori?

NoGate：The Nebraska Cornhuskers women's basketball team（EM=0.0, F1=0.888889）
NoRelation：None — Connie Yori is not currently coaching any team; she is the former head coach of the Nebraska Cornhuskers women's basketball team（EM=0.0, F1=0.320000）

AI分类：内容/范围变化；环节：时间与拒答范围。
共同句称Yori为former head coach。NoRelation据此扩成None/currently no team，这个当前全称否定没有独立证据；与NoGate给历史队名不只是同义改写。

双方共同原句：

- [4] Connie Yori：Connie Yori Connie Sue Yori (born October 3, 1963) is the former head coach of the Nebraska Cornhuskers women's basketball team representing the University of Nebraska in NCAA Division
- [5] Connie Yori：Connie Yori Connie Sue Yori (born October 3, 1963) is the former head coach of the Nebraska Cornhuskers women's basketball team representing the University of Nebraska in NCAA Division I competition.

仅NoGate保留：

（无）

仅NoRelation保留：

- [6] Connie Yori：She formerly coached Loras College (a Division III school) from 1990–92 and Creighton from 1992–2002.
- [11] Connie Yori：Yori's first head coaching job was at Loras College, a Division III institution in Dubuque, Iowa.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_4750.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_4750.json

## HotpotQA / dev_5433

What are both Eleutherococcus and Amaryllis?

NoGate：Both Eleutherococcus and Amaryllis are genera of plants（EM=0.0, F1=0.000000）
NoRelation：Both Eleutherococcus and Amaryllis are genera of plants (taxonomic plant genera)（EM=0.0, F1=0.000000）

AI分类：表述/别名主导；环节：相同分类复述。
两答案均称植物属，NoRelation括号复述taxonomy；共同证据只有Eleutherococcus明确genus，Amaryllis片段不完整，不能因预测一致宣称全链充分。

双方共同原句：

- [1] Eleutherococcus：Eleutherococcus Eleutherococcus is a genus of 38 species of thorny shrubs and trees in the family Araliaceae.
- [19] Amaryllis：Amaryllidinae are placed within Amaryllideae as follow: These are phylogenetically related as follows: The name ""Amaryllis"" is taken from a shepherdess in Virgil's pastoral ""Eclogues"", (from the Greek (""""), meaning ""to sparkle"") and also from ""Amarella"" for the bitterness of the bulb.

仅NoGate保留：

- [16] Eleutherococcus：Eleutherococcus
- [17] Amaryllis：1987 that ""Amaryllis"" should be a conserved name (i.e.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_5433.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_5433.json

## HotpotQA / dev_5143

Where will the student which pass the exam  for which Le Rêve de Rico has to pass progress to? 

NoGate：The student would progress to the next grade, but the exact grade cannot be determined because the document does not identify which exam "Le Rêve de Rico" refers to（EM=0.0, F1=0.000000）
NoRelation：The available information does not identify the exam or its progression rules, so the student's next stage cannot be determined（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：拒答与范围。
NoGate依据Haiti升年级材料给next grade并保留不确定性，NoRelation改用一般progress testing后拒答；都未证实LeRêve deRico对应考试，分数不变并不等于检索路径相同。

双方共同原句：

（无）

仅NoGate保留：

- [30] Education in Haiti：For example, the Haitian educational system has two exams that the government requires for a student to be promoted to the next grade.
- [31] Education in Haiti：These exams are taken at the end of the 5th and 7th grades.
- [33] Education in Haiti：The successful result will allow a promotion to the next grade- this includes public as well as private schools.

仅NoRelation保留：

- [5] Progress testing：Progress testing Progress tests are longitudinal, feedback oriented educational assessment tools for the evaluation of development and sustainability of cognitive knowledge during a learning process.
- [6] Progress testing：A progress test is a written knowledge exam (usually involving multiple choice questions) that is usually administered to all students in the ""A"" program at the same time and at regular intervals (usually twice to four times yearly) throughout the entire academic program.
- [7] Progress testing：The test samples the complete knowledge domain expected of new graduates upon completion of their courses, regardless of the year level of the student).
- [14] Progress testing：Progress Testing removes the need for resit examinations: every new test occasion is a renewed opportunity to demonstrate growth of knowledge.
- [16] Progress testing：they might have had relevant previous other training) and, depending on their performance, individual and more speeded pathways through the curriculum could be offered.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_5143.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_5143.json

## HotpotQA / dev_7100

Edwyn Collins and Ian Gillan both have which profession in common?

NoGate：singer (musician)（EM=0.0, F1=0.666667）
NoRelation：singer（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：职业表述。
共同原句Gillan是singer而Collins只明确musician；singer与singer(musician)的计分差是表述主导，NoRelation未补入Collins的singer原句。

双方共同原句：

- [6] Edwyn Collins：Edwyn Collins Edwyn Stephen Collins (born 23 August 1959) is a Scottish musician, producer and record label owner
- [19] Ian Gillan：with Deep Purple with Black Sabbath with The Javelins with Ian Gillan Band & Gillan solo with WhoCares Citations Sources Further reading Ian Gillan Ian Gillan (born 19 August 1945) is an English singer and songwriter.

仅NoGate保留：

- [9] Edwyn Collins：Collins has also worked as an illustrator, television actor, television producer and record producer.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_7100.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_7100.json

## HotpotQA / dev_6546

Were Guillermo Cabrera Infante and Guillaume Apollinaire of the same nationality?

NoGate：No（EM=1.0, F1=1.000000）
NoRelation：No, they were not of the same nationality（EM=0.0, F1=0.250000）

AI分类：表述/别名主导；环节：否答解释。
核心均No，NoRelation附加整句解释导致EM/F1下降；两侧都缺Infante国籍直接原句，表述差不说明国籍链修复或损害。

双方共同原句：

- [13] Guillaume Apollinaire：Guillaume Apollinaire Guillaume Apollinaire (; 26 August 1880 – 9 November 1918) was a French poet, playwright, short story writer, novelist, and art critic of Polish-Belarusian descent.
- [15] Guillermo Cabrera Infante：Havana, which would be the setting of nearly all of his writings other than his critical works.
- [16] Guillermo Cabrera Infante：His parents were founding members of the Cuban Communist Party.
- [30] Guillermo Cabrera Infante：With the triumph of the Cuban Revolution in 1959 he was named director of the Instituto del Cine.

仅NoGate保留：

（无）

仅NoRelation保留：

- [18] Guillermo Cabrera Infante：Starting in 1950, he studied journalism at the University of Havana.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_6546.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_6546.json

## HotpotQA / dev_5542

The W. H. Shipman House is in what Hawaii county?

NoGate：Hawaii County（EM=1.0, F1=1.000000）
NoRelation：Hawaiʻi County（EM=0.0, F1=0.500000）

AI分类：表述/别名主导；环节：Unicode地名。
Hawaii County与Hawaiʻi County为同一核心地名的字形差异；共同证据仅给Hilo/地址，并无新县属关系，失分不等于事实改错。

双方共同原句：

- [2] W. H. Shipman House：The Hilo house was listed on the state register of historic places on December 5, 1973 as site 10-35-7405, and the National Register of Historic Places listings on the island of Hawaii on June 23, 1978 as site 78001013.
- [10] W. H. Shipman House：Shipman House is a historic home used by William Herbert Shipman.
- [17] W. H. Shipman House：It is located at 141 Kaiulani Street, named for Princess Kaiulani, the last crown princess of the Kingdom and Liliuokalani's niece.
- [28] William Herbert Shipman：Shipman House in Hilo, Hawaii.

仅NoGate保留：

- [24] William Herbert Shipman：William Herbert Shipman William Herbert Shipman (1854–1943) was a wealthy businessman on the island of Hawaii.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_5542.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_5542.json

## HotpotQA / dev_3659

Near what ocean does the highway carried by the Long-Allen bridge terminate near?

NoGate：Atlantic Ocean（EM=1.0, F1=1.000000）
NoRelation：The Gulf of Mexico（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：桥与公路消歧。
NoRelation新增US190 Slidell端点，未给海洋句；NoGate保留Airline Highway片段，也无Atlantic Ocean证据。两答案内容相反，但不能仅据gold把NoGate称为证据支持的修复。

双方共同原句：

- [17] Huey P. Long Bridge (Baton Rouge)：Allen Bridge is a truss cantilever bridge over the Mississippi River carrying US 190 (Airline Highway) and one rail line between East Baton Rouge Parish, Louisiana and West Baton Rouge Parish, Louisiana.

仅NoGate保留：

- [44] Airline Highway：Highway 190 from Baton Rouge west over the Mississippi River on the Huey P.
- [45] Airline Highway：Long Bridge.
- [46] Airline Highway：US 190 continues west towards Opelousas on an extension built at roughly the same time.

仅NoRelation保留：

- [48] U.S. Route 190：The highway's eastern terminus is in the bayous near Slidell, at an intersection with US 90.
- [51] U.S. Route 190：The western terminus was in Baton Rouge, Louisiana, meeting US 71 at the Baton Rouge–Port Allen ferry across the Mississippi River.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/HotpotQA_dev_3659.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/HotpotQA_dev_3659.json

## TriviaQA / dev_6052

What type of fruit is a bullace?

NoGate：A variety of plum（EM=0.0, F1=0.500000）
NoRelation：A bullace is a variety of plum（EM=0.0, F1=0.333333）

AI分类：表述/别名主导；环节：回答冗长度。
共同首句明确bullace is a variety of plum；增加A bullace is的复述只改变token重叠，不是水果类型变化。

双方共同原句：

- [1] Bullace：Bullace The bullace is a variety of plum.
- [2] Bullace：It bears edible fruit similar to those of the damson, and like the damson is considered to be a strain of the ""insititia"" subspecies of ""Prunus domestica"".

仅NoGate保留：

（无）

仅NoRelation保留：

- [3] Bullace：Although the term has regionally been applied to several different kinds of ""wild plum"" found in the United Kingdom, it is usually taken to refer to varieties with a spherical shape, as opposed to the oval damsons.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_6052.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_6052.json

## TriviaQA / dev_3498

All or part of Eritrea, Somaliland, Tientsin, Libya, the Dodecanese Islands, Ethiopia and Albania were ruled by what country in 1942?

NoGate：Kingdom of Italy（EM=0.0, F1=0.666667）
NoRelation：Italy（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：名称与时间冲突。
Kingdom of Italy与Italy的评分差由称谓主导；NoRelation确有新增Dodecanese和1942埃塞俄比亚主权/厄立特里亚英管句，后两句反而暴露题目时间冲突，不能宣称全题事实已修复。

双方共同原句：

- [2] Kingdom of Italy：These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin).

仅NoGate保留：

- [1] Kingdom of Italy：end of World War II through colonies, protectorates, military occupations and puppet states.

仅NoRelation保留：

- [8] Italian Empire：In Albania, Yugoslavia, the Dodecanese, and other territories still held by the Italians, German military forces successfully attacked their former Italian allies and ended Italy's rule.
- [10] Italian Empire：In China, the Imperial Japanese Army occupied Italy's concession in Tientsin after getting news of the armistice.
- [13] East African Campaign (World War II)：In January 1942, with the final official surrender of the Italians, the British, under American pressure, signed an interim Anglo-Ethiopian Agreement with Selassie, acknowledging Ethiopian sovereignty.
- [15] East African Campaign (World War II)：Eritrea was placed under British military administration for the duration and in 1950, it became part of Ethiopia.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_3498.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_3498.json

## TriviaQA / dev_1167

Which religion calls outsiders ‘The English’?

NoGate：The Amish, an Anabaptist Christian community, call outsiders "the English."（EM=0.0, F1=0.444444）
NoRelation：The Amish, an Anabaptist Christian community, call outsiders “the English.”（EM=0.0, F1=0.400000）

AI分类：表述/别名主导；环节：引号字符。
两个答案只在直引号/弯引号上变化，核心均Amish；最终证据仍全是English people，未给宗教称呼依据。F1差不是事实差。

双方共同原句：

- [1] English people：MORI on behalf of The Catholic Agency For Overseas Development found the population of England and Wales to be 47.0% affiliated with the Church of England, which is also the state church, 9.6% with the Roman Catholic Church and 8.7% were other Christians, mainly Free church Protestants and Eastern Orthodox Christians.
- [5] English people：The first people to be called 'English' were the Anglo-Saxons, a group of closely related Germanic tribes that began migrating to eastern and southern Great Britain, from southern Denmark and northern Germany, in the 5th century AD, after the Romans had withdrawn from Britain.
- [6] English people：The Anglo-Saxons gave their name to England (""Engla land"", meaning ""Land of the Angles"") and to the English.

仅NoGate保留：

- [2] English people：4.8% were Muslim, 3.4% were members of other religions, 5.3% were Agnostics, 6.8% were Atheists and 15.0% were not sure about their religious affiliation or refused to answer to the question.

仅NoRelation保留：

- [12] English people：The established religion of the realm is the Church

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_1167.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_1167.json

## TriviaQA / dev_5801

Give a year in the life of Flemish artist Anthony Van Dyck?

NoGate：1599（EM=0.0, F1=0.666667）
NoRelation：1632（EM=0.0, F1=0.000000）

AI分类：问题/标签粒度歧义；环节：问题与标签粒度。
共同原句给生卒1599–1641；1599与1632均在其生年范围内，题问give a year而gold是整个区间。现有标签偏好端点，不据此认定1632事实错误。

双方共同原句：

- [1] Anthony van Dyck：Anthony van Dyck Sir Anthony van Dyck (, many variant spellings; 22 March 1599 – 9 December 1641) was a Flemish Baroque artist who became the leading court painter in England after success in the Southern Netherlands and Italy.

仅NoGate保留：

- [3] Anthony van Dyck：In his late teens he was already enjoying success as an independent painter, becoming a master in the Antwerp guild in 1618.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_5801.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_5801.json

## TriviaQA / dev_5758

In which war were the battles of Blenheim and Ramillies fought?

NoGate：The War of the Spanish Succession（EM=0.0, F1=0.666667）
NoRelation：the War of the Spanish Succession（EM=0.0, F1=0.666667）

AI分类：表述/别名主导；环节：大小写与标签别名。
仅首字母The/the变化；原句分别给两战役同属War ofSpanishSuccession。gold主别名混入西班牙君主列表且只含SpanishSuccession，规范化未把完整战争名视为EM。保留原计分并记标签别名疑点。

双方共同原句：

- [3] History of France：They inflicted a few resounding defeats on the French army; the Battle of Blenheim in 1704 was the first major land battle lost by France since its victory at Rocroi in 1643.
- [6] Battle of Ramillies：Battle of Ramillies The Battle of Ramillies (), fought on 23 May 1706, was a battle of the War of the Spanish Succession.

仅NoGate保留：

- [14] Blenheim order of battle：Blenheim order of battle The following units and commanders fought in the Battle of Blenheim during the War of the Spanish Succession on August 13, 1704.
- [16] Blenheim order of battle：Marquis de Rosel Field Marshal Johann Baptist, Count d'Arco Blenheim order of battle The following units and commanders fought in the Battle of Blenheim during the War of the Spanish Succession on August 13, 1704.
- [20] Battle of Blenheim：Battle of Blenheim The Battle of Blenheim (German: ""Zweite Schlacht bei Höchstädt""; French ""Bataille de Höchstädt""), fought on

仅NoRelation保留：

- [4] History of France：Yet, the extremely bloody battles of Ramillies (1706) and Malplaquet (1709) proved to be Pyrrhic victories for the allies, as they had lost too many men to continue the war.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_5758.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_5758.json

## TriviaQA / dev_6929

Politics. Who was the Russian President after Yuri Andropov and before Mikhail Gorbachev?

NoGate：Konstantin Chernenko (as Soviet General Secretary; no "Russian President" existed at that time)（EM=0.0, F1=0.266667）
NoRelation：Konstantin Chernenko（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：答案附注。
核心均Konstantin Chernenko；NoGate纠正Russian President称谓的附注造成失分。NoRelation补强继任句，但核心人名未变，得分提升主要是短答。

双方共同原句：

- [10] President of the Soviet Union：Starting with Leonid Brezhnev in 1977, the last four General Secretaries—Brezhnev, Yuri Andropov, Konstantin Chernenko and Gorbachev—simultaneously served as ""de jure"" head of state during their time in office.
- [27] Konstantin Chernenko：At the Central Committee plenary session on 13 February 1984, four days after Andropov's death, the Chairman of the Council of Ministers, Premier, and Politburo member Nikolai Tikhonov moved that Chernenko be elected general secretary, and the Committee duly voted him in.
- [2] Mikhail Gorbachev：He was the eighth and last leader of the Soviet Union, having been General Secretary of the governing Communist Party of the Soviet Union from 1985 until 1991.

仅NoGate保留：

（无）

仅NoRelation保留：

- [18] Konstantin Chernenko：Yuri Andropov died in February 1984, after just 15 months in office.
- [19] Konstantin Chernenko：Chernenko was then elected to replace Andropov even though Andropov himself stated he wanted Gorbachev to succeed him.
- [26] Grigory Romanov：In 1985, he was considered Mikhail Gorbachev's main rival in the succession struggle after the death of Konstantin Chernenko in March 1985, the third Soviet leader to die in just a few short years.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_6929.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_6929.json

## TriviaQA / dev_3494

What condition, often painful especially when standing or walking, is most common in the legs, because of higher blood pressure there when standing?

NoGate：Varicose veins（EM=1.0, F1=1.000000）
NoRelation：Chronic venous insufficiency（EM=0.0, F1=0.400000）

AI分类：内容/范围变化；环节：检索与疾病选择。
NoGate句44/45直接给腿部站立高压、疼痛和Varicose veins；NoRelation转向Claudication并答Chronic venous insufficiency。存在明确的目标疾病选句退化。

双方共同原句：

- [13] Long-term complications of standing：Prolonged standing increases the risk for hospitalization from varicose veins.

仅NoGate保留：

- [32] Varicose veins：Varicose veins Varicose veins are veins that have become enlarged and twisted.
- [33] Varicose veins：The term commonly refers to the veins on the leg, although varicose veins can occur elsewhere.
- [38] Varicose veins：Varicose veins are most common in the
- [44] Varicose veins：superficial veins of the legs, subject to high pressure when standing.
- [45] Varicose veins：Besides being a cosmetic problem, varicose veins can be painful, especially when standing.
- [43] Varicose veins：It has been seen in smokers, those who have chronic constipation and in people with occupations which necessitate long periods of standing such as lecturers, nurses, conductors (musical and bus), stage actors, umpires (cricket, javelin, etc.),

仅NoRelation保留：

- [26] Claudication：Claudication Claudication is a medical term usually referring to impairment in walking, or pain, discomfort, numbness, or tiredness in the legs that occurs during walking or standing and is relieved by rest.
- [28] Claudication：Claudication is most common in the calves but it can also affect the feet, thighs, hips, buttocks, or arms.
- [18] Claudication：Intermittent vascular (or arterial) claudication (Latin: ""claudicatio intermittens"") most often refers to cramping pains in the buttock or leg muscles, especially the calves.
- [19] Claudication：It is caused by poor circulation of the blood to the affected area, called peripheral arterial disease.
- [12] Long-term complications of standing：Varicose veins have also been associated with chronic heart and circulatory disorders and hypertension as well as complications related to pregnancy.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_3494.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_3494.json

## TriviaQA / dev_3357

"""The Unsinkable Seven"" is a nickname given to the only competitors to finish what rally, in both 1963 and 1968?"

NoGate：the East African Safari Rally（EM=1.0, F1=1.000000）
NoRelation：The East African Safari Rally（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：首字母大小写。
共同UnsinkableSeven句明确EastAfricanSafariRally；只有the/The大小写变化，既有评分正确保持相同。

双方共同原句：

- [7] Unsinkable Seven：The ""Unsinkable Seven"" nickname was awarded on two occasions, in 1963 and 1968, when a number of mishaps were caused by heavy rainfall, both before and during the rally.
- [12] Unsinkable Seven：Unsinkable Seven Unsinkable Seven was a nickname given to the seven drivers and co-drivers who managed to survive to finish the notoriously difficult East African Safari Rally that began and ended in Kenya, in the unusually difficult rallies of 1963 and 1968.

仅NoGate保留：

（无）

仅NoRelation保留：

- [3] Unsinkable Seven：At that rate of those who finished, only 8% completed the rally, matching the 1963 record for the highest attrition rate of finishers.
- [9] Unsinkable Seven：So only 8% finished, making it the lowest rate ever.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_3357.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_3357.json

## TriviaQA / dev_4622

In Australia what is nicknamed the Coathanger?

NoGate：The Sydney Harbour Bridge（EM=1.0, F1=1.000000）
NoRelation：the Sydney Harbour Bridge（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：首字母大小写。
共同句直接写SydneyHarbourBridge昵称Coathanger；两答案只变The/the，未发生核心事实变化。

双方共同原句：

- [1] Sydney Harbour Bridge：Sydney Harbour Bridge The Sydney Harbour Bridge is a heritage-listed steel through arch bridge across Sydney Harbour that carries rail, vehicular, bicycle, and pedestrian traffic between the Sydney central business district (CBD) and the North Shore.
- [3] Sydney Harbour Bridge：The bridge is nicknamed ""The Coathanger"" because of its arch-based design.
- [12] Sydney Harbour Bridge：The bridge is nicknamed ""The Coathanger"" because of its arch-based design.

仅NoGate保留：

（无）

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_4622.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_4622.json

## TriviaQA / dev_6532

What popular condiment in which egg yolk is the chief emulsifier originates from it being called as the 'sauce of Mahon'?

NoGate：Mayonnaise（EM=1.0, F1=1.000000）
NoRelation：mayonnaise（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：大小写。
Mayonnaise/mayonnaise核心一致，已有蛋黄乳化及PortMahon原句；NoRelation附加起源争议句，但预测语义不变。

双方共同原句：

- [12] Mayonnaise：Mayonnaise Mayonnaise (, , also ), informally mayo (), is a thick cold sauce or dressing usually used in sandwiches and composed salads.
- [13] Mayonnaise：It is a stable emulsion of oil, egg yolk, and acid, either vinegar or lemon juice.
- [15] Mayonnaise：The proteins and lecithin in the egg yolk serve as emulsifiers in mayonnaise (and hollandaise sauce).
- [20] Mayonnaise：A common theory is that it is named for Port Mahon in Menorca, in honor of the 3rd Duke of Richelieu's victory over the British in 1756, and in fact the name ""mahonnaise"" is used by some authors.

仅NoGate保留：

（无）

仅NoRelation保留：

- [21] Mayonnaise：But the name is only attested long after that event.
- [23] Mayonnaise：known as ""salsa mahonesa"" in Spanish, but that spelling is only attested later.
- [24] Mayonnaise：Grimod de La Reynière rejected the name ""mayonnaise"" because the word ""is not French""; he rejected ""mahonnaise"" because Port Mahon ""is not known for good food"", and thus he preferred ""bayonnaise"", after the city of Bayonne, which ""has many innovative gourmands and ...

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_6532.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_6532.json

## TriviaQA / dev_2674

Sage, thyme, rosemary, and marjoram are members of the plant genus?

NoGate：No single genus contains all four; they belong to different genera within the family Lamiaceae (mint family)（EM=0.0, F1=0.117647）
NoRelation：They are not all members of a single plant genus; they belong to different genera within the mint family, Lamiaceae（EM=0.0, F1=0.200000）

AI分类：表述/别名主导；环节：相同纠错表述。
两者均指出不是同一genus而属于Lamiaceae family，核心事实一致；共同family及不同属名原句支持这种质疑，F1差不能算新事实收益。

双方共同原句：

- [1] Rosmarinic acid：as culinary herbs such as ""Ocimum basilicum"" (basil), ""Ocimum tenuiflorum"" (holy basil), ""Melissa officinalis"" (lemon balm), ""Rosmarinus officinalis"" (rosemary), ""Origanum majorana"" (marjoram), ""Salvia officinalis"" (sage), thyme and peppermint or in plants with medicinal properties such as common self-heal (""Prunella vulgaris"") or species in the genus ""Stachys"".
- [8] Lamiaceae：Lamiaceae The Lamiaceae () or Labiatae are a family of flowering plants commonly known as the mint or deadnettle family.
- [9] Lamiaceae：Many of the plants are aromatic in all parts and include widely used culinary herbs, such as basil, mint, rosemary, sage, savory, marjoram, oregano, hyssop, thyme, lavender, and perilla.
- [13] Rosemary：It is a member of the mint family Lamiaceae, which includes many other herbs.

仅NoGate保留：

- [17] Rosemary：""Rosmarinus officinalis"" is one of 2–4 species in the genus ""Rosmarinus"".

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_2674.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_2674.json

## TriviaQA / dev_7517

Which town is the administrative centre of South Yorkshire?

NoGate：Sheffield（EM=0.0, F1=0.000000）
NoRelation：Barnsley（EM=1.0, F1=1.000000）

AI分类：内容/范围变化；环节：行政层级范围。
NoRelation新增Barnsley为其Metropolitan Borough行政中心，不能直接推出整个South Yorkshire的行政中心。它命中gold，但县/区层级仍未闭合；NoGate把最大城Sheffield当中心也无充分依据。

双方共同原句：

- [13] South Yorkshire：South Yorkshire South Yorkshire is a metropolitan county in England.
- [15] South Yorkshire：It has an area of and consists of four metropolitan boroughs, Barnsley, Doncaster, Rotherham and Sheffield.
- [16] South Yorkshire：South Yorkshire was created on 1 April 1974 as a result of the Local Government Act 1972.Its largest settlement is Sheffield.

仅NoGate保留：

（无）

仅NoRelation保留：

- [25] South Yorkshire：Although the county council was abolished, South Yorkshire remains a metropolitan and ceremonial county with a Lord Lieutenant of South Yorkshire and a High Sheriff.
- [32] Barnsley：Barnsley is surrounded by several smaller settlements which together form the Metropolitan Borough of Barnsley, of which Barnsley is the largest and its administrative centre.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_7517.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_7517.json

## TriviaQA / dev_2364

The fixing of what to bridges and street furniture by courting couples became a nuisance craze for authorities in Italy (spreading elsewhere), prompted by Frederico Moccia's 2006 novel I Want You?

NoGate：love padlocks（EM=0.0, F1=0.666667）
NoRelation：love padlocks (love locks)（EM=0.0, F1=0.400000）

AI分类：表述/别名主导；环节：同义括号。
共同Ponte Milvio句直接说attach padlocks；love padlocks与附加love locks核心相同，括号使F1改变。

双方共同原句：

- [2] Ponte Milvio：Following the release of the popular book and movie ""I Want You"" (""Ho voglia di te"" 2006) by author Federico Moccia, couples started - as a token of love - to attach padlocks to a lamppost on the bridge.
- [11] Federico Moccia：Following his successful book and film ""I Want You"" many people put love padlocks on Ponte Milvio in Rome and other places around the world.

仅NoGate保留：

- [7] Federico Moccia：In 2006 he published ""I want you"" (""Ho Voglia di Te""/""Tengo ganas de ti""), sequel to the previous novel, which was so successful that it was decided, again, to adapt it to film.

仅NoRelation保留：

- [3] Ponte Milvio：After attaching the lock, they throw the key behind them into the Tiber.
- [4] Ponte Milvio：However, after the lamppost partially collapsed in 2007 because of the weight of the padlocks, all parts of the bridge including its balustrades,

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_2364.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_2364.json

## TriviaQA / dev_2657

Latin 'Libens Volens Potens' means?

NoGate：“Libens Volens Potens” literally means “willing, wishing, powerful” (or “gladly, willingly, able/powerful”), often understood as “willing and able/powerful”; it is not a standard classical idiom with a single fixed meaning（EM=0.0, F1=0.000000）
NoRelation：“Libens Volens Potens” literally means “willing, wishing, powerful” (or “gladly, willingly, able/powerful”), commonly understood as “willing and able/powerful”; it is not a standard fixed Latin idiom（EM=0.0, F1=0.000000）

AI分类：表述/别名主导；环节：相同解释复述。
两答案都给willing/wishing/powerful及非固定习语说明，仅often/common等改写；检索没有完整拉丁短语释义，不能由双侧相似答案推断证据充分。

双方共同原句：

- [7] Nil volentibus arduum：Nil volentibus arduum Nil volentibus arduum is a Latin expression meaning ""nothing is impossible for those willing"", and the name of a 17th-century Dutch literary society that tried to bring French literature to the Dutch Republic.

仅NoGate保留：

（无）

仅NoRelation保留：

- [15] Volens：Volens In law, volens is a state of mind, referring to voluntary acceptance of a specific risk.
- [16] Volens：It is usually pleaded by way of defence, and often employs the legal Latin ""volenti non fit injuria"".
- [17] Volens：The term ""volens"" itself is often used in contradistinction to the terms ""sciens"" (meaning mere knowledge of the risk, without any voluntary assumption of it).

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_2657.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_2657.json

## TriviaQA / dev_2456

Sir Patrick Moore, world-leading expert on astronomy for six decades who died in 2012, was technically qualified at what academic level?

NoGate：He had no earned university degree—he was technically an amateur astronomer, largely self-taught, holding only honorary distinctions rather than a formal academic qualification（EM=0.0, F1=0.090909）
NoRelation：He had no university degree or earned academic qualification in astronomy—he was technically an "amateur astronomer," largely self-taught, holding only honorary doctorates/fellowships rather than an earned degree（EM=0.0, F1=0.076923）

AI分类：表述/别名主导；环节：回答冗长度。
共同原句明确amateur astronomer及Honorary Fellow；两答案核心同为amateur/self-taught，F1主要受长解释长度影响。无earned degree等扩展断言仍不逐条视为已验证。

双方共同原句：

- [3] Patrick Moore：Therefore, the list below is not exhaustive: Patrick Moore Sir Patrick Alfred Caldwell-Moore, (4 March 19239 December 2012) was an English amateur astronomer who attained prominent status in that field as a writer, researcher, radio commentator and television presenter.
- [5] Patrick Moore：Patrick Moore Sir Patrick Alfred Caldwell-Moore, (4 March 19239 December 2012) was an English amateur astronomer who attained prominent status in that field as a writer, researcher, radio commentator and television presenter.
- [10] Patrick Moore：In 2001, he was appointed an Honorary Fellow of the Royal Society (HonFRS), the only amateur astronomer ever to achieve the distinction.

仅NoGate保留：

- [14] Patrick Moore：Moore had a long association with the University of Leicester and its Department of Physics and

仅NoRelation保留：

- [25] Patrick Moore：His youth was marked by heart problems, which left him in poor health and he was educated at home by private tutors.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/TriviaQA_dev_2456.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/TriviaQA_dev_2456.json

## 2wiki / dev_10020

Where was the father of Ruth Hanna Mccormick born?

NoGate：New Lisbon, Ohio（EM=0.0, F1=0.800000）
NoRelation：New Lisbon (now Lisbon), Ohio（EM=0.0, F1=0.571429）

AI分类：表述/别名主导；环节：历史地名附注。
共同原句明确New Lisbon(in1895 renamed Lisbon)；NoRelation添加now Lisbon准确复述，却因更长与既有gold发生F1差，不是出生地事实变化。

双方共同原句：

- [2] Ruth Hanna McCormick：Ruth Hanna McCormick Simms was the daughter of Senator Mark Hanna and the wife of Senator Joseph Medill McCormick and later of Congressman Albert Gallatin Simms, hence her maiden name, Ruth Hanna, and name upon death, Ruth Hanna McCormick Simms, are also seen in the literature.
- [20] Mark Hanna：Marcus Alonzo Hanna was born on September 24, 1837, in New Lisbon (in 1895 renamed Lisbon), Ohio, to Dr.

仅NoGate保留：

（无）

仅NoRelation保留：

- [25] Mark Hanna：Hanna was born in New Lisbon (today Lisbon), Ohio, in 1837.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_10020.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_10020.json

## 2wiki / dev_11700

Who is the paternal grandfather of Sigismund I, Prince Of Anhalt-Dessau?

NoGate：Albert II, Prince of Anhalt-Zerbst（EM=1.0, F1=1.000000）
NoRelation：Albert I, Prince of Anhalt-Zerbst（EM=0.0, F1=0.800000）

AI分类：内容/范围变化；环节：父系链选句。
共同句7给Sigismund父John II；NoGate另保留John II是Albert II之子的句14，NoRelation没有该句而答Albert I。完整父系第二跳在NoGate包中可定位。

双方共同原句：

- [6] Sigismund I, Prince of Anhalt-Dessau：Sigismund I, Prince of Anhalt-Dessau Sigismund I, Prince of Anhalt-Dessau (died Coswig, 19 January 1405), was a German prince of the House of Ascania and ruler of the principality of Anhalt-Zerbst until 1396, when he became the first ruler of the principality of Anhalt-Dessau.
- [7] Sigismund I, Prince of Anhalt-Dessau：He was the eldest son of John II, Prince of Anhalt-Zerbst, by his wife Elisabeth, daughter of John I, Count of Henneberg-Schleusingen.

仅NoGate保留：

- [13] John II, Prince of Anhalt-Zerbst：John II, Prince of Anhalt-Zerbst John II, Prince of Anhalt-Zerbst (died 11 April 1382) was a German prince of the House of Ascania and ruler of the principality of Anhalt-Zerbst.
- [14] John II, Prince of Anhalt-Zerbst：He was the youngest son of Albert II, Prince of Anhalt-Zerbst, by his second wife Beatrix, daughter of Rudolf I, Elector of Saxony and Duke of Saxe-Wittemberg.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_11700.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_11700.json

## 2wiki / dev_9851

Who is the maternal grandmother of Janusz Aleksander Sanguszko?

NoGate：Zofia Krasińska（EM=0.0, F1=0.000000）
NoRelation：Zofia Krasińska (Zofia z Krasińskich Duninowa)（EM=0.0, F1=0.000000）

AI分类：表述/别名主导；环节：错误核心的别名扩展。
ZofiaKrasińska及括号别名核心相同，均非gold祖母；仅有母Marianna句，没有其母证据，未修复外祖母链。

双方共同原句：

- [4] Janusz Aleksander Sanguszko：Indebted, in 1753 he agreed to divide the ""ordynacja ostrogoska"" he inherited from his mother, Marianna Lubomirska, among the members and allies of the ""familia"".

仅NoGate保留：

（无）

仅NoRelation保留：

- [1] Janusz Aleksander Sanguszko：Janusz Aleksander Sanguszko Janusz Aleksander Sanguszko (5 May 1712, Lubartów – 14 September 1775, Dubno) was a magnate in the Polish-Lithuanian Commonwealth.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_9851.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_9851.json

## 2wiki / dev_4971

Who is the child of Mutnofret?

NoGate：Thutmose II（EM=0.0, F1=0.000000）
NoRelation：Thutmose II (and likely also Amenmose, Wadjmose, and Ramose)（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：答案内容扩展与标签冲突。
共同原句直接写Mutnofret母ThutmoseII，并称其他儿子likely；NoRelation扩展名单且保留likely，不等同纯别名。gold Hatshepsut与这些原句明显冲突，仍保留原EM/F1为0。

双方共同原句：

- [2] Mutnofret：She was a secondary wife of Thutmose I—Queen Ahmose was the chief wife—and the mother of Thutmose II.
- [4] Mutnofret：It is likely that she was also the mother of Thutmose I's other sons, Amenmose, Wadjmose and Ramose.
- [9] Mutnofret：She was a secondary wife of Thutmose I—Queen Ahmose was the chief wife—and the mother of Thutmose II.
- [12] Hatshepsut：Her husband Thutmose II was the son of Thutmose I and a secondary wife named Mutnofret, who carried the title King's daughter and was probably a child of Ahmose I.

仅NoGate保留：

- [6] Mutnofret：found at the Ramesseum; on the colossus of her son; and a statue of her bearing a dedication by Thutmose II was found in Wadjmose's chapel.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_4971.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_4971.json

## 2wiki / dev_8782

Are both directors of films Pavam Pavam Rajakumaran and Loafer (2011 Film) from the same country?

NoGate：Yes, both directors are from India（EM=0.0, F1=0.285714）
NoRelation：Yes（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：肯答解释。
核心均Yes，NoGate加both directors from India造成EM/F1下降；两包均只给电影导演，NoGate多一个无关Ram，未给两导演国籍完整链。

双方共同原句：

- [1] Loafer (2011 film)：Loafer (2011 film) Loafer is a 2011 Oriya film written & directed by Ashok Pati.
- [24] Pavam Pavam Rajakumaran：Pavam Pavam Rajakumaran Pavam Pavam Rajakumaran is a 1990 Malayalam film directed by Kamal and written by Sreenivasan.

仅NoGate保留：

- [31] Ram (director)：Ram (director) Ram is an Indian film director, who works in Tamil cinema.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_8782.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_8782.json

## 2wiki / dev_2810

Who is the paternal grandmother of David Pigot (Cricketer, Born 1929)?

NoGate：Alice Maud Knox（EM=1.0, F1=1.000000）
NoRelation：The paternal grandmother is not established by the provided sources（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：已有链的回答拒答。
两包核心原句同给1929年Pigot父David Sr及1900年Pigot母Alice Maud Knox；NoRelation仍拒答。它删去一份重复父亲句，文档编号也变化，实际回答输入不同，不能当同请求随机输出波动。

双方共同原句：

- [4] David Pigot (cricketer, born 1929)：Pigot was born at Dublin to Meta Violet Blood-Smyth, and her husband, the cricketer David Pigot, Sr..
- [8] David Pigot (cricketer, born 1929)：Pigot was born at Dublin to Meta Violet Blood-Smyth, and her husband, the cricketer David Pigot, Sr..
- [2] David Pigot (cricketer, born 1929)：His great great grandfather was the judge David Richard Pigot, while his grandfather, John Henry Pigot, was the president of the Irish Cricket Union from 1925–1928.
- [18] David Pigot (cricketer, born 1900)：Pigot was born at Dublin to Alice Maud Knox, and her husband, John Henry Pigot, who would serve as president of the Irish Cricket Union from 1925–1928.

仅NoGate保留：

（无）

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_2810.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_2810.json

## 2wiki / dev_9787

Which film has the director died earlier, Who Hesitates Is Lost or Snapshot Of A Crime?

NoGate：Snapshot Of A Crime（EM=1.0, F1=1.000000）
NoRelation：Who Hesitates Is Lost（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：检索失败与无依据作答。
NoGate最终空包，NoRelation收集All Is Lost/A Crime等错误影片及Chabrol日期。NoGate虽命中gold也无最终证据，NoRelation的相反答案同样未完成两导演死亡日期比较。

双方共同原句：

（无）

仅NoGate保留：

（无）

仅NoRelation保留：

- [1] All Is Lost：All Is Lost All Is Lost is a 2013 survival drama film written and directed by J.
- [2] All Is Lost：C.
- [3] All Is Lost：Chandor.
- [6] All Is Lost：""All Is Lost"" is Chandor's second feature film, following his 2011 debut ""Margin Call"".
- [9] A Crime：A Crime A Crime (French title: Un crime) is a 2006 thriller film directed by Manuel Pradal, written by Pradal and Tonino Benacquista, and starring Emmanuelle Béart.
- [20] The Lost People：The Lost People The Lost People is a 1949 British drama film directed by Muriel Box and Bernard Knowles and starring Dennis Price, Mai Zetterling and Richard Attenborough.
- [25] Claude Chabrol：on 12 September 2010 of leukemia.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_9787.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_9787.json

## 2wiki / dev_7167

Where does Jane Williams (Theologian)'s husband work at?

NoGate：Her husband, Rowan Williams, most recently worked as Master of Magdalene College, Cambridge (having previously served as Archbishop of Canterbury at Lambeth Palace)（EM=0.0, F1=0.076923）
NoRelation：He worked as the Archbishop of Canterbury（EM=0.0, F1=0.222222）

AI分类：内容/范围变化；环节：时间与回答对象。
NoGate给Cambridge并夹杂历史职务，NoRelation只答Archbishop of Canterbury；gold是Oxford。双方最终证据均未建立所问时间的工作地点，F1差不能当事实修复。

双方共同原句：

- [3] Jane Williams (theologian)：Williams has been married since July 1981 to Rowan Williams, who was appointed as the 104th Archbishop of Canterbury in 2002.
- [18] Rowan Williams：creation of his title on 8 January and its gazetting on 11 January 2013, he was introduced to the temporal benches of the House of Lords as Baron Williams of Oystermouth on 15 January 2013, sitting as a crossbencher.
- [28] Rowan Williams：In addition, he is president of WaveLength Charity, a UK-wide organisation which gives TVs and radios to isolated and vulnerable people; every Archbishop of Canterbury since the charity's inception in 1939 has actively participated in this role.

仅NoGate保留：

- [24] Rowan Williams：On 5 December 1991, Williams was elected Bishop of Monmouth in the Church in Wales: he was consecrated a bishop on 1 May 1992 at St Asaph Cathedral and enthroned at Newport Cathedral on 14 May.
- [25] Rowan Williams：He continued to serve as Bishop of Monmouth after he was elected to also be the Archbishop of Wales in December 1999, in which capacity he was enthroned again at Newport Cathedral on 26 February 2000.
- [26] Rowan Williams：In 2002, he was
- [34] Rowan Williams：Williams was also patron of the Birmingham-based charity The Feast, from 2010 until his retirement as Archbishop of Canterbury in December 2012.

仅NoRelation保留：

- [5] Jane Williams (theologian)：Following her husband's retirement as Archbishop of Canterbury and his subsequent peerage, Williams is entitled to

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_7167.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_7167.json

## 2wiki / dev_1523

Where was the place of burial of the performer of song Honky-Tonk Man?

NoGate：Hillcrest Memorial Park and Mausoleum in Haughton, east of Bossier City in northwestern Louisiana（EM=0.0, F1=0.235294）
NoRelation：Hillcrest Memorial Park and Mausoleum in Haughton, Louisiana（EM=0.0, F1=0.222222）

AI分类：表述/别名主导；环节：地点详略。
共同句21+26衔接Horton interred与墓地Louisiana；两答案同一墓地，只删去Bossier City等地理附注，F1差是答案范围/长度。

双方共同原句：

- [1] Honky-Tonk Man：Honky-Tonk Man ""Honky-Tonk Man"" is a song co-written and recorded by American country music singer Johnny Horton.
- [21] Johnny Horton：Horton is interred,
- [26] Johnny Horton：with a cemetery bench in his honor, at the Hillcrest Memorial Park and Mausoleum in Haughton, east of Bossier City in northwestern Louisiana.

仅NoGate保留：

（无）

仅NoRelation保留：

- [19] Johnny Horton：The funeral was held in Shreveport on November 8, 1960, officiated by Tillman Franks' younger brother, William Derrel ""Billy"" Franks, a Church of God minister.
- [22] Johnny Horton：Johnny Horton Johnny Horton (born as John LaGale Horton, April 30, 1925 – November 5, 1960) was an American country music, honky tonk and rockabilly singer and musician, during the 1950s and early 1960s, best known for his international hits beginning with the 1959 single ""The Battle of New Orleans"", which was awarded the 1960 Grammy Award for Best Country & Western Recording.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_1523.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_1523.json

## 2wiki / dev_5746

Where was the creator of Junkin' With Val And Dave born?

NoGate：The documents do not provide this information（EM=0.0, F1=0.000000）
NoRelation：Gloucester（EM=1.0, F1=1.000000）

AI分类：内容/范围变化；环节：同名实体混用。
NoRelation选Born in Gloucester句而命中gold；该检索原段明确Dave Bird是1984年生足球运动员，未证明是节目创作者。它改善字面命中，却不是可靠的创作者—出生地链修复。

双方共同原句：

- [3] Junkin' with Val and Dave：The show followed hosts Val Myers and Dave Bird (who was also the show's creator and executive producer) as they traveled throughout the Southeast visiting flea markets and yard sales, each episode based in a different city.
- [9] Junkin' with Val and Dave：The show followed hosts Val Myers and Dave Bird (who was also the show's creator and executive producer) as they traveled throughout the Southeast visiting flea markets and yard sales, each episode based in a different city.

仅NoGate保留：

- [14] Dave Diamond：He was born in Howard, South Dakota in 1936, the son of the owners of a local newspaper, the ""Miner County Pioneer"".

仅NoRelation保留：

- [18] Dave Bird：Born in Gloucester, Bird grew up in Cinderford attending Heywood School and playing for Cinderford Town from the age of 14.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_5746.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_5746.json

## 2wiki / dev_11904

Who is the maternal grandmother of Margaret De Clare?

NoGate：Maud de Prendergast（EM=0.0, F1=0.000000）
NoRelation：Eleanor of Castile（EM=1.0, F1=1.000000）

AI分类：内容/范围变化；环节：同名实体与缺失第二跳。
NoGate沿Baroness Badlesmere—Juliana链，NoRelation换成Countess ofGloucester—Joan ofAcre。后者更接近题目gold人物，但未保留Joan之母Eleanor句，正确答案仍有未证实第二跳。

双方共同原句：

（无）

仅NoGate保留：

- [3] Margaret de Clare, Baroness Badlesmere：Margaret was born at an unrecorded place in either Ireland or England on or about 1 April 1287, the youngest child of Thomas de Clare, Lord of Thomond and Juliana FitzGerald of Offaly, and was a granddaughter of Richard de Clare, Earl of Hertford and Gloucester.
- [22] Juliana FitzGerald, Lady of Thomond：Juliana FitzGerald, Lady of Thomond Juliana FitzMaurice, Lady of Thomond (12 April 1266 - 29 September 1300) was a Norman-Irish noblewoman, the daughter of Maurice FitzGerald, 3rd Lord of Offaly, and the wife of Thomas de Clare, Lord of Thomond, a powerful Anglo-Norman baron in Ireland, who was a younger brother of Gilbert de Clare, 6th Earl of Hertford.
- [28] Thomas de Clare, Lord of Thomond：In February 1275, he married Juliana FitzGerald, the 12-year-old daughter of Maurice FitzGerald, 3rd Lord of Offaly and Maud de Prendergast.

仅NoRelation保留：

- [5] Margaret de Clare：Margaret de Clare Margaret de Clare, Countess of Gloucester, Countess of Cornwall (12 October 1293 – 9 April 1342) was an English noblewoman, heiress, and the second-eldest of the three daughters of Gilbert de Clare, 6th Earl of Hertford and his wife Joan of Acre, making her a granddaughter of King Edward I of England.
- [11] Margaret de Clare：Margaret de Clare Margaret de Clare, Countess of Gloucester, Countess of Cornwall (12 October 1293 – 9 April 1342) was an English noblewoman, heiress, and the second-eldest of the three daughters of Gilbert de Clare, 6th Earl of Hertford and his wife Joan of Acre, making her a granddaughter of King Edward I of England.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_11904.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_11904.json

## 2wiki / dev_10150

Which country John, Duke Of Durazzo's father is from?

NoGate：Italy (the Kingdom of Naples)（EM=0.0, F1=0.857143）
NoRelation：Italy（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：历史国家范围。
共同句Charles II为King ofNaples，NoRelation只答Italy并新增上代亲属。相对带Kingdom ofNaples的NoGate答案，历史国家限定丢失；属于范围退化，不是纯括号冗长度。

双方共同原句：

- [5] John, Duke of Durazzo：John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- [13] Charles II of Naples：Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.

仅NoGate保留：

（无）

仅NoRelation保留：

- [22] Charles II of Naples：He was the son of Charles I of Anjouone of the most powerful European monarchs in the second half of the 13th centuryand Beatrice of Provence.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_10150.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_10150.json

## 2wiki / dev_982

Who is the mother-in-law of Ada Of Scotland?

NoGate：The provided documents do not contain enough information to identify the mother-in-law of Ada of Scotland（EM=0.0, F1=0.117647）
NoRelation：Sophia of Rheineck（EM=1.0, F1=1.000000）

AI分类：内容/范围变化；环节：规划错边与部分修复。
NoGate冻结计划把mother-in-law规划为mother等错误边；NoRelation保留Ada嫁Floris III的新句，但没有Floris III之母Sophia原句。命中标签不等于婆母第二跳已修复。

双方共同原句：

- [3] Ada of Huntingdon：Ada was born in Scotland, the daughter of Henry of Huntingdon (1114–1152) and Ada de Warenne (died ).
- [15] Ada de Warenne：Ada de Warenne Ada de Warenne (or Adeline de Varenne) ( 1120 – 1178) was a Scottish princess, the Anglo-Norman wife of Henry of Scotland, Earl of Northumbria and Earl of Huntingdon.

仅NoGate保留：

- [16] Ada de Warenne：She was the daughter of William de Warenne, 2nd Earl of Surrey by Elizabeth of Vermandois, and a great-granddaughter of Henry I of France.

仅NoRelation保留：

- [2] Ada of Huntingdon：Ada of Huntingdon Ada of Huntingdon ( – after 1206) was a Scottish noblewoman and Countess of Holland by marriage to Floris III, Count of Holland.
- [4] Ada of Huntingdon：Henry was the son of King David I of Scotland and Maud, Countess of Huntingdon, and Ada's siblings include the Scottish kings Malcolm IV, William the Lion, and David of Scotland, Earl of Huntingdon.
- [17] Ada de Warenne：She became mother to two Kings of Scots, Malcolm the Maiden and William the Lion.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_982.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_982.json

## 2wiki / dev_10133

Who is Mary Of Bourbon's paternal grandfather?

NoGate：François de Bourbon, Count of Vendôme（EM=0.0, F1=0.600000）
NoRelation：Francis (François) de Bourbon, Count of Vendôme（EM=0.0, F1=0.727273）

AI分类：表述/别名主导；环节：人名别称。
共同原句Mary父Charles，Charles父Francis；François与Francis(François)指同一核心祖父，F1差由加入英文别称导致。

双方共同原句：

- [1] Mary of Bourbon：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René, Duke of Alençon.
- [20] Charles, Duke of Vendôme：Charles was born at the Château de Vendôme, eldest son of Francis de Bourbon, Count of Vendôme and Marie of Luxembourg.
- [27] Charles, Duke of Vendôme：Charles was born at the Château de Vendôme, eldest son of Francis de Bourbon, Count of Vendôme and Marie of Luxembourg.

仅NoGate保留：

- [11] Mary of Bourbon：Mary of Bourbon Mary of Bourbon or Marie de Bourbon (29 October 1515 – 28 September 1538) was a daughter of Charles, Duke of Vendôme and Françoise d'Alençon, daughter of René,

仅NoRelation保留：

- [18] Charles, Duke of Vendôme：Charles, Duke of Vendôme Charles de Bourbon (2 June 1489 – 25 March 1537) was a French ""prince du sang"" and military commander at the court of Francis I of France.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_10133.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_10133.json

## 2wiki / dev_154

Do Alice Mary Dowd and Richard N. Palmer have the same nationality?

NoGate：Yes, Alice Mary Dowd and Richard N. Palmer have the same nationality; both are American（EM=0.0, F1=0.133333）
NoRelation：Yes, they have the same nationality (American)（EM=0.0, F1=0.285714）

AI分类：表述/别名主导；环节：表述与实体消歧。
核心均Yes/同为American，NoRelation较短而F1更高；其证据换为正确Richard N.Palmer，NoGate误用Alice Palmer，实际实体改善未被EM反映。出生美国仍不自动等于国籍证明。

双方共同原句：

- [5] Alice Mary Dowd：Alice Mary Dowd Alice Mary Dowd (December 16, 1855 – July 2, 1943) was an American educator and author.

仅NoGate保留：

- [9] Alice Palmer (politician)：Palmer (, born June 20, 1939) is an American educator and politician, a former Democratic member of the Illinois Senate.

仅NoRelation保留：

- [25] Richard N. Palmer：Palmer (born May 27, 1950) is an Associate Justice of the Connecticut Supreme Court.
- [26] Richard N. Palmer：Palmer was born in Hartford, Connecticut.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_154.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_154.json

## 2wiki / dev_11556

When did Sporus's wife die?

NoGate：There is no record of Sporus having a wife, so no such death date exists; Sporus himself died in 69 AD（EM=0.0, F1=0.000000）
NoRelation：The question rests on a false premise: Sporus had no wife. Sporus was a young man whom Nero married as a replacement for Poppaea Sabina; Sporus served as Nero's "wife," not as a husband. Poppaea Sabina, Nero's wife, died in 65, but she was not Sporus's wife. Therefore, there is no death date for a wife of Sporus（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：前提范围与拒答。
两者都拒绝wife前提，NoRelation增加Nero/Poppaea角色说明；共同证据并未给gold的9June68，不能按同为0将其称为相同事实链或已纠正标签。

双方共同原句：

- [6] Sporus：Nero's wife, Poppaea Sabina, died in 65, supposedly kicked to death by Nero.

仅NoGate保留：

- [21] Poppaea Sabina：Poppaea Sabina Poppaea Sabina (AD 30 – AD 65)—known as Poppaea Sabina the Younger (to differentiate her from her mother) and, after AD 63, as Poppaea Augusta Sabina—was a Roman Empress as the second wife of the Emperor Nero.

仅NoRelation保留：

- [7] Sporus：In the beginning of 66, Nero married Statilia Messalina.
- [9] Sporus：resemblance to Sabina and that Nero called Sporus by her name.
- [13] Sporus：It was to him, and not to his wife Messalina, that Nero turned as he began

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_11556.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_11556.json

## 2wiki / dev_8229

Where was the place of burial of John De Ferrers, 1St Baron Ferrers Of Chartley's father?

NoGate：Merevale Abbey, Warwickshire（EM=0.0, F1=0.000000）
NoRelation：The documents do not provide information about the place of burial of John de Ferrers, 1st Baron Ferrers of Chartley's father（EM=0.0, F1=0.000000）

AI分类：内容/范围变化；环节：父系链与拒答。
NoGate找到正确父Robert6thEarl但buried at句在语料截断，给Merevale仍缺地名原句；NoRelation转入后代John3rd材料并拒答，链对象变化未被同为0分体现。

双方共同原句：

- [11] Robert de Ferrers, 2nd Baron Ferrers of Chartley：Robert de Ferrers, 2nd Baron Ferrers of Chartley Robert de Ferrers, 2nd Baron Ferrers of Chartley (Chartley, Staffordshire, 25 March 1309 – 28 August 1350), was the son of John de Ferrers, 1st Baron Ferrers of Chartley and Hawise de Muscegros, a daughter of Robert de Muscegros.
- [12] Robert de Ferrers, 2nd Baron Ferrers of Chartley：He inherited the title Baron Ferrers of Chartley upon his father's death from poisoning in Gascony in 1324 and was summoned to parliament on 25 February 1342.

仅NoGate保留：

- [17] Robert de Ferrers, 6th Earl of Derby：The couple had two children: John born at Cardiff, Wales 20 June 1271 (who later became 1st Baron Ferrers of Chartley), and Eleanor, wife of Robert Fitz Walter, Knt., 1st Lord Fitz Walter.
- [18] Robert de Ferrers, 6th Earl of Derby：Sir Robert de Ferrers, sometime Earl of Derby, died shortly before 27 April 1279, and was buried at

仅NoRelation保留：

- [5] John de Ferrers, 3rd Baron Ferrers of Chartley：1331 – 3 April 1367) was the son of Robert de Ferrers, 2nd Baron Ferrers of Chartley
- [7] John de Ferrers, 3rd Baron Ferrers of Chartley：1331 – 3 April 1367) was the son of Robert de Ferrers, 2nd Baron Ferrers of Chartley and a woman named Margaret.

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_8229.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_8229.json

## 2wiki / dev_6711

Which country the director of film !Women Art Revolution is from?

NoGate：The United States（EM=1.0, F1=1.000000）
NoRelation：the United States（EM=1.0, F1=1.000000）

AI分类：表述/别名主导；环节：首字母大小写。
共同原句同时给导演LynnHershmanLeeson及American，只有The/the变化，评分相同合理。

双方共同原句：

- [2] !Women Art Revolution："" !Women Art Revolution !Women Art Revolution is a 2010 documentary film directed by Lynn Hershman Leeson and distributed by Zeitgeist Films.
- [18] Lynn Hershman Leeson：Los Angeles CA Lynn Hershman Leeson Lynn Hershman Leeson (born 1941) is an American artist and filmmaker.
- [33] Lynn Hershman Leeson：Lynn Hershman Leeson Lynn Hershman Leeson (born 1941) is an American artist and filmmaker.

仅NoGate保留：

- [12] !Women Art Revolution：!Women Art Revolution !Women Art Revolution is a 2010 documentary film directed by Lynn Hershman Leeson and distributed by Zeitgeist Films.
- [14] !Women Art Revolution：""!Women Art Revolution"" is a documentary film, created by Lynn Hershman Leeson, to examine the under-recognized world of feminist art.

仅NoRelation保留：

（无）

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_6711.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_6711.json

## 2wiki / dev_5863

What is the place of birth of the performer of song I Believe In Music (Song)?

NoGate：Lubbock, Texas（EM=1.0, F1=1.000000）
NoRelation：Lubbock, Texas, USA（EM=0.0, F1=0.800000）

AI分类：表述/别名主导；环节：地名国家附注。
Lubbock,Texas与加USA的版本是同一地点；双方均未保留直接born in Lubbock句，NoRelation新增的是成长/搬离句，不能当出生关系补齐。

双方共同原句：

- [1] I Believe in Music (song)：I Believe in Music (song) ""I Believe in Music"" is a 1972 song by Gallery, written and originally recorded by Mac Davis.
- [14] I Believe in Music (song)：I Believe in Music (song) ""I Believe in Music"" is a 1972 song by Gallery, written and originally recorded by Mac Davis.

仅NoGate保留：

（无）

仅NoRelation保留：

- [8] I Believe in Music (song)：Mac Davis's original version had been released as a single a year earlier and made a minor dent in the pop charts (US No.
- [24] Mac Davis：I joined Golden Gloves, but didn't do good even in my (own) division."" After he finished high school, Davis moved to Atlanta, Georgia, where his mother lived, to get out of Lubbock.
- [41] Mac Davis：Oh, man, I got beat up so much while I was growing up in Lubbock,"" Davis said in a March 2, 2008, interview with the ""Lubbock

NoGate日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400/records/Relation-D-NoGate/2wiki_dev_5863.json
NoRelation日志：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/norelation_dev400_20261104/norelation_records/records/NoRelation/2wiki_dev_5863.json

