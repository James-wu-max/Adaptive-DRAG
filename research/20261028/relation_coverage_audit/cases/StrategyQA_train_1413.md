# StrategyQA/train_1413

问题：Would Mount Wycheproof be a breeze for Edmund Hillary?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Yes |
| D | 依赖已列明的推理假设 | 依赖已列明的推理假设 | False | No |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Edmund Hillary→具有攀登技术山峰的经验 | 核心 | 原句明确支持。 E2 [Edmund Hillary] Edmund Hillary Sir Edmund Percival Hillary (20 July 1919 – 11 January 2008) was a New Zealand mountaineer, explorer, and philanthropist. E7 [Aoraki / Mount Cook] Sir Edmund Hillary made his first ascent in January 1948. | 原句明确支持。 E1 [Aoraki / Mount Cook] Sir Edmund Hillary made his first ascent in January 1948. E2 [Aoraki / Mount Cook] Aoraki / Mount Cook is a technically challenging mountain with a high level of glaciation. | Hillary登山职业/登顶记录。 |
| R2 Mount Wycheproof→很低/最小的山体 | 核心 | 保留包未建立。 无可引用的保留句。 | 原句明确支持。 E4 [Wycheproof] The name, Wycheproof, originates from an aboriginal word meaning 'grass on a hill', referring to Mount Wycheproof just off the Calder Highway, which is the smallest registered mountain in the world, standing at above sea level or above the surrounding plains. | C的高度数值缺失且无smallest陈述；D明确smallest registered mountain。 |
| R3 攀登经验相对该低难度山体→通常可认为轻松 | 核心 | 无法明确认定。 E2 [Edmund Hillary] Edmund Hillary Sir Edmund Percival Hillary (20 July 1919 – 11 January 2008) was a New Zealand mountaineer, explorer, and philanthropist. E4 [Mount Wycheproof] Mount Wycheproof Mount Wycheproof is a mountain in the small town of Wycheproof, Victoria, Australia, which stands at above the surrounding terrain. E7 [Aoraki / Mount Cook] Sir Edmund Hillary made his first ascent in January 1948. | 需列明推理/分类假设。 E1 [Aoraki / Mount Cook] Sir Edmund Hillary made his first ascent in January 1948. E2 [Aoraki / Mount Cook] Aoraki / Mount Cook is a technically challenging mountain with a high level of glaciation. E4 [Wycheproof] The name, Wycheproof, originates from an aboriginal word meaning 'grass on a hill', referring to Mount Wycheproof just off the Calder Highway, which is the smallest registered mountain in the world, standing at above sea level or above the surrounding plains. | breeze属定性推理，不声称原文直接写了最终结论。 |

## C900全部实际保留句

- E1；Edmund Hillary；corpus_index=10994966，sentence_id=0：walk from Huia to Muriwai on public walking tracks like the old-time Maori could do"".
- E2；Edmund Hillary；corpus_index=10994968，sentence_id=1：Edmund Hillary Sir Edmund Percival Hillary (20 July 1919 – 11 January 2008) was a New Zealand mountaineer, explorer, and philanthropist.
- E3；Edmund Hillary；corpus_index=10994968，sentence_id=5：He made his first major climb in 1939, reaching the summit of Mount
- E4；Mount Wycheproof；corpus_index=2949532，sentence_id=2：Mount Wycheproof Mount Wycheproof is a mountain in the small town of Wycheproof, Victoria, Australia, which stands at above the surrounding terrain.
- E5；Mount Wycheproof；corpus_index=2949532，sentence_id=4：The township of Wycheproof is located on the hill's south western slopes The settlement was started as early as 1846, but the township was not
- E6；Aoraki / Mount Cook；corpus_index=997262，sentence_id=0：Thomson, considered at the time ""a marvellous feat unequalled for daring in the annals of the Southern Alps"".
- E7；Aoraki / Mount Cook；corpus_index=997262，sentence_id=1：Sir Edmund Hillary made his first ascent in January 1948.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1413.json`。

## D全部实际保留句

- E1；Aoraki / Mount Cook；corpus_index=997262，sentence_id=1：Sir Edmund Hillary made his first ascent in January 1948.
- E2；Aoraki / Mount Cook；corpus_index=997262，sentence_id=3：Aoraki / Mount Cook is a technically challenging mountain with a high level of glaciation.
- E3；Aoraki / Mount Cook；corpus_index=997262，sentence_id=4：Its level of difficulty is often underestimated and can change dramatically depending on weather,
- E4；Wycheproof；corpus_index=18718397，sentence_id=2：The name, Wycheproof, originates from an aboriginal word meaning 'grass on a hill', referring to Mount Wycheproof just off the Calder Highway, which is the smallest registered mountain in the world, standing at above sea level or above the surrounding plains.
- E5；Mount Wycheproof；corpus_index=2949531，sentence_id=5：The hill rises to a height of above sea level or only above the surrounding plains, The hill is characterised by a rocky, conical peak, common in the western areas of Victoria.
- E6；Edmund Hillary；corpus_index=10994966，sentence_id=4：The South Ridge of Aoraki / Mount Cook, New Zealand's highest mountain, was renamed Hillary Ridge on 18 August 2011.
- E7；Aoraki/Mount Cook National Park；corpus_index=1008145，sentence_id=3：To climb successfully here requires skill, fitness, patience, and a great respect for the mountains.
- E8；Edmund Hillary；corpus_index=18047561，sentence_id=4：In giving his permission, Hillary insisted that Aoraki / Mount Cook rather than Mount Everest be used as the backdrop.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1413.json`。

