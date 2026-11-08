# StrategyQA/train_2221

问题：Is Earth Day celebrated in summer?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 依赖已列明的推理假设 | 依赖已列明的推理假设 | False | No |
| D | 依赖已列明的推理假设 | 依赖已列明的推理假设 | True | Yes |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Earth Day→April 22 | 核心 | 原句明确支持。 E1 [Earth Day] Earth Day Earth Day is an annual event celebrated on April 22. | 原句明确支持。 E1 [Earth Day] Earth Day Earth Day is an annual event celebrated on April 22. | 日期直接给出。 |
| R2 April 22→不属于通常所指夏季 | 核心 | 需列明推理/分类假设。 E1 [Earth Day] Earth Day Earth Day is an annual event celebrated on April 22. E4 [Earth Day] Earth Day draws on astronomical phenomena in a new way – which is also the most ancient way – by using the vernal Equinox, the time when the Sun crosses the equator making the length of night and day equal in all parts of the Earth. E5 [Season] During May, June, and July, the Northern Hemisphere is exposed to more direct sunlight because the hemisphere faces the Sun. | 需列明推理/分类假设。 E1 [Earth Day] Earth Day Earth Day is an annual event celebrated on April 22. E3 [Earth Day] The equinoctial Earth Day is celebrated on the March equinox (around March 20) to mark the precise moment of astronomical spring in the Northern Hemisphere, and of astronomical autumn in the Southern Hemisphere. | 需通常历法/季节知识连接；没有把这条常识写成原文明确陈述。 |

## C900全部实际保留句

- E1；Earth Day；corpus_index=13357705，sentence_id=0：Earth Day Earth Day is an annual event celebrated on April 22.
- E2；Earth Day；corpus_index=8723240，sentence_id=3：In most cultures, the equinoxes and solstices are considered to start or separate the seasons.
- E3；Earth Day；corpus_index=14163268，sentence_id=1：Earth Day Earth Day is an annual event celebrated on April 22.
- E4；Earth Day；corpus_index=8723243，sentence_id=1：Earth Day draws on astronomical phenomena in a new way – which is also the most ancient way – by using the vernal Equinox, the time when the Sun crosses the equator making the length of night and day equal in all parts of the Earth.
- E5；Season；corpus_index=20257891，sentence_id=3：During May, June, and July, the Northern Hemisphere is exposed to more direct sunlight because the hemisphere faces the Sun.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/StrategyQA_train_2221.json`。

## D全部实际保留句

- E1；Earth Day；corpus_index=13357705，sentence_id=0：Earth Day Earth Day is an annual event celebrated on April 22.
- E2；Earth Day；corpus_index=13357705，sentence_id=2：First celebrated in 1970, Earth Day now includes events in more than 193 countries, which are now coordinated globally by the Earth Day Network.
- E3；Earth Day；corpus_index=8723240，sentence_id=1：The equinoctial Earth Day is celebrated on the March equinox (around March 20) to mark the precise moment of astronomical spring in the Northern Hemisphere, and of astronomical autumn in the Southern Hemisphere.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/StrategyQA_train_2221.json`。

