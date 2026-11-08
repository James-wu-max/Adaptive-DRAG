# TriviaQA/dev_3498

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：答案称谓、粒度或别名敏感
- 判读信心：high
- 备注：The Kingdom of Italy与问题的历史国家指代相容，严格别名列表不含该表述，EM0/F1 2/3。保留原分数，作为实体称谓/别名敏感案例，不计为新的评分规则。
- 可并存标记：alias_or_specific_name

## 问题与标注

问题：All or part of Eritrea, Somaliland, Tientsin, Libya, the Dodecanese Islands, Ethiopia and Albania were ruled by what country in 1942?

参考答案（仅离线评分/审阅）：["Environment of Italy", "Italiën", "Subdivisions of Italy", "Republic of Italy", "ItalY", "ISO 3166-1:IT", "Etymology of Italy", "Itali", "Pollution in Italy", "Administrative divisions of Italy", "Austrian Empire (Italy)", "Italija", "Italie", "Italia", "Italian Republic", "Second Italian Republic", "Italy", "Italio", "Repubblica Italiana", "Itàlia", "The Italian republic"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Italy | 1.0 | 1.000000 | 1 | 9660 |
| A | Kingdom of Italy | 0.0 | 0.666667 | 4 | 14985 |
| B | Italy | 1.0 | 1.000000 | 3 | 11069 |
| C900 | Italy | 1.0 | 1.000000 | 4 | 14310 |
| D | The Kingdom of Italy | 0.0 | 0.666667 | 1 | 8691 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | The Kingdom of Italy | 0.0 | 0.666667 |
| 1 | The Kingdom of Italy | 0.0 | 0.666667 |
| 2 | The Kingdom of Italy | 0.0 | 0.666667 |

## D实际保留证据

状态：sufficient

- E1，Kingdom of Italy，corpus_index=18348421，sentence_id=1：These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin).
- E2，Italian Empire，corpus_index=2632030，sentence_id=2：In Albania, Yugoslavia, the Dodecanese, and other territories still held by the Italians, German military forces successfully attacked their former Italian allies and ended Italy's rule.
- E3，East African Campaign (World War II)，corpus_index=17952802，sentence_id=1：In January 1942, with the final official surrender of the Italians, the British, under American pressure, signed an interim Anglo-Ethiopian Agreement with Selassie, acknowledging Ethiopian sovereignty.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=18348421

"Kingdom of Italy"
end of World War II through colonies, protectorates, military occupations and puppet states. These included Eritrea, Italian Somaliland, Libya, Ethiopia (occupied by Italy from 1936 to 1941), Albania, British Somaliland, Greece (occupied in World War II), Tunisia, Croatia (Italian and German client state in World War II), Kosovo (occupied in World War II), Montenegro (occupied in World War II) and a 46-hectare concession from China in Tientsin (see Italian concession in Tianjin). The Kingdom of Italy was theoretically a constitutional monarchy. Executive power belonged to the monarch, as executed through appointed ministers. Two chambers of parliament restricted the monarch's power—an

### 原文2，corpus_index=2632030

"Italian Empire"
the Allied invasion of Italy, the new Italian government secretly signed an armistice with the Allies. On 8 September, the armistice was made public. In Albania, Yugoslavia, the Dodecanese, and other territories still held by the Italians, German military forces successfully attacked their former Italian allies and ended Italy's rule. During the Dodecanese Campaign, an Allied attempt to take the Dodecanese with the cooperation of the Italian troops ended in total German victory. In China, the Imperial Japanese Army occupied Italy's concession in Tientsin after getting news of the armistice. Later in 1943 the Italian Social Republic formally ceded control

### 原文3，corpus_index=17952802

"East African Campaign (World War II)"
1943, as they were unaware of the agreement when Italy surrendered to the Allies. In January 1942, with the final official surrender of the Italians, the British, under American pressure, signed an interim Anglo-Ethiopian Agreement with Selassie, acknowledging Ethiopian sovereignty. Makonnen Endelkachew was named as Prime Minister and on 19 December 1944, the final Anglo-Ethiopian Agreement was signed. Eritrea was placed under British military administration for the duration and in 1950, it became part of Ethiopia. After 1945, Britain controlled both Somalilands, as protectorates. In November 1949, during the Potsdam Conference, the United Nations granted Italy trusteeship of Italian Somaliland

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Kingdom of Italy："Kingdom of Italy"
- Italian Empire：the Allied invasion of Italy, the new Italian government secretly signed an armistice with the Allies.
- Italian East Africa：In 1949, Italian Somaliland was reconstituted as the Trust Territory of Somaliland, which was administered by Italy from 1950 until its independence in 1960.
- Eritrean War of Independence：In 1936, Italy invaded Ethiopia and declared it part of their colonial empire, which they called Italian East Africa.
- Paris Peace Treaties, 1947：Italy lost Italian Libya and Italian East Africa.
- Albania：After being militarily occupied by Italy from 1939 until 1943, the Kingdom of Albania was a protectorate and a dependency of the Kingdom of Italy governed by Victor Emmanuel III and his government.
- East African Campaign (World War II)：1943, as they were unaware of the agreement when Italy surrendered to the Allies.
- World War II by country：Britain's declaration of war against Italy reinvigorated the Patriot movement and paved the way for the final ousting of the Italians in Ethiopia and in the Horn of Africa.
- World War II in Albania：World War II in Albania In Albania, World War II began with its invasion by Italy in April 1939.
- Ethiopian nationalism：Ethiopia was occupied by Italy after the Second Italo-Abyssinian War, but it was liberated by the Allies during World War II.
- Least of the Great Powers：Italy defeated the Ottoman Empire in 1911–1912.
- Albanian Kingdom (1928–1939)：The kingdom was supported by the fascist regime in Italy, and the two countries maintained close relations until Italy's sudden invasion of the country in 1939.
- Italian protectorate of Albania (1939–1943)：Italian protectorate of Albania (1939–1943) The Italian protectorate of Albania, also known as Greater Albania, existed as a protectorate of the Kingdom of Italy.
- Axis powers：When the Fascist regime of Italy fell, in September 1943 Albania fell under German occupation.
- Italian protectorate of Albania (1939–1943)：Fascist Party, a quasi-statal organization, issued a directive on 16 June 1940, shortly after Italy's declarations of war against Britain and France, that stated that ""The Kingdom of Albania considers itself at war with all nations against which Italy is at war—at present or in the future."" In October 1940, during the Greco-Italian War, Albania served as a staging-area for Italian dictator Benito Mussolini's unsuccessful invasion of Greece.
### Original实际证据

- Kingdom of Italy："Kingdom of Italy"
- Italian Empire：the Allied invasion of Italy, the new Italian government secretly signed an armistice with the Allies.
- Italian East Africa：In 1949, Italian Somaliland was reconstituted as the Trust Territory of Somaliland, which was administered by Italy from 1950 until its independence in 1960.

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_3498.json`；SHA256 `926bdbb61261e612a4540376109ce92edde82296cbc5eb72e126a550d127c9e0`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_3498.json`；SHA256 `825611b4a3ab4048e068d4941f56dee01a5430d97d0714ef567e3b932db40891`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_3498.json`；SHA256 `0c717ae958c97374d4b4b092a7a035ad5329b952c1377baeda3d059ceabc12a1`。
