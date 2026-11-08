# TriviaQA/dev_5688

问题：Who, in 1989, replaced Robin Day as presenter of BBC TV's Question Time?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 核心关系明确闭合 | 核心关系明确闭合 | True | Peter Sissons |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | David Dimbleby |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Robin Day→1989退出主持 | 核心 | 原句明确支持。 E1 [Question Time (TV programme)] His last programme as presenter on 12 July 1989 was broadcast from Paris, and Day was allowed to choose his own guests. E2 [Question Time (TV programme)] Veteran newsman Sir Robin Day was the programme's first chairman, presenting it for nearly 10 years until June 1989. | 原句明确支持。 E1 [Question Time (TV programme)] His last programme as presenter on 12 July 1989 was broadcast from Paris, and Day was allowed to choose his own guests. E2 [Question Time (TV programme)] Veteran newsman Sir Robin Day was the programme's first chairman, presenting it for nearly 10 years until June 1989. | 直接年份/退出信息。 |
| R2 Robin Day之后→Peter Sissons接任 | 核心 | 原句明确支持。 E4 [Question Time (TV programme)] After Day retired, Peter Sissons took over and continued until 1993. | 保留包未建立。 无可引用的保留句。 | D只给Dimbleby在1994接替Peter，不能直接证明Peter紧接Day。 |

## C900全部实际保留句

- E1；Question Time (TV programme)；corpus_index=10657959，sentence_id=1：His last programme as presenter on 12 July 1989 was broadcast from Paris, and Day was allowed to choose his own guests.
- E2；Question Time (TV programme)；corpus_index=10657958，sentence_id=3：Veteran newsman Sir Robin Day was the programme's first chairman, presenting it for nearly 10 years until June 1989.
- E3；Question Time (TV programme)；corpus_index=10657958，sentence_id=5：His famous catchphrase when he had introduced the panel was: ""There they are, and here we go."" The programme was mainly filmed at the Greenwood Theatre in London on
- E4；Question Time (TV programme)；corpus_index=10657959，sentence_id=2：After Day retired, Peter Sissons took over and continued until 1993.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_5688.json`。

## D全部实际保留句

- E1；Question Time (TV programme)；corpus_index=10657959，sentence_id=1：His last programme as presenter on 12 July 1989 was broadcast from Paris, and Day was allowed to choose his own guests.
- E2；Question Time (TV programme)；corpus_index=10657958，sentence_id=3：Veteran newsman Sir Robin Day was the programme's first chairman, presenting it for nearly 10 years until June 1989.
- E3；Question Time (TV programme)；corpus_index=10657958，sentence_id=5：His famous catchphrase when he had introduced the panel was: ""There they are, and here we go."" The programme was mainly filmed at the Greenwood Theatre in London on
- E4；Question Time (TV programme)；corpus_index=10657960，sentence_id=2：David Dimbleby was chosen to succeed Peter Sissons as the programme’s presenter in 1994, after the BBC decided to hold two pilot show auditions between Dimbleby and Jeremy Paxman with two different audiences and two different panels.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_5688.json`。

