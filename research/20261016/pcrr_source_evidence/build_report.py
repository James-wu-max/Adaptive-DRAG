
import json,hashlib,subprocess
from pathlib import Path

ROOT=Path.cwd()
OUT=ROOT/"research/20261016/pcrr_source_evidence"
def read(run,name="summary.json"):
    return json.loads((ROOT/"experiments"/run/name).read_text(encoding="utf-8"))
def latest(pattern):
    paths=sorted((ROOT/"experiments").glob(pattern))
    if not paths:raise ValueError("Missing "+pattern)
    return paths[-1].name
def pct(value):return f"{100*value:.2f}%"
rname="pcrr_source_bound_dev30_20261016_081944Z"
oname="pcrr_reference_availability30_v2_20261016_083413Z"
a1name="pcrr_response_smoke10_20261016_083710Z"
a2name=latest("pcrr_response_smoke10_json_v2_*")
g1name="pcrr_existing_gate_replay10_20261016_084822Z"
g2name=latest("pcrr_existing_gate_replay10_json_v2_*")
r,o,a1,a2,g1,g2=[read(name) for name in [rname,oname,a1name,a2name,g1name,g2name]]
analysis=json.loads((OUT/"retrieval_analysis.json").read_text())
cases=read(a2name,"results.json")
names={"question_only":"直检＋标题去重","parallel_rrf":"一次性前提查询＋RRF","source_bound_rrf":"来源绑定逐跳查询＋RRF"}
lines=["# PCRR 实验验证报告", "", "日期：2026-10-16。结论状态：ANALYZED（开发诊断）。实验源码和完整输出保存在服务器，本地报告为服务器结果的副本。", "",
"## 结论", "",
"本轮完成了正文证据审计、完整 Wiki18 语料可用性检查、30 题检索对照、两版 10 题回答机制实验，以及已有门控的离线重放。来源绑定检索有正向开发信号，但尚无独立测试支持端到端优于原始 DRAG；也没有部署新的自动改答规则。", "",
"本轮实验与此前各 500 题的论文复现主结果是不同评测，不能互相替代。", "",
"## 1. 实现与协议", "",
"复用本地 Llama-3.1-8B-Instruct、E5-base-v2 和包含 21,015,324 向量的完整 Wiki18 索引。固定 seed=2024，贪心解码；每条查询候选数为 50，最终最多 10 个不同标题的段落，正文上下文上限为 2,200 个 Llama token。两种修复策略最多使用 3 次 E5 查询（含原题），记录实际查询数。", "",
"来源绑定策略从已检索正文中生成下一条实体—关系查询。程序要求锚实体同时出现在指定原句和新查询中，拒绝重复查询或不合法指针。此检查只验证来源绑定，evidence_verified 始终为 false，并不证明正文蕴含所需关系。", "",
"全部 30 题仍为 draft_requires_human_review，已经用于开发；没有改标为人工复核或 held-out。Gold 标题、答案和参考句没有参与查询生成或文档选择。", "",
"## 2. 检索结果（30 题）", "",
"| 方法 | 平均支持标题 Recall | 完整支持标题集合 | 参考原句完整覆盖 | 平均 E5 查询数 |",
"|---|---:|---:|---:|---:|"]
for key,label in names.items():
    m=r["metrics"][key];c=r["costs"][key]
    lines.append(f'| {label} | {pct(m["mean_title_recall"])} | {m["complete_title_count"]}/30 | {m["complete_reference_proxy_count"]}/18 | {c["mean_e5_queries"]:.2f} |')
