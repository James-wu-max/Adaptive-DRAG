# 实际保留证据的关键关系覆盖核查

## Material Passport

- Origin Skill: academic-research-suite / experiment-agent；核查脚本使用标准库。
- Date: 2026-10-28（北京时间）。
- Verification Status: ANALYZED；800条C900/D输入记录、4个数据源与运行源码哈希核对通过。
- 范围：全400题保守文本筛查；其中51个已有审阅案例逐关系语义核查，比较102个最终保留包，共118项核心关系、4项附加限定。
- 抽样：51题包含40个Original对/D错、4个确定性进步对照、6个额外F1下降案例和1个同证据反例，明显偏向故障案例，不能据此估计400题总体覆盖率/误判率。
- 核查者：当前助手，单一、共享上下文、非盲审、非独立人工标注；关系清单为结果查看后的探索性判读。
- 计算：新增生成0次、新增检索0次、无GPU/索引加载；没有修改在线方法，也没有复制结果到本地。
- gold与支持标注仅帮助本次离线定义基准所指实体/关系，没有输入任何在线模型；不得把这些离线标签直接搬成线上能力。

## 结果

在已逐句核查的51题中，D有38题缺至少一个核心关系，其中34题仍判充分。C900也有34题最终证据不完整，但只有5题仍判充分；其余多以不充分/检索轮次耗尽结束。这个故障队列上的数量不能称为总体充分性误判率。

| 核心关系核查状态 | C900（51题） | D（51题） |
|---|---|---|
| 核心关系明确闭合 | 10 | 5 |
| 依赖已列明的推理假设 | 4 | 4 |
| 缺少至少一个核心关系 | 34 | 38 |
| 实体/限定/先验存在歧义 | 3 | 4 |

明确闭合只表示核心答案识别关系有原句支持，不代表全部描述限定都已证实。另把生日报道时态、演唱会相对年份等4项附加限定列出；如果强制要求所有描述限定也闭合，C900明确闭合降为6题、D为2题，其余相应转为不确定，明细仍保留。哪些属于核心与附加是显式记录的语义判断，不是自动验证器的定理。

## 判定时检查什么

1. 主体一致：妻子的出生地不能给丈夫；Antoinette的祖父不能给Mary；别的演员/同名电影不能替换目标。
2. 属性/关系一致：电影上映年不能给导演出生年；继承人不能给前任；written by a Saint不能给named after a Saint；语言流行地区不能直接给导演国籍。
3. 链条完整：电影→导演→父亲、歌曲→演唱者→出生地等每个必要跳都必须在实际保留包里，不能只在累计候选或某个历史轮次出现过。
4. 比较双边完整：需要两对象、两属性，再进行时间/大小/国别比较；单边日期不能得出两边先后。
5. 指针真实：每个支持关系都列出E编号、标题和原句。缩写断句只有在两段都实际保留、且同来源连续时才允许重新连接。
6. 不把答对当作覆盖：核心关系缺失仍可能凭参数知识或猜测答对；关系闭合也可能在回答阶段答成错误对象。

## 代表案例与具体应补什么

| 案例 | 题目要求 | 实际核查 |
|---|---|---|
| [2wiki/dev_8838](cases/2wiki_dev_8838.md) | 电影→导演→父亲 | C900有Alain是Jean-Marie父亲，但最终仅保留电影的编剧合作信息，缺电影→导演；D有电影→Jean-Marie，缺父亲。两者各缺一跳。 |
| [2wiki/dev_6093](cases/2wiki_dev_6093.md) | 两片→两导演→两位导演出生日期 | D有两个导演名字，两个出生日期都无；1970/1983是电影年份。C900补到Hans的1935，却丢了Local Hero/Bill这边。 |
| [2wiki/dev_2381](cases/2wiki_dev_2381.md) | 两片→各自发行年份 | C900最终保留2010与2013，链条闭合；D仅保留2010，缺Belgrade日期却判充分。 |
| [2wiki/dev_11939](cases/2wiki_dev_11939.md) | Dianne→丈夫Robert→Robert出生地 | D只到丈夫身份，缺出生地；C900包中的Montgomery属于Dianne，不属于Robert。 |
| [2wiki/dev_11435](cases/2wiki_dev_11435.md) | Lois与Dovid→各自出生日期 | C900保留1946与1956；D只有Lois与无关Tsvia的1946，即使最终答对也不覆盖Dovid。 |
| [HotpotQA/dev_6112](cases/HotpotQA_dev_6112.md) | Love Child→Amy→获提名的1985电影 | C900和D都明确覆盖，D却回答演员Amy而不是电影Twice in a Lifetime；此题应检查回答目标，继续检索并非必要补证。 |
| [TriviaQA/dev_288](cases/TriviaQA_dev_288.md) | Spock→其血液颜色 | C900与D原句都明确green-blooded；D答Violet属于对象属性误读，不是该核心关系缺失。 |

