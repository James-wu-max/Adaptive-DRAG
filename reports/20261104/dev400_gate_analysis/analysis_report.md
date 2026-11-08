# 当前冻结版DEV400：NoGate配对比较与门槛分叉审计

## Material Passport

- 交付日期：2026-11-04（北京时间）。400个相同问题，四数据集各100题。仅离线分析，无新增模型或检索调用、无新增API费用；本地计算未定价。
- 当前方法、提示、检索/预算、三轮9回答、答案提取和评分均未改变；原六项检验及Holm校正文件逐字节保持不变。
- 审计由AI助手逐题作单助手非盲初审，**不是人类标注或双人审阅**。gate_audit.csv的human_review_status均为待人工确认，并保留人工分类/备注空列。真实人工终审尚未完成。

## 结论与取舍

**建议将现有NoGate作为下一步候选，当前完整D保持冻结归档，本轮不实施方法修改。** NoGate对NoRet有探索性的质量增益，但token也更高；完整D新增门槛额外消耗292234 token，没有得到显著增量质量支持。该选择是本批DEV的工程取舍，不是NoGate与D等效或非劣效的证明，也不是新TEST结论。

若研究目标必须保留门槛，只建议下一版围绕一个已定位问题修订：**未通过门槛的关系被写入known_support，并据此把补检强制路由为pool重选**。本轮只给出证据和建议，不修改该规则、不追加组件或预算，也不运行新版本。

## 1. NoGate相对NoRet的新增探索性配对统计

差值方向为NoGate−NoRet，宏质量对四数据集等权；成本比是同批总token之比。按数据集分层、保留题目配对bootstrap 10000次，seed20261030。95%区间为未多重校正的双侧区间。

| 指标 | NoRet | NoGate | 配对差或比 | 95%区间 |
|---|---:|---:|---:|---|
| 宏EM | 63.000% | 66.500% | +3.500个百分点 | [0.750, 6.250]个百分点 |
| 宏F1 | 73.133% | 76.246% | +3.113个百分点 | [0.962, 5.291]个百分点 |
| 总逻辑token | 2,641,931 | 3,345,944 | 比率1.266477（高26.65%） | [1.235699, 1.297995] |

新增检验明确为探索性：EM精确单侧McNemar、F1/token配对符号翻转，方向为NoGate质量提高/token降低。另列本新增三项的探索性Holm3，不合并、不替换原Holm6。CI不作同时覆盖保证；该探索性发现仍须新独立样本确认。

| 新增方向检验 | 原始p | 新探索性Holm3 p |
|---|---:|---:|
| EM提高 | 0.012153 | 0.024307 |
| F1提高 | 0.002100 | 0.006299 |
| token降低 | 1.000000 | 1.000000 |

逐数据集点估计并不一致，不能由宏提升推断每个数据集都受益：

| 数据集 | 配对数 | ΔEM(百分点) | ΔF1(百分点) | NoGate/NoRet token |
|---|---:|---:|---:|---:|
| StrategyQA | 100 | -1.00 | -1.00 | 1.5130 |
| HotpotQA | 100 | +10.00 | +8.91 | 1.1414 |
| TriviaQA | 100 | +0.00 | +1.46 | 1.0245 |
| 2wiki | 100 | +5.00 | +3.08 | 1.3929 |

### 原六项校正口径保持不变

| 原检验 | 原Holm6 p |
|---|---:|
| DRAG-NoRetDebate|f1 | 0.016198 |
| DRAG-NoRetDebate|em | 0.016198 |
| Relation-D-NoGate|em | 0.500000 |
| Relation-D-NoGate|f1 | 1.000000 |
| DRAG-NoRetDebate|tokens | 1.000000 |
| Relation-D-NoGate|tokens | 1.000000 |

原结果JSON SHA256：`c7f2a03468a5f1acfc4c8dd9b5e47977814f101159ecb3034c765d14259c1f2c`。分析前后校验相同；本报告不声称全部新旧九项共同控制FWER。

## 2. 全400题的首次门槛行为分叉

