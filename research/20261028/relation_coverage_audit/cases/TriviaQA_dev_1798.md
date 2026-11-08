# TriviaQA/dev_1798

问题：Who was born Amy Lyon near Neston in Cheshire, in May 1765?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 核心关系明确闭合 | 实体/限定/先验存在歧义 | True | Amy Lyon |
| D | 实体/限定/先验存在歧义 | 实体/限定/先验存在歧义 | True | Emy Lyon |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 出生名Amy Lyon→Emma/Lady Hamilton身份 | 核心 | 原句明确支持。 E2 [Emma, Lady Hamilton] She was born Amy Lyon in Swan Cottage, Ness near Neston, Cheshire, England, the daughter of Henry Lyon, a blacksmith who died when she was two months old. | 无法明确认定。 E1 [St Mary's and St Helen's Church, Neston] This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765. | C直接写born Amy；D为baptised as Emy，需额外姓名变体等价假设。 |
| R2 near Neston与May1765出生限定 | 附加限定 | 无法明确认定。 E1 [St Mary's and St Helen's Church, Neston] This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765. E2 [Emma, Lady Hamilton] She was born Amy Lyon in Swan Cottage, Ness near Neston, Cheshire, England, the daughter of Henry Lyon, a blacksmith who died when she was two months old. | 无法明确认定。 E1 [St Mary's and St Helen's Church, Neston] This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765. | baptism日期不是birth日期；该限定与名字身份核查分列。 |

## C900全部实际保留句

- E1；St Mary's and St Helen's Church, Neston；corpus_index=17150882，sentence_id=6：This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765.
- E2；Emma, Lady Hamilton；corpus_index=18787904，sentence_id=1：She was born Amy Lyon in Swan Cottage, Ness near Neston, Cheshire, England, the daughter of Henry Lyon, a blacksmith who died when she was two months old.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/TriviaQA_dev_1798.json`。

## D全部实际保留句

- E1；St Mary's and St Helen's Church, Neston；corpus_index=17150882，sentence_id=6：This is the font in which Lady Hamilton was baptised as Emy Lyon on 12 May 1765.
- E2；Agnes Lyon；corpus_index=6413025，sentence_id=0：Agnes Lyon Agnes Lyon (1762–1840) was a Scottish poet of the 18th and 19th century.
- E3；Agnes Lyon；corpus_index=6413025，sentence_id=1：Lyon was the eldest daughter of John Ramsay L'Amy of Dunkenny, Forfarshire.
- E4；Agnes Lyon；corpus_index=6413025，sentence_id=3：She was born in Dundee early in 1762.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/TriviaQA_dev_1798.json`。

