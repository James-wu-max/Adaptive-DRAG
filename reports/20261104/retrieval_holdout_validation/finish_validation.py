"""Join locked AI judgments, bootstrap paired audit questions, and render the report."""
from pathlib import Path
from collections import Counter
import datetime,hashlib,json
import numpy as np
B=Path(__file__).resolve().parent
DS=('StrategyQA','HotpotQA','TriviaQA','2wiki')
METHODS=('Relation-D-NoGate','NoRelation','DRAG-NoRetDebate','DRAG-Full')
DISPLAY={'Relation-D-NoGate':'NoGate','NoRelation':'NoRelation','DRAG-NoRetDebate':'NoRetDebate','DRAG-Full':'DRAG-Full'}
PAIRS=(('NoRelation','Relation-D-NoGate'),('DRAG-NoRetDebate','Relation-D-NoGate'),('DRAG-NoRetDebate','NoRelation'),('DRAG-Full','Relation-D-NoGate'),('DRAG-Full','NoRelation'))
STATUS={'full':'充分支持','partial':'部分支持','unsupported':'不支持','contradicted':'原句矛盾','abstention':'拒答','empty':'空包','label_ambiguous':'问题或标签歧义'}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def ci(v,scale=1):return f'[{v[0]*scale:.3f}, {v[1]*scale:.3f}]'
def pstr(x):return f'{x:.6g}'
def pname(a,b):return DISPLAY[b]+'−'+DISPLAY[a]
def main():
    s=read(B/'statistics.json');sup=read(B/'supplementary_intervals.json');eng=read(B/'engineering_and_cost_checks.json');ann=read(B/'AI_audit_annotations.json');lock=read(B/'AI_audit_lock.json');packets=read(B/'audit_packets_blind.json');decode=read(B/'audit_decode.json')
    assert sha(B/'AI_audit_annotations.json')==lock['annotations_SHA256'] and sha(B/'audit_packets_blind.json')==lock['packets_SHA256']
    assert len(ann['cases'])==160 and not any(r['human_confirmed'] for r in ann['cases'].values())
    assert sha(B/'statistics.json')=='9e5beb54ebc364d466dcc3cfc1135fe1a84903ee89c70abacc4ab4af8999ed39'
    pm={r['package_id']:r for r in packets};audit_rows=[];by_method={m:{} for m in METHODS}
    for package in sorted(ann['cases']):
        r=ann['cases'][package];v=pm[package];d=decode[package];m=d['method'];key=r['dataset'],r['id'];assert key not in by_method[m]
        by_method[m][key]=r
        assert all(q in v['evidence_as_sent'] for q in r['original_sentence_basis'])
        audit_rows.append({'dataset':r['dataset'],'id':r['id'],'question':v['question'],'method':m,'package_id':package,'sampling_method':'冻结分层随机；每数据集10题、四方法同40题，不按输出选样','sampling_seed':20261105,'prediction':v['prediction'],'reference_answers_json':json.dumps(v['golden_answers'],ensure_ascii=False),'prediction_support':r['prediction_support'],'prediction_support_ZH':STATUS[r['prediction_support']],'reference_support':r['reference_support'],'reference_support_ZH':STATUS[r['reference_support']],'original_sentence_basis_json':json.dumps(r['original_sentence_basis'],ensure_ascii=False),'AI_reason':r['AI_reason'],'severe_entity_or_contradiction':r['severe_entity_or_contradiction'],'reviewer_type':ann['reviewer_type'],'human_confirmed':False,'human_reviewer':'','human_confirmation_basis':'','human_review_status':'本轮未执行，不阻塞交付','reviewed_at_UTC':'UTC '+r['reviewed_at_utc'],'first_answer_input_truncated':v['first_answer_input_truncated'],'actual_sent_messages_sha256':v['actual_sent_messages_sha256'],'log_path':d['log_path'],'log_sha256':d['log_sha256']})
    assert all(len(x)==40 for x in by_method.values());keys=set(by_method[METHODS[0]])
    assert all(set(x)==keys for x in by_method.values())
    rng=np.random.default_rng(20261106);boot={m:np.zeros(10000) for m in METHODS}
    for ds in DS:
        kk=sorted(k for k in keys if k[0]==ds);assert len(kk)==10;idx=rng.integers(0,10,size=(10000,10))
        for m in METHODS:
            vals=np.array([by_method[m][k]['prediction_support']=='full' for k in kk],dtype=float);boot[m]+=vals[idx].mean(axis=1)/4
    audit_summary={'scope':'单AI初审、非独立人类真值；40固定问题、160包，方法名和总分在判断锁定后解码；结构仍可能暴露方法。区间未校正，只作诊断。','seed':20261106,'iterations':10000,'methods':{},'paired':{},'human_confirmed_count':0}
    for m,items in by_method.items():
        rows=list(items.values());audit_summary['methods'][m]={'n_packages':40,'prediction_support_counts':dict(Counter(r['prediction_support'] for r in rows)),'reference_support_counts':dict(Counter(r['reference_support'] for r in rows)),'fully_supported_prediction_rate':sum(r['prediction_support']=='full' for r in rows)/40,'CI95_unadjusted':np.quantile(boot[m],[.025,.975]).tolist(),'severe_unique_questions':len({r['id'] for r in rows if r['severe_entity_or_contradiction']})}
    for a,b in PAIRS:
        delta=audit_summary['methods'][b]['fully_supported_prediction_rate']-audit_summary['methods'][a]['fully_supported_prediction_rate'];dist=boot[b]-boot[a]
        audit_summary['paired'][b+'__minus__'+a]={'delta_fully_supported_rate':delta,'CI95_unadjusted':np.quantile(dist,[.025,.975]).tolist()}
    def qgain(m,reference):
        p=s['paired'][m+'__minus__'+reference]
        return p['delta_macro_em']>0 and p['delta_macro_f1']>0 and p['p_holm_family15']['em']<.05 and p['p_holm_family15']['f1']<.05
    criteria={m:{'EM_and_F1_gain_vs_NoRet_Holm15':qgain(m,'DRAG-NoRetDebate'),'EM_and_F1_gain_vs_Full_Holm15':qgain(m,'DRAG-Full'),'token_ratio_CI_upper_vs_Full_at_most_0_80':s['paired'][m+'__minus__DRAG-Full']['ci95_unadjusted_stratified_bootstrap']['token_ratio'][1]<=.80,'AI_severe_questions_below3':audit_summary['methods'][m]['severe_unique_questions']<3} for m in METHODS[:2]}
    direct=s['paired']['Relation-D-NoGate__minus__NoRelation'];quality_winner=None
    if all(direct['p_holm_family15'][k]<.05 for k in ('em','f1')):
        if direct['delta_macro_em']>0 and direct['delta_macro_f1']>0:quality_winner='Relation-D-NoGate'
        elif direct['delta_macro_em']<0 and direct['delta_macro_f1']<0:quality_winner='NoRelation'
    decision='uncertain'
    if quality_winner and all(criteria[quality_winner].values()):
        adverse=False
        for other in METHODS:
            if other==quality_winner:continue
            lo,hi=np.quantile(boot[quality_winner]-boot[other],[.025,.975]);adverse|=hi<0
        if not adverse:decision=quality_winner
    audit_summary['predeclared_choice']={'criteria':criteria,'head_to_head_quality_winner':quality_winner,'decision':decision,'meaning':'不确定不代表等效；未通过联合准入，不定版，不追加样本或改变方法。'}
    dump(B/'quality_audit_summary.json',audit_summary)
    dump(B/'quality_audit_matrix.json',{'quality_audit':{'headers':list(audit_rows[0]),'rows':[list(r.values()) for r in audit_rows]}})
    csvdata=read(B/'holdout_paired_matrix.json');csvdata.update(read(B/'quality_audit_matrix.json'));dump(B/'CSV_matrices.json',csvdata)
    macro={m:{'em':sum(g['em'] for g in s['groups'][m].values())/4,'f1':sum(g['f1'] for g in s['groups'][m].values())/4,**{k:sum(g[k] for g in s['groups'][m].values()) for k in ('prompt_tokens','completion_tokens','total_tokens','llm_calls','retrieval_calls')}} for m in METHODS}
    today=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=8)).strftime('%Y-%m-%d')
    lines=['# 检索阶段独立留出验证报告','', '## Material Passport','',f'生成日期：{today}（北京时间）。状态：6400条正式输出与离线统计完成，固定160包AI审计完成；真实人工确认0。统计解释状态ANALYZED，未做第二次托管模型独立重跑。','',
    '## 结论','', '**本轮保持不确定，不将NoGate或NoRelation定版为已验证胜者。** 两者相对DRAG-Full都显著减少token，但质量提升未同时通过预设Holm15。NoGate/NoRelation直接质量差异也未显著，不能据此声称质量等效、非劣或任一方更优。','',
    'NoRelation整套检索流程相对NoRetDebate的宏EM提高2.4375个百分点、宏F1提高1.8520个百分点，Holm15均通过；代价是总token增加14.69%。这支持该检索流程对廉价基线有质量收益，不能把收益单独归给控制器、重排或压缩中的某一项。NoGate相对NoRet只有EM通过、F1未通过。','',
    'NoRelation比NoGate少用8.60% token，而质量点估计略高（EM高0.1250、F1高0.5027个百分点）；直接质量Holm p均为1。当前没有证据证明额外的显式关系表示具有增量质量收益，也没有证明它有害。主决策不因更便宜就推定质量不劣。','',
    '## 宏平均质量与逻辑成本','', '每方法1600题，同题四组；EM/F1为百分比，括号是未校正95%分层bootstrap均值区间。成本含输入、输出及全部本地缓存命中逻辑usage。','',
    '| 方法 | 宏EM %（95%区间） | 宏F1 %（95%区间） | 总token | 平均token/题 | LLM调用 | 检索调用 | 运行失败 |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for m in METHODS:
        v=macro[m];level=sup['quality_levels'][m]['macro'];lines.append(f"| {DISPLAY[m]} | {v['em']*100:.4f} {ci(level['em']['CI95_unadjusted'],100)} | {v['f1']*100:.4f} {ci(level['f1']['CI95_unadjusted'],100)} | {v['total_tokens']:,} | {v['total_tokens']/1600:,.2f} | {v['llm_calls']:,} | {v['retrieval_calls']:,} | 0 |")
    lines += ['', '## 五组主比较：配对质量','', '每组EM/F1/token三项双侧检验，共15项唯一Holm家族。EM为精确McNemar，F1/token为10000次配对符号翻转，seed20261030。所有差为表中左方法减右方法；区间为未校正95%分层配对bootstrap，不能作为同时置信区间。','', '| 比较 | 指标 | 差值（百分点） | 未校正95%区间 | 原始双侧p | Holm15 p |', '|---|---|---:|---:|---:|---:|']
    for a,b in PAIRS:
        r=s['paired'][b+'__minus__'+a]
        for metric,name in [('em','EM'),('f1','F1')]:lines.append(f"| {pname(a,b)} | {name} | {r['delta_macro_'+metric]*100:+.4f} | {ci(r['ci95_unadjusted_stratified_bootstrap'][metric+'_delta'],100)} | {pstr(r['p_two_sided_unadjusted'][metric])} | {pstr(r['p_holm_family15'][metric])} |")
    lines += ['', '相对Full的EM未校正区间可以不跨0，但经过15项校正的p仍大于0.05，二者口径不同，并不矛盾。NoGate对Full的F1点差为−0.0745个百分点；NoRelation为+0.4283个百分点，均不能确认质量提升。NoRelation对Full的F1原始p约0.455、NoGate约0.902，校正前也未显著。两候选EM正确题数1017与1019，仅差2题。','',
    '| 比较（左/右） | 总token比 | 未校正95%比率区间 | 总token变化 | Holm15 p（双侧） |', '|---|---:|---:|---:|---:|']
    for a,b in PAIRS:
        r=s['paired'][b+'__minus__'+a];lines.append(f"| {pname(a,b)} | {r['total_token_ratio']:.6f} | {ci(r['ci95_unadjusted_stratified_bootstrap']['token_ratio'])} | {(r['total_token_ratio']-1)*100:+.2f}% | {pstr(r['p_holm_family15']['tokens'])} |")
    lines += ['', 'token双侧p显著只表明成本不同，必须结合方向：相对NoRet两者成本增加，相对Full两者成本下降。总和之比是主成本指标，未平均逐题比率。NoGate/Full区间上限0.4354、NoRelation/Full为0.3974，都达到≤0.80的节省门槛；质量门槛仍未达到。','',
    '## 各数据集质量与成本','', '| 数据集 | 方法 | n | EM %（95%区间） | F1 %（95%区间） | 总token | 平均token/题 | 输入token | 输出token | LLM/检索调用 |', '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for d in DS:
        for m in METHODS:
            v=s['groups'][m][d];lv=sup['quality_levels'][m][d];lines.append(f"| {d} | {DISPLAY[m]} | 400 | {v['em']*100:.2f} {ci(lv['em']['CI95_unadjusted'],100)} | {v['f1']*100:.2f} {ci(lv['f1']['CI95_unadjusted'],100)} | {v['total_tokens']:,} | {v['total_tokens']/400:,.2f} | {v['prompt_tokens']:,} | {v['completion_tokens']:,} | {v['llm_calls']:,}/{v['retrieval_calls']:,} |")
    lines += ['', '### 各数据集配对差及区间（描述性）','', '以下完整报告五比较×四数据集；不另挑单个数据集p、不新增主检验或调整原Holm家族。','', '| 数据集 | 比较 | EM差百分点（95%） | F1差百分点（95%） | 总token比（95%） |', '|---|---|---:|---:|---:|']
    for d in DS:
        for a,b in PAIRS:
            r=sup['dataset_paired'][b+'__minus__'+a][d];v=r['ci95_unadjusted_stratified_bootstrap'];lines.append(f"| {d} | {pname(a,b)} | {r['delta_macro_em']*100:+.3f} {ci(v['em_delta'],100)} | {r['delta_macro_f1']*100:+.3f} {ci(v['f1_delta'],100)} | {r['total_token_ratio']:.4f} {ci(v['token_ratio'])} |")
    lines += ['', '均值区间为另行描述性bootstrap；配对差区间直接重采同题差，未通过两个均值区间相减构造。数据集均衡，宏平均四数据集等权；不把宏改善推成各数据集一致改善，也不跨DEV与本留出的绝对分数直接判方法退化。','',
    '## 分阶段逻辑成本','', '| 方法 | 阶段 | 调用 | 输入token | 输出token | 总token |', '|---|---|---:|---:|---:|---:|']
    for m in METHODS:
        for phase,v in s['phase_costs'][m].items():lines.append(f"| {DISPLAY[m]} | {'回答' if phase=='response' else '检索控制/辩论'} | {v['calls']:,} | {v['prompt_tokens']:,} | {v['completion_tokens']:,} | {v['total_tokens']:,} |")
    lines += ['', 'NoGate控制3,473次、NoRelation3,515次，后者并没有靠少调用节省。NoGate控制token多1,186,600，回答反而少30,340，净多1,156,260；主要差额来自控制提示/状态/输出表示长度。两者回答均14,400次。相对NoRet，压缩证据降低回答输入，但新增控制开销仍使总成本上升。','',
    '## 新增物理API费用','', f"实际发送64,192次、已知usage62,651,459 token、未知usage0。逻辑调用75,607次，11,415次为本地命中；逻辑token共67,811,017。本地命中不重复收费，供应商缓存命中token仍计逻辑usage。已知API费用估算 **{eng['physical_known_fee_CNY']:.6f}元**，不是账户账单，本地E5/FAISS计算未定价。", '',
    f"供应商输入缓存命中率实测{eng['provider_input_cache_hit_fraction']*100:.2f}%，低于规划时70%–90%假设，所以不能将规划费用当实际费用。请求created北京时间范围{eng['provider_created_range_Beijing'][0]}至{eng['provider_created_range_Beijing'][1]}；全部64,192次在空闲时段。采用冻结官方CNY/百万input hit0.02/miss1/output4计算，详见逐阶段账本。", '',
    '| 方法 | 物理阶段 | HTTP发送 | 已知token | 估算CNY |', '|---|---|---:|---:|---:|']
    for m in METHODS:
        for phase in ('control','answer'):
            v=eng['physical_by_method_phase'].get(m+'|'+phase)
            if v:lines.append(f"| {DISPLAY[m]} | {'控制' if phase=='control' else '回答'} | {v['calls']:,} | {v['total_tokens']:,} | {v['fee_CNY']:.6f} |")
    lines += ['', '相同请求在本次内部共享，物理费用归首个发送方法，受任务交织与缓存先后影响；不能把单组物理费直接当独立部署的公平价格比较。主成本比较使用逻辑总token。四方法共享处理墙钟8919.41秒（不含完整初始化/离线分析），不当单方法速度。','',
    '## 工程有效性、格式及停止情况','', '6400条网格、ID/问题、每题9回答、参数、用量求和与冻结源码检查通过；运行错误0、未知usage0，逐调用attempt>1为0，没有模型/传输或语义重试。所有响应model=deepseek-flash，fingerprint=bc19ba97cbe016479903222bb1578db6。NoGate/NoRelation1600题初始Top20与RRF Top3逐项相同；Full/NoRet1600题初始DenseTop3相同。方法间后续查询/选句分叉属于待比较流程。','',
    '| 方法 | 控制JSON解析失败 | 控制基础守卫次数 | 最终空包 | 回答触达length | 回答输入截断 |', '|---|---:|---:|---:|---:|---:|']
    for m in METHODS:
        v=eng['diagnostics'][m];lines.append(f"| {DISPLAY[m]} | {v.get('controller_parse_failure_calls','—')} | {v.get('base_guard_calls','—')} | {v.get('empty_final_packages','—')} | {v.get('output_length:response',0)} | {v.get('input_truncated:response',0)} |")
    lines += ['', 'NoGate/NoRelation控制均无输入候选裁剪、无输出length、无实际预算删除；同3800/512与8句/900上限保持。Full检索辩论34次触达length。基础守卫或预算终止不是充分性真值，JSON合法也不保证规划/实体/路径语义正确。baseline空包字段未由关系跟踪器定义，表中“—”为不适用，不能冒称其独立机制检查为0。','',
    '| 停止原因 | NoGate | NoRelation |', '|---|---:|---:|']
    for reason in ('SUFFICIENT','NO_NEW_QUERY','NO_NEW_EVIDENCE','MAX_CONTROL_CALLS'):lines.append(f"| {reason} | {eng['diagnostics']['Relation-D-NoGate'].get('stop:'+reason,0)} | {eng['diagnostics']['NoRelation'].get('stop:'+reason,0)} |")
    lines += ['', '原离线脚本因Python3.10不接受raw[m,*key]语法而解析失败一次，38项预检未覆盖该离线文件的编译。保留原脚本/日志，兼容副本仅将3处索引改为raw[(m,*key)]；统计kernel逐字相同。离线修复未发送模型请求、未改6400条预测或54份原冻结文件，修复前后逐条SHA核验。各数据集区间为协议预先要求的离线补充，未新增主p或改变主statistics.json。','',
    '## 固定证据包AI审计','', 'seed20261105，四数据集各预抽10题，同40题×四方法=160包；未按输出/正确性抽样。判断已全部保存并锁定，之后才解码方法名与打开总体质量结果。隐藏方法与分数不保证结构/长度不暴露方法，且为单AI助手、非独立双人或人类审阅。human_confirmed全部false。','',
    '支持判断仅用实际发送给第一轮回答的文档；160包该次输入均未截断，不借用仅Top20存在、其他方法包或包外常识补事实。完整预测的实质性断言缺一必要前提可判部分；参考支持指至少一个与问题相关的有效参考值，不保证别名集合里每项正确。Query是检索假设，不当事实。后续回答的可见输入变化保留原调用，本审计不声称逐字覆盖所有9次可见性。','',
    '| 方法 | 充分支持预测 | 未校正95%分层配对bootstrap比例区间 | 部分 | 不支持 | 拒答 | 问题/标签歧义 | 严重错接问题数 |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    for m in METHODS:
        v=audit_summary['methods'][m];c=v['prediction_support_counts'];lines.append(f"| {DISPLAY[m]} | {c.get('full',0)}/40 ({v['fully_supported_prediction_rate']*100:.1f}%) | {ci(v['CI95_unadjusted'],100)} | {c.get('partial',0)} | {c.get('unsupported',0)} | {c.get('abstention',0)} | {c.get('label_ambiguous',0)} | {v['severe_unique_questions']} |")
    lines += ['', '| 比较 | AI充分支持率差（百分点） | 未校正95%配对区间 |', '|---|---:|---:|']
    for a,b in PAIRS:
        r=audit_summary['paired'][b+'__minus__'+a];lines.append(f"| {pname(a,b)} | {r['delta_fully_supported_rate']*100:+.2f} | {ci(r['CI95_unadjusted'],100)} |")
    lines += ['', '这些是40题AI诊断，不是1600题人工真实性率，也不能将非充分都叫事实错误/幻觉：其中含缺少前提、答案附带包外限定、题面/标签歧义及适当拒答。比例区间未校正且依赖AI判断，不作为额外质量主检验。NoGate相对Full在固定样本的充分支持率差为−17.5个百分点，区间[-30.0,-7.5]，是反向诊断信号；NoRelation相对Full为−10.0个百分点，区间[-22.5,0.0]，没有证明同等支持。','',
    '典型发现均来自固定随机审计，不另外混入比例：','',
    '- StrategyQA/train_422：所有包可见AK1945年设计；仅含SevenYearsWar1756–1763的包能完成两年代比较。正确No不自动等于证据链齐全。',
    '- StrategyQA/train_62：“a choice of2 magnesium frame seats”是GT/Competition两种座椅选项，不是ZR1载客两人的直接证据；另缺具体ZR1容量，未把字符串2/seats当语义证明。',
    '- HotpotQA/dev_3137：原句Klute1971或UptownSaturdayNight1974都早于Sister,Sister1982，题目未限定唯一前作，但gold只TheOmegaMan；记录有据替代答案，保持原评分。',
    '- TriviaQA/dev_3234：原句明确南半球顺时针，但gold别名同时包含逆时针；只确认Clockwise有效值，不把相反别名视为有据。',
    '- 2wiki/dev_3174：Samuel传记“son ofHeinrich”后的“He/Cocceji borninHeidelberg”仍指Samuel，将儿子出生地接到父亲是严重证据角色错层；其余包Heinrich fromBremen也未逐字证明bornin。',
    '- 2wiki/dev_4549：实际段为1986年TheMission和RolandJoffé，不能证明1983年同名影片导演国籍；部分包虽答中Iranian仍无目标年份证据，拒答包没有伪造该边。',
    '- 2wiki/dev_4604：BenCura原句British与goldArgentina口径不一致，出生BuenosAires不自动等于国籍；没有改标签或宣称排除双国籍。','',
    '## 按冻结标准的最终取舍','', '| 条件 | NoGate | NoRelation |', '|---|---|---|']
    for field,label in [('EM_and_F1_gain_vs_NoRet_Holm15','相对NoRet的EM/F1均通过'),('EM_and_F1_gain_vs_Full_Holm15','相对Full的EM/F1均通过'),('token_ratio_CI_upper_vs_Full_at_most_0_80','相对Full成本比区间上限≤0.80'),('AI_severe_questions_below3','固定审计严重项少于3题')]:lines.append(f"| {label} | {'是' if criteria[METHODS[0]][field] else '否'} | {'是' if criteria[METHODS[1]][field] else '否'} |")
    lines += ['', '直接NoGate/NoRelation质量没有显著同向胜者，两者又均未通过Full质量准入，因此最终不定版。NoRelation相对NoRet的质量收益和相对NoGate的成本优势是可报告的部分结果，不能升级为与Full或NoGate质量等效。主质量检验已足以决定不定版，该结论不依赖个别AI分类。审计未见≥3严重项也不证明证据支持等效。','',
    '## 范围、可复现性与限制','',
    '- 项目HOLDOUT1600，每数据集400；样本seed20261104、执行顺序20261108、方法顺序20261107；统计seed20261030/10000，审计bootstrap20261106/10000。问题与标签分离，标签只在6400条完成并退出0后由独立过程解析。',
    '- 排除旧DEV400/TEST800/其ABL400/AUDIT100、历史样本/诊断/可恢复缓存与近重复。来源为转换数据源，StrategyQA为训练来源；不称官方测试、预训练未见或穷尽所有未记录外部暴露。贪心近重复筛选不是所有合法子集上的均匀抽样。',
    '- 版本/提示/语料/索引/共同输入规则固定，均9回答；Full/NoRet仍原DenseTop3与原文档，NoGate/NoRelation仍Top20RRF→3与8句900token。比较的是完整检索策略，不是单一开关的所有差异。',
    '- DRAG-Full是本项目冻结原方法实现，在同DeepSeek及转换数据配置下比较，不冒称复现原论文全部模型/数据条件或官方成绩。本轮未额外运行有门槛的Relation-D组，因此不据本轮推断该门槛的独立价值。',
    '- 同deepseek-flash别名和一次运行；temperature0且同fingerprint不保证逐次确定性。区间针对本批固定生成的成对问题变异，不覆盖多次模型随机重复/权重更新的不确定性。本次内部相同请求共享不等于复制方法记录。',
    '- 这是候选冻结后的新留出；现已打开结果，后续修订不能再将同批当首次未见确认。当前未追加题、调参、短写答案、改规范化、加早停或换方法。回答早停研究留待检索定版后的新授权协议。',
    '- 统计解释覆盖11/11常见检查：分层/宏方向、个体推断、定向筛选、碰撞偏差、基准率、均值回归、失败幸存、择显著、研究者自由度、因果过度归因、反向因果；保持完整家族和分母，AI诊断不充确认性真值。','',
    '## 文件与哈希','',
    '服务器实验：/public/home/25wumingwei/ADRAG/Adaptive DRAG/experiments/retrieval_holdout_validation_20261104/predictions_and_calls。编排：research/20261104/retrieval_holdout_validation。报告目录与本地reports/实际交付日期/retrieval_holdout_validation双端核验。','',
    '- validation_protocol.md：运行前冻结方案；sample_manifest.json和holdout1600_questions.jsonl含完整样本清单。',
    '- predictions_and_calls/：6400条原始预测、请求/usage/重试与失败状态、配置、54份执行源码快照；ZIP用于传输，实际目录同时交付。',
    '- holdout_paired_results.csv：1600行同题四方法，83列含预测/EM/F1/阶段输入输出/调用/配对差/日志路径与SHA。',
    '- quality_audit.csv：160行固定包AI判断、原句、抽样seed、审阅者、人工状态与来源哈希；AI_audit_lock.json记录解码前锁定。',
    '- statistics.json为冻结主分析；supplementary_intervals.json为预定区间补充，quality_audit_summary.json与engineering_and_cost_checks.json提供诊断和物理成本。',
    '- 原离线错误与3处兼容修复、CPU检查、逐文件核验另有收据；原冻结文件不覆盖。delivery_sha256.json与predictions_and_calls_sha256.json用于双端复核。','',
    '主源码冻结SHA256：3f33206ae9eda20e541b33903e14b4df03820458ea16b37a804a7490eac0529d。协议SHA256：5572ea18c1a862ce3115d81e31b7a90133c8d5bd28137365a960ae58213a7079。主statistics.json SHA256：9e5beb54ebc364d466dcc3cfc1135fe1a84903ee89c70abacc4ab4af8999ed39。']
    (B/'validation_report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    dump(B/'final_selection.json',audit_summary['predeclared_choice'])
    print(json.dumps({'decision':decision,'audit_methods':audit_summary['methods'],'audit_paired':audit_summary['paired'],'criteria':criteria,'paired_CSV_rows':1600,'audit_CSV_rows':160},ensure_ascii=False))
if __name__=='__main__':main()