逐控制轮对齐实际请求参数/key和原始响应。gate_enabled标志不同本身不算行为分叉；只有接受/否决、实际选句、重组、下一查询/重选/反馈或停止决定不同才记录。首次分叉之前及当轮的共同控制输入/输出保持一致，能把第一个执行差异定位到门槛分支。分叉后不同提示导致的回答选择仍是单次生成路径，无法据此估计稳定语义因果效应。

| 全体日志项目 | 题数/数量 |
|---|---:|
| 无实际行为分叉 | 300题 |
| 首次门槛行为分叉 | 100题 |
| 成本增加 / 不变 / 降低 | 92 / 308 / 0题 |
| 最终证据包顺序或内容改变 | 22题 |
| 分叉但最终证据包完全相同 | 78题 |
| 成本增加但最终包完全相同 | 70题 |
| 分叉后最终未增加任何新原句文本 | 86题 |
| 同一回答输入出现不同输出 | 0题 |
| D/NoGate控制调用 | 1049 / 874 |
| D/NoGate检索调用 | 901 / 854 |
| 多出的控制token / 回答token | 289,620 / 2,614 |
| 多出的总token | 292,234 |

原句跨方法用(corpus_index, sentence_id, sentence_sha256)比对，保留顺序。局部global_id不可跨方法直接当同一证据。CSV分别给新指针、新文本、原先Top20是否已召回/Top3是否已选/控制器是否已可见，避免把重复分块当新事实。首轮进入前的查询不计作门槛后的补检。

首分叉中99题为否决型，1题为重组型。程序自报重组成功共3个事件、涉及2题，不能直接等同语义有效修复。

### 一个明确的控制状态一致性问题

100个分叉题中，65题首次被判缺失的关系同时在known_support中；60题紧接着进行池内重选。源代码先根据LLM的S状态、有效指针和已有变量写入known，不要求该关系通过门槛；随后gate_veto且chosen_gap已有known时把where改为pool。这个“既缺失又已知”的状态可把本应补证的分支反复留在旧池。它是可复核的程序路径事实，不证明这65题的否决语义都错误。

冻结`model/relation_mapped_drag.py`中known更新约216–219行、pool路由约220–231行。未来若只做一个修订，应只处理“未验证支持不应作为强制pool依据”这一状态契约，另行冻结验证；不能据本轮分析宣称修订必然提高EM/F1。

## 3. 固定审计样本及分类

全部5题EM或F1变化都纳入，其中3题严格EM变化；另从EM、F1均未变且D成本增加的87题中，按(dataset,id)字典序排序，Python random.Random(20261103).sample固定抽25题。抽样清单SHA256：`acf778a0b4111222062901ac2768bd4f47966695647d3c2105269c4941c5393a`，读案例前已固定，后续离线重整表格未换样本。

以下仅为30个定向样本的AI初审数量，**不估计400题或总体的语义误判比例**。分类评价具体触发关系和后续动作；“错误否决”不自动表示整包已充分，“有效修复”另标局部/完整。一个非否决型冗余重组无法诚实塞入四类，单列待定。

| AI初审类别 | 全部质量变化5题 | 随机成本样本25题 | 合计 |
|---|---:|---:|---:|
| 干预造成损害 | 1 | 0 | 1 |
| 错误否决 | 1 | 15 | 16 |
| 正确否决但未修复 | 2 | 7 | 9 |
| 有效修复 | 1 | 2 | 3 |
| 待定/四分类不适用 | 0 | 1 | 1 |

### 全部最终计分变化样本

| 题目 | D / NoGate答案 | ΔEM / ΔF1 | 初审解释 |
|---|---|---|---|
| 2wiki/dev_10150 | Italy / Italy (the Kingdom of Naples) | +0 / -0.8571 | F1下降；历史国名限定被删，不是完整正确答案变错 |
| HotpotQA/dev_6759 | Queen Mathilde / Queen Paola | +1 / +0.5000 | 真实人物答案改善；并非有原句支持的关系修复 |
| HotpotQA/dev_7100 | singer / singer (musician) | +1 / +0.3333 | EM改善主要是答案限定语差异 |
| TriviaQA/dev_3498 | Italy / Kingdom of Italy | +1 / +0.3333 | EM提升主要属同一历史国家的命名粒度差异 |
| TriviaQA/dev_8548 | Daisy Outdoor Products / Daisy Outdoor Products (Daisy) | +0 / +0.1000 | 仅F1表述变化，非厂商事实修复 |

