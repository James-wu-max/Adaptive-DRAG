"""Trace-based semantic review by the current assistant; no new model execution."""
from pathlib import Path
import json,collections
BASE=Path('research/20261028/attribution_audit');RUN=Path('experiments/retrieval_stage_D_schema_fixed_100x4_20261027')
# dataset, id, most prominent observed issue, confidence, overlapping flags, review rationale.
rows=[
('StrategyQA','train_2221','answer_reasoning','high',['moderator_regression'],'E1明确Earth Day为April 22，E3说明春分/秋分。裁判首轮No，后两轮改Yes；保留证据并未支持夏季。'),
('StrategyQA','train_1364','evidence_gap','medium',['moderator_regression','missing_bridge'],'保留了吉他使用Mother of Pearl的句子，但没有保留牡蛎产生nacre/mother-of-pearl的直接桥接事实；3轮检索后stalled。前两轮裁判Yes最终No，不能唯一归因为早停。'),
('StrategyQA','train_500','selection_loss','high',['moderator_regression','sufficiency_gap','duplicate_slots'],'两个已取回Laxative原文均有They are used to treat and prevent constipation，但最终8句未保留用途句，反而重复保留通便定义和高剂量腹泻；首轮No后改Yes。'),
('StrategyQA','train_1595','uncertain','low',['moderator_regression','premise_ambiguity'],'保留了watchmaker修表职业和Apple Watch软件信息，但没有直接说明其电子维修能力。likely表述及职业技能先验较强，无法从日志唯一判断是证据缺口还是推理/问题假设；裁判Yes→No→Yes。'),
('StrategyQA','train_1413','answer_reasoning','high',['query_drift','wrong_entity_attribute'],'保留了Wycheproof为最小登记山体及Hillary攀登技术山峰的事实，最终论证却把Aoraki的挑战性转给Wycheproof。第4条查询已写成Hillary would find Mount Wycheproof challenging；末轮反方仍答Yes而裁判No。'),
('StrategyQA','train_1491','evidence_gap','high',['sufficiency_gap','wrong_entity_attribute'],'前三篇和最终证据只给盐风险、健康饮食及olive oil，不含整颗olives的钠含量；将橄榄油/地中海饮食代替问题中的咸橄榄。'),
('StrategyQA','train_1200','evidence_gap','high',['query_drift','wrong_relation'],'查询从可能导致相同死因转成Immersion Baptism connection to Jeff Buckley death及no direct link；保留内容只有Buckley溺亡，回答讨论他本人是否受洗死亡，偏离类比风险问题。'),
('StrategyQA','train_1146','evidence_gap','high',['sufficiency_gap','moderator_regression','duplicate_slots','wrong_entity_attribute'],'取回内容主要为孵化保温和中世纪食物消费，缺少食用蛋保存/bloom信息。孵化与食品储存混淆；首轮No后改Yes，孵化灰烬句还重复占位。'),
('StrategyQA','train_1952','evidence_gap','high',['query_drift','entity_mismatch'],'缺少Hilux质量及Mr. Ed为马的事实；Mr. Ed weight查询落到Ed Savitz、Ed Coan和人体体重。3轮后stalled，不能归为判充分过早停止。'),
('StrategyQA','train_1103','evidence_gap','high',['sufficiency_gap','query_topic_mismatch'],'前三篇和最终证据为Atkins摔冰、低温治疗和商业冰荒，未覆盖只吃冰缺乏营养的问题关系，仍一轮判充分。'),
('StrategyQA','train_2055','evidence_gap','medium',['sufficiency_gap','moderator_regression','abbreviation_fragment'],'没有取回/保留题目所需的多个圣人颂歌实例；raw Christmas carol中St. Basil被句切分成to St.和后续部分，保留包只留下前半句。前两轮Yes最终No。'),
('StrategyQA','train_2203','evidence_gap','high',['moderator_regression','numeric_text_loss'],'保留caracal leap more than / leap higher than后均缺数字，原始片段也可见数值空缺；Sotomayor的2.45m在包中。4轮后仍不充分，前两轮No最终Yes；需区分语料数值缺失与控制早停。'),
('HotpotQA','dev_1941','evidence_gap','high',['sufficiency_gap','ranked_passage_gap','duplicate_slots'],'Top20有Benny Binion Lester Ben Binion的直接姓名句，实际前三篇选到另一段Benny生活/子女文字，缺Lester；保留Jack是Benny之子两次，最后将Benny猜成Benjamin。'),
('HotpotQA','dev_1399','answer_reasoning','high',['moderator_regression','entity_version_confusion'],'包中明确给Pocahontas版本1994和Born in China 2016，两者支持before；裁判Yes后改No。取回另一个Pocahontas版本及人物传记造成混杂，但现有两个年份本身不支持No。'),
('HotpotQA','dev_4389','evidence_gap','high',['sufficiency_gap','ranked_passage_gap'],'最终包只含BWI服务和Palmetto，缺少flagship归属关系。Top20有Acela相关片段，保留内容不足以把Palmetto确定为Amtrak旗舰。'),
('HotpotQA','dev_2086','evidence_gap','high',['sufficiency_gap','ranked_passage_gap','missing_bridge'],'Top20有Glen Campbell及CBS 1969–1972的直接句，实际前三篇却是Johnny Cash/Eddy Arnold/Andy Williams的节目；专辑→歌手桥接被绕过，ABC后改NBC。'),
('HotpotQA','dev_7100','answer_form','medium',['granularity','ranked_passage_gap'],'Musician是比singer更宽的共同职业类别；严格标注只接受singer。Top20确有Collins lead singer句，但前三篇只给Collins musician和Gillan singer，既有细粒度证据不足也有评分粒度敏感。'),
('TriviaQA','dev_6771','evidence_gap','high',['sufficiency_gap','ranked_passage_gap','duplicate_slots'],'前三篇是Olympus/Lykaion，缺Greek I burn→Etna的词源关系。把Greek词源问题转成希腊境内山峰，不能因候选里出现Mount Etna标题就称答案已受支持。'),
('TriviaQA','dev_288','answer_reasoning','high',['moderator_regression','wrong_entity_attribute'],'E1直接写McCoy referred to Spock as green-blooded，E2电影特效最终色violet属于另一血液对象；裁判Green后改Violet，错误在实体属性归属。'),
('TriviaQA','dev_8713','answer_reasoning','high',['moderator_regression','abstention_after_sufficient','temporal_overqualification'],'E1直接写书由Roald Dahl创作，前两轮均答对；最终因94th birthday/Monday的时态信息拒答，丢掉已明确的作者识别事实。'),
('TriviaQA','dev_4756','evidence_gap','high',['sufficiency_gap','moderator_regression','wrong_relation'],'前三篇和保留包没有John Balliol为前任的关系，只有Edward Bruce为王位继承人。前两轮凭其他知识答John Balliol，最后把heir当predecessor而改错。'),
('TriviaQA','dev_3498','answer_form','high',['alias_or_specific_name'],'The Kingdom of Italy与问题的历史国家指代相容，严格别名列表不含该表述，EM0/F1 2/3。保留原分数，作为实体称谓/别名敏感案例，不计为新的评分规则。'),
('TriviaQA','dev_1798','answer_form','medium',['moderator_regression','name_variant'],'同一保留句已经写Lady Hamilton baptised as Emy Lyon。首轮Emma Hamilton正确，后改成来源中的Emy Lyon；别名列表接受Emma Lyon但不接受Emy Lyon，含来源姓名变体与回答身份粒度问题。'),
('TriviaQA','dev_5688','selection_loss','high',['direct_link_omitted','wrong_temporal_relation'],'已取回原文明确After Day retired, Peter Sissons took over，但未选入包；选择了Dimbleby在1994接替Sissons的句子，最后回答错到下一任主持人。仅4句，非900预算删除。'),
('TriviaQA','dev_1380','evidence_gap','high',['sufficiency_gap','lexical_presence_not_relation'],'取回/保留内容仅有通用berries定义和strawberry例举，没有德语Earth Berry对应strawberry的关系。答案词出现不等于词源证据完整。'),
('2wiki','dev_8782','evidence_gap','high',['sufficiency_gap','moderator_regression','one_sided_comparison','entity_version_confusion'],'只保留Loafer及语言信息，混入2015版，没有Pavam/Kamal一侧国籍证据；未闭合两个导演国家比较，前两轮Yes最终No。'),
('2wiki','dev_11939','evidence_gap','high',['sufficiency_gap','missing_second_hop'],'只取到/保留Dianne婚配Robert Bentley，缺丈夫出生地。Original经过4次查询有Columbiana片段，D一轮即判充分并猜Auburndale。'),
('2wiki','dev_9412','evidence_gap','high',['sufficiency_gap','moderator_regression','one_sided_comparison','entity_mismatch'],'初始取回Another Woman而非One Woman to Another，第二轮仅补BaadAsssss/Isaac并混入Baadasssss!；两位导演生日均未在包中，前两轮正确最后改错。'),
('2wiki','dev_184','evidence_gap','high',['sufficiency_gap','one_sided_comparison','entity_mismatch','duplicate_slots'],'前三篇只有Ride Lonesome及Ride(2014)，缺Jesse James Women导演及双方出生日期，仍判充分；重复保留Ride Lonesome开头，首轮甚至回答Ride(2014)。'),
('2wiki','dev_6093','evidence_gap','high',['sufficiency_gap','moderator_regression','missing_comparison_attribute','duplicate_slots'],'两片导演名在包中，但双方出生年都缺失，不能用电影1970/1983替代导演1935/1946；次轮答对后最终改Local Hero。'),
('2wiki','dev_8838','evidence_gap','high',['sufficiency_gap','missing_second_hop','abstention_after_sufficient'],'包仅有电影→Jean-Marie Poiré，无导演→父亲Alain；一轮判充分后最终明确表示无法确认父亲，C900多一轮补证后正确。'),
('2wiki','dev_115','evidence_gap','high',['sufficiency_gap','ranked_passage_gap','missing_second_hop','abstention_after_sufficient'],'Top20有Peter Matthiessen leukemia句，但前三篇是Alex人物和同名小说；包仅建立父亲身份，缺死因且仍判充分，最终拒答。'),
('2wiki','dev_962','selection_loss','high',['sufficiency_gap','one_sided_comparison'],'实际前三篇同时包含An Unreasonable Man 2006与Lay the Favorite 2012；最终4句全部来自后者，漏了2006比较端，回答反而选前者。'),
('2wiki','dev_10133','evidence_gap','high',['sufficiency_gap','wrong_entity_attribute','missing_second_hop'],'包没有Mary→Charles→Francis的完整父系链；把Antoinette条目的Her paternal grandparents John VIII用于Mary，跨人物指代错配。raw Antoinette虽出现Francis，但它并非Charles父亲链的直接证明。'),
('2wiki','dev_2683','evidence_gap','high',['sufficiency_gap','moderator_regression','entity_mismatch','abbreviation_fragment','duplicate_slots'],'原始片段有两片导演身份，但未补双方生日；后续查询引入无关Priyadarshan，并从包中丢掉Heaven Soldiers一侧。A. Kodandarami Reddy被按句拆开，最终用错导演信息。'),
('2wiki','dev_12410','evidence_gap','high',['sufficiency_gap','moderator_regression','entity_mismatch','abstention_after_sufficient'],'初始片段为This Little Light及A Lil Light，两个问题专辑的日期都不在包中；仍判充分，次轮曾给正确题名但最终拒答。'),
('2wiki','dev_11861','evidence_gap','high',['sufficiency_gap','one_sided_comparison'],'前三篇只有A Day of Fury和Day of the Panther，缺Raiders of Red Gap及双方导演生日；保留剧情替代比较属性，未补证即停止。'),
('2wiki','dev_8724','selection_loss','high',['sufficiency_gap','missing_second_hop','duplicate_slots','entity_mismatch','abstention_after_sufficient'],'前三篇明确有Charlie Chaplin 2→Amresh Ganesh，但保留包4句全来自1992版Chaplin，含两组重复句；目标电影和作曲家第一跳被丢，且母亲第二跳未检索。'),
('2wiki','dev_7377','evidence_gap','high',['sufficiency_gap','one_sided_comparison','duplicate_slots'],'全部前三篇是My Brother Jonathan，缺Picture Brides/Phil Rosen及两位导演生日；6句中3句为跨chunk重复，证据仍被判充分。'),
('2wiki','dev_2381','evidence_gap','high',['sufficiency_gap','moderator_regression','ranked_passage_gap','one_sided_comparison','abstention_after_sufficient'],'Top20含Belgrade 2013，但前三篇和保留包全是Child Eye 2010。少了一侧比较日期，前两轮正确后最终拒答。'),
('StrategyQA','train_1828','gain_partial_evidence','medium',['debate_recovery'],'E1直接支持山羊胫骨用于逾越节盘，其余提供欧芹配菜信息；首轮No经辩论转Yes。未直接保留欧芹在seder plate上的专门事实，正确结果不等于完整的标注事实链。'),
('HotpotQA','dev_396','gain_direct_evidence','high',[],'Ernst Heinrich Lindemann条目中明确写孙子Ernst是Bismarck指挥官；D三轮稳定答Bismarck，说明短证据在直接关联完整时有效。'),
('TriviaQA','dev_1950','gain_direct_evidence','high',['duplicate_slots'],'E1直接写concert organised by Take That singer-songwriter Gary Barlow；三轮稳定正确。存在重复句但未妨碍该次回答，不能据重复与错误共现直接推因果。'),
('2wiki','dev_11435','gain_incomplete_evidence','high',['sufficiency_gap','entity_mismatch'],'D包内是Lois与无关Tsvia Walden，没有Dovid Katz生日；最终答案正确，但末轮论证自行引入未在证据中的1950（数据集为1956）。C900则继续检索补Dovid 1956；此为正确答案但证据不完整的反例。'),
('HotpotQA','dev_6830','selection_loss','high',['sufficiency_gap','wrong_entity_attribute','wrong_relation'],'raw前两篇明确生父为Metternich，却选入法定父亲Pyotr Bagration的赌博债务，把卖地产偿债混成外相辞职原因；未补1848革命关系。'),
('HotpotQA','dev_3100','answer_form','medium',['granularity'],'film and television industry与entertainment为相关层级/表述，C的entertainment industry有词重合而D完全无词重合；F1下降包含答案粒度，不可等同于行业事实完全改变。'),
('TriviaQA','dev_3629','evidence_gap','high',['semantic_earlier_answer_regression','sufficiency_gap'],'包里只有ME/XP等早期版本，没有Vista→7关系；前两轮Windows7语义正确但EM0，最终Windows8变成真正版本错误。说明只统计EM正确后改错会漏掉部分语义改错。'),
('TriviaQA','dev_1167','lexical_metric_artifact','high',['query_topic_mismatch'],'C答Church of England与Amish别名Amish Church共享church得到F1 0.4，但两者仍为不同宗教；D答Sikhism同样错误，F1变0不意味着可按该差值量化语义恶化。'),
('2wiki','dev_5863','evidence_gap','high',['sufficiency_gap','wrong_entity_attribute','fragmented_passage','semantic_earlier_answer_regression'],'取回Mac Davis生涯碎片但未给直接出生地句；将孤立Goldsboro in 1971当出生城市，而这本是相关歌手姓名片段。先给Lubbock Texas USA，最后丢掉已有部分正确答案。'),
('2wiki','dev_7055','evidence_gap','high',['sufficiency_gap','missing_second_hop','granularity'],'仅建立Isabella与Edmund婚配关系，没有其出生地Kings Langley；D回答England比C的Kings Langley Palace更粗，混入妻子/婚礼地点不能补第二跳。'),
]
cases=json.loads((BASE/'review_dossiers.json').read_text());lookup={(c['dataset'],c['id']):c for c in cases};assert len(rows)==len(lookup)==50
review=[]
for d,i,category,confidence,flags,note in rows:
 c=lookup[(d,i)];f=c['methods']['D']['features']
 if 'moderator_regression' in flags:assert f['earlier_moderator_correct_final_wrong'],(d,i)
 if 'sufficiency_gap' in flags:assert f['sufficient'] is True,(d,i)
 review.append({'dataset':d,'id':i,'cohort':c['cohort'],'primary_observed_issue':category,'confidence':confidence,'overlapping_flags':flags,'review_note_zh':note,'record_references':{n:{'path':m['path'],'sha256':m['sha256']} for n,m in c['methods'].items() if n in ('Original','C900','D')}})
