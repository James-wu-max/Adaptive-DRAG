# 2wiki/dev_6093

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：两片导演名在包中，但双方出生年都缺失，不能用电影1970/1983替代导演1935/1946；次轮答对后最终改Local Hero。
- 可并存标记：sufficiency_gap, moderator_regression, missing_comparison_attribute, duplicate_slots

## 问题与标注

问题：Which film has the director born earlier, Local Hero (Film) or Sex-Business: Made In Pasing?

参考答案（仅离线评分/审阅）：["Sex-Business: Made in Pasing", "Sex-Business: Made In Pasing"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Sex-Business: Made In Pasing | 1.0 | 1.000000 | 1 | 11092 |
| A | Local Hero | 0.0 | 0.000000 | 4 | 16088 |
| B | Sex-Business: Made In Pasing | 1.0 | 1.000000 | 4 | 15824 |
| C900 | Sex-Business: Made in Pasing | 1.0 | 1.000000 | 4 | 15163 |
| D | Local Hero | 0.0 | 0.000000 | 1 | 8501 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Rosa von Praunheim | 0.0 | 0.000000 |
| 1 | Sex-Business: Made In Pasing | 1.0 | 1.000000 |
| 2 | Local Hero | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Sex-Business: Made in Pasing，corpus_index=20172248，sentence_id=0：Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg.
- E2，Local Hero，corpus_index=2209239，sentence_id=0：Local Hero Local Hero is a 1983 Scottish comedy-drama film written and directed by Bill Forsyth and starring Peter Riegert, Denis Lawson, Fulton Mackay, and Burt Lancaster.
- E3，Local Hero，corpus_index=2209239，sentence_id=2：For his work on the film, Forsyth won the 1984 BAFTA Award for Best Direction.
- E4，Sex-Business: Made in Pasing，corpus_index=20172249，sentence_id=1：Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg.
- E5，Sex-Business: Made in Pasing，corpus_index=20172249，sentence_id=3：The film was shot in July 1970 in Pasing, Oberaudorf.
- E6，Sex-Business: Made in Pasing，corpus_index=20172249，sentence_id=5：The film premiered on 3 January 1970 at the Occam Studio für Filmkunst in Munich.
- E7，Sex-Business: Made in Pasing，corpus_index=20172249，sentence_id=7：It received the Filmband in Silber, the second-place prize, for Best Documentary Feature Film at the Deutscher Filmpreis 1970.
- E8，Sex-Business: Made in Pasing，corpus_index=20172249，sentence_id=8：The Münchner Anstalt

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=20172248

"Sex-Business: Made in Pasing"
Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg. It focuses on Alois Brummer, a Bavarian producer of pornographic comedies and sexploitation films. The film was shot in July 1970 in Pasing, Oberaudorf. It had a budget of 30,000 DM. The film premiered on 3 January 1970 at the Occam Studio für Filmkunst in Munich. It was broadcast on ARD on 23 March 1970. It received the Filmband in Silber, the second-place prize, for Best Documentary Feature Film at the Deutscher Filmpreis 1970. The Münchner Anstalt gave the film an

### 原文2，corpus_index=2209239

"Local Hero"
Local Hero Local Hero is a 1983 Scottish comedy-drama film written and directed by Bill Forsyth and starring Peter Riegert, Denis Lawson, Fulton Mackay, and Burt Lancaster. Produced by David Puttnam, the film is about an American oil company representative who is sent to the fictional village of Ferness on the west coast of Scotland to purchase the town and surrounding property for his company. For his work on the film, Forsyth won the 1984 BAFTA Award for Best Direction. ""Mac"" MacIntyre (Peter Riegert) is a typical 1980s hot-shot executive working for Knox Oil and Gas in Houston, Texas. The

### 原文3，corpus_index=20172249

"Sex-Business: Made in Pasing"
honorarium of 40,000 DM. Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg. It focuses on Alois Brummer, a Bavarian producer of pornographic comedies and sexploitation films. The film was shot in July 1970 in Pasing, Oberaudorf. It had a budget of 30,000 DM. The film premiered on 3 January 1970 at the Occam Studio für Filmkunst in Munich. It was broadcast on ARD on 23 March 1970. It received the Filmband in Silber, the second-place prize, for Best Documentary Feature Film at the Deutscher Filmpreis 1970. The Münchner Anstalt

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Local Hero (film)", "sentence_index": 0, "annotation_text": "Local Hero is a 1983 Scottish comedy-drama film written and directed by Bill Forsyth and starring Peter Riegert, Denis Lawson, Fulton Mackay and Burt Lancaster."}
- {"title": "Sex-Business: Made in Pasing", "sentence_index": 1, "annotation_text": "Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg."}
- {"title": "Bill Forsyth", "sentence_index": 0, "annotation_text": "William David \"Bill\" Forsyth (born 29 July 1946) is a Scottish film director and writer known for his films \"Gregory's Girl\" (1981), \"Local Hero\" (1983), and \"Comfort and Joy\" (1984)."}
- {"title": "Hans-Jürgen Syberberg", "sentence_index": 0, "annotation_text": "Hans-Jürgen Syberberg (born 8 December 1935) is a German film director, whose best known film is his lengthy feature ."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Sex-Business: Made in Pasing："Sex-Business: Made in Pasing"
Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg. It focuses on Alois Brummer, a Bavarian producer of pornographic comedies and sexploitation films. The film was shot in July 1970 in Pasing, Oberaudorf. It had a budget of 30,000 DM. The film premiered on 3 January 1970 at the Occam Studio für Filmkunst in Munich. It was broadcast on ARD on 23 March 1970. It received the Filmband in Silber, the second-place prize, for Best Documentary Feature Film at the Deutscher Filmpreis 1970. The Münchner Anstalt gave the film an
### Original实际证据

- Sex-Business: Made in Pasing："Sex-Business: Made in Pasing"
Sex-Business: Made in Pasing Sex-Business: Made in Pasing is a 1970 West German documentary film directed by Hans-Jürgen Syberberg. It focuses on Alois Brummer, a Bavarian producer of pornographic comedies and sexploitation films. The film was shot in July 1970 in Pasing, Oberaudorf. It had a budget of 30,000 DM. The film premiered on 3 January 1970 at the Occam Studio für Filmkunst in Munich. It was broadcast on ARD on 23 March 1970. It received the Filmband in Silber, the second-place prize, for Best Documentary Feature Film at the Deutscher Filmpreis 1970. The Münchner Anstalt gave the film an

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_6093.json`；SHA256 `c717d230b5eb50d8e5d16a7f57bc33a8328da16dd0b675249ef88f7357148c7c`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_6093.json`；SHA256 `ad479cc712115d78304bcbbf6aceed6032fa058cd707bc5577e8ee0ba07af42a`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_6093.json`；SHA256 `acee849f0decd3e9b136c8e99784bb8b096a611a2b9efda63e955eb6e8132ecf`。
