"""Record the assistant's case-by-case review, explicitly separate from human review."""
from pathlib import Path
from collections import Counter
import csv
import datetime
import hashlib
import json

B = Path(__file__).resolve().parent
OLD = B.parents[1] / '20261103/dev400_gate_analysis'

# These judgments were made after reading the saved original evidence, not by scoring again.
NOTES = {
 'train_1416': ('C', '回答推理', '共同原句明确Cable-Satellite；NoGate还保留通信卫星与轨道解释却答No。NoRelation答Yes符合标签，主要是既有证据的回答解释变化，非新增太空关系证据。'),
 'train_926': ('C', '年龄与角色范围', '两者均有Cadet Second Lieutenants和21岁Senior Member句；NoRelation删去儿童定义后答No。儿童、学员军衔与成年正式军衔的范围仍须区分，不能仅按标签认定链已充分。'),
 'train_2203': ('C', '比较量缺失', '共同证据只有Sotomayor的2.45m；Caracal句的跳跃数值在原语料已缺失。NoGate答中No、NoRelation答Yes，但双方都未形成可核实数值比较链。'),
 'dev_1941': ('C', '检索与选句', 'NoGate新增Benny Binion全文名Lester Ben Binion（句23），NoRelation只保留父亲称Benny的句子并停止。这里存在可定位的名字展开证据差异，NoGate更完整。'),
 'dev_5402': ('C', '答案层级', '共同原句定义tempo为speed or pace，并称It Girl为mid-tempo。NoGate回答概念tempo，NoRelation回答其具体修饰mid-tempo；属于答题层级偏差，不当成完全同义表述。'),
 'dev_1101': ('W', '表述与实体消歧', '两者核心均Yes，NoRelation附加解释导致EM/F1下降；但它保留的是正确Paul Andrew Williams原句，NoGate使用同名Paul Williams。表述失分掩盖了NoRelation的实体证据改善。'),
 'dev_1627': ('W', '回答表述', '共同证据定位Yakutat与San Antonio；NoGate的Yes附加United States解释，NoRelation只答Yes。计分差主要由冗长解释引起，不是相反事实判断。'),
 'dev_3171': ('W', '名称空格', '共同句9已写Sim Theme Park；SimTheme Park与Sim Theme Park指同一游戏，主要是空格使既有评分不同。'),
 'dev_4389': ('W', '名称完整度', 'Acela与Acela Express的称谓完整度影响评分；新句26是重命名计划，并未直接补齐flagship且服务BWI的全部关系，不能把名称命中当作全链修复。'),
 'dev_6973': ('W', '同错答案的冗长度', '两者核心都答five nights a week，gold为seven；增加或删去括号改变F1。共同资料指向Art Bell，仍混入NBC Late Night，NoRelation没有修复节目对象/频率。'),
 'dev_752': ('W', '否答解释', '核心同为No，NoRelation补充not from the same country使评分下降；它另增加Russell出生与家族句，不能把这项失分解释为事实倒退。'),
 'dev_4750': ('C', '时间与拒答范围', '共同句称Yori为former head coach。NoRelation据此扩成None/currently no team，这个当前全称否定没有独立证据；与NoGate给历史队名不只是同义改写。'),
 'dev_7100': ('W', '职业表述', '共同原句Gillan是singer而Collins只明确musician；singer与singer(musician)的计分差是表述主导，NoRelation未补入Collins的singer原句。'),
 'dev_6546': ('W', '否答解释', '核心均No，NoRelation附加整句解释导致EM/F1下降；两侧都缺Infante国籍直接原句，表述差不说明国籍链修复或损害。'),
 'dev_5542': ('W', 'Unicode地名', 'Hawaii County与Hawaiʻi County为同一核心地名的字形差异；共同证据仅给Hilo/地址，并无新县属关系，失分不等于事实改错。'),
 'dev_3659': ('C', '桥与公路消歧', 'NoRelation新增US190 Slidell端点，未给海洋句；NoGate保留Airline Highway片段，也无Atlantic Ocean证据。两答案内容相反，但不能仅据gold把NoGate称为证据支持的修复。'),
 'dev_6052': ('W', '回答冗长度', '共同首句明确bullace is a variety of plum；增加A bullace is的复述只改变token重叠，不是水果类型变化。'),
 'dev_3498': ('W', '名称与时间冲突', 'Kingdom of Italy与Italy的评分差由称谓主导；NoRelation确有新增Dodecanese和1942埃塞俄比亚主权/厄立特里亚英管句，后两句反而暴露题目时间冲突，不能宣称全题事实已修复。'),
 'dev_1167': ('W', '引号字符', '两个答案只在直引号/弯引号上变化，核心均Amish；最终证据仍全是English people，未给宗教称呼依据。F1差不是事实差。'),
 'dev_5801': ('A', '问题与标签粒度', '共同原句给生卒1599–1641；1599与1632均在其生年范围内，题问give a year而gold是整个区间。现有标签偏好端点，不据此认定1632事实错误。'),
 'dev_6929': ('W', '答案附注', '核心均Konstantin Chernenko；NoGate纠正Russian President称谓的附注造成失分。NoRelation补强继任句，但核心人名未变，得分提升主要是短答。'),
 'dev_3494': ('C', '检索与疾病选择', 'NoGate句44/45直接给腿部站立高压、疼痛和Varicose veins；NoRelation转向Claudication并答Chronic venous insufficiency。存在明确的目标疾病选句退化。'),
 'dev_2674': ('W', '相同纠错表述', '两者均指出不是同一genus而属于Lamiaceae family，核心事实一致；共同family及不同属名原句支持这种质疑，F1差不能算新事实收益。'),
 'dev_7517': ('C', '行政层级范围', 'NoRelation新增Barnsley为其Metropolitan Borough行政中心，不能直接推出整个South Yorkshire的行政中心。它命中gold，但县/区层级仍未闭合；NoGate把最大城Sheffield当中心也无充分依据。'),
 'dev_2364': ('W', '同义括号', '共同Ponte Milvio句直接说attach padlocks；love padlocks与附加love locks核心相同，括号使F1改变。'),
 'dev_2456': ('W', '回答冗长度', '共同原句明确amateur astronomer及Honorary Fellow；两答案核心同为amateur/self-taught，F1主要受长解释长度影响。无earned degree等扩展断言仍不逐条视为已验证。'),
 'dev_10020': ('W', '历史地名附注', '共同原句明确New Lisbon(in1895 renamed Lisbon)；NoRelation添加now Lisbon准确复述，却因更长与既有gold发生F1差，不是出生地事实变化。'),
 'dev_11700': ('C', '父系链选句', '共同句7给Sigismund父John II；NoGate另保留John II是Albert II之子的句14，NoRelation没有该句而答Albert I。完整父系第二跳在NoGate包中可定位。'),
 'dev_8782': ('W', '肯答解释', '核心均Yes，NoGate加both directors from India造成EM/F1下降；两包均只给电影导演，NoGate多一个无关Ram，未给两导演国籍完整链。'),
 'dev_2810': ('C', '已有链的回答拒答', '两包核心原句同给1929年Pigot父David Sr及1900年Pigot母Alice Maud Knox；NoRelation仍拒答。它删去一份重复父亲句，文档编号也变化，实际回答输入不同，不能当同请求随机输出波动。'),
 'dev_9787': ('C', '检索失败与无依据作答', 'NoGate最终空包，NoRelation收集All Is Lost/A Crime等错误影片及Chabrol日期。NoGate虽命中gold也无最终证据，NoRelation的相反答案同样未完成两导演死亡日期比较。'),
 'dev_7167': ('C', '时间与回答对象', 'NoGate给Cambridge并夹杂历史职务，NoRelation只答Archbishop of Canterbury；gold是Oxford。双方最终证据均未建立所问时间的工作地点，F1差不能当事实修复。'),
 'dev_1523': ('W', '地点详略', '共同句21+26衔接Horton interred与墓地Louisiana；两答案同一墓地，只删去Bossier City等地理附注，F1差是答案范围/长度。'),
 'dev_5746': ('C', '同名实体混用', 'NoRelation选Born in Gloucester句而命中gold；该检索原段明确Dave Bird是1984年生足球运动员，未证明是节目创作者。它改善字面命中，却不是可靠的创作者—出生地链修复。'),
 'dev_11904': ('C', '同名实体与缺失第二跳', 'NoGate沿Baroness Badlesmere—Juliana链，NoRelation换成Countess ofGloucester—Joan ofAcre。后者更接近题目gold人物，但未保留Joan之母Eleanor句，正确答案仍有未证实第二跳。'),
 'dev_10150': ('C', '历史国家范围', '共同句Charles II为King ofNaples，NoRelation只答Italy并新增上代亲属。相对带Kingdom ofNaples的NoGate答案，历史国家限定丢失；属于范围退化，不是纯括号冗长度。'),
 'dev_982': ('C', '规划错边与部分修复', 'NoGate冻结计划把mother-in-law规划为mother等错误边；NoRelation保留Ada嫁Floris III的新句，但没有Floris III之母Sophia原句。命中标签不等于婆母第二跳已修复。'),
 'dev_10133': ('W', '人名别称', '共同原句Mary父Charles，Charles父Francis；François与Francis(François)指同一核心祖父，F1差由加入英文别称导致。'),
 'dev_154': ('W', '表述与实体消歧', '核心均Yes/同为American，NoRelation较短而F1更高；其证据换为正确Richard N.Palmer，NoGate误用Alice Palmer，实际实体改善未被EM反映。出生美国仍不自动等于国籍证明。'),
 'dev_5863': ('W', '地名国家附注', 'Lubbock,Texas与加USA的版本是同一地点；双方均未保留直接born in Lubbock句，NoRelation新增的是成长/搬离句，不能当出生关系补齐。'),
 'dev_2420': ('W', '相同核心解释', '两答案同为无相同海拔、均7000m以上；共同语料缺高度数值，gold的mountain也提示问题层级差异。表述换写未改变这项证据缺口。'),
 'dev_2360': ('W', '昵称别名', '共同句明确Balu为Baloo的德语版，括号不改变核心昵称；两者均未找到gold BFG所指人物，别名变化没有修复目标对象。'),
 'dev_4121': ('C', '已有证据的回答纠错', '共同原句明确current holder LeroySané在2017–18为ManchesterCity效力；NoGate还多有Sané句却答Chelsea。NoRelation答ManchesterCity更贴原句，gold仅PremierLeagueclub使两者EM/F1都0。'),
 'dev_6314': ('C', '平台关系选句', '共同句指获胜车Mustang；NoGate句34明确基于second-generation NorthAmerican FordFalcon，NoRelation转入Escort材料而答Escort。两者F1同为0.5掩盖了可定位的关系退化。'),
 'dev_5433': ('W', '相同分类复述', '两答案均称植物属，NoRelation括号复述taxonomy；共同证据只有Eleutherococcus明确genus，Amaryllis片段不完整，不能因预测一致宣称全链充分。'),
 'dev_5143': ('C', '拒答与范围', 'NoGate依据Haiti升年级材料给next grade并保留不确定性，NoRelation改用一般progress testing后拒答；都未证实LeRêve deRico对应考试，分数不变并不等于检索路径相同。'),
 'dev_5758': ('W', '大小写与标签别名', '仅首字母The/the变化；原句分别给两战役同属War ofSpanishSuccession。gold主别名混入西班牙君主列表且只含SpanishSuccession，规范化未把完整战争名视为EM。保留原计分并记标签别名疑点。'),
 'dev_3357': ('W', '首字母大小写', '共同UnsinkableSeven句明确EastAfricanSafariRally；只有the/The大小写变化，既有评分正确保持相同。'),
 'dev_4622': ('W', '首字母大小写', '共同句直接写SydneyHarbourBridge昵称Coathanger；两答案只变The/the，未发生核心事实变化。'),
 'dev_6532': ('W', '大小写', 'Mayonnaise/mayonnaise核心一致，已有蛋黄乳化及PortMahon原句；NoRelation附加起源争议句，但预测语义不变。'),
 'dev_2657': ('W', '相同解释复述', '两答案都给willing/wishing/powerful及非固定习语说明，仅often/common等改写；检索没有完整拉丁短语释义，不能由双侧相似答案推断证据充分。'),
 'dev_9851': ('W', '错误核心的别名扩展', 'ZofiaKrasińska及括号别名核心相同，均非gold祖母；仅有母Marianna句，没有其母证据，未修复外祖母链。'),
 'dev_4971': ('C', '答案内容扩展与标签冲突', '共同原句直接写Mutnofret母ThutmoseII，并称其他儿子likely；NoRelation扩展名单且保留likely，不等同纯别名。gold Hatshepsut与这些原句明显冲突，仍保留原EM/F1为0。'),
 'dev_11556': ('C', '前提范围与拒答', '两者都拒绝wife前提，NoRelation增加Nero/Poppaea角色说明；共同证据并未给gold的9June68，不能按同为0将其称为相同事实链或已纠正标签。'),
 'dev_8229': ('C', '父系链与拒答', 'NoGate找到正确父Robert6thEarl但buried at句在语料截断，给Merevale仍缺地名原句；NoRelation转入后代John3rd材料并拒答，链对象变化未被同为0分体现。'),
 'dev_6711': ('W', '首字母大小写', '共同原句同时给导演LynnHershmanLeeson及American，只有The/the变化，评分相同合理。'),
}

