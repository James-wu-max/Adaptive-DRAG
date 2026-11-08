# 2wiki/dev_184

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：前三篇只有Ride Lonesome及Ride(2014)，缺Jesse James Women导演及双方出生日期，仍判充分；重复保留Ride Lonesome开头，首轮甚至回答Ride(2014)。
- 可并存标记：sufficiency_gap, one_sided_comparison, entity_mismatch, duplicate_slots

## 问题与标注

问题：Which film has the director born later, Jesse James' Women or Ride Lonesome?

参考答案（仅离线评分/审阅）：["Ride Lonesome"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Ride Lonesome | 1.0 | 1.000000 | 4 | 16986 |
| A | Jesse James' Women | 0.0 | 0.000000 | 1 | 7191 |
| B | Jesse James' Women | 0.0 | 0.000000 | 4 | 16122 |
| C900 | Jesse James' Women | 0.0 | 0.000000 | 4 | 17340 |
| D | Jesse James' Women | 0.0 | 0.000000 | 1 | 7683 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Ride (2014 film) | 0.0 | 0.400000 |
| 1 | Jesse James' Women | 0.0 | 0.000000 |
| 2 | Jesse James' Women | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Ride Lonesome，corpus_index=17053901，sentence_id=0：Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut.
- E2，Ride Lonesome，corpus_index=4488013，sentence_id=3：Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut.
- E3，Ride (2014 film)，corpus_index=6788238，sentence_id=1：Ride (2014 film) Ride is a 2014 American drama film written and directed by Helen Hunt.
- E4，Ride (2014 film)，corpus_index=6788238，sentence_id=2：The film stars Helen Hunt, Luke Wilson, Brenton Thwaites and Leonor Varela.
- E5，Ride Lonesome，corpus_index=17053901，sentence_id=1：This Eastmancolor film is one of Boetticher's so-called ""Ranown cycle"" of westerns, made with Randolph Scott, executive producer Harry Joe Brown and screenwriter Burt Kennedy, beginning with ""Seven Men from Now"".
- E6，Ride (2014 film)，corpus_index=6788238，sentence_id=0：a director."" On Metacritic, the film has a score of 48 out of 100, based on 16 critics, indicating ""mixed or average reviews"".

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=17053901

"Ride Lonesome"
Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut. This Eastmancolor film is one of Boetticher's so-called ""Ranown cycle"" of westerns, made with Randolph Scott, executive producer Harry Joe Brown and screenwriter Burt Kennedy, beginning with ""Seven Men from Now"". When bounty hunter Ben Brigade (Randolph Scott) finds killer Billy John (James Best) hiding in some rocks along a ridge, he prepares to take Billy to the town of Santa Cruz, where he is wanted for murder. From

### 原文2，corpus_index=4488013

"Ride Lonesome"
artist. The Middleman, solver of exotic problems, tells her that he's seen the first act of the movie 16 times. And, true to form, he is again called away before he can see the end. Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut. This Eastmancolor film is one of Boetticher's so-called ""Ranown cycle"" of westerns, made with Randolph Scott, executive producer Harry Joe Brown and screenwriter Burt Kennedy, beginning with ""Seven Men from Now"". When bounty hunter

### 原文3，corpus_index=6788238

"Ride (2014 film)"
a director."" On Metacritic, the film has a score of 48 out of 100, based on 16 critics, indicating ""mixed or average reviews"". Ride (2014 film) Ride is a 2014 American drama film written and directed by Helen Hunt. The film stars Helen Hunt, Luke Wilson, Brenton Thwaites and Leonor Varela. The film had a limited release in theaters and was released on video on demand beginning on May 1, 2015 by Screen Media Films. A mother travels cross-country to California to be with her son after he decides to drop out of school and become a surfer. On July

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- {"title": "Jesse James' Women", "sentence_index": 0, "annotation_text": "Jesse James' Women is a 1954 American Technicolor Western film starring as well as directed, co-produced and co-written by Don \"Red\" Barry, who portrays Jesse James."}
- {"title": "Ride Lonesome", "sentence_index": 0, "annotation_text": "Ride Lonesome is a 1959 American CinemaScope Western film directed by Budd Boetticher and starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut."}
- {"title": "Don \"Red\" Barry", "sentence_index": 0, "annotation_text": "Donald Barry de Acosta (January 11, 1912 – July 17, 1980), born Donald Barry De Acosta, known as Red Barry, was an American film and television actor."}
- {"title": "Budd Boetticher", "sentence_index": 1, "annotation_text": "Boetticher Jr. (July 29, 1916 – November 29, 2001) was an American film director."}

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Ride Lonesome："Ride Lonesome"
Ride Lonesome Ride Lonesome is a 1959 CinemaScope Western film directed by Budd Boetticher starring Randolph Scott, Karen Steele, Pernell Roberts, Lee Van Cleef, and James Coburn in his film debut. This Eastmancolor film is one of Boetticher's so-called ""Ranown cycle"" of westerns, made with Randolph Scott, executive producer Harry Joe Brown and screenwriter Burt Kennedy, beginning with ""Seven Men from Now"". When bounty hunter Ben Brigade (Randolph Scott) finds killer Billy John (James Best) hiding in some rocks along a ridge, he prepares to take Billy to the town of Santa Cruz, where he is wanted for murder. From
### Original实际证据

- Budd Boetticher："Budd Boetticher"
Budd Boetticher Oscar ""Budd"" Boetticher Jr. ( ; July 29, 1916 – November 29, 2001) was an American film director. He was famous for the series of low-budget Westerns he made in the late 1950s starring Randolph Scott. Boetticher was born in Chicago. His mother died in childbirth and his father was killed in an accident shortly afterwards. He was adopted by a wealthy couple Oscar Boetticher, Sr. (1867–1953) and Georgia Naas Boetticher (1888–1955) and was raised in Evansville, Indiana along with his younger brother Henry Edward Boetticher (1924–2004). He attended Culver Military Academy where he became friends with Hal

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/2wiki_dev_184.json`；SHA256 `9ed5d4fd2a2f638243ce518687a5304c2c04d70fed017d754e4d0b42e77c90f0`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_184.json`；SHA256 `26f3278503262cb284a745e6b04daf3db3dde821e901a19e99c22449c2a60a7e`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_184.json`；SHA256 `0e292e11bdaff63658e6a717c9f1dd2055383213fa15703e5082bfcafd3f27d0`。
