
import json
from pathlib import Path
from scripts.pcrr_core import title_key
root=Path.cwd()
run=root/"experiments/pcrr_source_bound_dev30_20261016_081944Z"
rows=json.loads((run/"results.json").read_text())
docs=json.loads((run/"documents.json").read_text())
bench={r["id"]:r for r in map(json.loads,(root/"dataset/decision_bridge_hotpotqa_v1.jsonl").read_text().splitlines())}
oracle={r["id"]:r for r in json.loads((root/"experiments/pcrr_reference_availability30_v2_20261016_083413Z/results.json").read_text())}
names={"question_only":"直检＋标题去重","parallel_rrf":"一次性前提查询＋RRF","source_bound_rrf":"来源绑定逐跳查询＋RRF"}
lines=["# PCRR 30 题证据复核包", "", "日期：2026-10-16。全部样本仍为 draft_requires_human_review。本文件汇集待核查证据，没有声称完成了人工复核。",
       "", "参考原句完整匹配只是保守代理，不等同于关系成立。所有标注信息仅用于运行结束后的评估和本复核包，未进入查询生成或文档选择。",
       "", f"原始检索输出：{run}/results.json", f"完整文档正文：{run}/documents.json", ""]
for row in rows:
    record=bench[row["id"]]
    lines += [f'## {row["id"]}', "", row["question"], "",
              "参考答案（仅评估）："+json.dumps(record["answer"],ensure_ascii=False),
              "支持标题（待复核）："+json.dumps(record["gold_support_titles"],ensure_ascii=False),
              "参考句覆盖所有支持页面："+str(row["metrics"]["question_only"]["reference_eligible"]),
              "全库可逐字恢复所有参考句："+str(oracle[row["id"]]["metrics"]["complete_reference_proxy"]), "",
              "| 方法 | 标题 Recall | 完整标题集合 | 参考原句匹配 |", "|---|---:|---|---:|"]
    for name,label in names.items():
        metric=row["metrics"][name]
        matched=sum(bool(x["matching_corpus_indices"]) for x in metric["reference_matches"])
        lines.append(f'| {label} | {metric["title_recall"]:.3f} | {metric["complete_titles"]} | {matched}/{len(metric["reference_matches"])} |')
    lines += ["", "### 来源绑定轨迹", ""]
    for step in row["sequential_steps"]:
        plan,validation=step["plan"],step["validation"]
        lines += [f'- 第 {step["round"]} 轮：{json.dumps(plan,ensure_ascii=False)}',
                  "  检查结果："+validation["reason"]]
        if validation["valid"]:
            lines += ["  来源原句："+validation["quote"]]
    lines += ["", "### 检索到的支持页面正文（运行结束后按标注整理）", ""]
    pool={h["corpus_index"]:h for hits in row["variants"].values() for h in hits}
    for title in record["gold_support_titles"]:
        found=[h for h in pool.values() if title_key(h["title"])==title_key(title)]
        if not found:
            lines += [f"- {title}：三组最终上下文均未包含此页面。"]
        for hit in found[:2]:
            lines += [f'- {title}，corpus_index={hit["corpus_index"]}', "", "> "+docs[str(hit["corpus_index"])]["contents"].replace("\n","\n> "), ""]
    lines += ["", "### 人工复核栏（待填写）", "",
              "- 必要实体与关系：", "- 原文是否支持每个必要前提：", "- 桥接实体是否一致：",
              "- 是否存在时间、同名实体或答案粒度冲突：", "- 复核人／结论／备注：", ""]
out=root/"research/20261016/pcrr_source_evidence/REVIEW_PACKET.md"
out.write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({"review_packet":str(out),"bytes":out.stat().st_size,"records":len(rows)}))
