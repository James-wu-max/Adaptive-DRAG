# 2wiki/dev_7055

问题：Where was the husband of Isabella Of Castile, Duchess Of York born?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 核心关系明确闭合 | 核心关系明确闭合 | True | Kings Langley Palace in Hertfordshire |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | England |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Isabella Duchess of York→丈夫Edmund of Langley | 核心 | 原句明确支持。 E1 [Isabella of Castile, Duchess of York] Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile. | 原句明确支持。 E1 [Isabella of Castile, Duchess of York] She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York. E2 [Isabella of Castile, Duchess of York] Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile. | 婚配目标明确。 |
| R2 Edmund本人→出生地Kings Langley Palace | 核心 | 原句明确支持。 E2 [Edmund of Langley, 1st Duke of York] Like many medieval English princes, Edmund gained his nickname from his birthplace: Kings Langley Palace in Hertfordshire. | 保留包未建立。 无可引用的保留句。 | 婚礼地点、妻子籍贯和England不能代替丈夫出生地。 |

## C900全部实际保留句

- E1；Isabella of Castile, Duchess of York；corpus_index=3658680，sentence_id=2：Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile.
- E2；Edmund of Langley, 1st Duke of York；corpus_index=13719504，sentence_id=1：Like many medieval English princes, Edmund gained his nickname from his birthplace: Kings Langley Palace in Hertfordshire.
- E3；Edmund of Langley, 1st Duke of York；corpus_index=13719504，sentence_id=0：Edmund of Langley, 1st Duke of York Edmund of Langley, 1st Duke of York, KG (5 June 1341 – 1 August 1402) was the fourth surviving son of King Edward III of England and Philippa of Hainault.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/2wiki_dev_7055.json`。

## D全部实际保留句

- E1；Isabella of Castile, Duchess of York；corpus_index=10072487，sentence_id=2：She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York.
- E2；Isabella of Castile, Duchess of York；corpus_index=3658680，sentence_id=2：Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/2wiki_dev_7055.json`。

