# 2wiki/dev_7377

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：全部前三篇是My Brother Jonathan，缺Picture Brides/Phil Rosen及两位导演生日；6句中3句为跨chunk重复，证据仍被判充分。
- 可并存标记：sufficiency_gap, one_sided_comparison, duplicate_slots

## 问题与标注

问题：Which film has the director born first, Picture Brides or My Brother Jonathan?

参考答案（仅离线评分/审阅）：["Picture Brides"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Picture Brides | 1.0 | 1.000000 | 1 | 10032 |
| A | My Brother Jonathan | 0.0 | 0.000000 | 4 | 14637 |
| B | Picture Brides | 1.0 | 1.000000 | 4 | 15285 |
| C900 | My Brother Jonathan | 0.0 | 0.000000 | 4 | 13369 |
| D | My Brother Jonathan | 0.0 | 0.000000 | 1 | 7595 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | William A. Seiter | 0.0 | 0.000000 |
| 1 | My Brother Jonathan | 0.0 | 0.000000 |
| 2 | My Brother Jonathan | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，My Brother Jonathan，corpus_index=10865735，sentence_id=0：My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young.
- E2，My Brother Jonathan，corpus_index=10865735，sentence_id=1：It starred Michael Denison, Dulcie Gray and James Robertson Justice.
- E3，My Brother Jonathan，corpus_index=10865735，sentence_id=2：The story revolves around the life of Jonathan Dakers (Denison), a small town doctor.
- E4，My Brother Jonathan，corpus_index=10865738，sentence_id=2：My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young.
- E5，My Brother Jonathan，corpus_index=10865738，sentence_id=3：It starred Michael Denison, Dulcie Gray and James Robertson Justice.
- E6，My Brother Jonathan，corpus_index=10865738，sentence_id=4：The story revolves around the life of Jonathan Dakers (Denison), a small town doctor.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=10865735

"My Brother Jonathan"
My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young. It starred Michael Denison, Dulcie Gray and James Robertson Justice. The story revolves around the life of Jonathan Dakers (Denison), a small town doctor. He is training to be a surgeon when his father dies. Due to the resulting financial problems, he cannot continue his training. He buys a share in Dr. Hammond's general practice in Wednesford, a poor foundry town. When Dakers notes that many patients have been injured in industrial accidents at the foundry,

### 原文2，corpus_index=10865737

"My Brother Jonathan"
training in a hospital. He becomes infatuated with Edie; however, she begins a relationship with his brother Harold, who is killed in the First World War, leaving Edie pregnant. To save her from shame Jonathan marries her, despite being in love with Rachel Hammond (Gray), the daughter of his medical partner. Soon after giving birth to a son, Edie dies, first telling Jonathan to be happy with Rachel, whom he later marries. The film was a big hit on release, being the third most popular movie at the British box office in 1948. It led to Michael Denison being voted

### 原文3，corpus_index=10865738

"My Brother Jonathan"
the 6th most popular British star. Michael Balcon later claimed the film earned £1,041,000 at the UK box office of which £416,000 went on the entertainment tax, £375,000 went to exhibitors and £57,000 to the distributors, meaning the makers of the film did not recover their costs from the UK release. My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young. It starred Michael Denison, Dulcie Gray and James Robertson Justice. The story revolves around the life of Jonathan Dakers (Denison), a small town doctor. He

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Picture Brides", "sentence_index": 0, "annotation_text": "Picture Brides is a 1933 American Pre-Code adventure film, directed by Phil Rosen."}
- {"title": "My Brother Jonathan", "sentence_index": 0, "annotation_text": "My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young."}
- {"title": "Phil Rosen", "sentence_index": 0, "annotation_text": "Philip E. Rosen( May 8, 1888 – October 22, 1951) was an American film director and cinematographer."}
- {"title": "Harold French", "sentence_index": 0, "annotation_text": "Harold French( 23 April 1897 – 19 October 1997) was an English film director, screenwriter and actor."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- My Brother Jonathan："My Brother Jonathan"
My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young. It starred Michael Denison, Dulcie Gray and James Robertson Justice. The story revolves around the life of Jonathan Dakers (Denison), a small town doctor. He is training to be a surgeon when his father dies. Due to the resulting financial problems, he cannot continue his training. He buys a share in Dr. Hammond's general practice in Wednesford, a poor foundry town. When Dakers notes that many patients have been injured in industrial accidents at the foundry,
### Original实际证据

- My Brother Jonathan："My Brother Jonathan"
My Brother Jonathan My Brother Jonathan is a 1948 British drama film directed by Harold French, adapted from a novel by Francis Brett Young. It starred Michael Denison, Dulcie Gray and James Robertson Justice. The story revolves around the life of Jonathan Dakers (Denison), a small town doctor. He is training to be a surgeon when his father dies. Due to the resulting financial problems, he cannot continue his training. He buys a share in Dr. Hammond's general practice in Wednesford, a poor foundry town. When Dakers notes that many patients have been injured in industrial accidents at the foundry,

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_7377.json`；SHA256 `848a69494d4d90b592f06263b9390f3b3f0a1dc08fb181c96d3e382b184210b4`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_7377.json`；SHA256 `7f2b1be7f1058ac8c503b89a287b6429f38c5d732a66e3e7da23b4f2fce8b20f`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_7377.json`；SHA256 `37423ee4045fccce88b5e00f6f3f164bf5c7e3db3c87634b01c18aae06dcbc78`。
