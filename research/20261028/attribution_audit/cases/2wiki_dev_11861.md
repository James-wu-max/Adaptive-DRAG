# 2wiki/dev_11861

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：前三篇只有A Day of Fury和Day of the Panther，缺Raiders of Red Gap及双方导演生日；保留剧情替代比较属性，未补证即停止。
- 可并存标记：sufficiency_gap, one_sided_comparison

## 问题与标注

问题：Which film has the director who was born first, Raiders Of Red Gap or A Day Of Fury?

参考答案（仅离线评分/审阅）：["Raiders Of Red Gap", "Raiders of Red Gap"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Raiders Of Red Gap | 1.0 | 1.000000 | 1 | 12789 |
| A | Red Gap | 0.0 | 0.666667 | 2 | 11156 |
| B | A Day of Fury | 0.0 | 0.285714 | 4 | 16155 |
| C900 | Raiders Of Red Gap | 1.0 | 1.000000 | 4 | 17548 |
| D | A Day of Fury | 0.0 | 0.285714 | 1 | 9124 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | A Day Of Fury | 0.0 | 0.285714 |
| 1 | A Day Of Fury | 0.0 | 0.285714 |
| 2 | A Day of Fury | 0.0 | 0.285714 |

## D实际保留证据

状态：sufficient

- E1，A Day of Fury，corpus_index=11200145，sentence_id=0：A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney.
- E2，A Day of Fury，corpus_index=11200145，sentence_id=1：A gunslinger named Jagade happens upon a stranger in trouble on the trail and saves his life.
- E3，A Day of Fury，corpus_index=11200145，sentence_id=2：Jagade immediately regrets it upon learning the man is Alan Burnett, who is now only a U.S.
- E4，A Day of Fury，corpus_index=11200145，sentence_id=3：Marshal but on his way to the town of West End to marry Jagade's former sweetheart that very day.
- E5，A Day of Fury，corpus_index=11200147，sentence_id=6：A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=11200145

"A Day of Fury"
A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney. A gunslinger named Jagade happens upon a stranger in trouble on the trail and saves his life. Jagade immediately regrets it upon learning the man is Alan Burnett, who is now only a U.S. Marshal but on his way to the town of West End to marry Jagade's former sweetheart that very day. Jagade gets to town first and disrupts the proceedings. He taunts the betrothed woman, Sharman Fulton, in public. She was once

### 原文2，corpus_index=11200147

"A Day of Fury"
dancehall costume of old. She is called a harlot in town and kicked out of the Judge's home. A young cowboy, Billy Brand, who admires Jagade shoots the preacher. But he is overcome with remorse when Miss Timmons is humiliated by Jagade and hangs herself. A church bell distracts Jagade during a shootout and Burnett's bullet fatally wounds him. As he dies, Jagade realizes the bell was rung in honor of the preacher he killed. A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock

### 原文3，corpus_index=4586196

"Day of the Panther"
Day of the Panther Day of the Panther and Strike of the Panther are two Australian direct-to-video martial arts action films directed by Brian Trenchard-Smith in 1987 starring Edward Stazak as Jason Blade. The films were shot at the same time and released consecutively. The director described them as a ""martial arts adolescent macho adventure, with as much credibly linked non-stop action as possible"" starring a lead who is ""attractive, has cat-like grace, and, as tends to happen a lot in my movies, gets his shirt off a lot, and has a good set of pectorals."" Jason Blade and Linda

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Raiders of Red Gap", "sentence_index": 0, "annotation_text": "Raiders of Red Gap is a 1943 American Western film directed by Sam Newfield and written by Joseph O'Donnell."}
- {"title": "A Day of Fury", "sentence_index": 0, "annotation_text": "A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney."}
- {"title": "Sam Newfield", "sentence_index": 0, "annotation_text": "Sam Newfield, born Samuel Neufeld,( December 6, 1899- November 10, 1964), also known as Sherman Scott or Peter Stewart, was an American B-movie director, one of the most prolific in American film history —he is credited with directing over 250 feature films in a career which began during the silent era and ended in 1958."}
- {"title": "Harmon Jones", "sentence_index": 0, "annotation_text": "Harmon Clifford Jones( June 3, 1911 – July 10, 1972) was a Canadian- born film editor and director who worked for many years at the 20th Century- Fox studio in Southern California."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- A Day of Fury："A Day of Fury"
A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney. A gunslinger named Jagade happens upon a stranger in trouble on the trail and saves his life. Jagade immediately regrets it upon learning the man is Alan Burnett, who is now only a U.S. Marshal but on his way to the town of West End to marry Jagade's former sweetheart that very day. Jagade gets to town first and disrupts the proceedings. He taunts the betrothed woman, Sharman Fulton, in public. She was once
### Original实际证据

- A Day of Fury："A Day of Fury"
A Day of Fury A Day of Fury is a 1956 Technicolor Western film directed by Harmon Jones starring Dale Robertson, Mara Corday and Jock Mahoney. A gunslinger named Jagade happens upon a stranger in trouble on the trail and saves his life. Jagade immediately regrets it upon learning the man is Alan Burnett, who is now only a U.S. Marshal but on his way to the town of West End to marry Jagade's former sweetheart that very day. Jagade gets to town first and disrupts the proceedings. He taunts the betrothed woman, Sharman Fulton, in public. She was once

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_11861.json`；SHA256 `8c66f280102afa1a573a699255b237fdd6d4f64c77a1b4f53f4cfcfd0695ef93`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_11861.json`；SHA256 `9b36c8e87cc34d7644baa448ebca4801b85a26ece59789defeddff83b29879af`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_11861.json`；SHA256 `0f7831fa6706e96e07116b6787b8ac4c5fca4b371af97f2a7c48364dedde7763`。
