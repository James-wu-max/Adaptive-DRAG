# StrategyQA/train_1491

问题：If you're reducing salt intake, are olives a healthy snack?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Yes |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Yes |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 所吃的olives果实→高钠/盐渍含盐这一属性 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | C的果实多酚和D的olive oil均不能替代果实钠含量。 |
| R2 限制钠摄入→应避免高钠零食 | 核心 | 需列明推理/分类假设。 E5 [Salt and cardiovascular disease] In the majority of studies, reducing sodium intake lowers the risk of hypertension and associated cardiovascular disorders. E6 [Salt and cardiovascular disease] A 2014 Cochrane review found evidence that salt reduction prevented cardiovascular disease, but that the magnitude of the effect was uncertain and ""larger than would be predicted from the small blood pressure reductions achieved."" The World Health Organization issued a 2014 fact sheet to encourage reducing global salt consumption by 30% through 2025. | 需列明推理/分类假设。 E2 [Salt and cardiovascular disease] In the majority of studies, reducing sodium intake lowers the risk of hypertension and associated cardiovascular disorders. E3 [Healthy diet] A major feature of the plan is limiting intake of sodium, and the diet also generally encourages the consumption of nuts, whole grains, fish, poultry, fruits, and vegetables while lowering the consumption of red meats, sweets, and sugar. | 可由限制钠与盐风险作通常饮食推理；前提果实含钠仍缺。 |

## C900全部实际保留句

- E1；Salt and cardiovascular disease；corpus_index=7525454，sentence_id=0：rates of cardiovascular disease.
- E2；Olive oil；corpus_index=14074796，sentence_id=0：Olive oil Olive oil is a liquid fat obtained from olives (the fruit of ""Olea europaea""; family Oleaceae), a traditional tree crop of the Mediterranean Basin.
- E3；Olive；corpus_index=10463168，sentence_id=1：The main bitter flavor of olives before curing results from oleuropein and its aglycone which total in content, respectively, 72 and 82 mg/100 g in black olives, and 56 and 59 mg/100 g in green olives.
- E4；Olive；corpus_index=7682630，sentence_id=3：In raw fruit, total polyphenol contents, as measured by the Folin method, are 117 mg/100 g in black olives and 161 mg/100 g in green olives, compared to 55 and 21 mg/100 g for extra virgin and virgin olive oil, respectively.
- E5；Salt and cardiovascular disease；corpus_index=7525454，sentence_id=4：In the majority of studies, reducing sodium intake lowers the risk of hypertension and associated cardiovascular disorders.
- E6；Salt and cardiovascular disease；corpus_index=9742737，sentence_id=1：A 2014 Cochrane review found evidence that salt reduction prevented cardiovascular disease, but that the magnitude of the effect was uncertain and ""larger than would be predicted from the small blood pressure reductions achieved."" The World Health Organization issued a 2014 fact sheet to encourage reducing global salt consumption by 30% through 2025.
- E7；Healthy diet；corpus_index=9454268，sentence_id=3：The Mediterranean diet, which includes limiting consumption of red meat and using olive oil in cooking, has also been shown to improve cardiovascular outcomes.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_1491.json`。

## D全部实际保留句

- E1；Salt and cardiovascular disease；corpus_index=7525454，sentence_id=3：.we have found that the Japanese dietary pattern is associated with lower CVD mortality, despite the fact that the Japanese dietary pattern appeared to be related to higher sodium intake and high prevalence of hypertension."" Some studies have shown that salt consumption has been found to increase the risk of myocardial infarction, stroke, arterial stiffness and heart failure.
- E2；Salt and cardiovascular disease；corpus_index=7525454，sentence_id=4：In the majority of studies, reducing sodium intake lowers the risk of hypertension and associated cardiovascular disorders.
- E3；Healthy diet；corpus_index=9454268，sentence_id=1：A major feature of the plan is limiting intake of sodium, and the diet also generally encourages the consumption of nuts, whole grains, fish, poultry, fruits, and vegetables while lowering the consumption of red meats, sweets, and sugar.
- E4；Healthy diet；corpus_index=9454268，sentence_id=3：The Mediterranean diet, which includes limiting consumption of red meat and using olive oil in cooking, has also been shown to improve cardiovascular outcomes.
- E5；Healthy diet；corpus_index=9454266，sentence_id=0：“key recommendations” of the 2005 Dietary Guidelines, for example.
- E6；Healthy diet；corpus_index=9454266，sentence_id=4：In addition to dietary recommendations for the general population, there are many specific diets that have primarily been developed to promote better health in specific population groups, such as people with high blood pressure (as in low sodium diets or the more specific DASH diet), or people who are overweight or obese
- E7；Healthy diet；corpus_index=9454268，sentence_id=2：It is also ""rich in potassium, magnesium, and calcium, as well as protein"".

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_1491.json`。

