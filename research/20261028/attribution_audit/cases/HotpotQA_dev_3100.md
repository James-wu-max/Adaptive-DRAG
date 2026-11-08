# HotpotQA/dev_3100

- 队列：partial_F1_regression
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答案称谓、粒度或别名敏感
- 判读信心：medium
- 备注：film and television industry与entertainment为相关层级/表述，C的entertainment industry有词重合而D完全无词重合；F1下降包含答案粒度，不可等同于行业事实完全改变。
- 可并存标记：granularity

## 问题与标注

问题：Josh Trank and Mike Valerio both work in what industry?

参考答案（仅离线评分/审阅）：["entertainment"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Film and television industry | 0.0 | 0.000000 | 1 | 8775 |
| A | Film industry | 0.0 | 0.000000 | 4 | 14226 |
| B | The film industry | 0.0 | 0.000000 | 4 | 13725 |
| C900 | The entertainment industry | 0.0 | 0.666667 | 3 | 10569 |
| D | The film and television industry | 0.0 | 0.000000 | 1 | 6860 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | The film and television industry | 0.0 | 0.000000 |
| 1 | The film and television industry | 0.0 | 0.000000 |
| 2 | The film and television industry | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Josh Trank，corpus_index=15774346，sentence_id=1：In 2009, Trank edited the independent film ""Big Fan"", starring Patton Oswalt.
- E2，Josh Trank，corpus_index=15774346，sentence_id=3：In 2011, Trank directed his first feature film, ""Chronicle"".
- E3，Mike Valerio，corpus_index=19512710，sentence_id=3：Valerio graduated from Rhode Island College in 1980 and began his career as producer of PM Magazine in Providence, Rhode Island at WJAR-TV.
- E4，Mike Valerio，corpus_index=19512710，sentence_id=4：Valerio has since worked as a writer/ director/ producer & creative executive at companies including NBC, CBS, ABC, Warner Bros., Fox, Disney, Telepictures, and ABC Family.
- E5，Josh Trank，corpus_index=14950434，sentence_id=1：Trank told the ""Los Angeles Times"" in an interview that the reason he left the film was because he wanted to do something original and smaller-scale, due to the amount of online scrutiny he received during the filming of ""Fantastic Four"".
- E6，Josh Trank，corpus_index=14950434，sentence_id=2：As reported in late October 2016, Trank wrote and will direct his original Al Capone biopic, ""Fonzo"", with Tom Hardy set to star.
- E7，Josh Trank，corpus_index=14950434，sentence_id=3：""Fonzo"" is scheduled to be released in 2019.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=15774346

"Josh Trank"
editor. In 2009, Trank edited the independent film ""Big Fan"", starring Patton Oswalt. He was also credited as a co-producer and had a small acting role in the film. In 2011, Trank directed his first feature film, ""Chronicle"". It was released on February 3, 2012 by 20th Century Fox and has grossed over $125 million worldwide. ""Chronicle"", made for a budget of $12 million, was received positively by critics, earning an 85% score on Rotten Tomatoes. With ""Chronicle"" released at the age of 27, Trank became the youngest director to open a film at number one at the US box

### 原文2，corpus_index=19512710

"Mike Valerio"
1994. Carlo's Wake, Valerio's first feature film and was received with critical success. Valerio and Taravella divorced in 2004. Valerio graduated from Rhode Island College in 1980 and began his career as producer of PM Magazine in Providence, Rhode Island at WJAR-TV. Valerio has since worked as a writer/ director/ producer & creative executive at companies including NBC, CBS, ABC, Warner Bros., Fox, Disney, Telepictures, and ABC Family. Mike Valerio died due to heart failure on March 17, 2010. Valerio has held many executive positions at various production and entertainment companies. Mike Valerio Mike Valerio is an award-winning writer, producer,

### 原文3，corpus_index=14950434

"Josh Trank"
project due to issues during production of ""Fantastic Four"", primarily a lack of communication with the film's producers, and that Lucasfilm had decided to pursue another director. Trank told the ""Los Angeles Times"" in an interview that the reason he left the film was because he wanted to do something original and smaller-scale, due to the amount of online scrutiny he received during the filming of ""Fantastic Four"". As reported in late October 2016, Trank wrote and will direct his original Al Capone biopic, ""Fonzo"", with Tom Hardy set to star. ""Fonzo"" is scheduled to be released in 2019. Trank

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Josh Trank", "sentence_index": 0, "annotation_text": "Joshua Benjamin \"Josh\" Trank (born February 19, 1984) is an American film director, screenwriter, and editor."}
- {"title": "Mike Valerio", "sentence_index": 0, "annotation_text": "Mike Valerio is an award-winning writer, producer, director, and executive in the entertainment industry for over 20 years."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Josh Trank："Josh Trank"
editor. In 2009, Trank edited the independent film ""Big Fan"", starring Patton Oswalt. He was also credited as a co-producer and had a small acting role in the film. In 2011, Trank directed his first feature film, ""Chronicle"". It was released on February 3, 2012 by 20th Century Fox and has grossed over $125 million worldwide. ""Chronicle"", made for a budget of $12 million, was received positively by critics, earning an 85% score on Rotten Tomatoes. With ""Chronicle"" released at the age of 27, Trank became the youngest director to open a film at number one at the US box
- Mike Valerio：Valerio has held many executive positions at various production and entertainment companies.
- Joe Escalante：Joe Escalante Joseph Patrick ""Joe"" Escalante (born January 30, 1963) is an American musician, record label owner, radio host, film and music video director, and amateur matador, as well as a former television executive and entertainment lawyer.
- Mike McCoy (filmmaker)：Before entering the entertainment industry, McCoy worked as a professional motorcycle racer and stunt man.
### Original实际证据

- Josh Trank："Josh Trank"
editor. In 2009, Trank edited the independent film ""Big Fan"", starring Patton Oswalt. He was also credited as a co-producer and had a small acting role in the film. In 2011, Trank directed his first feature film, ""Chronicle"". It was released on February 3, 2012 by 20th Century Fox and has grossed over $125 million worldwide. ""Chronicle"", made for a budget of $12 million, was received positively by critics, earning an 85% score on Rotten Tomatoes. With ""Chronicle"" released at the age of 27, Trank became the youngest director to open a film at number one at the US box
- Mike Valerio：Valerio has held many executive positions at various production and entertainment companies.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_3100.json`；SHA256 `974fc4ee24b92c87c95b7c70480d5eef4e8c1b9a178e96585bdf491ee17bebe3`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_3100.json`；SHA256 `012b31cf7548048f3c6b42a218caa4e5c4c978f5d77deb31fba97dd5ebc39486`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_3100.json`；SHA256 `a7b538c262a6bb31e5e6d0de2f8d93178fc773851397b442004994929ca55c36`。
