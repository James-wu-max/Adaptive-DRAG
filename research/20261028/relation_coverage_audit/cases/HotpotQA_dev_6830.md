# HotpotQA/dev_6830

问题：Princess Marie-Clementine Bagration was the illegitimate daughter of the Austrian Empire's Foreign Minister whose resignation was forced by what?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | The Revolutions of 1848 |
| D | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | his heavy gambling debts |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 Marie-Clementine Bagration→生父Metternich | 核心 | 原句明确支持。 E1 [Marie-Clementine Bagration] Marie-Clementine Bagration Princess Marie-Clementine Bagration () (1810-1829) was the illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration. | 保留包未建立。 无可引用的保留句。 | Pyotr是法定父亲/认领者，不能替代生父。 |
| R2 Metternich→奥地利外相身份 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 所选Pyotr的经历不是Metternich的官职。 |
| R3 Metternich辞职→1848自由革命 | 核心 | 保留包未建立。 无可引用的保留句。 | 保留包未建立。 无可引用的保留句。 | 赌博卖地产或另一Clementine父亲退位为其他主体/关系。 |

## C900全部实际保留句

- E1；Marie-Clementine Bagration；corpus_index=12370805，sentence_id=0：Marie-Clementine Bagration Princess Marie-Clementine Bagration () (1810-1829) was the illegitimate daughter of Prince Klemens von Metternich with Princess Catherine Bagration.
- E2；Pyotr Bagration；corpus_index=9257683，sentence_id=1：Bagration was obliged by the emperor to claim their daughter, Marie-Clementine, as his own and to subsidize thousands of rubles of Catherine's debts.
- E3；Princess Clémentine of Orléans；corpus_index=9632279，sentence_id=1：This was particularly poignant, as it recalled her father's forced abdication and flight from Paris in 1848.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_6830.json`。

## D全部实际保留句

- E1；Pyotr Bagration；corpus_index=9257683，sentence_id=1：Bagration was obliged by the emperor to claim their daughter, Marie-Clementine, as his own and to subsidize thousands of rubles of Catherine's debts.
- E2；Pyotr Bagration；corpus_index=9257683，sentence_id=2：He had a reputation as a heavy gambler, as well, and was forced to sell estates to cover losses that rose as high as 80,000 roubles.

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_6830.json`。