lines += ["",
"相对直检，完整支持标题集合新增 dev_2、dev_44、dev_45 三题，没有损失；配对 McNemar p=0.25。平均标题 Recall 的差值为 +5 个百分点，配对 bootstrap 95% 区间为 [0, 10] 个百分点。样本较小且属于开发集，不能据此宣称稳定显著提升。", "",
"相对简单一次性前提查询，完整标题集合增加 7 题，未校正 McNemar p=0.015625。这只支持本轮开发对照，所用对照不是 S2G-RAG 或 IRCoT 的完整复现。", "",
"候选池层面，直检和来源绑定分别在 20/30、21/30 题中含有完整支持标题；最终上下文分别保留 17/30、20/30。召回与候选选择都仍有改善空间。", "",
"## 3. 回答阶段（预先固定的前 10 题）", "",
"使用相同的现有 Raw+Notes Fixed-1 策略：证据笔记、正方、反方、仲裁，共 4 次逻辑调用。仅替换检索上下文。第一版有 16/72 次实际生成达到 256 token 上限；因此进行了统一简短 JSON 输出的格式复验。上下文、样本顺序、评分和调用结构不变，所有历史输出保留。v2 是开发过程中的格式修复复验，不是独立测试。", "",
"| 版本 | 检索上下文 | EM | F1 | 每题逻辑回答调用 |",
"|---|---|---:|---:|---:|"]
for label,s in [("v1 原输出格式",a1),("v2 简短 JSON",a2)]:
    for key in ["question_only","source_bound_rrf"]:
        m=s["metrics"][key]
        lines.append(f'| {label} | {names[key]} | {pct(m["em"])} | {pct(m["f1"])} | {m["mean_response_calls"]:.0f} |')
lines += ["",
f'v1：修正 {a1["em_gains"]}，有害改答 {a1["em_losses"]}。',
f'v2：修正 {a2["em_gains"]}，有害改答 {a2["em_losses"]}。',
f'v2 达到生成上限的调用数为 {a2["calls_at_generation_cap"]}/{a2["physical_calls"]}；实际生成 {a2["physical_calls"]} 次，使用 {a2["physical_tokens"]:,} token。相同格式上下文复用了 {a2["identical_context_reuses"]} 组确定性结果；表中仍按每种策略单独部署时的 4 次逻辑调用报告。', "",
"v2 的所有正反方与仲裁输出均为可解析 JSON，均未达到生成上限；但证据笔记仍有 12/18 次达到上限并未形成完整 JSON。这是尚未解决的证据状态抽取限制，当前结果不能视为完整证据控制方法的验证。", "",
"v1 的典型正确修复：dev_2 从 The Andalite Chronicles 改为 Animorphs。典型有害变更：dev_16 从 North Atlantic Conference 改为 Yankee Conference；新仲裁器自己标记 supported=false，并指出文档涉及橄榄球队而非题目中的男子足球队，仍返回了该候选。检索查询遗漏了 men's soccer 这一决定性约束。", "",
"### 单列的事后案例 dev_45", "",
"此案例不计入前 10 题均值。来源绑定检索找到了 Yellowcraigs 段落，原文明确说明该海岸区域南侧与 Dirleton 和 Dirleton Castle 接壤。但检索成功并不保证回答使用了正确关系。", ""]
for label,source in [("v1",read(a1name,"results.json")),("v2",cases)]:
    row=next(x for x in source if x["id"]=="dev_45")
    left,right=row["variants"]["question_only"],row["variants"]["source_bound_rrf"]
    lines.append(f'- {label}：直检答案 {left["pred"]}（EM={left["em"]:.0f}），来源绑定答案 {right["pred"]}（EM={right["em"]:.0f}）。')
