# 2wiki/dev_9412

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：初始取回Another Woman而非One Woman to Another，第二轮仅补BaadAsssss/Isaac并混入Baadasssss!；两位导演生日均未在包中，前两轮正确最后改错。
- 可并存标记：sufficiency_gap, moderator_regression, one_sided_comparison, entity_mismatch

## 问题与标注

问题：Which film whose director is younger, Baadasssss Cinema or One Woman To Another?

参考答案（仅离线评分/审阅）：["BaadAsssss Cinema", "Baadasssss Cinema"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Baadasssss Cinema | 1.0 | 1.000000 | 1 | 10222 |
| A | Baadasssss Cinema | 1.0 | 1.000000 | 4 | 15453 |
| B | Isaac Julien | 0.0 | 0.000000 | 4 | 15670 |
| C900 | We cannot determine which film's director is younger | 0.0 | 0.000000 | 4 | 15343 |
| D | One Woman To Another | 0.0 | 0.000000 | 2 | 8567 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Baadasssss Cinema | 1.0 | 1.000000 |
| 1 | Baadasssss Cinema | 1.0 | 1.000000 |
| 2 | One Woman To Another | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，BaadAsssss Cinema，corpus_index=9169369，sentence_id=0：BaadAsssss Cinema BaadAsssss Cinema is a 2002 TV documentary film, directed by Isaac Julien.
- E2，Baadasssss!，corpus_index=15000037，sentence_id=2：is a 2003 American biopic, written, produced, directed by, and starring Mario Van Peebles.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=5901155

"Another Woman"
Another Woman Another Woman is a 1988 American drama film written and directed by Woody Allen. It stars Gena Rowlands as a philosophy professor who accidentally overhears the private analysis of a stranger, and finds the woman's regrets and despair awaken something personal in her. ""Another Woman"" is viewed favorably by modern film critics. Marion Post is a New York philosophy professor past the age of 50 on a leave of absence to write a new book. Due to construction work in their building, she sublets a furnished flat downtown to have peace and quiet. Her work there is interrupted

### 原文2，corpus_index=1389707

"Another Woman"
critics Robbie Collin and Tim Robey named ""Another Woman"" the director's fourth greatest film, praising its ""remarkably elegant hold on tone"" and lauding Rowlands's performance as one of the finest in any film directed by Allen. Dan Schneider places it among Allen's masterpieces, referring to it as ""the apex of Woody’s vaunted & hailed insights into the feminine."" Another Woman Another Woman is a 1988 American drama film written and directed by Woody Allen. It stars Gena Rowlands as a philosophy professor who accidentally overhears the private analysis of a stranger, and finds the woman's regrets and despair awaken something

### 原文3，corpus_index=8371198

"Women's cinema"
is the first African American woman to write, direct and act in a full-length movie released by a major studio, ""Phat Girlz"" (2006) starring Jimmy Jean-Louis and Mo'Nique. For a much fuller accounting of the larger history of black women filmmakers, see Yvonne Welbon's 62-minute documentary ""Sisters in Cinema"" (2003). The Cameroonian journalist Thérèse Sita-Bella directed a 1963 documentary, ""Tam-Tam à Paris"", and Sarah Maldoror, a French filmmaker of Guadeloupean descent, shot the feature-film ""Sambizanga"" in Angola in 1972. But the first African woman film director to gain international recognition was the Senegalese ethnologist Safi Faye with a film about

### 原文4，corpus_index=9169369

"BaadAsssss Cinema"
BaadAsssss Cinema BaadAsssss Cinema is a 2002 TV documentary film, directed by Isaac Julien. Julien looks at the Blaxploitation era of the 1970s in this hour-long documentary. With archive film clips and interviews, this brief look at a frequently overlooked historical period of filmmaking acts as an introduction rather than a complete record. It features interviews with some of the genre's biggest stars, like Fred Williamson, Pam Grier, and Richard Roundtree. Director Melvin Van Peebles discusses the historical importance of his landmark film ""Sweet Sweetback's Baadasssss Song"". For a contemporary perspective, director Quentin Tarantino offers his spirited commentary, and author/critic

### 原文5，corpus_index=4277461

"Ram (director)"
Ram (director) Ram is an Indian film director, who works in Tamil cinema. After assisting Hindi directors Rajkumar Santoshi and working under Balu Mahendra, he made his directorial debut with ""Kattradhu Thamizh"" (2007), which fetched him strong critical acclaim. His second film ""Thanga Meengal"" (2013) also won critical praise and three National Film Awards. He released his next film Taramani in August 2017 which was critically acclaimed and a box-office hit. His fourth film Peranbu starring Mammootty was premiered at International Film Festival Rotterdam in January 2018. Ram, completed his Bachelor of Arts in American College in Madurai,while he was

### 原文6，corpus_index=15000037

Baadasssss!
Baadasssss! Baadasssss! is a 2003 American biopic, written, produced, directed by, and starring Mario Van Peebles. The film is based on the struggles of Van Peebles' father Melvin Van Peebles (played by Mario himself), as he attempts to film and distribute ""Sweet Sweetback's Baadasssss Song"", a film that was widely credited with showing Hollywood that a viable African-American audience existed, and thus influencing the creation of the Blaxploitation genre. The film also stars Joy Bryant, Nia Long, Ossie Davis, Paul Rodriguez, Rainn Wilson, and Terry Crews. Various people appear as themselves, including Melvin Van Peebles and Bill Cosby. The film

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "BaadAsssss Cinema", "sentence_index": 0, "annotation_text": "BaadAsssss Cinema is a 2002 TV documentary film, directed by Isaac Julien."}
- {"title": "One Woman to Another", "sentence_index": 0, "annotation_text": "One Woman to Another is a lost 1927 American silent comedy film directed by Frank Tuttle and written by J.L. Campbell and George Marion Jr. based upon a play by Frances Nordstrom."}
- {"title": "Isaac Julien", "sentence_index": 0, "annotation_text": "Isaac Julien, CBE( born 21 February 1960) is a British installation artist and filmmaker."}
- {"title": "Frank Tuttle", "sentence_index": 0, "annotation_text": "Frank Wright Tuttle( August 6, 1892 – January 6, 1963) was a Hollywood film director and writer who directed films from 1922(\" The Cradle Buster\") to 1959(\" Island of Lost Women\")."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- BaadAsssss Cinema："BaadAsssss Cinema"
BaadAsssss Cinema BaadAsssss Cinema is a 2002 TV documentary film, directed by Isaac Julien. Julien looks at the Blaxploitation era of the 1970s in this hour-long documentary. With archive film clips and interviews, this brief look at a frequently overlooked historical period of filmmaking acts as an introduction rather than a complete record. It features interviews with some of the genre's biggest stars, like Fred Williamson, Pam Grier, and Richard Roundtree. Director Melvin Van Peebles discusses the historical importance of his landmark film ""Sweet Sweetback's Baadasssss Song"". For a contemporary perspective, director Quentin Tarantino offers his spirited commentary, and author/critic
### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_9412.json`；SHA256 `4e3ed3f7c0c315ec3a23819bc2ab63f9b4406a0f1540d3e2c2fc4956ba2b9c8b`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_9412.json`；SHA256 `55889e1b86d4cfee4b020e8ccee406611313f57271f765140a28d3a7528c5056`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_9412.json`；SHA256 `b976138b4f2f0f9bfa5fcf20240354b76aa993e5c696a18a5b8930be8b371402`。
