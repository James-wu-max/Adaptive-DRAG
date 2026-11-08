# StrategyQA/train_1413

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：证据可支持答案，但回答读错/改错
- 判读信心：high
- 备注：保留了Wycheproof为最小登记山体及Hillary攀登技术山峰的事实，最终论证却把Aoraki的挑战性转给Wycheproof。第4条查询已写成Hillary would find Mount Wycheproof challenging；末轮反方仍答Yes而裁判No。
- 可并存标记：query_drift, wrong_entity_attribute

## 问题与标注

问题：Would Mount Wycheproof be a breeze for Edmund Hillary?

参考答案（仅离线评分/审阅）：["yes"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Yes | 1.0 | 1.000000 | 1 | 9683 |
| A | No | 0.0 | 0.000000 | 4 | 15204 |
| B | No | 0.0 | 0.000000 | 4 | 14681 |
| C900 | Yes | 1.0 | 1.000000 | 4 | 14149 |
| D | No | 0.0 | 0.000000 | 4 | 14206 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | No | 0.0 | 0.000000 |
| 1 | No | 0.0 | 0.000000 |
| 2 | No | 0.0 | 0.000000 |

## D实际保留证据

状态：budget_exhausted

- E1，Aoraki / Mount Cook，corpus_index=997262，sentence_id=1：Sir Edmund Hillary made his first ascent in January 1948.
- E2，Aoraki / Mount Cook，corpus_index=997262，sentence_id=3：Aoraki / Mount Cook is a technically challenging mountain with a high level of glaciation.
- E3，Aoraki / Mount Cook，corpus_index=997262，sentence_id=4：Its level of difficulty is often underestimated and can change dramatically depending on weather,
- E4，Wycheproof，corpus_index=18718397，sentence_id=2：The name, Wycheproof, originates from an aboriginal word meaning 'grass on a hill', referring to Mount Wycheproof just off the Calder Highway, which is the smallest registered mountain in the world, standing at above sea level or above the surrounding plains.
- E5，Mount Wycheproof，corpus_index=2949531，sentence_id=5：The hill rises to a height of above sea level or only above the surrounding plains, The hill is characterised by a rocky, conical peak, common in the western areas of Victoria.
- E6，Edmund Hillary，corpus_index=10994966，sentence_id=4：The South Ridge of Aoraki / Mount Cook, New Zealand's highest mountain, was renamed Hillary Ridge on 18 August 2011.
- E7，Aoraki/Mount Cook National Park，corpus_index=1008145，sentence_id=3：To climb successfully here requires skill, fitness, patience, and a great respect for the mountains.
- E8，Edmund Hillary，corpus_index=18047561，sentence_id=4：In giving his permission, Hillary insisted that Aoraki / Mount Cook rather than Mount Everest be used as the backdrop.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=10994966

"Edmund Hillary"
walk from Huia to Muriwai on public walking tracks like the old-time Maori could do"". Hillary loved the area, and had his own bach near Anawhata. The track was opened on 11 January 2010, the second anniversary of Hillary's death. Rose Track, descending from Anawhata Road to Whites Beach, is named after the Rose family. The South Ridge of Aoraki / Mount Cook, New Zealand's highest mountain, was renamed Hillary Ridge on 18 August 2011. Hillary and three other climbers were the first party to successfully climb the ridge in 1948. In September 2013 the Government of Nepal proposed naming

### 原文2，corpus_index=18047561

"Edmund Hillary"
civilian award, the Padma Vibhushan, posthumously, in 2008. To mark the 50th anniversary of the first successful ascent of Everest, the Nepalese government conferred honorary citizenship upon Hillary at a special Golden Jubilee celebration in Kathmandu, Nepal. He was the first foreign national to receive that honour. Since 1992, New Zealand's $5 note has featured Hillary's portrait, making him the only living person not a current head of state ever to appear on a New Zealand banknote. In giving his permission, Hillary insisted that Aoraki / Mount Cook rather than Mount Everest be used as the backdrop. Annual ""Reader's Digest""

### 原文3，corpus_index=997262

"Aoraki / Mount Cook"
Thomson, considered at the time ""a marvellous feat unequalled for daring in the annals of the Southern Alps"". Sir Edmund Hillary made his first ascent in January 1948. In February 1948 with Ruth Adams, Harry Ayres and Mick Sullivan, Hillary made the first ascent of the South Ridge to the Low Peak In order to celebrate the life of Hillary the South Ridge was renamed as Hillary Ridge in August 2011. Aoraki / Mount Cook is a technically challenging mountain with a high level of glaciation. Its level of difficulty is often underestimated and can change dramatically depending on weather,

### 原文4，corpus_index=2949530

"Mount Wycheproof"
Mount Wycheproof Mount Wycheproof is a mountain in the small town of Wycheproof, Victoria, Australia, which stands at above the surrounding terrain. The township of Wycheproof is located on the hillside, and a unique geological substance known as Wycheproofite is exclusive to the local area. The township of Wycheproof is located on the hill's south western slopes The settlement was started as early as 1846, but the township was not surveyed until 1875. The name 'Wycheproof' originates from the local Aboriginal language, 'wichi-poorp', meaning 'grass on a hill'. The hill plays a role in the local community, with annual races

### 原文5，corpus_index=18718397

Wycheproof
Wycheproof Wycheproof is a small regional locality in the centre of the Shire of Buloke, in north western Victoria, Australia. As of the , it had a population of 789. The name, Wycheproof, originates from an aboriginal word meaning 'grass on a hill', referring to Mount Wycheproof just off the Calder Highway, which is the smallest registered mountain in the world, standing at above sea level or above the surrounding plains. The economy of Wycheproof is driven mainly by wheat. The railway from Bendigo and Korong Vale reached the area in 1883 and was later extended north. The township was

### 原文6，corpus_index=2949532

"Mount Wycheproof"
relatively rare in Victoria, yet the Wycheproof area is known to have its own unique mineral, known as Wycheproofite. Wycheproofite can be characterised by its pinkish colour and its transparency. Mount Wycheproof Mount Wycheproof is a mountain in the small town of Wycheproof, Victoria, Australia, which stands at above the surrounding terrain. The township of Wycheproof is located on the hillside, and a unique geological substance known as Wycheproofite is exclusive to the local area. The township of Wycheproof is located on the hill's south western slopes The settlement was started as early as 1846, but the township was not

### 原文7，corpus_index=18718397

Wycheproof
Wycheproof Wycheproof is a small regional locality in the centre of the Shire of Buloke, in north western Victoria, Australia. As of the , it had a population of 789. The name, Wycheproof, originates from an aboriginal word meaning 'grass on a hill', referring to Mount Wycheproof just off the Calder Highway, which is the smallest registered mountain in the world, standing at above sea level or above the surrounding plains. The economy of Wycheproof is driven mainly by wheat. The railway from Bendigo and Korong Vale reached the area in 1883 and was later extended north. The township was

### 原文8，corpus_index=2949530

"Mount Wycheproof"
Mount Wycheproof Mount Wycheproof is a mountain in the small town of Wycheproof, Victoria, Australia, which stands at above the surrounding terrain. The township of Wycheproof is located on the hillside, and a unique geological substance known as Wycheproofite is exclusive to the local area. The township of Wycheproof is located on the hill's south western slopes The settlement was started as early as 1846, but the township was not surveyed until 1875. The name 'Wycheproof' originates from the local Aboriginal language, 'wichi-poorp', meaning 'grass on a hill'. The hill plays a role in the local community, with annual races

### 原文9，corpus_index=2949531

"Mount Wycheproof"
to the hilltop. There are many walking tracks in the area, and local wildlife such as emus and kangaroos can be seen. Mount Wycheproof is a granite outcrop. Located in a flat grassland area, the rounded terrain of Mount Wycheproof is consistent with that of the surrounding area. Sharing several similarities to nearby Pyramid Hill, Mount Wycheproof is part of the low-lying Terrick Terrick range. The hill rises to a height of above sea level or only above the surrounding plains, The hill is characterised by a rocky, conical peak, common in the western areas of Victoria. Phosphate materials are

### 原文10，corpus_index=997262

"Aoraki / Mount Cook"
Thomson, considered at the time ""a marvellous feat unequalled for daring in the annals of the Southern Alps"". Sir Edmund Hillary made his first ascent in January 1948. In February 1948 with Ruth Adams, Harry Ayres and Mick Sullivan, Hillary made the first ascent of the South Ridge to the Low Peak In order to celebrate the life of Hillary the South Ridge was renamed as Hillary Ridge in August 2011. Aoraki / Mount Cook is a technically challenging mountain with a high level of glaciation. Its level of difficulty is often underestimated and can change dramatically depending on weather,

### 原文11，corpus_index=1008145

"Aoraki/Mount Cook National Park"
the world for the last 100 years. The dramatic nature of these mountains provides a rare challenge. The combination of heavy glaciation, tremendous vertical scale and unpredictable weather means that they are not readily won. To climb successfully here requires skill, fitness, patience, and a great respect for the mountains. Mountaineering on the Aoraki / Mount Cook massif is a hazardous activity. Other mountaineering routes include crossing the Aroarokaehe Range via the Copland Pass, the Mount Cook Range via the Ball Pass, and routes crossing the Tasman Saddle further north. All of these routes still require significant alpine mountaineering experience.

### 原文12，corpus_index=3407227

"Aoraki/Mount Cook National Park"
On the opposite side of the Hooker Valley, Mt Ollivier was Sir Edmund Hillary's first major climb, in 1939, and since the establishment of a tramping track to Mueller Hut, not far below the summit, is now one of the easiest accessible mountains in the park. Another mountain popular for mountaineers of intermediate skills is Sebastopol, the closest mountain to Mount Cook Village. At 1,468 m height, it is only 750 m above Mount Cook Village, with the lower half of the ascent following the Red Tarns tramping track. Sebastopol offers one of few view points taking in both the

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- Edmund Hillary was a mountaineer that climbed Mount Everest.
- Mount Everest reaches 29,029 feet in the air.
- Mount Wycheproof is the smallest mountain in the world.
- Mount Wycheproof rises a mere 486 feet above sea level.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1413.json`；SHA256 `c383dbceaf4439bc5418a40df3860dfee41edce8e85edb54ff291e6a8baaed39`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1413.json`；SHA256 `2e295d4817d4adb1f5cb973734d19295e7d615bfcda2565fbefbcd306fe6a75c`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1413.json`；SHA256 `d1a5d4d419d114dd972ff70e158d9ef10b81742b6a10375af997b1758f291845`。
