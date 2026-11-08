# StrategyQA/train_1952

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：缺少Hilux质量及Mr. Ed为马的事实；Mr. Ed weight查询落到Ed Savitz、Ed Coan和人体体重。3轮后stalled，不能归为判充分过早停止。
- 可并存标记：query_drift, entity_mismatch

## 问题与标注

问题：Can the Toyota Hilux tip the scales against Mr. Ed?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 1 | 11311 |
| A | No | 0.0 | 0.000000 | 4 | 15839 |
| B | No | 0.0 | 0.000000 | 4 | 15785 |
| C900 | Yes | 1.0 | 1.000000 | 4 | 13755 |
| D | No | 0.0 | 0.000000 | 3 | 12970 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 0.0 | 0.000000 |
| 1 | No | 0.0 | 0.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：stalled

- E1，Toyota Hilux，corpus_index=8802989，sentence_id=4：The Hilux has gained a reputation for exceptional sturdiness and reliability during sustained heavy use or even abuse.
- E2，Ed Coan，corpus_index=11703108，sentence_id=1：Coan's best result in a drug tested international competition is 1,035 kg (2,282 lbs) in the 100 kg weight class at the 1994 IPF Senior World Championships.
- E3，Toyota Hilux，corpus_index=11624382，sentence_id=2：According to terrorism analyst Andrew Exum, the Hilux is ""the vehicular equivalent of the AK-47.
- E4，Toyota Hilux，corpus_index=11624382，sentence_id=5：Mark Wallace, the CEO of the Counter Extremism Project said, ""Regrettably, the Toyota Land Cruiser and Hilux have
- E5，Human body weight，corpus_index=6003529，sentence_id=0：Human body weight Human body weight refers to a person's mass or weight.
- E6，Human body weight，corpus_index=6003529，sentence_id=1：Body weight is measured in kilograms, a measure of mass, throughout the world, although in some countries such as the United States it is measured in pounds, or as in the United Kingdom, stones and pounds.
- E7，Human body weight，corpus_index=6003529，sentence_id=2：Most hospitals, even in the United States, now use kilograms for calculations, but use kilograms and pounds together for other purposes.
- E8，Weight plate，corpus_index=20963416，sentence_id=1：Tom Lincir, founder of the Ivanko Barbell Company, has encountered 45-lb plates weighing as little as 38 pounds, or as much as 59 pounds.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=8802989

"Toyota Hilux"
safety features for the Rocco remain unchanged. The facelifted model was introduced in Malaysia as Hilux L-Edition in 2018. In the Philippines, the facelift model was introduced in February 2018. This facelift model is only available as the new top-of-the-line 'Conquest' variant. The Hilux has gained a reputation for exceptional sturdiness and reliability during sustained heavy use or even abuse. This reputation was highlighted in several episodes of the BBC motoring show ""Top Gear"". In series 3, episodes 5 and 6, a 1988 diesel N50 Hilux with on the odometer was subjected to extraordinary abuse including being left on a

### 原文2，corpus_index=11624382

"Toyota Hilux"
years since discontinuation. Due to its durability and reliability, the Toyota Hilux, along with the larger Toyota Land Cruiser, has become popular among militant groups in war-torn regions as a technical. According to terrorism analyst Andrew Exum, the Hilux is ""the vehicular equivalent of the AK-47. It's ubiquitous to insurgent warfare."" U.S. counter-terror officials have inquired with Toyota how the Salafi jihadist extremist group Islamic State of Iraq and the Levant has apparently acquired large numbers of Toyota Hiluxes and Land Cruisers. Mark Wallace, the CEO of the Counter Extremism Project said, ""Regrettably, the Toyota Land Cruiser and Hilux have

### 原文3，corpus_index=19289633

"MDT David"
MDT David The MDT David is an ultra light armored personnel carrier and light Armored Vehicle assembled by MDT Armor Corporation for the Israeli Security Forces. The vehicle is based on Land Rover Defender and Toyota Land Cruiser platforms and replaces the AIL Storm. It is designed to provide protection in low intensity conflict. It is capable of resistance from assault rifle fire, blast from floor and roof, and limited protection against Improvised Explosive Devices. The David has a 4 cylinder, turbocharged inter-cooled diesel engine. It can accommodate 4–6 fully armed people with three doors, roof hatch and 4–6 windows.

