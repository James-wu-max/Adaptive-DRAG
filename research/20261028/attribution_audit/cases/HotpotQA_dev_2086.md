# HotpotQA/dev_2086

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：Top20有Glen Campbell及CBS 1969–1972的直接句，实际前三篇却是Johnny Cash/Eddy Arnold/Andy Williams的节目；专辑→歌手桥接被绕过，ABC后改NBC。
- 可并存标记：sufficiency_gap, ranked_passage_gap, missing_bridge

## 问题与标注

问题：The album "Mr. 12 String Guitar" features a singer that hosted a variety show from 1969 to 1972 on what newtork?

参考答案（仅离线评分/审阅）：["CBS"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | CBS | 1.0 | 1.000000 | 1 | 11147 |
| A | CBS | 1.0 | 1.000000 | 2 | 10495 |
| B | ABC | 0.0 | 0.000000 | 4 | 16834 |
| C900 | ABC | 0.0 | 0.000000 | 3 | 13805 |
| D | NBC | 0.0 | 0.000000 | 1 | 9367 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | ABC | 0.0 | 0.000000 |
| 1 | ABC | 0.0 | 0.000000 |
| 2 | NBC | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，The Johnny Cash Show (TV series)，corpus_index=6895490，sentence_id=4：The Screen Gems 58-episode series ran from June 7, 1969 to March 31, 1971 on ABC; it was taped at the Ryman Auditorium in Nashville, Tennessee.
- E2，The Eddy Arnold Show，corpus_index=18617332，sentence_id=2：""The Eddy Arnold Show"" debuted on CBS-TV on July 14, 1952 from New York City, as a live 15-minute summer replacement for ""The Perry Como Show"" on Monday, Wednesday, and Friday nights from 7:45–8 pm ET.
- E3，The Johnny Cash Show (TV series)，corpus_index=6895490，sentence_id=3：DVD 1 DVD 2 The Johnny Cash Show (TV series) The Johnny Cash Show is an American television music variety show hosted by Johnny Cash.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=6895490

"The Johnny Cash Show (TV series)"
directed by Michael B. Borofsky, and was produced by Reverse Angle Productions for Sony Pictures Entertainment and Legacy Recordings, Sony Music Entertainment's catalog division. An accompanying CD, featuring selected numbers from the show (some of them not on the DVD set), was also released. DVD 1 DVD 2 The Johnny Cash Show (TV series) The Johnny Cash Show is an American television music variety show hosted by Johnny Cash. The Screen Gems 58-episode series ran from June 7, 1969 to March 31, 1971 on ABC; it was taped at the Ryman Auditorium in Nashville, Tennessee. The show reached No. 17

### 原文2，corpus_index=18617332

"The Eddy Arnold Show"
The Eddy Arnold Show The Eddy Arnold Show is the name of three similar American network television summer variety programs during the 1950s hosted by Eddy Arnold and featuring popular music stars of the day. It was also the name of a radio program starring Arnold. ""The Eddy Arnold Show"" debuted on CBS-TV on July 14, 1952 from New York City, as a live 15-minute summer replacement for ""The Perry Como Show"" on Monday, Wednesday, and Friday nights from 7:45–8 pm ET. Arnold's guitarists Hank Garland and Roy Wiggins (steel guitar) appeared. The program's final broadcast was August 22, 1952.

### 原文3，corpus_index=20707309

"The Andy Williams Show"
The Andy Williams Show The Andy Williams Show was an American television variety show that ran from 1962 to 1971 (alternating during the summer of 1970 with ""Andy Williams Presents Ray Stevens""), and a short-lived run in syndication, beginning in the fall of 1976. It was hosted by crooner Andy Williams. ""The Andy Williams Show"" featured a number of regular performers, including, from time to time: The first series began as a summer replacement on CBS in 1959. The weekly year-round series premiered on NBC in 1962, where it ran until 1967 before being revived from 1969 through 1971. During

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Mr. 12 String Guitar", "sentence_index": 0, "annotation_text": "Mr. 12 String Guitar is an instrumental folk album featuring the 12 string guitar of American singer/guitarist Glen Campbell, released in 1966 (see 1966 in music)."}
- {"title": "Glen Campbell", "sentence_index": 1, "annotation_text": null}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- The Jim Nabors Hour：The Jim Nabors Hour The Jim Nabors Hour is an American variety television series hosted by Jim Nabors that aired on the CBS television network from 1969 to 1971.
- The Andy Williams Show：""The Andy Williams Show"" featured a number of regular performers, including, from time to time: The first series began as a summer replacement on CBS in 1959.
- The Andy Williams Show：""The Andy Williams Show"" featured a number of regular performers, including, from time to time: The first series began as a summer replacement on CBS in 1959.
- The Leslie Uggams Show：""The Glen Campbell Goodtime Hour"" took over the Sunday night slot on CBS starting on , with ""Hee Haw"" taking over Campbell's vacated Wednesday night slot.
- Glen Campbell：He was best known for a series of hit songs in the 1960s and 1970s, and for hosting a music and comedy variety show called ""The Glen Campbell Goodtime Hour"" on CBS television, from January 1969 until June 1972.
- Variety show：In 1970 and 1971, the American TV networks, CBS especially, conducted the so-called ""rural purge"", in which shows that appealed to more rural and older audiences were cancelled as part of a greater focus on appealing to wealthier demographics.
- Musical Chairs (1975 game show)：Musical Chairs (1975 game show) Musical Chairs is an American game show that aired from June 16 to October 31, 1975 on CBS.
- Sports Challenge：Sports Challenge Sports Challenge is a sports-centered game show that aired in weekly syndication from 1971 to 1979, with a separate version that aired briefly on CBS weekends from May 20 to September 9, 1973.
### Original实际证据

- The Jim Nabors Hour：The Jim Nabors Hour The Jim Nabors Hour is an American variety television series hosted by Jim Nabors that aired on the CBS television network from 1969 to 1971.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_2086.json`；SHA256 `fcb20815c3c7fda4ab41846bef2352a57c3ce3bca43c746d2ca56a2e49d35512`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_2086.json`；SHA256 `1363f5efee562225b67a28cb905615a4d21c178b3b04b0295c621f2a8a4253e2`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_2086.json`；SHA256 `1459a3fb64da81770304d8211b90a9715c47f4d2df1533c7ba99ab0b3744f405`。
