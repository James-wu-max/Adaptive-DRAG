# StrategyQA/train_2203

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：保留caracal leap more than / leap higher than后均缺数字，原始片段也可见数值空缺；Sotomayor的2.45m在包中。4轮后仍不充分，前两轮No最终Yes；需区分语料数值缺失与控制早停。
- 可并存标记：moderator_regression, numeric_text_loss

## 问题与标注

问题：Would a caracal be defeated by Javier Sotomayor in a high jump competition?

参考答案（仅离线评分/审阅）：["no"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | No | 1.0 | 1.000000 | 1 | 12328 |
| A | No | 1.0 | 1.000000 | 4 | 15983 |
| B | Yes | 0.0 | 0.000000 | 4 | 16310 |
| C900 | Yes | 0.0 | 0.000000 | 4 | 14889 |
| D | Yes | 0.0 | 0.000000 | 4 | 15974 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 1.0 | 1.000000 |
| 1 | No | 1.0 | 1.000000 |
| 2 | Yes | 0.0 | 0.000000 |

## D实际保留证据

状态：budget_exhausted

- E1，High jump，corpus_index=8623526，sentence_id=3：Javier Sotomayor (Cuba) is the current men's record holder with a jump of set in 1993 – the longest standing record in the history of the men's high jump.
- E2，Caracal，corpus_index=1526220，sentence_id=4：The powerful hind legs allow it to leap more than in the air to catch birds on the wing.
- E3，Caracal，corpus_index=20644292，sentence_id=2：It can leap higher than and catch birds in midair.
- E4，Javier Sotomayor，corpus_index=11074180，sentence_id=0：Javier Sotomayor Javier Sotomayor Sanabria (; born October 13, 1967) is a Cuban former track and field athlete, who specialized in the high jump and is the current world record holder.
- E5，Javier Sotomayor，corpus_index=11074180，sentence_id=1：The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet.
- E6，Javier Sotomayor，corpus_index=11870654，sentence_id=4：He then thrilled the crowd by having the bar raised 10 cm to a new world record of 2.45, but

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=11074180

"Javier Sotomayor"
Javier Sotomayor Javier Sotomayor Sanabria (; born October 13, 1967) is a Cuban former track and field athlete, who specialized in the high jump and is the current world record holder. The 1992 Olympic champion, he was the dominant high jumper of the 1990s; his personal best of 2.45 m (8 ft 1/2 in) makes him the only person ever to have cleared eight feet. He was a two-time gold medallist at the IAAF World Championships in Athletics and also won two silver medals at the competition. At the IAAF World Indoor Championships he won four gold medals between 1989

### 原文2，corpus_index=11870654

"Javier Sotomayor"
fans, as that was the first jump over 8 feet. After setting the record at 2.44 m in July 1989, Sotomayor became inconsistent the following year. He missed much of the 1990 outdoor season after surgery to remove scar tissue in his knee and heel. Competing before an adoring Cuban public at the Pan American Games in Havana on Saturday 10 August 1991, Sotomayor defeated his principal rival, American Hollis Conway, with a jump of 2.35 m (7' 8 1/2""). He then thrilled the crowd by having the bar raised 10 cm to a new world record of 2.45, but

### 原文3，corpus_index=11870650

"Javier Sotomayor"
a prospective basketball player because of his height. At age 14, coaches made him a high jumper. By 19, he was ranked No. 5 in the world. Sotomayor listed his competition weight at 82 kilograms (181 pounds). He is . Sotomayor is engaged to Amaya Gonzalez, sharing private and professional life. Has four sons. One of his sons, Javier Sotomayor García, has also competed in the high jump. Sotomayor was only 14 when he first cleared 2 meters (6' 6 3/4"") and by the end of 1983 he had a best of 2.15 m. He then set the junior world

### 原文4，corpus_index=20644292

Caracal
and lives mainly alone or in pairs. The caracal is a carnivore that typically preys upon small mammals, birds, and rodents. It can leap higher than and catch birds in midair. It stalks its prey until it is within of it, after which it runs it down, the prey being killed by a bite to the throat or to the back of the neck. Breeding takes place throughout the year, with both sexes becoming sexually mature by the time they are a year old. Gestation lasts between two and three months, resulting in a litter of one to six kittens.

### 原文5，corpus_index=8623526

"High jump"
events to feature on the Olympic athletics programme. It is contested at the World Championships in Athletics and IAAF World Indoor Championships, and is a common occurrence at track and field meetings. The high jump was among the first events deemed acceptable for women, having been held at the 1928 Olympic Games. Javier Sotomayor (Cuba) is the current men's record holder with a jump of set in 1993 – the longest standing record in the history of the men's high jump. Stefka Kostadinova (Bulgaria) has held the women's world record at since 1987, also the longest-held record in the event.

### 原文6，corpus_index=8623525

"High jump"
High jump The high jump is a track and field event in which competitors must jump unaided over a horizontal bar placed at measured heights without dislodging it. In its modern most practised format, a bar is placed between two standards with a crash mat for landing. In the modern era, athletes run towards the bar and use the Fosbury Flop method of jumping, leaping head first with their back to the bar. Since ancient times, competitors have introduced increasingly effective techniques to arrive at the current form. The discipline is, alongside the pole vault, one of two vertical clearance

### 原文7，corpus_index=20644292

Caracal
and lives mainly alone or in pairs. The caracal is a carnivore that typically preys upon small mammals, birds, and rodents. It can leap higher than and catch birds in midair. It stalks its prey until it is within of it, after which it runs it down, the prey being killed by a bite to the throat or to the back of the neck. Breeding takes place throughout the year, with both sexes becoming sexually mature by the time they are a year old. Gestation lasts between two and three months, resulting in a litter of one to six kittens.

### 原文8，corpus_index=1526220

Caracal
at least 80% of the diet. Lizards, snakes, and insects are infrequently eaten. They are notorious for attacking livestock, but rarely attack humans. Its speed and agility make it an efficient hunter, able to take down prey two to three times its size. The powerful hind legs allow it to leap more than in the air to catch birds on the wing. It can even twist and change its direction mid-air. It is an adroit climber. It stalks its prey until it is within , following which it can launch into a sprint. While large prey such as antelopes are

### 原文9，corpus_index=18662621

Caracal
these are used to give the killing bite to the prey. The caracal lacks the second upper premolars, and the upper molars are diminutive. The large paws, similar to those of the cheetah, consist of four digits in the hind legs and five in the fore legs. The first digit of the fore leg remains above the ground and features the dewclaw. The claws, sharp and retractable (able to be drawn in), are larger but less curved in the hind legs. The caracal is typically nocturnal (active at night), though some activity may be observed during the day as well.

### 原文10，corpus_index=18662620

Caracal
has a similar build as the caracal's, but is darker and lacks the ear tufts. The sympatric serval can be distinguished from the caracal by the former's lack of ear tufts, white spots behind the ears, spotted coat, longer legs, longer tail, and smaller footprints. The skull of the caracal is high and rounded, featuring large auditory bullae, a well-developed supraoccipital crest normal to the sagittal crest, and a strong lower jaw. The caracal has a total of 30 teeth; the dental formula is . The deciduous dentition is . The striking canines are up to long, heavy, and sharp;

### 原文11，corpus_index=20644292

Caracal
and lives mainly alone or in pairs. The caracal is a carnivore that typically preys upon small mammals, birds, and rodents. It can leap higher than and catch birds in midair. It stalks its prey until it is within of it, after which it runs it down, the prey being killed by a bite to the throat or to the back of the neck. Breeding takes place throughout the year, with both sexes becoming sexually mature by the time they are a year old. Gestation lasts between two and three months, resulting in a litter of one to six kittens.

### 原文12，corpus_index=12917637

"Caracal, Romania"
Caracal, Romania Caracal () is a city in Olt county, Romania, situated in the historic region of Oltenia, on the plains between the lower reaches of the Jiu and Olt rivers. The region's plains are well known for their agricultural specialty in cultivating grains and over the centuries, Caracal has been the trading center for the region's agricultural output. Caracal has a population of approximately 31,000 and is the second largest city in the region. While 19th century historians thought that the name of Caracal is linked to Roman Emperor Caracalla, the current accepted etymology is that city's name is

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- The caracal can leap higher than 12 feet in the air.
- Javier Sotomayor is the current men's high jump record holder with a jump of 2.45 m (8 ft 1⁄4 in).

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_2203.json`；SHA256 `f92cff6b3e8c570939f637f8d215167ec33f51aa3938e7501aa750023b492baf`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_2203.json`；SHA256 `93bf2f12356af875f2224c20decae9291ecfdf542a7bf4ce7b7e9bed4d8e3b69`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_2203.json`；SHA256 `13ed0609dbd31e37e3cc6b6de1704623212b2b7f568dde74477640c4d4c52c66`。
