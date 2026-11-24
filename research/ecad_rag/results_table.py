"""Render the research branch's audited results. Missing stages stay explicitly pending."""
import json
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

HERE=Path(__file__).resolve().parent

def pct(value):
    return (100*Decimal(str(value))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def tokens(value):
    return int(Decimal(str(value)).quantize(Decimal("1"),rounding=ROUND_HALF_UP))

def get(key):
    p=HERE/(key+".json")
    return json.loads(p.read_text()) if p.exists() else None

def render():
    lines=["# ECAD-RAG 实验结果","",
      "HotpotQA 开发集。四题组和 32 题组分别比较。EM、F1 以百分数计；调用、token、回答轮数均为每题均值。每阶段的原始目录、配置提交、逐题记录哈希保存在对应 JSON 中。","",
      "| 阶段 | 题数 | EM | F1 | 调用 | Token | 回答轮数 | 配对对象 |","|---|---:|---:|---:|---:|---:|---:|---|"]
    for size in (4,32):
        for arm in ("B0","B1","B2","B3","B4","A3","A4","A5","A1","A2","A6","A7"):
            key=arm.lower()+("_smoke4" if size==4 else "_dev32")
            x=get(key)
            display=arm
            if not x and arm=="B1" and size==4 and get("b1_dev32"):
                prefix=get("b1_dev32")["result"]["rows"][:4]
                keys=("em","f1","llm_calls","total_tokens","answer_rounds")
                r={"n":4,"averages":{k:sum(v[k] for v in prefix)/4 for k in keys}}
                display="B1（前四题）"
            elif x:r=x.get("result") or x["run"]
            else:continue
            a=r["averages"]
            ref="B4" if arm.startswith("A") else {"B0":"—","B1":"论文基线","B2":"B1","B3":"B2","B4":"B3"}[arm]
            lines.append(f'| {display} | {r["n"]} | {pct(a["em"])} | {pct(a["f1"])} | {a["llm_calls"]:.2f} | {tokens(a["total_tokens"]):,} | {a["answer_rounds"]:.2f} | {ref} |')
    lines+=["","B0、B1 使用同一论文实现。B2–B4 逐项加入选句与缺口、检索证据状态、回答控制器。B4 与回答访问消融使用已核验的检索回放；逻辑 token 含复用请求，回放墙钟不代表独立部署速度。"]
    if get("a2_formatcheck_v1_partial"):
        lines+=["","A2 首版小样（c290842）因同时改变了 JSON 格式提示而转为格式诊断，不纳入主消融表。修正版保留中性重试反馈和明确的操作示例；原始记录见 a2_formatcheck_v1_smoke4.json。"]
    lines+=["","## 32 题配对差值","",
            "| 方法与对照 | ΔEM（百分点，95% 区间） | ΔF1（百分点，95% 区间） | 每题 Δtoken |",
            "|---|---:|---:|---:|"]
    for arm in ("B2","B3","B4","A3","A4","A5","A1","A2","A6","A7"):
        x=get(arm.lower()+"_dev32")
        if not x:continue
        paired=x["paired"];diff=paired["mean_delta"];ci=paired.get("bootstrap_95")
        def interval(k):
            return (f'{pct(diff[k]):+} [{pct(ci[k][0]):+}, {pct(ci[k][1]):+}]' if ci else f'{pct(diff[k]):+}')
        ref={"B2":"B1","B3":"B2","B4":"B3"}.get(arm,"B4")
        lines.append(f'| {arm} − {ref} | {interval("em_delta")} | {interval("f1_delta")} | {diff["token_delta"]:+,.1f} |')
    lines+=["","区间为逐题配对 bootstrap 的未校正区间。样本量小，点估计和方向均需结合区间解读。"]
    for ds in ("2wiki","NQ","MuSiQue"):
        for n in (4,32):
            x=get(f"{ds}_comparison{n}")
            if not x:continue
            lines+=["",f"## {ds} · {n} 道开发题","","| 方法 | EM | F1 | 调用 | Token |","|---|---:|---:|---:|---:|"]
            for m,r in x["methods"].items():
                a=r["averages"];lines.append(f'| {m} | {pct(a["em"])} | {pct(a["f1"])} | {a["llm_calls"]:.2f} | {tokens(a["total_tokens"]):,} |')
    for n in (7,35):
        x=get(f"stress{n}_result")
        if not x:continue
        lines+=["",f"## 受控压力集 · {n} 个情境","","| 证据条件 | 系统 | EM | F1 | 检索通过率 |","|---|---|---:|---:|---:|"]
        for m,conds in x["condition_metrics"].items():
            for c,v in conds.items():lines.append(f'| {c} | {m} | {pct(v["em"])} | {pct(v["f1"])} | {pct(v["retrieval_pass"])}% |')
    gated=[ds for ds in ("HotpotQA","2wiki","NQ","MuSiQue") if get(ds+"_gate500")]
    if gated:
        lines+=["","## 扩展至 500 题","","| 数据集 | 32 题筛选入选方法 | 已提交题数 |","|---|---|---:|"]
        for ds in gated:
            g=get(ds+"_gate500")
            n=sum(100 for i in range(1,6) if get(f"{ds}_500_block{i:02d}"))
            lines.append(f'| {ds} | {", ".join(g["selected"])} | {n}/500 |')
        for ds in gated:
            batches=[b for i in range(1,6) if (b:=get(f"{ds}_500_block{i:02d}"))]
            if not batches:continue
            lines+=["",f"### {ds} 扩容结果","","| 范围 | 方法 | EM | F1 | 平均 token |","|---|---|---:|---:|---:|"]
            final=get(ds+"_500_result")
            if final:
                for group in ("all500","new468","prefix32"):
                    for m,v in final[group]["methods"].items():
                        a=v["averages"];lines.append(f'| {group} | {m} | {pct(a["em"])} | {pct(a["f1"])} | {tokens(a["total_tokens"]):,} |')
            else:
                for m in batches[0]["methods"]:
                    rows=[row for b in batches for row in b["methods"][m]["rows"]];n=len(rows)
                    avg=lambda k:sum(r[k] for r in rows)/n
                    lines.append(f'| 已提交 {n}/500 | {m} | {pct(avg("em"))} | {pct(avg("f1"))} | {tokens(avg("total_tokens")):,} |')
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    (HERE/"RESULTS.md").write_text(render())