GATE_NOTES = {
 'dev_10150': ('历史国名范围损失', 'King ofNaples已在句13；新句14只加祖父CharlesI。F1损失是历史国名限定丢失，不是EM由对变错；单次轨迹损害不能外推总体。'),
 'dev_7055': ('证据已支持，重复干预', '句18/21明确birthplace:KingsLangleyPalace；触发birth_attribute词形规则，未新增出生事实。保留错误否决分类，附上两跳婚姻句3。'),
 'dev_982': ('错规划未修复', '计划先求Ada母亲再把mother-in-law指回Ada，方向错误。追加成本后仍无丈夫母亲链；否决发现缺口但冻结坏计划未被纠正。'),
 'dev_1316': ('局部已支持，精确短语误拒', '句11写GreatNeck等NewYork服务地区，句2给学校在GreatNeck。object完整串匹配失败；支持地点推理但学校所在与学区服务范围仍有语义边界，置信度中。'),
 'dev_2283': ('目标主体缺失未修复', '最终只有Hermannstadt/Eupen俱乐部城市句，没有RobinHimmelmann所属边；Hamburg虽命中标签但并非由保留证据推出。'),
 'dev_263': ('触发边可支持，题目输出边遗漏', 'Romeo/Benvolio相邻原句支持同一戏剧，subject串未完整出现导致局部误拒；计划却遗漏真正要问slay谁，整题链仍不完整。'),
 'dev_3367': ('直接证据补强，答案未变', '新句37直接给JossWhedon为American，替换出生地与父亲国籍推断；Norman句24已直接给American。属于证据补强，不是EM/F1收益。'),
 'dev_4181': ('非否决重组，四分类不适用', '首处分叉含关系重组，所示post gate已pass；另ctrl3是restored转pool而非known强制。州名支持地理常识比较但没补经度；不能硬记成正确/错误否决。'),
 'dev_4358': ('核心第二跳修复，答案未变', 'Cal/Carl别名导致subject误拒，但新增句21/24确实给ColumbiaCollege founded1754，移去Multnomah1897混淆；有效性仅指证据，未产生新计分正确题。'),
 'dev_4999': ('触发关系语义支持，人物仍错', '句2已陈述AIM地址警察骚扰/种族主义目标，语义对象与问题一致，整串匹配拒绝。候选activist却为Sundance而答案RussellMeans，不能称整题已充分。'),
 'dev_6051': ('复合限定缺失未修复', 'RoyalAlbertHall位置句充分，但songs chosen from number ofconcerts限定仍无来源；后续未新增，答案保持不代表完整证据修复。'),
 'dev_6759': ('答案改对，关系链未修复', 'QueenPaola改Mathilde是人物事实内容变化；保留原句仍只有Coghen—Philippe，始终没有Philippe配偶Mathilde句。不得记为有证据的全链修复。'),
 'dev_7100': ('表述计分变化，局部误拒', 'Gillan句19写singer，Collins句6只写musician。触发关系的共享职业绑定有粒度问题，删producer旁句后EM变好主要来自去括号，未补Collins的singer证据。'),
 'dev_7344': ('局部词形误拒，实体仍混', 'Valencia句1明确Argentinian forwardMarioKempes，Argentine词形触发误拒；retired句却是另一JoséValencia，且goldClaudioLópez未找到。只在触发边上认错误否决。'),
 'train_1230': ('错规划与群体绑定未修复', '以squat/immigrant为中间变量偏离居住选择，Bern人口句不支持所有绑定群体的xenophobic attitude；新轮无补强，保持Yes也未命中goldNo。'),
 'train_1416': ('已有常识链仍被误拒', 'Cable-Satellite、通信卫星及orbit原句已保留；字符串主体/outerspace映射规则未接受，重复轮数没有修复回答No。'),
 'train_786': ('尺寸信息确缺', 'MoscowKremlin句没有面积，另一个24hectare是Epcot TheLand而非DisneyLand；追加轮数未改正实体或补齐面积，答案Yes不是证据修复。'),
 'train_92': ('计划结构过严', '原句all three PowerpuffGirls及tagmatch two teams oftwo已经支持3不足4；将competes_in强制作为需求引入不必要边。重复控制未增加人数依据。'),
 'dev_3002': ('括号分隔词串误拒', '首句two(singles)or fourplayers直接给人数、四壁与球；object two orfour不连续被拒。后加击球句不是修复缺失人数事实。'),
 'dev_3026': ('未落地变量误拒', '动脉被切与心跳同步喷血原句已给关键机制；强求?injury实体值及固定bleedingtype映射产生程序缺口，不对应实际待检索伤者。'),
 'dev_3498': ('局部补强，时间仍冲突', '新增Dodecanese句8确实补先前缺项，但原计划少Ethiopia/1942范围；KingdomofItaly到Italy也有规范名收益。有效修复限局部，非全题已正确。'),
 'dev_3713': ('同名与拼写错位未修复', 'PrithviBirBikram不是PrithviNarayan，Jung/Jang及Gyanendra称谓又有别名；多个领导人与Nepal逐个对应未建立，重复未补链。'),
 'dev_4257': ('抽象变量不必要', '原句直接mostinfamous actoftreason和BenedictArnold同义treason；未绑定?n是过度形式化，无新增notability证据必要性。'),
 'dev_498': ('局部拼写与场景推理', 'Dianne/Diane拼写和RussianRevolution语境导致字面对象拒绝；Reds/WarrenBeatty/Keaton原句明确。location Russia属语境推断，分类置信度中不视全称已逐字满足。'),
 'dev_6532': ('释义与历史名称变体', 'PortMahon/mahonnaise与sauceofMahon不是同一连续字符串，但配合蛋黄乳化句已可解释；追加检索未改变依据，保留局部误拒。'),
 'dev_659': ('数字释义误拒', '白色a five-pointed white star为一颗五角星，不是五颗；变量?n未绑定只是形式约束，已有句支持数量一。'),
 'dev_6861': ('拼写变体误拒', 'lachrymal/lacrimal变体对应同一腺体，句11直接produces tears；主体精确匹配失败，未新增产物证据。'),
 'dev_7882': ('赛事消歧缺失未修复', '只有BritishOpenShowJumping Sheffield/NEC场馆，不能当所问BritishShowjumpingChampionship；答案ArenaUK亦无保留支持，goldHickstead未取到。'),
 'dev_8365': ('切句打断人名', 'P./G./Wodehouse被切成相邻三句，组合已能识别作者；单句来源绑定拒绝不等于缺作者事实，未新增原句。'),
 'dev_8548': ('排名缺口未修复，F1表述改变', '新增knownprimarilyasDaisy仅补简称，不补worldlargest排名；DaisyOutdoorProducts括号增删改变F1，没有修复最大制造商约束。'),
}


