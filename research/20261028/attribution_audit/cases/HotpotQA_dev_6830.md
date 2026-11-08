# HotpotQA/dev_6830

- 队列：partial_F1_regression
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：取回原文有关键句，选句遗漏
- 判读信心：high
- 备注：raw前两篇明确生父为Metternich，却选入法定父亲Pyotr Bagration的赌博债务，把卖地产偿债混成外相辞职原因；未补1848革命关系。
- 可并存标记：sufficiency_gap, wrong_entity_attribute, wrong_relation

## 问题与标注

问题：Princess Marie-Clementine Bagration was the illegitimate daughter of the Austrian Empire's Foreign Minister whose resignation was forced by what?

参考答案（仅离线评分/审阅）：["the liberal revolutions of 1848"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | There is no information in the provided documents to answer this question accurately, but based on external knowledge, Prince Klemens von Metternich's resignation was likely due to a scandal involving his daughter's marriage | 0.0 | 0.000000 | 1 | 9385 |
| A | the liberal revolutions of 1848 | 1.0 | 1.000000 | 3 | 10132 |
| B | gambling losses and debts | 0.0 | 0.000000 | 4 | 13588 |
| C900 | The Revolutions of 1848 | 0.0 | 0.857143 | 4 | 14770 |
| D | his heavy gambling debts | 0.0 | 0.000000 | 1 | 5241 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | his heavy gambling debts | 0.0 | 0.000000 |
| 1 | his heavy gambling debts | 0.0 | 0.000000 |
| 2 | his heavy gambling debts | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Pyotr Bagration，corpus_index=9257683，sentence_id=1：Bagration was obliged by the emperor to claim their daughter, Marie-Clementine, as his own and to subsidize thousands of rubles of Catherine's debts.
- E2，Pyotr Bagration，corpus_index=9257683，sentence_id=2：He had a reputation as a heavy gambler, as well, and was forced to sell estates to cover losses that rose as high as 80,000 roubles.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=12370805

"Marie-Clementine Bagration"
Marie-Clementine Bagration Princess Marie-Clementine Bagration () (1810-1829) was the illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration. Marie-Clementine was born on 29 September 1810 in Vienna. By the order and personal involvement of Emperor Alexander I of Russia she was recognized and recorded as the legitimate daughter of General of Russian imperial army Prince Pyotr Bagration who was a husband of Catherine Bagration, and became an official member of the Georgian royal Bagrationi dynasty. Marie-Clementine married Prince Otto von Blome (1795-1884) on 12 July 1828 and had a son Otto Paul Julius Gustav von Blome (1829 -1906).

### 原文2，corpus_index=522865

"Marie-Clementine Bagration"
Marie-Clementine died on 26 May 1829 in Paris. Marie-Clementine Bagration Princess Marie-Clementine Bagration () (1810-1829) was the illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration. Marie-Clementine was born on 29 September 1810 in Vienna. By the order and personal involvement of Emperor Alexander I of Russia she was recognized and recorded as the legitimate daughter of General of Russian imperial army Prince Pyotr Bagration who was a husband of Catherine Bagration, and became an official member of the Georgian royal Bagrationi dynasty. Marie-Clementine married Prince Otto von Blome (1795-1884) on 12 July 1828 and had a son

### 原文3，corpus_index=9257683

"Pyotr Bagration"
an important agent of Russian intelligence and diplomacy. Bagration was obliged by the emperor to claim their daughter, Marie-Clementine, as his own and to subsidize thousands of rubles of Catherine's debts. He had a reputation as a heavy gambler, as well, and was forced to sell estates to cover losses that rose as high as 80,000 roubles. In the wars of 1805 Bagration's achievements appeared even more brilliant. When Napoleon ordered Murat to break an armistice he had just signed with Bagration, the general was able to successfully resist the repeated attacks of forces five times his own numbers under

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Marie-Clementine Bagration", "sentence_index": 0, "annotation_text": "Princess Marie-Clementine Bagration (German: \"Marie-Klementine Bagration\" ) (1810-1829) was illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration."}
- {"title": "Klemens von Metternich", "sentence_index": 0, "annotation_text": "Klemens Wenzel Nepomuk Lothar, Prince von Metternich-Winneburg zu Beilstein (15 May 1773 – 11 June 1859) was a German diplomat and statesman and one of the most important of his era, serving as the Austrian Empire's Foreign Minister from 1809 and Chancellor from 1821 until the liberal revolutions of 1848 forced his resignation."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Marie-Clementine Bagration："Marie-Clementine Bagration"
Marie-Clementine Bagration Princess Marie-Clementine Bagration () (1810-1829) was the illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration. Marie-Clementine was born on 29 September 1810 in Vienna. By the order and personal involvement of Emperor Alexander I of Russia she was recognized and recorded as the legitimate daughter of General of Russian imperial army Prince Pyotr Bagration who was a husband of Catherine Bagration, and became an official member of the Georgian royal Bagrationi dynasty. Marie-Clementine married Prince Otto von Blome (1795-1884) on 12 July 1828 and had a son Otto Paul Julius Gustav von Blome (1829 -1906).
### Original实际证据

- Marie-Clementine Bagration："Marie-Clementine Bagration"
Marie-Clementine Bagration Princess Marie-Clementine Bagration () (1810-1829) was the illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration. Marie-Clementine was born on 29 September 1810 in Vienna. By the order and personal involvement of Emperor Alexander I of Russia she was recognized and recorded as the legitimate daughter of General of Russian imperial army Prince Pyotr Bagration who was a husband of Catherine Bagration, and became an official member of the Georgian royal Bagrationi dynasty. Marie-Clementine married Prince Otto von Blome (1795-1884) on 12 July 1828 and had a son Otto Paul Julius Gustav von Blome (1829 -1906).

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/HotpotQA_dev_6830.json`；SHA256 `7f8a13cd52e5950a5e0f5713d242fd0b09738bccd063400253ae0f81c86457b9`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_6830.json`；SHA256 `ab45ee9773b9746921463cf2742c7829ff859d0c6ac24a7703a5d3ee42ec5e5e`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_6830.json`；SHA256 `d973d7e4f2cd45bff37d247df850bd28ebc59e408504600eb72369b97339285d`。
