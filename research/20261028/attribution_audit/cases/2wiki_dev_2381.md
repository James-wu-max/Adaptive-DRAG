# 2wiki/dev_2381

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：Top20含Belgrade 2013，但前三篇和保留包全是Child Eye 2010。少了一侧比较日期，前两轮正确后最终拒答。
- 可并存标记：sufficiency_gap, moderator_regression, ranked_passage_gap, one_sided_comparison, abstention_after_sufficient

## 问题与标注

问题：Which film was released earlier, The Child'S Eye or Belgrade (Film)?

参考答案（仅离线评分/审阅）：["The Child'S Eye", "Child's Eye", "The Child's Eye"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | The Child's Eye | 1.0 | 1.000000 | 1 | 11197 |
| A | The Child's Eye | 1.0 | 1.000000 | 4 | 13687 |
| B | The Child's Eye | 1.0 | 1.000000 | 2 | 8941 |
| C900 | The Child's Eye | 1.0 | 1.000000 | 4 | 12108 |
| D | We cannot determine which film was released earlier | 0.0 | 0.000000 | 1 | 7065 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | The Child's Eye | 1.0 | 1.000000 |
| 1 | The Child's Eye | 1.0 | 1.000000 |
| 2 | We cannot determine which film was released earlier | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，The Child's Eye，corpus_index=19984295，sentence_id=0：The Child's Eye The Child's Eye (Chinese: 童眼) is a 2010 Hong Kong horror film by the Pang brothers.
- E2，The Child's Eye，corpus_index=19984295，sentence_id=4：""The Child's Eye"" premiered on September 4, 2010 at the Venice Film Festival, making it the first 3D Hong Kong horror film.
- E3，The Child's Eye，corpus_index=17753371，sentence_id=2：The film premiered out of competition at the Venice Film Festival on September 4, 2010.
- E4，The Child's Eye，corpus_index=17753371，sentence_id=3：It was released in Hong Kong on October 14, 2010.
- E5，The Child's Eye，corpus_index=17753371，sentence_id=5：The film premiered at number one position on its first week in the Hong Kong box office grossing $572,080.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=19984295

"The Child's Eye"
The Child's Eye The Child's Eye (Chinese: 童眼) is a 2010 Hong Kong horror film by the Pang brothers. The film takes place in 2008 in Bangkok where six find themselves at the Chung Tai Hotel. After Rainie (Rainie Yang) sees a female ghost and Ling (Elanne Kwong) finds a disembodied hand, they find that while at dinner, the three men they came with have disappeared. Rainie leads the girls to find their friends. ""The Child's Eye"" premiered on September 4, 2010 at the Venice Film Festival, making it the first 3D Hong Kong horror film. The film received negative

### 原文2，corpus_index=19140150

"The Child's Eye"
the film a rating of 1.5 out of 5, saying that ""poor acting, the lack of cast cohesiveness and too many plot holes makes this wannabe fright flick one huge disappointment"". The Child's Eye The Child's Eye (Chinese: 童眼) is a 2010 Hong Kong horror film by the Pang brothers. The film takes place in 2008 in Bangkok where six find themselves at the Chung Tai Hotel. After Rainie (Rainie Yang) sees a female ghost and Ling (Elanne Kwong) finds a disembodied hand, they find that while at dinner, the three men they came with have disappeared. Rainie leads the

### 原文3，corpus_index=17753371

"The Child's Eye"
all depends on your own imagination. But I feel lucky that I could try such special role which others may want to try but could never have a chance"". The film premiered out of competition at the Venice Film Festival on September 4, 2010. It was released in Hong Kong on October 14, 2010. Clips to promote the film were shown at Ocean Park in Hong Kong before its release. The film premiered at number one position on its first week in the Hong Kong box office grossing $572,080. The film was also successful in Malaysia where it was the

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "The Child's Eye", "sentence_index": 0, "annotation_text": "The Child's Eye( Chinese: 童眼) is a 2010 Hong Kong horror film by the Pang brothers."}
- {"title": "Belgrade (film)", "sentence_index": 0, "annotation_text": "Belgrade( also known as Belgrade with Boris Malagurski) is a 2013 Serbian documentary film directed by Boris Malagurski about Belgrade, the capital of Serbia."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- The Child's Eye："The Child's Eye"
The Child's Eye The Child's Eye (Chinese: 童眼) is a 2010 Hong Kong horror film by the Pang brothers. The film takes place in 2008 in Bangkok where six find themselves at the Chung Tai Hotel. After Rainie (Rainie Yang) sees a female ghost and Ling (Elanne Kwong) finds a disembodied hand, they find that while at dinner, the three men they came with have disappeared. Rainie leads the girls to find their friends. ""The Child's Eye"" premiered on September 4, 2010 at the Venice Film Festival, making it the first 3D Hong Kong horror film. The film received negative
- Belgrade (film)："Belgrade (film)"
all in English, ""presenting cultural monuments, museums, all the important parts of the Belgrade mosaic, as well as hidden secrets and romantic stories."" Belgrade (film) Belgrade (also known as Belgrade with Boris Malagurski) is a 2013 Serbian documentary film directed by Boris Malagurski about Belgrade, the capital of Serbia. The documentary film had its world premiere on 19 October 2013 at Sava Centar in Belgrade and was aired on Radio Television Serbia on 20 October 2014. As the first feature documentary film about Belgrade, it presents the Serbian capital through the eyes of its inhabitants, presenting the history, culture, food
### Original实际证据

- The Child's Eye："The Child's Eye"
The Child's Eye The Child's Eye (Chinese: 童眼) is a 2010 Hong Kong horror film by the Pang brothers. The film takes place in 2008 in Bangkok where six find themselves at the Chung Tai Hotel. After Rainie (Rainie Yang) sees a female ghost and Ling (Elanne Kwong) finds a disembodied hand, they find that while at dinner, the three men they came with have disappeared. Rainie leads the girls to find their friends. ""The Child's Eye"" premiered on September 4, 2010 at the Venice Film Festival, making it the first 3D Hong Kong horror film. The film received negative

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_2381.json`；SHA256 `e54c919a4ee818ecf42b1305571499b794b97642ec86d175e13dd94a0006dd6c`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_2381.json`；SHA256 `0663ba7620772d80472d07386c610b33aa88ff9eda8844ae6a0834328e0c875d`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_2381.json`；SHA256 `b1419a74226f9acc159af725a42a40f11523572881943ebe96d688b1cd7502d6`。