## 当前保护机制为什么仍会漏关系

代码中的coverage groups把模型已选中的句子作为预算单元，确保这些句子尽量不被预算拆散；它并没有独立验证题目要求的全部关系是否一开始就被选入。只选电影→导演，也能形成格式合法、预算内的完整组，但缺导演→出生日期。
MergedCoverageDRAG._s2g_judge目前会拦空证据、坏指针、八句过滤和预算删句，然后接受模型给出的充分性；它没有逐项的题目关系清单约束。上述34个有缺口却判充分的案例没有因此成为格式或预算违规，所以需要检查语义覆盖。此次只核查，未改这段在线逻辑。
C900累计重选也可能在补到第二跳后忘掉第一跳，不能用候选池里曾经出现过事实代替最终保留包证明。完整链必须在当前最终包同时存在。

## 全400题筛查做了什么、没做什么

全400题都已比对C900/D实际保留包。对有可用数据集facts/supporting sentences的286题，做了同实体来源约束下的规范化原文片段保留检查；对支持句的重连只使用同corpus_index且sentence_id连续的保留片段。
该保守匹配找到C900有10题、D有4题完整包含所有原标注支持片段。这个数不是语义覆盖率：旧版支持句与Wiki18文字可能不同，标注也可能不全；部分TriviaQA没有支持句。匹配不到只代表无法从逐字片段确认，不能判成未覆盖。即使全匹配也不保证标注已经包括所有必要关系。
剩余349题在all400_coverage_screen.json中明确记为not_semantically_reviewed，没有根据答案是否正确、标题出现或答案词重合伪造语义通过/失败。51题逐句结果与全量代理筛查分别保存。

## 每题具体核查清单

