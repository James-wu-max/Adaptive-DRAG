"""Publish the server-only offline key-relation coverage checklist."""
from pathlib import Path
from collections import Counter
import datetime,hashlib,json,re,zipfile
ROOT=Path('.').resolve();OUT=ROOT/'research/20261028/relation_coverage_audit';RUN=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def table(headers,rows):return ['| '+' | '.join(headers)+' |','|'+'|'.join('---' for _ in headers)+'|']+['| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in r)+' |' for r in rows]+['']
cases=read(OUT/'relation_coverage_review.json');summary=read(OUT/'coverage_summary.json');screen=read(OUT/'all400_coverage_screen.json');index={(r['dataset'],r['id']):r for r in cases}
labels={'explicit':'原句明确支持','inferred':'需列明推理/分类假设','missing':'保留包未建立','uncertain':'无法明确认定'}
verdict={'explicitly_closed':'核心关系明确闭合','supported_with_stated_inference':'依赖已列明的推理假设','missing_required_relation':'缺少至少一个核心关系','uncertain':'实体/限定/先验存在歧义'}
for key,digest in read(OUT/'input_record_sha256.json').items():assert sha(ROOT/key)==digest
contract=read(RUN/'comparison_contract.json')
for key,digest in contract['source_sha256'].items():assert sha(ROOT/key)==digest
prev=ROOT/'research/20261028/attribution_audit';assert sha(prev/'ATTRIBUTION_AUDIT_BUNDLE.zip')==(prev/'ATTRIBUTION_AUDIT_BUNDLE.sha256').read_text().split()[0]
assert index[('2wiki','dev_2381')]['coverage']['C900']=='explicitly_closed' and index[('2wiki','dev_2381')]['coverage']['D']=='missing_required_relation'
assert index[('2wiki','dev_11435')]['methods']['D']['em']==1 and index[('2wiki','dev_11435')]['coverage']['D']=='missing_required_relation'
assert index[('HotpotQA','dev_6112')]['methods']['D']['em']==0 and index[('HotpotQA','dev_6112')]['coverage']['D']=='explicitly_closed'
assert index[('2wiki','dev_8838')]['coverage']['C900']==index[('2wiki','dev_8838')]['coverage']['D']=='missing_required_relation'
# A split name counts only because both original adjacent pieces are actually retained.
p=index[('2wiki','dev_2683')]['required_relations'][0]['D']['evidence'];assert p[0]['corpus_index']==p[1]['corpus_index'] and p[1]['sentence_id']==p[0]['sentence_id']+1
checks=[]
for c in cases:
 checks.append({'dataset':c['dataset'],'id':c['id'],'question':c['question'],'D_missing_core_relations':[s['required_relation'] for s in c['required_relations'] if s['core_required'] and s['D']['status']=='missing'],'C900_missing_core_relations':[s['required_relation'] for s in c['required_relations'] if s['core_required'] and s['C900']['status']=='missing'],'D_reported_sufficient':c['methods']['D']['reported_sufficient'],'D_should_not_accept_sufficiency_on_current_package':c['methods']['D']['has_definite_gap_but_reported_sufficient'],'D_core_status':c['coverage']['D'],'scope':'offline audit labels only; not a deployed controller or predicted recovery count'})
save('required_followups.json',checks)
casedir=OUT/'cases';casedir.mkdir(exist_ok=True)
def proof(s,model):
 w=s[model];parts=[f"{labels[w['status']]}。"]
 for e in w['evidence']:parts.append(f"E{e['evidence_id']} [{e['title']}] {e['sentence']}")
 if not w['evidence']:parts.append('无可引用的保留句。')
 return ' '.join(parts)
for c in cases:
 lines=['# '+c['dataset']+'/'+c['id'],'','问题：'+c['question'],'','核查来源：当前助手逐句审阅，非独立盲审；答案正误不作为关系是否覆盖的标签。','']
 lines+=table(['方法','核心关系状态','含全部描述限定的状态','模型判充分','最终答案（仅对照）'],[[n,verdict[c['coverage'][n]],verdict[c['all_descriptive_constraints_coverage'][n]],c['methods'][n]['reported_sufficient'],c['methods'][n]['prediction']] for n in ('C900','D')])
 lines+=['## 必要关系逐项核对','']
 lines+=table(['关系','核心/附加','C900实际原句','D实际原句','解释'],[[r['relation_id']+' '+r['required_relation'],'核心' if r['core_required'] else '附加限定',proof(r,'C900'),proof(r,'D'),r['interpretation_note']] for r in c['required_relations']])
 for n in ('C900','D'):
  lines+=['## '+n+'全部实际保留句','']
  for e in c['methods'][n]['retained_evidence']:lines += [f"- E{e['evidence_id']}；{e['title']}；corpus_index={e['corpus_index']}，sentence_id={e['sentence_id']}：{e['sentence']}"]
  lines+=['','原记录：`'+c['methods'][n]['source_record']+'`。','']
 (casedir/(c['dataset']+'_'+c['id']+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
lines=['# 实际保留证据的关键关系覆盖核查','','## Material Passport','','- Origin Skill: academic-research-suite / experiment-agent；核查脚本使用标准库。','- Date: 2026-10-28（北京时间）。','- Verification Status: ANALYZED；800条C900/D输入记录、4个数据源与运行源码哈希核对通过。','- 范围：全400题保守文本筛查；其中51个已有审阅案例逐关系语义核查，比较102个最终保留包，共118项核心关系、4项附加限定。','- 抽样：51题包含40个Original对/D错、4个确定性进步对照、6个额外F1下降案例和1个同证据反例，明显偏向故障案例，不能据此估计400题总体覆盖率/误判率。','- 核查者：当前助手，单一、共享上下文、非盲审、非独立人工标注；关系清单为结果查看后的探索性判读。','- 计算：新增生成0次、新增检索0次、无GPU/索引加载；没有修改在线方法，也没有复制结果到本地。','- gold与支持标注仅帮助本次离线定义基准所指实体/关系，没有输入任何在线模型；不得把这些离线标签直接搬成线上能力。','',
'## 结果','','在已逐句核查的51题中，D有38题缺至少一个核心关系，其中34题仍判充分。C900也有34题最终证据不完整，但只有5题仍判充分；其余多以不充分/检索轮次耗尽结束。这个故障队列上的数量不能称为总体充分性误判率。','']
order=['explicitly_closed','supported_with_stated_inference','missing_required_relation','uncertain']
lines+=table(['核心关系核查状态','C900（51题）','D（51题）'],[[verdict[k],summary['coverage_counts']['C900'].get(k,0),summary['coverage_counts']['D'].get(k,0)] for k in order])
lines+=['明确闭合只表示核心答案识别关系有原句支持，不代表全部描述限定都已证实。另把生日报道时态、演唱会相对年份等4项附加限定列出；如果强制要求所有描述限定也闭合，C900明确闭合降为6题、D为2题，其余相应转为不确定，明细仍保留。哪些属于核心与附加是显式记录的语义判断，不是自动验证器的定理。','',
'## 判定时检查什么','','1. 主体一致：妻子的出生地不能给丈夫；Antoinette的祖父不能给Mary；别的演员/同名电影不能替换目标。','2. 属性/关系一致：电影上映年不能给导演出生年；继承人不能给前任；written by a Saint不能给named after a Saint；语言流行地区不能直接给导演国籍。','3. 链条完整：电影→导演→父亲、歌曲→演唱者→出生地等每个必要跳都必须在实际保留包里，不能只在累计候选或某个历史轮次出现过。','4. 比较双边完整：需要两对象、两属性，再进行时间/大小/国别比较；单边日期不能得出两边先后。','5. 指针真实：每个支持关系都列出E编号、标题和原句。缩写断句只有在两段都实际保留、且同来源连续时才允许重新连接。','6. 不把答对当作覆盖：核心关系缺失仍可能凭参数知识或猜测答对；关系闭合也可能在回答阶段答成错误对象。','',
'## 代表案例与具体应补什么','']
examples=[('2wiki','dev_8838','电影→导演→父亲','C900有Alain是Jean-Marie父亲，但最终仅保留电影的编剧合作信息，缺电影→导演；D有电影→Jean-Marie，缺父亲。两者各缺一跳。'),('2wiki','dev_6093','两片→两导演→两位导演出生日期','D有两个导演名字，两个出生日期都无；1970/1983是电影年份。C900补到Hans的1935，却丢了Local Hero/Bill这边。'),('2wiki','dev_2381','两片→各自发行年份','C900最终保留2010与2013，链条闭合；D仅保留2010，缺Belgrade日期却判充分。'),('2wiki','dev_11939','Dianne→丈夫Robert→Robert出生地','D只到丈夫身份，缺出生地；C900包中的Montgomery属于Dianne，不属于Robert。'),('2wiki','dev_11435','Lois与Dovid→各自出生日期','C900保留1946与1956；D只有Lois与无关Tsvia的1946，即使最终答对也不覆盖Dovid。'),('HotpotQA','dev_6112','Love Child→Amy→获提名的1985电影','C900和D都明确覆盖，D却回答演员Amy而不是电影Twice in a Lifetime；此题应检查回答目标，继续检索并非必要补证。'),('TriviaQA','dev_288','Spock→其血液颜色','C900与D原句都明确green-blooded；D答Violet属于对象属性误读，不是该核心关系缺失。')]
lines+=table(['案例','题目要求','实际核查'],[[f'[{d}/{i}](cases/{d}_{i}.md)',need,note] for d,i,need,note in examples])
lines+=['## 当前保护机制为什么仍会漏关系','','代码中的coverage groups把模型已选中的句子作为预算单元，确保这些句子尽量不被预算拆散；它并没有独立验证题目要求的全部关系是否一开始就被选入。只选电影→导演，也能形成格式合法、预算内的完整组，但缺导演→出生日期。','MergedCoverageDRAG._s2g_judge目前会拦空证据、坏指针、八句过滤和预算删句，然后接受模型给出的充分性；它没有逐项的题目关系清单约束。上述34个有缺口却判充分的案例没有因此成为格式或预算违规，所以需要检查语义覆盖。此次只核查，未改这段在线逻辑。','C900累计重选也可能在补到第二跳后忘掉第一跳，不能用候选池里曾经出现过事实代替最终保留包证明。完整链必须在当前最终包同时存在。','',
'## 全400题筛查做了什么、没做什么','','全400题都已比对C900/D实际保留包。对有可用数据集facts/supporting sentences的286题，做了同实体来源约束下的规范化原文片段保留检查；对支持句的重连只使用同corpus_index且sentence_id连续的保留片段。','该保守匹配找到C900有10题、D有4题完整包含所有原标注支持片段。这个数不是语义覆盖率：旧版支持句与Wiki18文字可能不同，标注也可能不全；部分TriviaQA没有支持句。匹配不到只代表无法从逐字片段确认，不能判成未覆盖。即使全匹配也不保证标注已经包括所有必要关系。','剩余349题在all400_coverage_screen.json中明确记为not_semantically_reviewed，没有根据答案是否正确、标题出现或答案词重合伪造语义通过/失败。51题逐句结果与全量代理筛查分别保存。','',
'## 每题具体核查清单','']
lines+=table(['案例','C900核心关系','D核心关系','D判充分','D仍缺的核心关系'],[[f"[{x['dataset']}/{x['id']}](cases/{x['dataset']}_{x['id']}.md)",verdict[x['coverage']['C900']],verdict[x['coverage']['D']],x['methods']['D']['reported_sufficient'],'；'.join(s['required_relation'] for s in x['required_relations'] if s['core_required'] and s['D']['status']=='missing') or '无明确缺口；详见推理/歧义记录'] for x in cases])
lines+=['## 下一步可使用的检查条件','','线上若要落实，应先从问题自身列出必要关系，再让每项关系引用实际保留的E编号并确认主体、属性、时间/版本绑定；不能用离线gold答案或支持事实填充在线需求。','有任一明确核心缺口，就不能接受充分；若仍有原定检索预算，应只补该缺口，预算耗尽时保留不充分状态。未知/歧义应保守处理。核心已闭合却答错的案例，应检查回答目标和推理，不要机械追加检索。','这份材料是离线核查清单及回归依据，不是已经部署的自动语义判定器，也没有估计加门槛后能恢复几题或还能省多少token。原三轮回答/九次调用没有改变。','',
'## 文件与复算','','- relation_coverage_review.json：51题118项核心关系、4项附加限定与逐句E指针。','- required_followups.json：每题明确缺哪些关系及充分性冲突标记，不是在线gold规则。','- all400_coverage_screen.json：全量保守片段筛查，未语义审阅349题明确保留unknown范围。','- cases/：51份中文逐题核查，包含两个方法的完整实际保留包。','- coverage_summary.json、coverage_validation.json：范围、统计与输入/源码哈希核对。','- RELATION_COVERAGE_AUDIT_BUNDLE.zip及.sha256：服务器材料包。','',
'复算：先运行check_relations.py，再render_relation_report.py。重新运行会复用本助手记录的语义判读，不构成独立盲审；不会生成模型答案或发起检索。','']
(OUT/'RELATION_COVERAGE_REPORT_ZH.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
status={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ANALYZED','input_records_hash_checked':800,'input_data_sources_hash_checked':4,'runtime_source_hash_checked':len(contract['source_sha256']),'previous_attribution_bundle_unchanged':True,'relation_cases':51,'core_relations':summary['core_relation_slots'],'qualifier_relations':summary['auxiliary_qualifier_slots'],'evidence_references_validated':True,'new_generation_calls':0,'new_retrieval_calls':0,'online_controller_modified':False,'local_artifact_copy':False,'limits':'Single-assistant, post-outcome, fault-enriched51; do not generalize counts to population. 349 remain unreviewed semantically. Auxiliary constraints and ordinary inference assumptions explicit.'}
save('coverage_validation.json',status)
files=[p for p in OUT.rglob('*') if p.is_file() and p.suffix not in ('.zip','.sha256') and p.name!='coverage_manifest.json']
manifest={str(p.relative_to(OUT)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in files};save('coverage_manifest.json',{'files':manifest})
archive=OUT/'RELATION_COVERAGE_AUDIT_BUNDLE.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files+[OUT/'coverage_manifest.json']:z.write(p,str(p.relative_to(OUT)))
digest=sha(archive);archive.with_suffix('.sha256').write_text(digest+'  '+archive.name+'\n')
with zipfile.ZipFile(archive) as z:
 for name,m in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==m['sha256']
for link in re.findall(r'\]\((cases/[^)]+)\)',(OUT/'RELATION_COVERAGE_REPORT_ZH.md').read_text()):assert (OUT/link).exists()
print(json.dumps({'report':str(OUT/'RELATION_COVERAGE_REPORT_ZH.md'),'bundle':str(archive),'sha256':digest,'bundle_bytes':archive.stat().st_size,'verified_files':len(files),'validation':status},ensure_ascii=False))
