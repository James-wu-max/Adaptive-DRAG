# 2wiki/dev_962

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：取回原文有关键句，选句遗漏
- 判读信心：high
- 备注：实际前三篇同时包含An Unreasonable Man 2006与Lay the Favorite 2012；最终4句全部来自后者，漏了2006比较端，回答反而选前者。
- 可并存标记：sufficiency_gap, one_sided_comparison

## 问题与标注

问题：Which film was released more recently, An Unreasonable Man or Lay The Favorite?

参考答案（仅离线评分/审阅）：["Lay The Favorite", "Lay the Favorite"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Lay the Favorite | 1.0 | 1.000000 | 1 | 10842 |
| A | Lay the Favorite | 1.0 | 1.000000 | 4 | 16025 |
| B | An Unreasonable Man | 0.0 | 0.000000 | 4 | 15994 |
| C900 | An Unreasonable Man | 0.0 | 0.000000 | 1 | 7446 |
| D | An Unreasonable Man | 0.0 | 0.000000 | 1 | 7401 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | An Unreasonable Man | 0.0 | 0.000000 |
| 1 | An Unreasonable Man | 0.0 | 0.000000 |
| 2 | An Unreasonable Man | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Lay the Favorite，corpus_index=715115，sentence_id=0：Lay the Favorite Lay the Favorite (promoted as Lay the Favourite in the UK) is a 2012 American comedy-drama film starring Bruce Willis, Rebecca Hall, Catherine Zeta-Jones and Joshua Jackson.
- E2，Lay the Favorite，corpus_index=715115，sentence_id=1：Based on Beth Raymer's memoir of the same title, the film follows a young, free-spirited woman as she journeys through the legal and illegal world of sports gambling.
- E3，Lay the Favorite，corpus_index=715115，sentence_id=2：The film was directed by Stephen Frears.
- E4，Lay the Favorite，corpus_index=715119，sentence_id=7：It was released January 21, 2012.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=715115

"Lay the Favorite"
Lay the Favorite Lay the Favorite (promoted as Lay the Favourite in the UK) is a 2012 American comedy-drama film starring Bruce Willis, Rebecca Hall, Catherine Zeta-Jones and Joshua Jackson. Based on Beth Raymer's memoir of the same title, the film follows a young, free-spirited woman as she journeys through the legal and illegal world of sports gambling. The film was directed by Stephen Frears. Beth is becoming bored with her life in Florida, doing stripteases and lap dances for private customers. Her dad, Jerry, tells her to follow her dream of moving to Las Vegas, where she seeks honest

### 原文2，corpus_index=7551366

"An Unreasonable Man"
An Unreasonable Man An Unreasonable Man is a 2006 documentary film that traces the life and career of political activist Ralph Nader, the founder of modern consumer protection in America and perennial presidential candidate. The film was created to defend Nader and restore his reputation after his controversial role in the 2000 U.S. presidential election. The film presents interviews with current and former members of Nader's Raiders, including Joan Claybrook and Robert Fellmeth, as well as politicians and political analysts such as Phil Donahue, Pat Buchanan, and Eric Alterman. The film takes its name from the George Bernard Shaw quotation,

### 原文3，corpus_index=715119

"Lay the Favorite"
the Feds. Dink and his wife Tulip come to New York to help out Beth and Jeremy. They strong arm Greenberg and he gives them a hot tip on a New Jersey basketball team. The team wins in the last second by one point and everyone clears their gambling debts. The movie is a true story based on Beth Raymer's memoir who in real life goes to college and becomes a writer. Filming began in April 2011 in Las Vegas, Nevada. Shooting also took place in New Orleans, and New York City. It was released January 21, 2012. The film

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "An Unreasonable Man", "sentence_index": 0, "annotation_text": "An Unreasonable Man is a 2006 documentary film that traces the life and career of political activist Ralph Nader, the founder of modern consumer protection in America and perennial presidential candidate."}
- {"title": "Lay the Favorite", "sentence_index": 0, "annotation_text": "Lay the Favorite( promoted as Lay the Favourite in the UK) is a 2012 American comedy- drama film starring Bruce Willis, Rebecca Hall, Catherine Zeta- Jones and Joshua Jackson."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- An Unreasonable Man："An Unreasonable Man"
An Unreasonable Man An Unreasonable Man is a 2006 documentary film that traces the life and career of political activist Ralph Nader, the founder of modern consumer protection in America and perennial presidential candidate. The film was created to defend Nader and restore his reputation after his controversial role in the 2000 U.S. presidential election. The film presents interviews with current and former members of Nader's Raiders, including Joan Claybrook and Robert Fellmeth, as well as politicians and political analysts such as Phil Donahue, Pat Buchanan, and Eric Alterman. The film takes its name from the George Bernard Shaw quotation,
- Lay the Favorite："Lay the Favorite"
Lay the Favorite Lay the Favorite (promoted as Lay the Favourite in the UK) is a 2012 American comedy-drama film starring Bruce Willis, Rebecca Hall, Catherine Zeta-Jones and Joshua Jackson. Based on Beth Raymer's memoir of the same title, the film follows a young, free-spirited woman as she journeys through the legal and illegal world of sports gambling. The film was directed by Stephen Frears. Beth is becoming bored with her life in Florida, doing stripteases and lap dances for private customers. Her dad, Jerry, tells her to follow her dream of moving to Las Vegas, where she seeks honest
### Original实际证据

- An Unreasonable Man："An Unreasonable Man"
An Unreasonable Man An Unreasonable Man is a 2006 documentary film that traces the life and career of political activist Ralph Nader, the founder of modern consumer protection in America and perennial presidential candidate. The film was created to defend Nader and restore his reputation after his controversial role in the 2000 U.S. presidential election. The film presents interviews with current and former members of Nader's Raiders, including Joan Claybrook and Robert Fellmeth, as well as politicians and political analysts such as Phil Donahue, Pat Buchanan, and Eric Alterman. The film takes its name from the George Bernard Shaw quotation,
- Lay the Favorite："Lay the Favorite"
Lay the Favorite Lay the Favorite (promoted as Lay the Favourite in the UK) is a 2012 American comedy-drama film starring Bruce Willis, Rebecca Hall, Catherine Zeta-Jones and Joshua Jackson. Based on Beth Raymer's memoir of the same title, the film follows a young, free-spirited woman as she journeys through the legal and illegal world of sports gambling. The film was directed by Stephen Frears. Beth is becoming bored with her life in Florida, doing stripteases and lap dances for private customers. Her dad, Jerry, tells her to follow her dream of moving to Las Vegas, where she seeks honest

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_962.json`；SHA256 `ec84e89538e4b8f104265e561a54e2e0b9d3e61350264b8a95a2100c64c785d0`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_962.json`；SHA256 `07d838f5274beddf1844c9e82a09b0ca93a53096189f2b16eeeb48b52b51b263`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_962.json`；SHA256 `6624edb6dc7dcc70fe6dd8172b9703c376850f689b45d7f25476a57ec21e84df`。