primary=collections.Counter(r['primary_observed_issue'] for r in review if r['cohort']=='Original_correct_D_wrong');flags=collections.Counter(x for r in review if r['cohort']=='Original_correct_D_wrong' for x in r['overlapping_flags'])
output={'reviewer':'Current assistant, inline shared-context semantic assessment; not independent human annotation or a blinded reviewer.','scope':'All40 Original-correct/D-wrong cases, four deterministically selected gains, six additional largest both-EM-wrong F1 loss examples (purposive examples, not a prevalence sample).','interpretation':'Primary bins describe the most prominent observed bottleneck. They are judgement calls, may have co-occurring causes, and are not causal effects or recoverable-question guarantees. Flags overlap and must not be summed as unique causes.','primary_bins_Original_regressions':dict(primary),'flags_Original_regressions':dict(flags),'cases':review}
(BASE/'semantic_review.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
# A direct same-evidence comparison illustrates that the separate judge can also be too conservative.
d='HotpotQA';i='dev_6112';pair={}
for n,v in [('C900','Gap_DRAG_C900'),('D','Gap_DRAG_D900')]:
 p=RUN/'records'/v/(d+'_'+i+'.json');r=json.loads(p.read_text());pair[n]={'path':str(p.resolve()),'question':r['question'],'gold':r['golden_answers'],'prediction':r['prediction'],'em':r['em'],'first_trace':r['output']['S2G_Trace'][0],'final_evidence':r['output']['S2G_Evidence_Context']}
assert pair['C900']['first_trace']['selected_evidence']==pair['D']['first_trace']['selected_evidence']
(BASE/'same_evidence_counterexample.json').write_text(json.dumps({'dataset':d,'id':i,'review_note_zh':'首轮同样证据已经同时给出Amy参演Love Child和Twice in a Lifetime获提名。C900仍判缺片名并多查一轮，D判充分在事实层面合理，却最终把问题要求的电影答成演员Amy Madigan。该例反对将所有D错误归为充分性过于乐观。','pair':pair},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'reviewed_cases':len(review),'original_regressions':sum(primary.values()),'primary':dict(primary),'flags':dict(flags),'additional_same_evidence_counterexample':1},ensure_ascii=False))
