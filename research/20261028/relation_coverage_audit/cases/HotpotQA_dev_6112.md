# HotpotQA/dev_6112

问题：Love Child is a 1982 biopic starring Beau Bridges, Mackenzie Phillips, and an actress that was nominated for the Academy Award for Best Supporting Actress for what 1985 film? 

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 核心关系明确闭合 | 核心关系明确闭合 | True | Twice in a Lifetime |
| D | 核心关系明确闭合 | 核心关系明确闭合 | True | Amy Madigan |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Love Child→参演女演员Amy Madigan | 核心 | 原句明确支持。 E1 [Love Child (1982 film)] The film stars Amy Madigan, Beau Bridges, and Mackenzie Phillips. | 原句明确支持。 E2 [Love Child (1982 film)] The film stars Amy Madigan, Beau Bridges, and Mackenzie Phillips. | 明确与Beau Bridges/Mackenzie Phillips同片。 |
| R2 Amy Madigan→因1985年Twice in a Lifetime获提名 | 核心 | 原句明确支持。 E2 [Amy Madigan] She was nominated for the Academy Award for Best Supporting Actress for the 1985 film ""Twice in a Lifetime"". | 原句明确支持。 E3 [Amy Madigan] She was nominated for the Academy Award for Best Supporting Actress for the 1985 film ""Twice in a Lifetime"". | 同一演员及奖项、年份、电影名称全部明确。 |

## C900全部实际保留句

- E1；Love Child (1982 film)；corpus_index=18903022，sentence_id=4：The film stars Amy Madigan, Beau Bridges, and Mackenzie Phillips.
- E2；Amy Madigan；corpus_index=6540550，sentence_id=1：She was nominated for the Academy Award for Best Supporting Actress for the 1985 film ""Twice in a Lifetime"".
- E3；Love Child (1982 film)；corpus_index=702176，sentence_id=1：The film stars Amy Madigan, Beau Bridges, and Mackenzie Phillips.
- E4；Amy Madigan；corpus_index=6540550，sentence_id=2：Her other film credits include ""Love Child"" (1982), ""Places in the Heart"" (1984), ""Field of Dreams"" (1989), ""Uncle Buck"" (1989), ""The Dark Half"" (1993), ""Pollock"" (2000), and ""Gone Baby Gone"" (2007).

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_6112.json`。

## D全部实际保留句

- E1；Love Child (1982 film)；corpus_index=18903022，sentence_id=0：force.
- E2；Love Child (1982 film)；corpus_index=18903022，sentence_id=4：The film stars Amy Madigan, Beau Bridges, and Mackenzie Phillips.
- E3；Amy Madigan；corpus_index=6540550，sentence_id=1：She was nominated for the Academy Award for Best Supporting Actress for the 1985 film ""Twice in a Lifetime"".

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_6112.json`。