3道EM改善不能写成3次证据链被修复：Queen Mathilde是人物答案改正，但包内没有新增关键配偶原句；singer与singer (musician)、Italy与Kingdom of Italy主要受严格答案范围影响。两个F1-only差异也单列，未通过改别名或规范化回写主分数。

## 4. 典型成功与失败案例

### HotpotQA/dev_3367：有效修复

Were Joss Whedon and Norman Mailer both Americans?

D追加Joss Whedon nationality后取回[37]明确is an American screenwriter，与[24]Mailer American句组成直接双侧证据。最终SUFFICIENT，增加1347 token；两者仍输出冗长Yes句而严格EM均0，证据补强没有带来评分改善。

原句依据：

- 分叉前 [3] Joss Whedon，corpus=11534175，sentence=2：Born in New York City on June 23, 1964 as Joseph Hill Whedon, and being a third-generation TV writer, he is a son of Tom Whedon, a screenwriter for ""Alice"" in the 1970s and ""The Golden Girls"" in the 1980s, and a grandson of John Whedon, who worked on ""The Donna Reed Show""
- 分叉前 [9] Tom Whedon，corpus=1431638，sentence=0：Tom Whedon Thomas Avery ""Tom"" Whedon (August 3, 1932 – March 23, 2016) was an American television screenwriter.
- 分叉前 [17] Norman Mailer，corpus=4159598，sentence=0：Mailer was born to a Jewish family in Long Branch, New Jersey on January 31, 1923.
- 最终D [37] Joss Whedon，corpus=14149522，sentence=0：Joss Whedon Joseph Hill Whedon (; born June 23, 1964) is an American screenwriter, director, producer, comic book writer, and composer.
- 最终D [24] Norman Mailer bibliography，corpus=20683825，sentence=1：Notes Citations Works Cited Norman Mailer bibliography This Norman Mailer bibliography lists major books by and about Mailer (January 31, 1923 – November 10, 2007), an American novelist, new journalist, essayist, public intellectual, filmmaker, and biographer.

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/HotpotQA_dev_3367.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/dev400_resume2/records/Relation-D-NoGate/HotpotQA_dev_3367.json`。

### HotpotQA/dev_4358：有效修复

In what year was the college that Cal Hovde served as dean for founded?

D后续检索Columbia College founded，删除Multnomah句，加入[21]/[24]Columbia 1754原句，关键年份链得到修复。最终仍因Cal/Carl差异到MAX_CONTROL_CALLS而非门槛接受；两方法原先就答1754，计分不变，成本增加5656 token。

原句依据：

- 分叉前 [7] Carl Hovde，corpus=11001262，sentence=0：Carl Hovde Carl Frederick Hovde (pronounced HUV-dee; October 11, 1926 – September 5, 2009) was an American educator who from 1968 until 1972 was the Dean of Columbia College, the undergraduate division of Columbia University.
- 分叉前 [3] Multnomah College，corpus=4897441，sentence=2：Established in 1897 as the Educational Department of the YMCA in downtown Portland, the school was the oldest fully accredited two-year college in the U.S.
- 最终D [7] Carl Hovde，corpus=11001262，sentence=0：Carl Hovde Carl Frederick Hovde (pronounced HUV-dee; October 11, 1926 – September 5, 2009) was an American educator who from 1968 until 1972 was the Dean of Columbia College, the undergraduate division of Columbia University.
- 最终D [21] Columbia College (New York)，corpus=11956223，sentence=3：Columbia College was founded as King's College, by royal charter of King George II of Great Britain in the Province of New York in 1754.
- 最终D [24] Columbia College (New York)，corpus=11184662，sentence=1：It was founded by the Church of England in 1754 as King's College, receiving a royal charter from King George II of Great Britain.

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/HotpotQA_dev_4358.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/dev400_resume2/records/Relation-D-NoGate/HotpotQA_dev_4358.json`。

### 2wiki/dev_7055：错误否决

Where was the husband of Isabella Of Castile, Duchess Of York born?

婚姻边和出生地句在NoGate包中均已给出。D又做两轮池内重选，最终仍保留相同出生地句，没有新出生事实，增加2839 token。最终答案及原EM/F1均未变。

