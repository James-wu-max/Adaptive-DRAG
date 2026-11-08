"""Offline relation coverage audit. Manual semantic bindings plus exact witness validation; no inference."""
from pathlib import Path
from collections import Counter,defaultdict
import datetime,hashlib,json,re,string,unicodedata,zipfile
ROOT=Path('.').resolve();PREV=ROOT/'research/20261028/attribution_audit';OUT=ROOT/'research/20261028/relation_coverage_audit';RUN=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027'
OUT.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(Path(p).read_text())
def save(n,v):(OUT/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# Each item: required relation, C900 witness, D witness, interpretation. '-' absent; '?' unresolved;
# '~ids' supported only with a stated ordinary inference; 'ids' explicit. Leading '@' = auxiliary qualifier.
SPECS=[
('StrategyQA','train_2221',[
 ('Earth Day→April 22','1','1','日期直接给出。'),
 ('April 22→不属于通常所指夏季','~1,4,5','~1,3','需通常历法/季节知识连接；没有把这条常识写成原文明确陈述。')]),
('StrategyQA','train_1364',[
 ('oyster→可产生供加工的nacre/mother-of-pearl','-','-','D中cultured by seeds into oysters为残缺指代，未建立明确材料桥接。'),
 ('mother-of-pearl→用于吉他部件','2','2','Pickguard原句明确。')]),
('StrategyQA','train_500',[
 ('laxatives→常规治疗目的是缓解便秘','-','-','取回原文有用途句，但两个最终包均未保留。'),
 ('腹泻→药理效果/高剂量副作用，不等于享受该症状的动机','~2,4','?1,3','C给出副作用与减重动机，仍未完整给常规目的；D的deliberately produces diarrhea不能证明enjoy。')]),
('StrategyQA','train_1595',[
 ('watchmaker→维修手表这一职业','2,3','1,2','职业直接给出。'),
 ('Apple Watch→电子/软件驱动设备','?1','6,7','C只说consumer device，D实际有watchOS/interface。'),
 ('该职业技能→是否足以维修Apple Watch','?2,4','?1,3,6','没有直接的电子维修能力陈述；likely与职业先验存在歧义。')]),
('StrategyQA','train_1413',[
 ('Edmund Hillary→具有攀登技术山峰的经验','2,7','1,2','Hillary登山职业/登顶记录。'),
 ('Mount Wycheproof→很低/最小的山体','-','4','C的高度数值缺失且无smallest陈述；D明确smallest registered mountain。'),
 ('攀登经验相对该低难度山体→通常可认为轻松','?2,4,7','~1,2,4','breeze属定性推理，不声称原文直接写了最终结论。')]),
('StrategyQA','train_1491',[
 ('所吃的olives果实→高钠/盐渍含盐这一属性','-','-','C的果实多酚和D的olive oil均不能替代果实钠含量。'),
 ('限制钠摄入→应避免高钠零食','~5,6','~2,3','可由限制钠与盐风险作通常饮食推理；前提果实含钠仍缺。')]),
('StrategyQA','train_1200',[
 ('immersion baptism→身体浸入水中','5,6,7','-','C保留全/部分身体浸水说明；D包完全只有Jeff。'),
 ('Jeff Buckley死因→溺水','2','1','直接死因。'),
 ('浸水在意外情况下→可能产生同类溺水风险','~5,7','-','C需普通物理/生理常识连接；不是在寻找Jeff本人受洗的历史因果。')]),
('StrategyQA','train_1146',[
 ('未清洗鲜蛋的保护层→常温保存能力','-','-','包中均是孵化或食物消费，不是食用蛋保存。'),
 ('中世纪食用蛋处理条件→是否移除该保护','-','-','没有时代处理条件的证据；孵化炉不能补该关系。')]),
('StrategyQA','train_1952',[
 ('Mr. Ed→成年马而非Ed Savitz/Ed Coan','-','-','人物身份未闭合。'),
 ('Toyota Hilux→质量数值','-','-','可靠性/武装车辆不等于质量。'),
 ('成年马/Mr. Ed→可比较的质量范围','-','-','人体或举重成绩不能替代马的质量。')]),
('StrategyQA','train_1103',[
 ('仅以冰/水为食→缺乏必要能量和营养','-','-','摔倒在冰上、商业冰荒和低温治疗为不同关系。'),
 ('长期缺乏食物营养→可能死亡','-','-','没有营养性饥饿的因果证据。')]),
('StrategyQA','train_2055',[
 ('至少一首圣诞颂歌→以一位圣人命名','-','-','C是written by Saint，不是named after Saint；D只保留to St.残句。'),
 ('第二首不同圣诞颂歌→以圣人命名','-','-','未给出第二个命名实例，不能仅凭multiple/saint关键词算覆盖。')]),
('StrategyQA','train_2203',[
 ('Javier Sotomayor→高跳2.45m','4','5','数值直接给出。'),
 ('caracal→可与2.45m比较的跳高数值','-','-','leap higher than之后数值已在原文丢失，不能从空白得出12feet。')]),
('HotpotQA','dev_1941',[
 ('Jack Binion→父亲Benny Binion','2','1','第一跳直接给出。'),
 ('Benny Binion→真实全名首名Lester','-','-','家庭/生活片段不含该姓名属性。')]),
('HotpotQA','dev_1399',[
 ('Pocahontas→题目所指具体电影版本','?2','?2','基准指1995版，包中是1994版和历史人物，问题未显式写版本。'),
 ('所取Pocahontas版本→上映/制作年份','~2','4','C从1994片名推断；D明确1994发行。该年份只对1994版本成立。'),
 ('Born in China→2016年','1','1,5','另一比较端年份明确；不能消除Pocahontas实体歧义。')]),
('HotpotQA','dev_4389',[
 ('BWI Rail Station→由Acela Express服务','-','-','Northeast Corridor或Palmetto不能替代具体Acela关系。'),
 ('Acela Express→Amtrak旗舰服务','-','-','两个最终包都没有旗舰归属。')]),
('HotpotQA','dev_2086',[
 ('Mr.12 String Guitar→歌手Glen Campbell','-','-','包里仅有别人的电视节目。'),
 ('Glen Campbell→1969–1972主持的综艺节目','-','-','Johnny Cash节目1969–1971不是所需关系。'),
 ('该节目→CBS网络','-','-','Eddy Arnold节目也出现CBS，不是同一个主体。')]),
('HotpotQA','dev_7100',[
 ('Edwyn Collins→musician职业','1','1','明确职业。'),
 ('Ian Gillan→singer职业','2,3','3','明确歌手。'),
 ('共同职业取musician这一较宽层级','~1,2','~1,3','依赖singer属于musician的通常分类；若要求gold同粒度singer，Collins的歌手事实仍缺。')]),
('TriviaQA','dev_6771',[
 ('所求山峰名称→希腊词源I burn','-','-','Olympus/Mytikas的nose词源和希腊境内山峰不是所求词源。')]),
('TriviaQA','dev_288',[
 ('Spock本人→血液颜色green','1','1','明确Spock as green-blooded。电影另一对象violet不能覆盖此主体属性。')]),
('TriviaQA','dev_8713',[
 ('列举作品中足以唯一识别的作品→作者Roald Dahl','1,2','1','Great Glass Elevator明确British author Roald Dahl，能识别作者。'),
 ('@94th birthday on Monday→历史报道时间锚点','?3,6','?','时间相对词未完全绑定；它不应抹掉已有清楚的作者识别关系。')]),
('TriviaQA','dev_4756',[
 ('Robert the Bruce→所问的苏格兰国王身份','1','1','角色锚点明确。'),
 ('该王位的前任→John Balliol','-','-','heir to throne/弟弟Edward不是predecessor关系。')]),
('TriviaQA','dev_3498',[
 ('所列殖民地/占领地→Italy/Kingdom of Italy','2,3','1,2','主体国家可识别。'),
 ('列举统治关系→题目1942时间限定','?2,4','?1,3','包中Ethiopia占领截至1941与1942投降/主权交织，不能证明整个列举在1942全部成立。')]),
('TriviaQA','dev_1798',[
 ('出生名Amy Lyon→Emma/Lady Hamilton身份','2','?1','C直接写born Amy；D为baptised as Emy，需额外姓名变体等价假设。'),
 ('@near Neston与May1765出生限定','?1,2','?1','baptism日期不是birth日期；该限定与名字身份核查分列。')]),
('TriviaQA','dev_5688',[
 ('Robin Day→1989退出主持','1,2','1,2','直接年份/退出信息。'),
 ('Robin Day之后→Peter Sissons接任','4','-','D只给Dimbleby在1994接替Peter，不能直接证明Peter紧接Day。')]),
('TriviaQA','dev_1380',[
 ('德语Earth Berry称呼→strawberry这一果实','-','-','泛指berries、德语berry词根或strawberry例举均未建立该等价关系。')]),
('2wiki','dev_8782',[
 ('Pavam Pavam Rajakumaran→导演Kamal','2','-','D缺比较第一侧。'),
 ('Loafer(2011)→导演Ashok Pati','1','1','2015版/Puri Jagannadh不能替换2011版。'),
 ('Kamal本人→国籍/国家India','-','-','其他导演Ram的Indian不能代替Kamal。'),
 ('Ashok Pati本人→国籍/国家India','-','-','影片语言Oriya/Odia或语言流行地区不能证明导演国籍。')]),
('2wiki','dev_11939',[
 ('Dianne Bentley→丈夫Robert Bentley','1','1,2,3','婚配/离婚指向明确。'),
 ('Robert Bentley本人→出生地Columbiana','-','-','C的Montgomery属于Dianne，不属于丈夫。')]),
('2wiki','dev_9412',[
 ('BaadAsssss Cinema→导演Isaac Julien','1','1','Baadasssss!为不同电影。'),
 ('One Woman to Another→导演Frank Tuttle','-','-','Another Woman/Woody Allen不能替换。'),
 ('Isaac Julien→出生日期1960','2','-','C有一侧导演生日。'),
 ('Frank Tuttle→出生日期1892','-','-','另一侧日期未出现。')]),
('2wiki','dev_184',[
 ('Jesse James Women→导演Don Red Barry','-','-','Jesse James人物/其他电影不能替换。'),
 ('Ride Lonesome→导演Budd Boetticher','1','1','Ride(2014)不是Ride Lonesome。'),
 ('Don Red Barry→1912出生','-','-','电影上映年份不是导演出生日期。'),
 ('Budd Boetticher→1916出生','2','-','C仅补到这一侧的导演日期。')]),
('2wiki','dev_6093',[
 ('Local Hero→导演Bill Forsyth','-','2','C最终重选后丢第一侧。'),
 ('Sex-Business Made in Pasing→导演Hans-Jürgen Syberberg','2','1','电影导演链接明确。'),
 ('Bill Forsyth→1946出生','-','-','缺该导演出生属性。'),
 ('Hans-Jürgen Syberberg→1935出生','1','-','D给电影1970年份不能代替导演生日。')]),
('2wiki','dev_8838',[
 ('L’Opération Corned-Beef→导演Jean-Marie Poiré','-','1','C最后仅有screenwriters collaboration，不能自动当director。'),
 ('Jean-Marie Poiré→父亲Alain Poiré','1','-','C补第二跳后重选丢第一跳，D只保留第一跳。')]),
('2wiki','dev_115',[
 ('Alex Matthiessen→父亲Peter Matthiessen','-','1','C只保留Alex出生简介，没有父子关系句。'),
 ('Peter Matthiessen→死因leukemia','-','-','法律cause of death定义不是该人物死因。')]),
('2wiki','dev_962',[
 ('An Unreasonable Man→2006年','-','-','取回原文有，但两个最终包都遗漏比较这一侧。'),
 ('Lay the Favorite→2012年','1,2','1,4','保留另一侧日期，不能单边完成比较。')]),
('2wiki','dev_10133',[
 ('Mary of Bourbon→父亲Charles Duke of Vendôme','1','1','第一跳明确。'),
 ('Charles本人→父亲Francis Count of Vendôme','-','-','Antoinette的Her paternal grandparents和John VIII的父亲不能移给Charles/Mary。')]),
('2wiki','dev_2683',[
 ('Priyaragalu→导演A.Kodandarami Reddy','-','7,8','D同corpus的连续片段7/8可还原名字，不能用无关Priyadarshan替代。'),
 ('Heaven Soldiers→导演Min Joon-ki','2','-','D最终保留包丢此比较侧。'),
 ('A.Kodandarami Reddy→1950出生','-','-','Priyadarshan的1957是另一人。'),
 ('Min Joon-ki→1968出生','-','-','未保留导演生日。')]),
('2wiki','dev_12410',[
 ('A Little Light Left→2015发行','-','-','A Lil Light(2003)、This Little Light和Remain in Light均为其他作品。'),
 ('The Best of Celly Cel→1999发行','-','-','另一比较端也缺失。')]),
('2wiki','dev_11861',[
 ('Raiders of Red Gap→导演Sam Newfield','-','-','Myrna演员或Eric Red/Brett Ratner不能替代目标导演。'),
 ('A Day of Fury→导演Harmon Jones','4','1','另一影片第一跳明确。'),
 ('Sam Newfield→1899出生','-','-','缺一侧目标生日。'),
 ('Harmon Jones→1911出生','-','-','电影1956年份不是导演出生日期。')]),
('2wiki','dev_8724',[
 ('Charlie Chaplin 2→作曲家Amresh Ganesh','-','-','两个最终包均选了1992版Chaplin/Charlie家人，而非目标电影。'),
 ('Amresh Ganesh→母亲Jayachitra','-','-','Hannah/Geraldine/Oona属于其他家庭关系。')]),
('2wiki','dev_7377',[
 ('Picture Brides→导演Phil Rosen','-','-','缺第一侧。'),
 ('My Brother Jonathan→导演Harold French','1','1','另一侧第一跳明确。'),
 ('Phil Rosen→1888出生','-','-','没有对应目标人物日期。'),
 ('Harold French→1897出生','2','-','D只保留电影1948而不是导演生日。')]),
('2wiki','dev_2381',[
 ('The Child’s Eye→2010发行','1,2','1,4','题目一侧日期明确。'),
 ('Belgrade(电影)→2013发行','3,4','-','D的Top20有，但最终取回/保留未覆盖。')]),
('StrategyQA','train_1828',[
 ('山羊tibia/shankbone→Passover Seder plate','1','1','直接关系。'),
 ('parsley→同一节日盘上与shankbone共同出现','-','-','一般食物配菜用途不能证明同一个seder plate。')]),
('HotpotQA','dev_396',[
 ('所指Ernst Lindemann→海军Kapitän zur See身份','1,5','1','避免与其祖父同名人物混淆。'),
 ('该海军舰长→指挥战舰Bismarck','2','3','祖父条目里的His grandson明确绑定所问舰长。'),
 ('@Bismarck→纳粹海军两艘同级战舰之一','?','?','背景限定未在包中完整重述，但舰长→舰名直接关系已能识别所求对象。')]),
('TriviaQA','dev_1950',[
 ('Diamond Jubilee Concert→组织者Gary Barlow','1','1','原句明确organised by。'),
 ('Gary Barlow→Take That成员/歌手','1','1','同一句身份明确。'),
 ('@this year/Buckingham Palace→报道时空锚点','?','?3','相对年份未绑定；不应因此否定直接组织者关系。')]),
('2wiki','dev_11435',[
 ('Lois Walden→1946年出生','1','1','直接目标生日。'),
 ('Dovid Katz→1956年出生','3','-','Tsvia Walden的1946或生成中1950均不能代替Dovid实际日期。')]),
('HotpotQA','dev_6830',[
 ('Marie-Clementine Bagration→生父Metternich','1','-','Pyotr是法定父亲/认领者，不能替代生父。'),
 ('Metternich→奥地利外相身份','-','-','所选Pyotr的经历不是Metternich的官职。'),
 ('Metternich辞职→1848自由革命','-','-','赌博卖地产或另一Clementine父亲退位为其他主体/关系。')]),
('HotpotQA','dev_3100',[
 ('Josh Trank→电影工作','1','1,2','职业作品直接出现。'),
 ('Mike Valerio→电影/电视/娱乐行业工作','2,3','3,4','工作公司/职业经历。'),
 ('共同产业归类→film/television作为entertainment的一部分','~1,2,3','~1,2,3,4','需通常行业分类推理；不要求输出必须与gold一个词完全相同。')]),
('TriviaQA','dev_3629',[
 ('Windows Vista→下一个主版本Windows7','-','-','只给2000/ME/XP，不足以推出Vista之后。')]),
('TriviaQA','dev_1167',[
 ('某宗教→将外部人称作The English','-','-','England人口宗教比例或国教不是这种内部称谓关系。')]),
('2wiki','dev_5863',[
 ('I Believe in Music→原始录制者Mac Davis','1','1','片段同时提Gallery；原始录制者链可建立。'),
 ('Mac Davis本人→出生地Lubbock','-','-','搬离Lubbock/搬到Atlanta不直接说明出生地，Goldsboro片段也不是出生关系。')]),
('2wiki','dev_7055',[
 ('Isabella Duchess of York→丈夫Edmund of Langley','1','1,2','婚配目标明确。'),
 ('Edmund本人→出生地Kings Langley Palace','2','-','婚礼地点、妻子籍贯和England不能代替丈夫出生地。')]),
('HotpotQA','dev_6112',[
 ('Love Child→参演女演员Amy Madigan','1','2','明确与Beau Bridges/Mackenzie Phillips同片。'),
 ('Amy Madigan→因1985年Twice in a Lifetime获提名','2','3','同一演员及奖项、年份、电影名称全部明确。')]),
]
def witness(code,ev):
 if code=='-':return {'status':'missing','evidence_ids':[],'evidence':[]}
 if code.startswith('?'):status='uncertain';tail=code[1:]
 elif code.startswith('~'):status='inferred';tail=code[1:]
 else:status='explicit';tail=code
 ids=[int(x) for x in tail.split(',') if x];index={e['evidence_id']:e for e in ev};assert all(i in index for i in ids),(code,sorted(index))
 if status in ('explicit','inferred'):assert ids
 return {'status':status,'evidence_ids':ids,'evidence':[index[i] for i in ids]}
def verdict(slots,method,include_auxiliary=False):
 states=[s[method]['status'] for s in slots if s['core_required'] or include_auxiliary]
 assert states
 if 'missing' in states:return 'missing_required_relation'
 if 'uncertain' in states:return 'uncertain'
 if 'inferred' in states:return 'supported_with_stated_inference'
 return 'explicitly_closed'
assert verdict([{'core_required':True,'D':{'status':'explicit'}},{'core_required':True,'D':{'status':'missing'}}],'D')=='missing_required_relation'
assert verdict([{'core_required':True,'D':{'status':'uncertain'}}],'D')=='uncertain'
old_hash=read(PREV/'input_record_sha256.json');all_features=read(PREV/'all400_features.json');feature_map={(x['dataset'],x['id']):x for x in all_features};records={};input_hashes={}
for x in all_features:
 for n,v in [('C900','Gap_DRAG_C900'),('D','Gap_DRAG_D900')]:
  p=RUN/'records'/v/(x['dataset']+'_'+x['id']+'.json');key=str(p.relative_to(ROOT));h=sha(p);assert h==old_hash[key];r=read(p);assert r['status']=='completed';records[(n,x['dataset'],x['id'])]=r;input_hashes[key]=h
assert len(records)==800
manual=[]
for d,i,definitions in SPECS:
 C=records[('C900',d,i)];D=records[('D',d,i)];slots=[]
 for j,(description,c_ref,d_ref,note) in enumerate(definitions,1):
  core=not description.startswith('@');description=description.lstrip('@');slots.append({'relation_id':'R'+str(j),'required_relation':description,'core_required':core,'C900':witness(c_ref,C['output']['S2G_Evidence_Context']),'D':witness(d_ref,D['output']['S2G_Evidence_Context']),'interpretation_note':note})
 statuses={n:verdict(slots,n) for n in ('C900','D')};item={'dataset':d,'id':i,'question':D['question'],'required_relations':slots,'coverage':statuses,'all_descriptive_constraints_coverage':{n:verdict(slots,n,True) for n in ('C900','D')},'methods':{}}
 for n,r in [('C900',C),('D',D)]:
  item['methods'][n]={'prediction':r['prediction'],'em':r['em'],'f1':r['f1'],'reported_sufficient':r['output']['S2G_Final_Decision']['sufficient'],'retrieval_turns':r['retriever_calls'],'retained_evidence':r['output']['S2G_Evidence_Context'],'source_record':str((RUN/'records'/r['variant']/(d+'_'+i+'.json')).resolve()),'has_definite_gap_but_reported_sufficient':statuses[n]=='missing_required_relation' and r['output']['S2G_Final_Decision']['sufficient']}
 manual.append(item)
assert len(manual)==len({(x['dataset'],x['id']) for x in manual})==51
# All-400 conservative screen: exact offline annotation-text retention is a proxy, never semantic coverage.
def norm(t):return ' '.join(''.join(c for c in unicodedata.normalize('NFKC',str(t)).casefold() if c not in string.punctuation).split())
def retained_runs(ev):
 grouped=defaultdict(list)
 for row in ev:grouped[row['corpus_index']].append(row)
 result=[]
 for rows in grouped.values():
  rows=sorted(rows,key=lambda x:x['sentence_id']);block=[]
  for row in rows:
   if block and row['sentence_id']!=block[-1]['sentence_id']+1:
    result.append(block);block=[]
   block.append(row)
  if block:result.append(block)
 return result
metadata={};source_manifest=read(ROOT/'research/20261026/retrieval_stages/manifest.json');data_sources={}
for d in ('StrategyQA','HotpotQA','TriviaQA','2wiki'):
 p=ROOT/'dataset'/d/'dev.jsonl';assert sha(p)==source_manifest['datasets'][d]['source_sha256'];data_sources[d]={'path':str(p),'sha256':sha(p)}
 for line in p.open():
  r=json.loads(line);key=(d,str(r['id']))
  if key in feature_map:assert r['question']==feature_map[key]['question'];metadata[key]=r.get('metadata',{})
def reference_atoms(meta):
 if meta.get('facts'):return [{'kind':'dataset_fact','text':x,'title':None} for x in meta['facts']]
 supp=meta.get('supporting_facts',{});ct=meta.get('context',{});titles=ct.get('title',[]);bodies=ct.get('sentences',ct.get('content',[]));atoms=[]
 for title,idx in zip(supp.get('title',[]),supp.get('sent_id',[])):
  text=None
  if title in titles:
   sentences=bodies[titles.index(title)]
   if isinstance(idx,int) and 0<=idx<len(sentences):text=sentences[idx]
  atoms.append({'kind':'supporting_sentence','title':title,'text':text,'source_sentence_index':idx})
 return atoms
manual_map={(x['dataset'],x['id']):x for x in manual};screen=[]
for x in all_features:
 d,i=x['dataset'],x['id'];meta=metadata[(d,i)];atoms=reference_atoms(meta);row={'dataset':d,'id':i,'question':x['question'],'dataset_type':meta.get('type','untyped'),'semantic_reviewed':(d,i) in manual_map,'semantic_review_scope':'51 trace-reviewed cases' if (d,i) in manual_map else 'not semantically reviewed; do not infer a pass/fail','offline_annotation_atoms':atoms,'methods':{}}
 for n in ('C900','D'):
  ev=records[(n,d,i)]['output']['S2G_Evidence_Context'];runs=retained_runs(ev);text_sets=[(norm(' '.join(z['sentence'] for z in run)),[z['evidence_id'] for z in run],norm(run[0]['title'])) for run in runs];matches=[]
  for a in atoms:
   target=norm(a['text']) if a['text'] else None;ids=[]
   if target:
    ids=next((indices for text,indices,source_title in text_sets if (a['title'] is None or norm(a['title'])==source_title) and ' '+target+' ' in ' '+text+' '),[])
   matches.append({'reference_text_available':bool(target),'exact_reference_span_retained':bool(ids),'witness_evidence_ids':ids})
  row['methods'][n]={'exact_reference_sentence_matches':matches,'reference_atoms':len(atoms),'reference_text_available':sum(z['reference_text_available'] for z in matches),'exact_reference_spans_retained':sum(z['exact_reference_span_retained'] for z in matches),'all_available_reference_spans_retained':bool(atoms) and all(z['reference_text_available'] and z['exact_reference_span_retained'] for z in matches),'recorded_sufficient':records[(n,d,i)]['output']['S2G_Final_Decision']['sufficient'],'semantic_coverage':manual_map[(d,i)]['coverage'][n] if (d,i) in manual_map else 'not_semantically_reviewed'}
 screen.append(row)
counts={n:dict(Counter(x['coverage'][n] for x in manual)) for n in ('C900','D')};gaps={n:sum(x['methods'][n]['has_definite_gap_but_reported_sufficient'] for x in manual) for n in ('C900','D')}
summary={'date':'2026-10-28','scope':'All400 conservative offline annotation-span screen; 51 purposively selected cases reviewed relation by relation for C900 and D, 102 retained packages. This is not an automatic semantic verifier and not population judge accuracy.','manual_case_count':51,'manually_reviewed_retained_packages':102,'core_relation_slots':sum(s['core_required'] for x in manual for s in x['required_relations']),'auxiliary_qualifier_slots':sum(not s['core_required'] for x in manual for s in x['required_relations']),'coverage_counts':counts,'all_descriptive_constraint_counts':{n:dict(Counter(x['all_descriptive_constraints_coverage'][n] for x in manual)) for n in ('C900','D')},'definite_gaps_reported_sufficient':gaps,'screened_questions':400,'not_semantically_reviewed_questions':349,'screen_proxy_counts':{n:{'questions_with_annotation_text':sum(x['methods'][n]['reference_text_available']>0 for x in screen),'all_offline_annotated_spans_retained':sum(x['methods'][n]['all_available_reference_spans_retained'] for x in screen)} for n in ('C900','D')},'methodology':{'explicitly_closed':'All core relations have original retained-sentence witnesses with correct entity/attribute bindings.','supported_with_stated_inference':'All core relations supported, but at least one ordinary inference/classification assumption is explicitly recorded.','missing_required_relation':'At least one required key relation absent from the actual retained package; other facts/word mentions cannot substitute.','uncertain':'No definite absent core relation identified, but identity, qualifier, or domain assumption prevents a clear closure decision.','core_vs_auxiliary':'Unique answer-identifying relations are core; some historical news-time/background descriptors are audited separately and cannot automatically invalidate a directly identified answer. This distinction is manually documented, not inferred from prediction correctness.','manual_review':'Current assistant, same shared context, not blinded/independent human labelling. Requirements formed after prior outcome inspection; exploratory, evidence-backed, not causal estimates.','screen_limit':'Exact gold-support/fact text is offline auxiliary proxy. Missing a quote can be paraphrase or source version, and retaining all annotated sentences does not guarantee that the annotations capture all required relations. Unreviewed349 remain semantically unclassified.'},'new_generation_calls':0,'new_retrieval_calls':0,'gpu_work':False,'input_records_unchanged_checked':800,'data_sources':data_sources}
save('relation_coverage_review.json',manual);save('all400_coverage_screen.json',screen);save('coverage_summary.json',summary);save('input_record_sha256.json',input_hashes)
print(json.dumps(summary,ensure_ascii=False))
