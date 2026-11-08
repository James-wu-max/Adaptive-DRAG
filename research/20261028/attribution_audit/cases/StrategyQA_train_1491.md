# StrategyQA/train_1491

- 队列：Original_correct_D_wrong
- 审阅：当前助手逐题语义核查，非独立人工/盲审标注。
- 主要可观察问题：保留证据缺关键事实/关系
- 判读信心：high
- 备注：前三篇和最终证据只给盐风险、健康饮食及olive oil，不含整颗olives的钠含量；将橄榄油/地中海饮食代替问题中的咸橄榄。
- 可并存标记：sufficiency_gap, wrong_entity_attribute

## 问题与标注

问题：If you're reducing salt intake, are olives a healthy snack?

参考答案（仅离线评分/审阅）：["no"]

| 方法 | 最终答案 | EM | F1 | 检索次数 | 总token |
|---|---|---|---|---|---|
| Original | No | 1.0 | 1.000000 | 1 | 10011 |
| A | Yes | 0.0 | 0.000000 | 3 | 12869 |
| B | Yes | 0.0 | 0.000000 | 4 | 14250 |
| C900 | Yes | 0.0 | 0.000000 | 4 | 16135 |
| D | Yes | 0.0 | 0.000000 | 1 | 8542 |

## D裁判逐轮输出

| 轮次（0起） | 提取后的答案 | EM | F1 |
|---|---|---|---|
| 0 | Yes | 0.0 | 0.000000 |
| 1 | Yes | 0.0 | 0.000000 |
| 2 | Yes | 0.0 | 0.000000 |

## D实际保留证据

状态：sufficient

- E1，Salt and cardiovascular disease，corpus_index=7525454，sentence_id=3：.we have found that the Japanese dietary pattern is associated with lower CVD mortality, despite the fact that the Japanese dietary pattern appeared to be related to higher sodium intake and high prevalence of hypertension."" Some studies have shown that salt consumption has been found to increase the risk of myocardial infarction, stroke, arterial stiffness and heart failure.
- E2，Salt and cardiovascular disease，corpus_index=7525454，sentence_id=4：In the majority of studies, reducing sodium intake lowers the risk of hypertension and associated cardiovascular disorders.
- E3，Healthy diet，corpus_index=9454268，sentence_id=1：A major feature of the plan is limiting intake of sodium, and the diet also generally encourages the consumption of nuts, whole grains, fish, poultry, fruits, and vegetables while lowering the consumption of red meats, sweets, and sugar.
- E4，Healthy diet，corpus_index=9454268，sentence_id=3：The Mediterranean diet, which includes limiting consumption of red meat and using olive oil in cooking, has also been shown to improve cardiovascular outcomes.
- E5，Healthy diet，corpus_index=9454266，sentence_id=0：“key recommendations” of the 2005 Dietary Guidelines, for example.
- E6，Healthy diet，corpus_index=9454266，sentence_id=4：In addition to dietary recommendations for the general population, there are many specific diets that have primarily been developed to promote better health in specific population groups, such as people with high blood pressure (as in low sodium diets or the more specific DASH diet), or people who are overweight or obese
- E7，Healthy diet，corpus_index=9454268，sentence_id=2：It is also ""rich in potassium, magnesium, and calcium, as well as protein"".

## D实际取回的前三篇原文（按各次查询累积列出）

### 原文1，corpus_index=7525454

"Salt and cardiovascular disease"
rates of cardiovascular disease. "". . .we have found that the Japanese dietary pattern is associated with lower CVD mortality, despite the fact that the Japanese dietary pattern appeared to be related to higher sodium intake and high prevalence of hypertension."" Some studies have shown that salt consumption has been found to increase the risk of myocardial infarction, stroke, arterial stiffness and heart failure. In the majority of studies, reducing sodium intake lowers the risk of hypertension and associated cardiovascular disorders. In a few studies, both high (more than 7 g/day) and low salt intake (less than 3 g/day) were

### 原文2，corpus_index=9454266

"Healthy diet"
“key recommendations” of the 2005 Dietary Guidelines, for example. ... Although you may feel as though advice about nutrition is constantly changing, the basic ideas behind my four precepts have not changed in half a century. And they leave plenty of room for enjoying the pleasures of food. In addition to dietary recommendations for the general population, there are many specific diets that have primarily been developed to promote better health in specific population groups, such as people with high blood pressure (as in low sodium diets or the more specific DASH diet), or people who are overweight or obese

### 原文3，corpus_index=9454268

"Healthy diet"
organization) to control hypertension. A major feature of the plan is limiting intake of sodium, and the diet also generally encourages the consumption of nuts, whole grains, fish, poultry, fruits, and vegetables while lowering the consumption of red meats, sweets, and sugar. It is also ""rich in potassium, magnesium, and calcium, as well as protein"". The Mediterranean diet, which includes limiting consumption of red meat and using olive oil in cooking, has also been shown to improve cardiovascular outcomes. Weight control diets aim to maintain a controlled weight. In most cases, those who are overweight or obese use dieting in

## 离线数据集事实/支持标注

以下是原数据集提供的辅助标注，没有进入任何新在线查询或生成；这些标注本身也可能不完整，不能替代逐句判断。

- The average amount of sodium a healthy person should have is 2,300mg daily.
- A half cup serving of olives has an average of 735mg sodium in it.

## D候选池与Original支持片段

候选片段可能仅有答案词/同名标题，不能据词面出现认定关系完整。

### D Top20

### Original实际证据


## 输入记录及SHA256

- Original：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Original_DRAG/StrategyQA_train_1491.json`；SHA256 `7c0bf91721bd8ed9119dc796dcb2695414204b1a733a9f65fae89a125cc68d28`。
- C900：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1491.json`；SHA256 `fb10be2c73d3351338abaabd4b35b442c4561160926653be0ee6c235d2c0c048`。
- D：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1491.json`；SHA256 `736a7f9b4d215672da6efa20a2bdbaacbd36654466bba4156d1a1665a1a43519`。