原句依据：

- 分叉前 [3] Isabella of Castile, Duchess of York，corpus=10072487，sentence=2：She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York.
- 分叉前 [18] Edmund of Langley, 1st Duke of York，corpus=13719513，sentence=2：Like many medieval English princes, Edmund gained his nickname from his birthplace: Kings Langley Palace in Hertfordshire.
- 分叉前 [21] Edmund of Langley, 1st Duke of York，corpus=13719504，sentence=1：Like many medieval English princes, Edmund gained his nickname from his birthplace: Kings Langley Palace in Hertfordshire.
- 最终D [3] Isabella of Castile, Duchess of York，corpus=10072487，sentence=2：She accompanied her elder sister, Constance, to England after Constance's marriage to John of Gaunt, 1st Duke of Lancaster, and married Gaunt's younger brother, Edmund of Langley, 1st Duke of York.
- 最终D [13] Isabella of Castile, Duchess of York，corpus=3658680，sentence=2：Isabella accompanied her sister to England, and on 11 July 1372, at about the age of 17, married John of Gaunt's younger brother, Edmund of Langley, 1st Duke of York, fifth son of King Edward III and Philippa of Hainault, at Wallingford, Oxfordshire, as part of a dynastic alliance in furtherance of the Plantagenet claim to the crown of Castile.
- 最终D [18] Edmund of Langley, 1st Duke of York，corpus=13719513，sentence=2：Like many medieval English princes, Edmund gained his nickname from his birthplace: Kings Langley Palace in Hertfordshire.

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/2wiki_dev_7055.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/dev400_resume2/records/Relation-D-NoGate/2wiki_dev_7055.json`。

### TriviaQA/dev_3002：错误否决

Which racquet sport game is played by two or four players in a four-walled court with a small, hollow rubber ball?

D改选更多Squash规则句、去除Tennis/Paddle-ball，但三条件在最初[1]已齐全。随后仍因同一人数串重复拒绝到四控制，增加3308 token，答案Squash不变。

原句依据：

- 分叉前 [1] Squash (sport)，corpus=16327558，sentence=0：Squash (sport) Squash is a ball sport played by two (singles) or four players (doubles squash) in a four-walled court with a small, hollow rubber ball.
- 最终D [1] Squash (sport)，corpus=16327558，sentence=0：Squash (sport) Squash is a ball sport played by two (singles) or four players (doubles squash) in a four-walled court with a small, hollow rubber ball.
- 最终D [2] Squash (sport)，corpus=16327558，sentence=1：The players must alternate in striking the ball with their racquet and hit the ball onto the playable surfaces of the four walls of the court.
- 最终D [3] Squash (sport)，corpus=16327558，sentence=2：The game was formerly called squash rackets, a reference to the ""squashable"" soft ball used in the game (compared with the harder ball used in its sister game rackets).

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/TriviaQA_dev_3002.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/dev400_resume2/records/Relation-D-NoGate/TriviaQA_dev_3002.json`。

### HotpotQA/dev_6759：正确否决但未修复

Jacques Coghen is a direct ancestor to the spouse of which Belgian Queen?

D后续三轮均为pool重选，仅删除一条Philippe祖先句，没有新增Philippe与Mathilde配偶原句，最终仍MAX_CONTROL_CALLS。D裁判由Paola转Mathilde，产生一题真实身份EM改善，但正确配偶来自回答阶段知识，不能算证据链被门槛修复。

原句依据：

