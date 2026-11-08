# HotpotQA/dev_396

- 队列：D_gain_contrast
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答对，保留了直接支持
- 判读信心：high
- 备注：Ernst Heinrich Lindemann条目中明确写孙子Ernst是Bismarck指挥官；D三轮稳定答Bismarck，说明短证据在直接关联完整时有效。
- 可并存标记：

## 问题与标注

问题："Kapitän zur See" Ernst Lindemann was the commander of which one of two battleships built for Nazi Germany's "Kriegsmarine"?

参考答案（仅离线评分/审阅）：["Bismarck"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Tirpitz | 0.0 | 0.000000 | 2 | 11796 |
| A | Bismarck | 1.0 | 1.000000 | 1 | 6526 |
| B | Bismarck | 1.0 | 1.000000 | 4 | 15268 |
| C900 | Bismarck | 1.0 | 1.000000 | 4 | 13045 |
| D | Bismarck | 1.0 | 1.000000 | 1 | 6508 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Bismarck | 1.0 | 1.000000 |
| 1 | Bismarck | 1.0 | 1.000000 |
| 2 | Bismarck | 1.0 | 1.000000 |

## D实际保留证据

状态：sufficient

- E1，Ernst Lindemann，corpus_index=16248234，sentence_id=0：Ernst Lindemann Otto Ernst Lindemann (28 March 1894 – 27 May 1941) was a German ""Kapitän zur See"" (naval captain).
- E2，Ernst Lindemann，corpus_index=16248234，sentence_id=2：Lindemann joined the German Imperial Navy () in 1913, and after his basic military training, served on a number of warships during World War I as a wireless telegraphy officer.
- E3，Ernst Heinrich Lindemann，corpus_index=16329411，sentence_id=1：His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"".

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=16248234

"Ernst Lindemann"
Ernst Lindemann Otto Ernst Lindemann (28 March 1894 – 27 May 1941) was a German ""Kapitän zur See"" (naval captain). He was the only commander of the battleship during its eight months of service in World War II. Lindemann joined the German Imperial Navy () in 1913, and after his basic military training, served on a number of warships during World War I as a wireless telegraphy officer. On board , he participated in Operation Albion in 1917. After World War I, he served in various staff and naval gunnery training positions. One year after the outbreak of World War

### 原文2，corpus_index=6978236

"Ernst Lindemann"
the British Governor and Rear Admiral James Somerville. After Lindemann returned to Germany, he was promoted to commander on 1 October 1936. Between 1936 and 1938, he was an adviser and later head of the ship construction department at the Naval High Command, and at the same time a consultant to and later chief of the Naval Training Department. On 1 April 1938, he was promoted to the rank of ""Kapitän zur See"" (captain at sea). On 30 September 1939, one month after the outbreak of World War II, Lindemann succeeded Captain Heinrich Woldag as commander of the Naval Gunnery

### 原文3，corpus_index=16329411

"Ernst Heinrich Lindemann"
Ernst Heinrich Lindemann Ernst Heinrich Lindemann (25 January 1833 in Kirchlengern – 8 May 1900 in Düsseldorf) was German politician and mayor of Essen, Dortmund and Düsseldorf. His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"". Lindemann was the son of the Theologian Heinrich Lindemann (1805–1861) who was the pastor of Kirchlegern since 1832. Lindemann studied law at the universities in Bonn, Heidelberg and Berlin from 1851 to 1854. He was elected mayor of Essen in December 1858. He held this office nine years from 1859 to 1868. He resigned from office and worked as

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Ernst Heinrich Lindemann", "sentence_index": 0, "annotation_text": "Ernst Heinrich Lindemann (25 January 1833 in Kirchlengern – 8 May 1900 in Düsseldorf) was German politician and mayor of Essen, Dortmund and Düsseldorf."}
- {"title": "German battleship Bismarck", "sentence_index": 0, "annotation_text": null}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Ernst Heinrich Lindemann：His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"".
- Ernst Lindemann：II, he was appointed commander of the battleship ""Bismarck"", at the time the largest warship in commission anywhere in the world and the pride of the ""Kriegsmarine"" (Nazi Germany's navy).
- Ernst Heinrich Lindemann：His oldest son, Georg Heinrich Ernst Lindemann, was the father of the Captain of the battleship ""Bismarck"", Otto Ernst Lindemann.
- German battleship Bismarck："German battleship Bismarck"
- Ernst Lindemann：he would be able to get ""Bismarck"" ready for action before the war was over.
- Ernst Lindemann：Burkard Freiherr von Müllenheim-Rechberg joined ""Bismarck"" as fourth gunnery officer in June 1940, and he would become the highest-ranking officer to survive ""Bismarck""s last battle on 27 May 1941.
- Bismarck-class battleship：Footnotes Citations Bismarck-class battleship The ""Bismarck"" class was a pair of fast battleships built for Nazi Germany's ""Kriegsmarine"" shortly before the outbreak of World War II.
- Ernst Lindemann：The Germans were preparing to scuttle ""Bismarck"" when three torpedoes fired by ""Dorsetshire"" hit the ship's side armour.
- Bismarck-class battleship：Further trials and tests were conducted in the Baltic in March and April; ""Bismarck"" was placed on active status the following month.
- Bismarck-class battleship：Bismarck-class battleship The ""Bismarck"" class was a pair of fast battleships built for Nazi Germany's ""Kriegsmarine"" shortly before the outbreak of World War II.
### Original实际证据

- German battleship Bismarck："German battleship Bismarck"
- Ernst Heinrich Lindemann：His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"".

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_396.json`；SHA256 `4ac5598b95d0a7123456e92c235b7fa9c1cbda151f2d609f68bd936d7fda54da`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_396.json`；SHA256 `2b2d54ddfab6cbe70dbda0ce5a9cebcfc0b0cc204629b2accf72558d9dd468fd`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_396.json`；SHA256 `d0aecd1335441342a5ddf2aacb078814d08bf0a976a9a6dc9bdcd747b4c798b8`。