lines += ["", "## 4. 已有保守门控的事后重放", "",
"直接复用未修改的现有门控：候选不同、双方一致、仲裁支持、无未解冲突、引用 ID 有效才更新。此分析不新增 LLM 调用，已观察到的结果被再次使用，必须单列，不能充当新验证集。", "",
"| 缓存版本 | 门控后 EM | 门控后 F1 | 接受更新的主集样本 |",
"|---|---:|---:|---|",
f'| v1 | {pct(g1["em"])} | {pct(g1["f1"])} | {g1["accepted_ids"]} |',
f'| v2 | {pct(g2["em"])} | {pct(g2["f1"])} | {g2["accepted_ids"]} |',
"",
"v1 门控拦住了有害变更，也拦住了 dev_2 的正确修复；后者的反方输出已截断，没有终结答案。门控的结果同时受生成格式影响。即便某次重放能保护答案，也不能据此认为共识和合法引用已完成语义验证。真实部署仍需生成初答与候选答，重放时零新增调用不代表部署零成本。", "",
"## 5. 评测数据和成本限制", "",
"- 30 题中有 12 题缺少至少一个支持页面的参考句，完整参考句指标只在另外 18 题计算。",
f'- 全库精确标题检查找到 {o["exact_support_titles_found"]}/{o["expected_support_titles"]} 个支持标题，其中 {analysis["oracle_complete_title_count"]}/30 题的全部标题可找到。',
"- 只有 dev_45、dev_49、dev_54 三题能在对应 Wiki18 段落中逐字恢复全部参考句。原句代理存在明显可达到上限，不能等同于语义证明链覆盖；年份、别名、改写和段落边界都可能影响匹配。",
"- 初次语料检查遗漏了无引号标题，已经通过回归测试复现并修复；v1 标为 SUPERSEDED，应引用 availability v2。",
"- 46 次来源绑定规划产生 23 条通过检查的查询；16 次锚实体与指定句不符、7 次查询重复。其中 8 次实体实际出现在同一引用文档的其他句子，可优先研究程序定位句子来减少接口错误。",
"- 来源绑定规划使用 86,985 token、46 次生成；一次性前提规划为 7,122 token、30 次生成。来源绑定目前需要明显更多的规划计算，不能仅凭查询次数较少宣称更高效。",
"- 所有推理均使用服务器本地模型，没有调用付费外部模型 API。调用、token 和耗时仍是实际计算成本。",
"- 已筛查 11 类统计/方法学误区；主要限制为开发样本选择、参考句子集、重复试验和事后案例选择。没有进行总体或正式 held-out 的显著性宣称。", "",
"## 6. 修改、测试与后续门槛", "",
"新增正文审计、来源绑定逐跳检索和回答探针；复用现有流式正文加载器、回答模板、评分函数及门控。原有主方法的自动改答接入仍待语义标注校准。", ""]
for path in ["scripts/pcrr_core.py","scripts/run_pcrr_evidence_probe.py","scripts/audit_pcrr_reference_availability.py","scripts/run_pcrr_answer_probe.py","tests/test_pcrr_evidence.py","tests/test_pcrr_answer_probe.py"]:
    lines.append("- "+str(ROOT/path))
lines += ["", "相关 16 项测试通过，已完成 Python 编译检查。旧 core 内容作为前缀保留，原有已跟踪工作区补丁未被本轮修改；没有提交或推送既有改动。", "",
"下一阶段应先完成：①基于实际 Wiki18 的必要关系—支持句标注；②程序定位来源句与保留运动项目、年份、空间方向等问题约束；③在新冻结样本上验证关系支持与答案更新。当前不应直接扩大为 500 题有效性宣称。", "",
"## 7. 可复查输出", ""]
runs=["pcrr_body_audit30_20261016_081459Z",rname,oname,a1name,a2name,g1name,g2name]
for name in runs:
    manifest=read(name,"manifest.json")
    if manifest["status"]!="completed":raise ValueError("Incomplete "+name)
    lines.append("- "+str(ROOT/"experiments"/name))
lines += ["", "每次运行均保存 manifest、日志及源文件快照。大型索引和模型目录记录了元数据，本轮没有重新全量哈希，因此不声称历史权重或索引的字节级一致。", "",
"30 题逐项复核包："+str(OUT/"REVIEW_PACKET.md"),
"配对统计与指针诊断："+str(OUT/"retrieval_analysis.json")]
report=OUT/"RESULTS_20261016.md"
report.write_text("\n".join(lines)+"\n",encoding="utf-8")
manifest={"retrieval":r,"availability":o,"response_v1":a1,"response_v2":a2,
          "gate_replay_v1":g1,"gate_replay_v2":g2,"run_directories":runs}
(OUT/"RESULTS_SUMMARY.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"report":str(report),"bytes":report.stat().st_size,
                  "sha256":hashlib.sha256(report.read_bytes()).hexdigest()}))