- 分叉前 [1] Jacques Coghen，corpus=264458，sentence=0：Jacques Coghen Count Jacques Andres Coghen (31 October 1791 in Brussels – 15 May 1858 in Brussels) was the second Minister of Finance of the Kingdom of Belgium (1831-1832), and a direct ancestor of the current King, Philippe of Belgium.
- 分叉前 [6] Jacques Coghen，corpus=264469，sentence=0：in turn was the father of Queen Paola.
- 分叉前 [7] Jacques Coghen，corpus=264469，sentence=1：Through them, Coghen is a great-great-great grandfather of the current King of the Belgians, Phillipe.
- 最终D [1] Jacques Coghen，corpus=264458，sentence=0：Jacques Coghen Count Jacques Andres Coghen (31 October 1791 in Brussels – 15 May 1858 in Brussels) was the second Minister of Finance of the Kingdom of Belgium (1831-1832), and a direct ancestor of the current King, Philippe of Belgium.
- 最终D [6] Jacques Coghen，corpus=264469，sentence=0：in turn was the father of Queen Paola.
- 最终D [18] Jacques Coghen，corpus=264468，sentence=6：His daughter, Isabelle Coghen (1822-1891), married Theodore Mosselman du Chenoy.

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/HotpotQA_dev_6759.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/dev400_resume2/records/Relation-D-NoGate/HotpotQA_dev_6759.json`。

### 2wiki/dev_10150：干预造成损害

Which country John, Duke Of Durazzo's father is from?

追加一次country evidence检索后，只多保留Charles II之父Charles I的句子，没有补强历史国名。D从NoGate含Kingdom of Naples的答案变为仅Italy，F1由0.8571降到0；两者EM都为0。这是本轨迹的表述/粒度损害，不是EM正确转错或总体有害性证明。

原句依据：

- 分叉前 [5] John, Duke of Durazzo，corpus=1599186，sentence=0：John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- 分叉前 [13] Charles II of Naples，corpus=11590184，sentence=0：Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.
- 最终D [5] John, Duke of Durazzo，corpus=1599186，sentence=0：John, Duke of Durazzo John of Gravina (1294 – 5 April 1336), Count of Gravina 1315–1336, Prince of Achaea 1318-1332, Duke of Durazzo 1332–1336 and ruler of the Kingdom of Albania (although he never used a royal title), was a younger son of Charles II of Naples and Maria of Hungary.
- 最终D [13] Charles II of Naples，corpus=11590184，sentence=0：Charles II of Naples Charles II, also known as Charles the Lame (; ; 1254 – 5 May 1309), was King of Naples, Count of Provence and Forcalquier (1285–1309), Prince of Achaea (1285–1289), and Count of Anjou and Maine (1285–1290); he also styled himself King of Albania and claimed the Kingdom of Jerusalem from 1285.
- 最终D [14] Charles II of Naples，corpus=11590184，sentence=1：He was the son of Charles I of Anjouone of the most powerful European monarchs in the second half of the 13th centuryand Beatrice of Provence.

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/2wiki_dev_10150.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/dev400_resume2/records/Relation-D-NoGate/2wiki_dev_10150.json`。

### HotpotQA/dev_4181：待定/四分类不适用

Is Ohio State University or California State University, Dominguez Hills further west?

四句城市材料在分叉前后完全相同。计划要求数值longitude且将两侧写成OR；D重组只恢复内部支持状态，额外第4轮仍没有经度或新原句，增加2205 token。答案正确且不变。

原句依据：

- 分叉前 [2] California State University, Dominguez Hills，corpus=15038039，sentence=1：It is located in the city of Carson, California in the South Bay region of Los Angeles County and was founded in 1960.
- 分叉前 [5] President of California State University, Dominguez Hills，corpus=18519030，sentence=0：of service, they are: President of California State University, Dominguez Hills California State University, Dominguez Hills, also known as CSUDH, Dominguez Hills, or Cal State Dominguez Hills, is a public university located in the city of Carson, California in the South Bay region of Los Angeles County and was founded in 1960.
- 分叉前 [20] Ohio State University，corpus=12089234，sentence=0：Ohio State University The Ohio State University, commonly referred to as Ohio State or OSU, is a large, primarily residential, public university in Columbus, Ohio.
- 最终D [2] California State University, Dominguez Hills，corpus=15038039，sentence=1：It is located in the city of Carson, California in the South Bay region of Los Angeles County and was founded in 1960.
- 最终D [5] President of California State University, Dominguez Hills，corpus=18519030，sentence=0：of service, they are: President of California State University, Dominguez Hills California State University, Dominguez Hills, also known as CSUDH, Dominguez Hills, or Cal State Dominguez Hills, is a public university located in the city of Carson, California in the South Bay region of Los Angeles County and was founded in 1960.
- 最终D [20] Ohio State University，corpus=12089234，sentence=0：Ohio State University The Ohio State University, commonly referred to as Ohio State or OSU, is a large, primarily residential, public university in Columbus, Ohio.

