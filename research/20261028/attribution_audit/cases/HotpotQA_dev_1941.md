# HotpotQA/dev_1941

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：Top20有Benny Binion Lester Ben Binion的直接姓名句，实际前三篇选到另一段Benny生活/子女文字，缺Lester；保留Jack是Benny之子两次，最后将Benny猜成Benjamin。
- 可并存标记：sufficiency_gap, ranked_passage_gap, duplicate_slots

## 问题与标注

问题：What is the first name of Jack Benny Binion's father?

参考答案（仅离线评分/审阅）：["Lester"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Lester | 1.0 | 1.000000 | 1 | 8078 |
| A | Benny | 0.0 | 0.000000 | 3 | 8587 |
| B | Benjamin | 0.0 | 0.000000 | 1 | 4663 |
| C900 | Benjamin | 0.0 | 0.000000 | 1 | 7392 |
| D | Benjamin | 0.0 | 0.000000 | 1 | 5727 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Benny | 0.0 | 0.000000 |
| 1 | Benny | 0.0 | 0.000000 |
| 2 | Benjamin | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Jack Binion，corpus_index=5425532，sentence_id=1：Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada.
- E2，Jack Binion，corpus_index=4005911，sentence_id=4：Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada.
- E3，Benny Binion，corpus_index=18336047，sentence_id=4：Binion and his wife, Teddy Jane, had five children: two sons, Jack and Ted, and three daughters, Barbara, Brenda and Becky.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=5425532

"Jack Binion"
Jack Binion Jack Benny Binion (born February 21, 1937 in Dallas, Texas) is an American businessman. Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada. Binion became president of the Horseshoe in 1963 at the age of 26. His fame grew following his 1970 hosting of the first World Series of Poker at the Horseshoe which became the largest set of poker tournaments in the world. Privately held, Binion's Horseshoe became renowned as one of Nevada's most successful casino operations. In 1998, following a

### 原文2，corpus_index=4005911

"Jack Binion"
2006, Binion became chairman of Wynn International. His responsibilities included opening the Wynn Macau. He has since resigned the position but has remained with Wynn Resorts in a consulting role. Jack Binion Jack Benny Binion (born February 21, 1937 in Dallas, Texas) is an American businessman. Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada. Binion became president of the Horseshoe in 1963 at the age of 26. His fame grew following his 1970 hosting of the first World Series of Poker at the

### 原文3，corpus_index=18336047

"Benny Binion"
styled himself a cowboy throughout his life. He almost never wore a necktie, and used gold coins as buttons on his cowboy shirts. Despite being technically barred from owning guns, he carried at least one pistol all his life, and kept a sawed-off shotgun close by. His office was a booth in the downstairs restaurant, and he knew many of his customers by name. Binion and his wife, Teddy Jane, had five children: two sons, Jack and Ted, and three daughters, Barbara, Brenda and Becky. Jack and Ted took over as president and casino manager, respectively, in 1964. Benny's wife,

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Jack Binion", "sentence_index": 0, "annotation_text": "Jack Benny Binion (born February 21, 1937 in Dallas, Texas) is an American businessman."}
- {"title": "Jack Binion", "sentence_index": 1, "annotation_text": " Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada."}
- {"title": "Benny Binion", "sentence_index": 0, "annotation_text": null}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Jack Binion："Jack Binion"
Jack Binion Jack Benny Binion (born February 21, 1937 in Dallas, Texas) is an American businessman. Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada. Binion became president of the Horseshoe in 1963 at the age of 26. His fame grew following his 1970 hosting of the first World Series of Poker at the Horseshoe which became the largest set of poker tournaments in the world. Privately held, Binion's Horseshoe became renowned as one of Nevada's most successful casino operations. In 1998, following a
- Benny Binion：Benny Binion Lester Ben Binion (November 20, 1904 – December 25, 1989) was an American gambling icon and mob boss.
- Benny Binion：Benny Binion Lester Ben Binion (November 20, 1904 – December 25, 1989) was an American gambling icon and mob boss.
### Original实际证据

- Jack Binion："Jack Binion"
Jack Binion Jack Benny Binion (born February 21, 1937 in Dallas, Texas) is an American businessman. Binion is the son of casino magnate Benny Binion and worked for his father at Binion's Horseshoe, a casino and hotel in Las Vegas, Nevada. Binion became president of the Horseshoe in 1963 at the age of 26. His fame grew following his 1970 hosting of the first World Series of Poker at the Horseshoe which became the largest set of poker tournaments in the world. Privately held, Binion's Horseshoe became renowned as one of Nevada's most successful casino operations. In 1998, following a
- Benny Binion：Benny Binion Lester Ben Binion (November 20, 1904 – December 25, 1989) was an American gambling icon and mob boss.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_1941.json`；SHA256 `2872550d189b8accab8b196e53d2a7b9914d33ebfd6ee73f70d0bf066792d7d6`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_1941.json`；SHA256 `dcd574fa545dafc29f508c8633096acc0996d4af7c2aee87d1e26ce1d12104cb`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_1941.json`；SHA256 `dbb736466116231006bf7c1da61153cbc35d2c4440185858be4f28008ee7df83`。
