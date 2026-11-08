# TriviaQA/dev_288

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：证据可支持答案，但回答读错/改错
- 判读信心：high
- 备注：E1直接写McCoy referred to Spock as green-blooded，E2电影特效最终色violet属于另一血液对象；裁判Green后改Violet，错误在实体属性归属。
- 可并存标记：moderator_regression, wrong_entity_attribute

## 问题与标注

问题：In Star Trek, what colour is Mr. Spock's blood?

参考答案（仅离线评分/审阅）：["Greenishly", "Avacado (color)", "Green (color)", "Rgb(0, 255, 0)", "Greenishness", "The colour green", "Greenest", "List of terms associated with the color green", "The color green", "Green", "Pastel green", "(0, 255, 0)", "Green (colour)", "Greenness"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | Green | 1.0 | 1.000000 | 2 | 10987 |
| A | green | 1.0 | 1.000000 | 4 | 13457 |
| B | Green | 1.0 | 1.000000 | 2 | 7250 |
| C900 | Green | 1.0 | 1.000000 | 2 | 7594 |
| D | Violet | 0.0 | 0.000000 | 1 | 5179 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Green | 1.0 | 1.000000 |
| 1 | Violet | 0.0 | 0.000000 |
| 2 | Violet | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Star Trek VI: The Undiscovered Country，corpus_index=12760289，sentence_id=2：Initially, the blood was to be colored green, but the filmmakers realized that McCoy had referred to Spock as green-blooded.
- E2，Star Trek VI: The Undiscovered Country，corpus_index=12760289，sentence_id=3：The final color was violet, a color Meyer disliked but had to go ahead with, because his first choice—red—would almost certainly earn the film an ""R"" rating from the MPAA.

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=4601014

"Captain's Blood"
Captain's Blood Captain's Blood is a novel by William Shatner, co-written with Judith and Garfield Reeves-Stevens, based upon the television series """". The novel was released in 2002 in hardcover format. It is the second novel in the ""Totality"" trilogy. The story began with ""Captain's Peril"" and concludes with ""Captain's Glory"". Following the explosive events of ""Star Trek Nemesis"", the Romulan Star Empire is in disarray, and Ambassador Spock attempts to render aid by launching a last-ditch effort to reunify the Romulans with their distant forebears, the Vulcans. But when Spock is publicly assassinated at a Romulan peace rally, Starfleet

### 原文2，corpus_index=4601019

"Captain's Blood"
the secret to his startling destiny. Captain's Blood Captain's Blood is a novel by William Shatner, co-written with Judith and Garfield Reeves-Stevens, based upon the television series """". The novel was released in 2002 in hardcover format. It is the second novel in the ""Totality"" trilogy. The story began with ""Captain's Peril"" and concludes with ""Captain's Glory"". Following the explosive events of ""Star Trek Nemesis"", the Romulan Star Empire is in disarray, and Ambassador Spock attempts to render aid by launching a last-ditch effort to reunify the Romulans with their distant forebears, the Vulcans. But when Spock is publicly assassinated

### 原文3，corpus_index=12760289

"Star Trek VI: The Undiscovered Country"
imagery; the animators had to make sure that the blood floated in a convincing manner while still looking interesting and not too gory. The effects artist looked at NASA footage of floating globules of water to inform the physics of the blood particles. Initially, the blood was to be colored green, but the filmmakers realized that McCoy had referred to Spock as green-blooded. The final color was violet, a color Meyer disliked but had to go ahead with, because his first choice—red—would almost certainly earn the film an ""R"" rating from the MPAA. The initial killing of the Klingon in

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。


## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

- Star Trek VI: The Undiscovered Country：Initially, the blood was to be colored green, but the filmmakers realized that McCoy had referred to Spock as green-blooded.
- Vulcan (Star Trek)：Most caucasoid-like Vulcans (most of those shown throughout the series' runs) typically appear with a subtle greenish hue to their skin, due to Vulcans' copper-based blood, which is green (Earth's horseshoe crabs have blue blood, due to copper-based hemocyanin).
- The Man Trap：For the sickbay scenes when Spock bleeds, Daniels decided that Vulcans should have green blood.
- Romulan：is green when oxygenated in the arteries and copper or rust-colored when deoxygenated in the veins.
- Weapons in Star Trek：When fired, photon torpedoes usually appear as a spiky orb of energy of varying colours, such as red, orange, yellow, blue, or green, or in the case of ""The Original Series"", red bolts (However ""Enterprise"" ignores this).
### Original实际证据

- Star Trek VI: The Undiscovered Country：Initially, the blood was to be colored green, but the filmmakers realized that McCoy had referred to Spock as green-blooded.
- Vulcan (Star Trek)：Most caucasoid-like Vulcans (most of those shown throughout the series' runs) typically appear with a subtle greenish hue to their skin, due to Vulcans' copper-based blood, which is green (Earth's horseshoe crabs have blue blood, due to copper-based hemocyanin).

## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/TriviaQA_dev_288.json`；SHA256 `21d095725183777ac63d98b41d184eb3c0930ac9bf05d601b3a86a41516dc52b`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_288.json`；SHA256 `bf244658e90732c97dc30ee396ca6c164c03f86a0d83332409f3822833bf9d3f`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_288.json`；SHA256 `95e57473dc813b315035621ec8d34fbba4d79f026ec492419679e803d9c5365a`。