日志：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400/records/Relation-D/HotpotQA_dev_4181.json`；NoGate：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/deepseek_dev400_ablations_v1/records/Relation-D-NoGate/HotpotQA_dev_4181.json`。

## 5. 交付表字段与复现

- paired_results.csv：400行，四方法预测、原EM/F1（0–1）、控制/回答输入输出/总token、调用、配对差值和总量比；每方法run_id、实际日志路径及SHA256。表中逐题成本比仅供查题，宏成本使用总量之比。
- gate_divergence.csv：400行，包含全部300个无分叉题；首个接受/选择/查询/反馈分叉、否决理由（重组前理由用冻结纯函数从日志还原）、后续动作、最终包与新增/删除原句、分阶段成本及同输入输出检查。
- gate_audit.csv：30行，审计方式/seed、问题关系要求、原句引用、AI初审分类/理由、真实计分变化及待人工确认列。不能称已完成人类审计。
- CSV为UTF-8 BOM、RFC4180，JSON列保存结构化列表，缺失/不适用使用空值，不能按零解释。

复现统计和分叉：从项目根目录运行`python reports/20261103/dev400_gate_analysis/prepare_gate_analysis.py`；运行finalize脚本校验固定30题审阅注释并生成矩阵/报告。CSV通过本地bundled artifact-tool写入、读回校验后按RFC4180导出，不生成额外XLSX。

## 6. 源码、配置与run_id

- 原Full/D run_id：`deepseek_full_v1_dev400`，路径：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400`。
- NoRet/NoGate合并视图：`/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400`，逐题resolved_log_path指出首次完整记录或resume2真实来源，不冒称全部由同次API生成。
- 历史失败尝试仍留在原目录与此前包中；本轮只读取最终完整流程，不新增模型调用、也不重新发送失败请求。
- 模型：官方deepseek-flash，temperature0、thinking disabled、seed=null，记录的成功响应fingerprint为bc19ba97cbe016479903222bb1578db6。托管别名不能强制固定权重版本。
- 9次回答，每次输出256；关系控制512，仅控制JSON Output；输入4096/控制3800，E5/Wiki18、RRF Top20→Top3，最多4控制/4检索，8句/900token。NoRet原问题DenseTop3/零控制。

| 关键源码 | SHA256 |
|---|---|
| model/relation_mapped_drag.py | `5f712be2482f93556ff6a67f02c1ac4ab8005fcd8a0b52c495e5d5ef3d2e8c6a` |
| model/retrieval_reranking.py | `32e06f1fd2cc7944f44e6c52711afec5c0b5f933ae5778a81c86598bb4cce2bf` |
| model/response_control.py | `4e03e58cbc322e9f9766088d546420db86457e3c4695d95821034109ab315aa2` |
| scripts/deepseek_relation_runtime.py | `85cae4745bfe90f4bfe2af73f16fff92f511c8e42c65916c8e511969779d2736` |
| scripts/evaluate_relation_validation.py | `aa9a84eeacd8175b6503d21b1a5e11ba07ce9585a76f39781f41a8d36e0e9795` |
| scripts/analyze_relation_validation.py | `b3f87b03f992b88dd33efebe147240874d5e9614ba4bf2cd5abe8efd5efc01cf` |

原问题/标签/逐题日志输入SHA与全部来源见statistics_and_provenance.json；冻结抽样清单与逐题原句见audit_selection.json、gate_audit.csv。旧六项结果JSON的SHA在分析前后相同。

## 7. 解释限制与统计误区检查

覆盖11/11项：比较各数据集与宏方向；不以宏均值推断个体；定向选样不估总体比例；不按最终质量删题；同时给基线与绝对差；已看DEV不替代独立确认；保留全部400题；新探索性与旧六项分别披露；固定seed/评分/方向不择优；首次执行分叉可定位但终局单次生成不等于稳定语义因果；不作反向因果推断。

人类终审尚待完成。当前证据支持以NoGate作为后续候选、将现门槛保持归档/诊断用途；不支持宣称NoGate已证明与D等效，或宣称门槛在所有问题上无用。真实补证案例与错误拒绝均存在，下一步选择应在人工确认后明确质量/成本取舍，并用新独立样本验证。
