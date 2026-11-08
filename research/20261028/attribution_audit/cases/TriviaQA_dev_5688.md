# TriviaQA/dev_5688

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：取回原文有关键句，选句遗漏
- 判读信心：high
- 备注：已取回原文明确After Day retired, Peter Sissons took over，但未选入包；选择了Dimbleby在1994接替Sissons的句子，最后回答错到下一任主持人。仅4句，非900预算删除。
- 可并存标记：direct_link_omitted, wrong_temporal_relation

## 问题与标注

问题：Who, in 1989, replaced Robin Day as presenter of BBC TV's Question Time?

参考答案（仅离线评分/审阅）：["Peter Sissons"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Peter Sissons | 1.0 | 1.000000 | 1 | 7970 |
| A | Peter Sissons | 1.0 | 1.000000 | 1 | 4566 |
| B | Peter Sissons | 1.0 | 1.000000 | 4 | 14172 |
| C900 | Peter Sissons | 1.0 | 1.000000 | 1 | 5241 |
| D | David Dimbleby | 0.0 | 0.000000 | 1 | 6510 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | David Dimbleby | 0.0 | 0.000000 |
| 1 | David Dimbleby | 0.0 | 0.000000 |
| 2 | David Dimbleby | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Question Time (TV programme)，corpus_index=10657959，sentence_id=1：His last programme as presenter on 12 July 1989 was broadcast from Paris, and Day was allowed to choose his own guests.
- E2，Question Time (TV programme)，corpus_index=10657958，sentence_id=3：Veteran newsman Sir Robin Day was the programme's first chairman, presenting it for nearly 10 years until June 1989.
- E3，Question Time (TV programme)，corpus_index=10657958，sentence_id=5：His famous catchphrase when he had introduced the panel was: ""There they are, and here we go."" The programme was mainly filmed at the Greenwood Theatre in London on
- E4，Question Time (TV programme)，corpus_index=10657960，sentence_id=2：David Dimbleby was chosen to succeed Peter Sissons as the programme’s presenter in 1994, after the BBC decided to hold two pilot show auditions between Dimbleby and Jeremy Paxman with two different audiences and two different panels.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=10657959

"Question Time (TV programme)"
the south side of London Bridge. His last programme as presenter on 12 July 1989 was broadcast from Paris, and Day was allowed to choose his own guests. After Day retired, Peter Sissons took over and continued until 1993. After Day's departure the BBC decided to widen the programme's appeal by moving it around the country. The programme also changed its London location from the Greenwood Theatre to the Barbican Centre. Sissons' tenure as ""Question Time"" chairman included three different editors. There were several problems during filming, including a bomb scare during a live recording, which resulted in the programme

### 原文2，corpus_index=10657958

"Question Time (TV programme)"
as single guests and fielding questions from the audience. The theme music was originally written by Stanley Meyers. A re-arranged this theme for Mcasso was created by Ben Foster and the current arrangement is by Mike Connaris. Veteran newsman Sir Robin Day was the programme's first chairman, presenting it for nearly 10 years until June 1989. The programme soon gained popularity under Day's chairmanship, with his quick wit and interrogation skills. His famous catchphrase when he had introduced the panel was: ""There they are, and here we go."" The programme was mainly filmed at the Greenwood Theatre in London on

### 原文3，corpus_index=10657960

"Question Time (TV programme)"
being taken off the air, and the death of an audience member who collapsed while recording. The programme continued to enjoy good ratings during this period, notably on the day of Margaret Thatcher's resignation on 22 November 1990, which featured two different panels over two editions. David Dimbleby was chosen to succeed Peter Sissons as the programme’s presenter in 1994, after the BBC decided to hold two pilot show auditions between Dimbleby and Jeremy Paxman with two different audiences and two different panels. For a brief period under Dimbleby’s chairmanship in the mid-1990s there were a number of variations to

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Question Time (TV programme)：After Day retired, Peter Sissons took over and continued until 1993.
- Peter Sissons："Peter Sissons"
- Question Time (TV programme)：David Dimbleby was chosen to succeed Peter Sissons as the programme’s presenter in 1994, after the BBC decided to hold two pilot show auditions between Dimbleby and Jeremy Paxman with two different audiences and two different panels.
### Original实际证据

- Question Time (TV programme)：After Day retired, Peter Sissons took over and continued until 1993.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_5688.json`；SHA256 `c124f5b88bdc67d141e1a193b08e565c06e68d6d11fbe09179234e71aca1f44b`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_5688.json`；SHA256 `16837257888e7379c0886dbf3496353886b8ead07979bdd675aca33ded9113a9`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_5688.json`；SHA256 `29201766c98364790b3b36c09e4344093b99d9a5cec1b1da6bbb50bf05b00e4e`。