def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p, v): Path(p).write_text(json.dumps(v, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    cases = read(B / 'norelation_changed_cases.json')
    assert len(cases) == len(NOTES) == 56 and {c['id'] for c in cases} == set(NOTES)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rows = []; verdicts = {}; counts = Counter(); em_directions = Counter()
    classes = {'W': '表述/别名主导', 'C': '内容/范围变化', 'A': '问题/标签粒度歧义'}
    for c in cases:
        code, stage, finding = NOTES[c['id']]
        category = classes[code]
        counts[('score_changed|' if c['score_changed'] else 'score_unchanged|') + category] += 1
        a=c['methods']['nogate']; b=c['methods']['norelation']
        if a['em'] != b['em']:
            em_directions[category + ('|NoGate_EM_gain' if a['em'] > b['em'] else '|NoRelation_EM_gain')] += 1
        row = {'dataset': c['dataset'], 'id': c['id'], 'question': c['question'], 'score_changed': c['score_changed'], 'nogate_prediction': a['prediction'], 'norelation_prediction': b['prediction'], 'nogate_em': a['em'], 'norelation_em': b['em'], 'nogate_f1': a['f1'], 'norelation_f1': b['f1'], 'ai_score_driver': category, 'ai_primary_stage': stage, 'ai_finding': finding, 'common_original_sentences_json': json.dumps(c['common_evidence'], ensure_ascii=False), 'nogate_only_original_sentences_json': json.dumps(c['nogate_only'], ensure_ascii=False), 'norelation_only_original_sentences_json': json.dumps(c['norelation_only'], ensure_ascii=False), 'gold_answers_json': json.dumps(c['gold'], ensure_ascii=False), 'nogate_log_path': a['log_path'], 'norelation_log_path': b['log_path'], 'nogate_log_sha256': a['log_sha256'], 'norelation_log_sha256': b['log_sha256'], 'identical_answer_inputs': c['identical_answer_inputs'], 'same_request_different_output': c['same_request_different_output'], 'reviewer_type': 'AI助手逐题复核；同一助手、非盲；不是独立人类或双人复核', 'reviewed_at_utc': 'UTC '+timestamp, 'human_confirmed': False}
        rows.append(row); verdicts[(c['dataset'], c['id'])] = row
    oldcases = read(OLD / 'audit_dossier.json')['cases']; oldnotes = {c['id']: c for c in read(OLD / 'audit_annotations.json')['cases']}
    assert len(oldcases) == len(GATE_NOTES) == 30
    gate_rows=[]
    for c in oldcases:
        n=c['id']; note=oldnotes[n]; topic,finding=GATE_NOTES[n]
        index=int(c['first_divergence'].get('control') or 1)-1
        before=c['NoGate_traces'][min(index,len(c['NoGate_traces'])-1)]['evidence']; after=c['D_traces'][-1]['evidence']
        d=c['divergence']; p=c['paired']; label=note['audit_class'] if n!='dev_4181' else '非否决重组/四分类不适用'
        gate_rows.append({'dataset':c['dataset'],'id':n,'question':c['question'],'sampling_method':c['sampling_method'],'sampling_seed':c['sampling_seed'],'original_AI_classification':note['audit_class'],'AI_recheck_classification':label,'AI_recheck_topic':topic,'AI_recheck_reason':finding,'AI_recheck_confidence':note['confidence'],'first_control':index+1,'trigger_gate_reasons_json':json.dumps(c['D_traces'][index]['gate_result'],ensure_ascii=False),'evidence_before_json':json.dumps(before,ensure_ascii=False),'final_D_evidence_json':json.dumps(after,ensure_ascii=False),'D_prediction':d['d_prediction'],'NoGate_prediction':d['nogate_prediction'],'D_minus_NoGate_tokens':d['d_minus_nogate_total_tokens'],'D_log_sha256':p['d_record_sha256'],'NoGate_log_sha256':p['nogate_record_sha256'],'reviewer_type':'AI助手二次逐题复核；非独立盲审；非人类确认','reviewed_at_utc':'UTC '+timestamp,'human_confirmed':False,'human_review_status':'用户已明确延期，本轮不阻塞交付'})
    matrix=read(B/'pair_check_matrix.json'); check=matrix['norelation_pair_checks']; oldpair=list(csv.DictReader((B/'nogate_vs_norelation.csv').open(encoding='utf-8-sig',newline=''))); originals={(r['dataset'],r['id']):r for r in oldpair}
    census=[]
    for values in check['rows']:
        x=dict(zip(check['headers'],values)); key=x['dataset'],x['id']; source=originals[key]; v=verdicts.get(key)
        census.append({'dataset':key[0],'id':key[1],'question':source['question'],**{k:source[k] for k in ['nogate_prediction','norelation_prediction','nogate_em','norelation_em','nogate_f1','norelation_f1']},**{k:v0 for k,v0 in x.items() if k not in ['dataset','id']},'AI_review_scope':'预测不同，已逐题阅读证据复核' if v else '预测相同，工程逐题核验；不宣称证据链语义已判真','AI_score_driver':v['ai_score_driver'] if v else '预测相同','AI_finding':v['ai_finding'] if v else '预测相同不等于证据充分；此行完成固定评分/原句来源/调用与预算核验。','human_confirmed':False})
    pack=lambda a:{'headers':list(a[0]),'rows':[list(v.values()) for v in a]}
    dump(B/'AI_review_matrices.json',{'norelation_pair_checks':pack(census),'norelation_ai_review':pack(rows),'gate_audit_ai_reviewed':pack(gate_rows)})
    summary={'scope':'AI-only offline review; human review explicitly deferred by user. No new model/API requests, score changes or Holm regrouping.', '400_pair_engineering':read(B/'pair_check_summary.json'), 'prediction_different_semantic_reviews':56, 'unchanged_prediction_engineering_only':344, 'classification_counts':dict(counts),'EM_change_diagnostic_counts':dict(em_directions),'gate_AI_recheck_count':30,'gate_AI_recheck_classifications':dict(Counter(x['AI_recheck_classification'] for x in gate_rows)), 'human_confirmed_count':0,'human_stage':'deferred_by_user_not_a_delivery_blocker','reviewer_type':'single AI assistant, non-blind, not independent replication','source_dossier_sha256':sha(OLD/'audit_dossier.json'),'source_previous_annotations_sha256':sha(OLD/'audit_annotations.json'),'reviewed_at_utc':timestamp}
    dump(B/'AI_review_summary.json',summary)
    lines=['# NoRelation与NoGate逐题AI复核','','本轮按用户指示延期人审。此文件为单助手、非盲AI复核，不是人类确认；不修改原始预测、计分或任何既有Holm结果。','','400题均完成原句与哈希、固定评分、调用/token/预算核验；其中56题预测不同全部对照原句复核，40题评分变化、16题评分不变。其余344题预测相同，仅声明工程核验，不冒称完成独立语义真值判定。','']
    for row in rows:
        lines += [f"## {row['dataset']} / {row['id']}",'',row['question'],'',f"NoGate：{row['nogate_prediction']}（EM={row['nogate_em']}, F1={row['nogate_f1']:.6f}）",f"NoRelation：{row['norelation_prediction']}（EM={row['norelation_em']}, F1={row['norelation_f1']:.6f}）",'',f"AI分类：{row['ai_score_driver']}；环节：{row['ai_primary_stage']}。",row['ai_finding'],'']
        for label, field in [('双方共同原句','common_original_sentences_json'),('仅NoGate保留','nogate_only_original_sentences_json'),('仅NoRelation保留','norelation_only_original_sentences_json')]:
            lines += [label+'：','']
            evidence=json.loads(row[field]);lines += [f"- [{s['id']}] {s['title']}：{s['text']}" for s in evidence] if evidence else ['（无）']
            lines += ['']
        lines += [f"NoGate日志：{row['nogate_log_path']}",f"NoRelation日志：{row['norelation_log_path']}",'']
    (B/'AI_case_review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__':main()
