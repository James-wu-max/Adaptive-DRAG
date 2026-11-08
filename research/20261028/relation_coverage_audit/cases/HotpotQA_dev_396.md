# HotpotQA/dev_396

问题："Kapitän zur See" Ernst Lindemann was the commander of which one of two battleships built for Nazi Germany's "Kriegsmarine"?

核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。

| 方法 | 核心关系状态 | 含全部描述限定的状态 | 模型判充分 | 最终答案（仅对照） |
|---|---|---|---|---|
| C900 | 核心关系明确闭合 | 实体/限定/先验存在歧义 | False | Bismarck |
| D | 核心关系明确闭合 | 实体/限定/先验存在歧义 | True | Bismarck |

## 必要关系逐项核对

| 关系 | 核心/附加 | C900实际原句 | D实际原句 | 解释 |
|---|---|---|---|---|
| R1 所指Ernst Lindemann→海军Kapitän zur See身份 | 核心 | 原句明确支持。 E1 [Ernst Lindemann] Ernst Lindemann Otto Ernst Lindemann (28 March 1894 – 27 May 1941) was a German ""Kapitän zur See"" (naval captain). E5 [Ernst Lindemann] On 1 April 1938, he was promoted to the rank of ""Kapitän zur See"" (captain at sea). | 原句明确支持。 E1 [Ernst Lindemann] Ernst Lindemann Otto Ernst Lindemann (28 March 1894 – 27 May 1941) was a German ""Kapitän zur See"" (naval captain). | 避免与其祖父同名人物混淆。 |
| R2 该海军舰长→指挥战舰Bismarck | 核心 | 原句明确支持。 E2 [Ernst Heinrich Lindemann] His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"". | 原句明确支持。 E3 [Ernst Heinrich Lindemann] His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"". | 祖父条目里的His grandson明确绑定所问舰长。 |
| R3 Bismarck→纳粹海军两艘同级战舰之一 | 附加限定 | 无法明确认定。 无可引用的保留句。 | 无法明确认定。 无可引用的保留句。 | 背景限定未在包中完整重述，但舰长→舰名直接关系已能识别所求对象。 |

## C900全部实际保留句

- E1；Ernst Lindemann；corpus_index=16248234，sentence_id=0：Ernst Lindemann Otto Ernst Lindemann (28 March 1894 – 27 May 1941) was a German ""Kapitän zur See"" (naval captain).
- E2；Ernst Heinrich Lindemann；corpus_index=16329411，sentence_id=1：His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"".
- E3；Ernst Lindemann；corpus_index=16248234，sentence_id=1：He was the only commander of the battleship during its eight months of service in World War II.
- E4；Ernst Lindemann；corpus_index=16248234，sentence_id=2：Lindemann joined the German Imperial Navy () in 1913, and after his basic military training, served on a number of warships during World War I as a wireless telegraphy officer.
- E5；Ernst Lindemann；corpus_index=6978236，sentence_id=3：On 1 April 1938, he was promoted to the rank of ""Kapitän zur See"" (captain at sea).

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_C900/HotpotQA_dev_396.json`。

## D全部实际保留句

- E1；Ernst Lindemann；corpus_index=16248234，sentence_id=0：Ernst Lindemann Otto Ernst Lindemann (28 March 1894 – 27 May 1941) was a German ""Kapitän zur See"" (naval captain).
- E2；Ernst Lindemann；corpus_index=16248234，sentence_id=2：Lindemann joined the German Imperial Navy () in 1913, and after his basic military training, served on a number of warships during World War I as a wireless telegraphy officer.
- E3；Ernst Heinrich Lindemann；corpus_index=16329411，sentence_id=1：His grandson ""Kapitän zur See"" Ernst Lindemann was the commander of the battleship ""Bismarck"".

原记录：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_stage_D_schema_fixed_100x4_20261027/records/Gap_DRAG_D900/HotpotQA_dev_396.json`。