### 原文4，corpus_index=14439620

"Ed Savitz"
brought him to a fundraiser near Harrisburg for the Second Mile Foundation, which had recently been established by Penn State Defensive Coordinator Jerry Sandusky. Savitz's former friend claims he is unaware of any communication Savitz ever had with Sandusky. Ed Savitz Edward Isadore ""Ed"" Savitz (also known as Uncle Eddie, Fast Eddie and Dr. Feel Good) (February 22, 1942 – March 27, 1993) was an American businessman, largely an actuary who was arrested for paying thousands of boys and young men for either engaging in anal and oral sex or for giving him their dirty underwear and feces, which he

### 原文5，corpus_index=3134655

"Body mass index"
20% and about 10% have body fat percentage above 30%. BMI is particularly inaccurate for people who are very fit or athletic, as their high muscle mass can classify them in the ""overweight"" category by BMI, even though their body fat percentages frequently fall in the 10–15% category, which is below that of a more sedentary person of average build who has a ""normal"" BMI number. For example, bodybuilder and eight-time Mr. Olympia Ronnie Coleman would be considered morbidly obese based on his BMI of 41.8. Body composition for athletes is often better calculated using measures of body fat, as

### 原文6，corpus_index=20963416

"Weight plate"
much as 50). Tom Lincir, founder of the Ivanko Barbell Company, has encountered 45-lb plates weighing as little as 38 pounds, or as much as 59 pounds. Plates can be weighed, and the equipment marked (using a paint pen or other permanent marker) with the true weight. Calibrated plates are available from high-end manufacturers; many advertise these plates as being accurate to within of marked weight, which is the tolerance mandated by the International Weightlifting Federation for plates used in competition. Olympic plates may come in the form of bumper plates, which are made of resilient rubber. These are used

### 原文7，corpus_index=6003529

"Human body weight"
Human body weight Human body weight refers to a person's mass or weight. Body weight is measured in kilograms, a measure of mass, throughout the world, although in some countries such as the United States it is measured in pounds, or as in the United Kingdom, stones and pounds. Most hospitals, even in the United States, now use kilograms for calculations, but use kilograms and pounds together for other purposes. Strictly speaking, body weight is the measurement of weight without items located on the person. Practically though, body weight may be measured with clothes on, but without shoes or heavy

### 原文8，corpus_index=20963416

"Weight plate"
much as 50). Tom Lincir, founder of the Ivanko Barbell Company, has encountered 45-lb plates weighing as little as 38 pounds, or as much as 59 pounds. Plates can be weighed, and the equipment marked (using a paint pen or other permanent marker) with the true weight. Calibrated plates are available from high-end manufacturers; many advertise these plates as being accurate to within of marked weight, which is the tolerance mandated by the International Weightlifting Federation for plates used in competition. Olympic plates may come in the form of bumper plates, which are made of resilient rubber. These are used

### 原文9，corpus_index=11703108

"Ed Coan"
the heaviest weight class. Coan's best result in a drug tested international competition is 1,035 kg (2,282 lbs) in the 100 kg weight class at the 1994 IPF Senior World Championships. establishing a new world record at the time. Even though serving a lifetime ban from the IPF for doping, today Coan is among some people still acknowledged and regarded a legend in the world of powerlifting and spends much of his time mentoring young lifters coming into the sport. Coan's best single ply lifts: Total: 2504 lbs (1135.79 kg) His best competition lifts as a 220 lb lifter: Squat

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- The current generation of Toyota Hilux weighs at least 4,310 lbs
- Mr. Ed was portrayed by an adult horse
- The average adult horse weighs up to 2,000 lbs

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1952.json`；SHA256 `38dfea9307241a59a680dbbd0869861b7b3177b363bbb6a67329cea13fecf2c9`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1952.json`；SHA256 `c7584ab613a93db298d6d9c5226613e6469d34b9066de2f901b2a546267f35fa`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1952.json`；SHA256 `73caba2f108c603f94803bf4293b0ad80835b74663361aa39d97e7ea6065579d`。