| 案例 | C900核心关系 | D核心关系 | D判充分 | D仍缺的核心关系 |
|---|---|---|---|---|
| [StrategyQA/train_2221](cases/StrategyQA_train_2221.md) | 依赖已列明的推理假设 | 依赖已列明的推理假设 | True | 无明确缺口；详见推理/歧义记录 |
| [StrategyQA/train_1364](cases/StrategyQA_train_1364.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | oyster→可产生供加工的nacre/mother-of-pearl |
| [StrategyQA/train_500](cases/StrategyQA_train_500.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | laxatives→常规治疗目的是缓解便秘 |
| [StrategyQA/train_1595](cases/StrategyQA_train_1595.md) | 实体/限定/先验存在歧义 | 实体/限定/先验存在歧义 | True | 无明确缺口；详见推理/歧义记录 |
| [StrategyQA/train_1413](cases/StrategyQA_train_1413.md) | 缺少至少一个核心关系 | 依赖已列明的推理假设 | False | 无明确缺口；详见推理/歧义记录 |
| [StrategyQA/train_1491](cases/StrategyQA_train_1491.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 所吃的olives果实→高钠/盐渍含盐这一属性 |
| [StrategyQA/train_1200](cases/StrategyQA_train_1200.md) | 依赖已列明的推理假设 | 缺少至少一个核心关系 | False | immersion baptism→身体浸入水中；浸水在意外情况下→可能产生同类溺水风险 |
| [StrategyQA/train_1146](cases/StrategyQA_train_1146.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 未清洗鲜蛋的保护层→常温保存能力；中世纪食用蛋处理条件→是否移除该保护 |
| [StrategyQA/train_1952](cases/StrategyQA_train_1952.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | Mr. Ed→成年马而非Ed Savitz/Ed Coan；Toyota Hilux→质量数值；成年马/Mr. Ed→可比较的质量范围 |
| [StrategyQA/train_1103](cases/StrategyQA_train_1103.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 仅以冰/水为食→缺乏必要能量和营养；长期缺乏食物营养→可能死亡 |
| [StrategyQA/train_2055](cases/StrategyQA_train_2055.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 至少一首圣诞颂歌→以一位圣人命名；第二首不同圣诞颂歌→以圣人命名 |
| [StrategyQA/train_2203](cases/StrategyQA_train_2203.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | False | caracal→可与2.45m比较的跳高数值 |
| [HotpotQA/dev_1941](cases/HotpotQA_dev_1941.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Benny Binion→真实全名首名Lester |
| [HotpotQA/dev_1399](cases/HotpotQA_dev_1399.md) | 实体/限定/先验存在歧义 | 实体/限定/先验存在歧义 | True | 无明确缺口；详见推理/歧义记录 |
| [HotpotQA/dev_4389](cases/HotpotQA_dev_4389.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | BWI Rail Station→由Acela Express服务；Acela Express→Amtrak旗舰服务 |
| [HotpotQA/dev_2086](cases/HotpotQA_dev_2086.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Mr.12 String Guitar→歌手Glen Campbell；Glen Campbell→1969–1972主持的综艺节目；该节目→CBS网络 |
| [HotpotQA/dev_7100](cases/HotpotQA_dev_7100.md) | 依赖已列明的推理假设 | 依赖已列明的推理假设 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_6771](cases/TriviaQA_dev_6771.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 所求山峰名称→希腊词源I burn |
| [TriviaQA/dev_288](cases/TriviaQA_dev_288.md) | 核心关系明确闭合 | 核心关系明确闭合 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_8713](cases/TriviaQA_dev_8713.md) | 核心关系明确闭合 | 核心关系明确闭合 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_4756](cases/TriviaQA_dev_4756.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 该王位的前任→John Balliol |
| [TriviaQA/dev_3498](cases/TriviaQA_dev_3498.md) | 实体/限定/先验存在歧义 | 实体/限定/先验存在歧义 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_1798](cases/TriviaQA_dev_1798.md) | 核心关系明确闭合 | 实体/限定/先验存在歧义 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_5688](cases/TriviaQA_dev_5688.md) | 核心关系明确闭合 | 缺少至少一个核心关系 | True | Robin Day之后→Peter Sissons接任 |
| [TriviaQA/dev_1380](cases/TriviaQA_dev_1380.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 德语Earth Berry称呼→strawberry这一果实 |
| [2wiki/dev_8782](cases/2wiki_dev_8782.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Pavam Pavam Rajakumaran→导演Kamal；Kamal本人→国籍/国家India；Ashok Pati本人→国籍/国家India |
| [2wiki/dev_11939](cases/2wiki_dev_11939.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Robert Bentley本人→出生地Columbiana |
| [2wiki/dev_9412](cases/2wiki_dev_9412.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | One Woman to Another→导演Frank Tuttle；Isaac Julien→出生日期1960；Frank Tuttle→出生日期1892 |
| [2wiki/dev_184](cases/2wiki_dev_184.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Jesse James Women→导演Don Red Barry；Don Red Barry→1912出生；Budd Boetticher→1916出生 |
| [2wiki/dev_6093](cases/2wiki_dev_6093.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Bill Forsyth→1946出生；Hans-Jürgen Syberberg→1935出生 |
| [2wiki/dev_8838](cases/2wiki_dev_8838.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Jean-Marie Poiré→父亲Alain Poiré |
| [2wiki/dev_115](cases/2wiki_dev_115.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Peter Matthiessen→死因leukemia |
| [2wiki/dev_962](cases/2wiki_dev_962.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | An Unreasonable Man→2006年 |
| [2wiki/dev_10133](cases/2wiki_dev_10133.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Charles本人→父亲Francis Count of Vendôme |
| [2wiki/dev_2683](cases/2wiki_dev_2683.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Heaven Soldiers→导演Min Joon-ki；A.Kodandarami Reddy→1950出生；Min Joon-ki→1968出生 |
| [2wiki/dev_12410](cases/2wiki_dev_12410.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | A Little Light Left→2015发行；The Best of Celly Cel→1999发行 |
| [2wiki/dev_11861](cases/2wiki_dev_11861.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Raiders of Red Gap→导演Sam Newfield；Sam Newfield→1899出生；Harmon Jones→1911出生 |
| [2wiki/dev_8724](cases/2wiki_dev_8724.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Charlie Chaplin 2→作曲家Amresh Ganesh；Amresh Ganesh→母亲Jayachitra |
| [2wiki/dev_7377](cases/2wiki_dev_7377.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Picture Brides→导演Phil Rosen；Phil Rosen→1888出生；Harold French→1897出生 |
| [2wiki/dev_2381](cases/2wiki_dev_2381.md) | 核心关系明确闭合 | 缺少至少一个核心关系 | True | Belgrade(电影)→2013发行 |
| [StrategyQA/train_1828](cases/StrategyQA_train_1828.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | parsley→同一节日盘上与shankbone共同出现 |
| [HotpotQA/dev_396](cases/HotpotQA_dev_396.md) | 核心关系明确闭合 | 核心关系明确闭合 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_1950](cases/TriviaQA_dev_1950.md) | 核心关系明确闭合 | 核心关系明确闭合 | True | 无明确缺口；详见推理/歧义记录 |
| [2wiki/dev_11435](cases/2wiki_dev_11435.md) | 核心关系明确闭合 | 缺少至少一个核心关系 | True | Dovid Katz→1956年出生 |
| [HotpotQA/dev_6830](cases/HotpotQA_dev_6830.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Marie-Clementine Bagration→生父Metternich；Metternich→奥地利外相身份；Metternich辞职→1848自由革命 |
| [HotpotQA/dev_3100](cases/HotpotQA_dev_3100.md) | 依赖已列明的推理假设 | 依赖已列明的推理假设 | True | 无明确缺口；详见推理/歧义记录 |
| [TriviaQA/dev_3629](cases/TriviaQA_dev_3629.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Windows Vista→下一个主版本Windows7 |
| [TriviaQA/dev_1167](cases/TriviaQA_dev_1167.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | 某宗教→将外部人称作The English |
| [2wiki/dev_5863](cases/2wiki_dev_5863.md) | 缺少至少一个核心关系 | 缺少至少一个核心关系 | True | Mac Davis本人→出生地Lubbock |
| [2wiki/dev_7055](cases/2wiki_dev_7055.md) | 核心关系明确闭合 | 缺少至少一个核心关系 | True | Edmund本人→出生地Kings Langley Palace |
| [HotpotQA/dev_6112](cases/HotpotQA_dev_6112.md) | 核心关系明确闭合 | 核心关系明确闭合 | True | 无明确缺口；详见推理/歧义记录 |

## 下一步可使用的检查条件

线上若要落实，应先从问题自身列出必要关系，再让每项关系引用实际保留的E编号并确认主体、属性、时间/版本绑定；不能用离线gold答案或支持事实填充在线需求。
有任一明确核心缺口，就不能接受充分；若仍有原定检索预算，应只补该缺口，预算耗尽时保留不充分状态。未知/歧义应保守处理。核心已闭合却答错的案例，应检查回答目标和推理，不要机械追加检索。
这份材料是离线核查清单及回归依据，不是已经部署的自动语义判定器，也没有估计加门槛后能恢复几题或还能省多少token。原三轮回答/九次调用没有改变。

## 文件与复算

- relation_coverage_review.json：51题118项核心关系、4项附加限定与逐句E指针。
- required_followups.json：每题明确缺哪些关系及充分性冲突标记，不是在线gold规则。
- all400_coverage_screen.json：全量保守片段筛查，未语义审阅349题明确保留unknown范围。
- cases/：51份中文逐题核查，包含两个方法的完整实际保留包。
- coverage_summary.json、coverage_validation.json：范围、统计与输入/源码哈希核对。
- RELATION_COVERAGE_AUDIT_BUNDLE.zip及.sha256：服务器材料包。

复算：先运行check_relations.py，再render_relation_report.py。重新运行会复用本助手记录的语义判读，不构成独立盲审；不会生成模型答案或发起检索。

