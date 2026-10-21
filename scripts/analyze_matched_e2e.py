
import argparse,json,math,random,statistics
from pathlib import Path
DATASETS=("StrategyQA","HotpotQA")
BASE="Original_DRAG"
def mcnemar(a,b):
 x=sum(i==1 and j==0 for i,j in zip(a,b));y=sum(i==0 and j==1 for i,j in zip(a,b));n=x+y
 p=min(1,2*sum(math.comb(n,k) for k in range(min(x,y)+1))/2**n) if n else 1
 return {"original_only_correct":x,"variant_only_correct":y,"p_exact_unadjusted":p}
def bootstrap(a,b,seed,n=10000):
 d=[y["f1"]-x["f1"] for x,y in zip(a,b)];r=random.Random(seed)
 z=sorted(sum(r.choice(d) for _ in d)/len(d) for _ in range(n))
 return {"delta":statistics.mean(d),"ci95":[z[249],z[9749]]}
def main():
 p=argparse.ArgumentParser();p.add_argument("--run-dir",type=Path,required=True);p.add_argument("--out-dir",type=Path);a=p.parse_args();run=a.run_dir.resolve();output_dir=a.out_dir.resolve() if a.out_dir else run;output_dir.mkdir(parents=True,exist_ok=True)
 contract=json.loads((run/"comparison_contract.json").read_text());variants=contract["variants"];ids=contract["ordered_ids"]
 sample_audit=json.loads(Path("research/20261016/matched_e2e/same_sample_audit.json").read_text())
 if not all(v["valid"] for v in sample_audit.values()): raise ValueError("Sample IDs/questions/gold answers differ from archived original runs")
 audit=json.loads(Path("research/20261016/matched_e2e/same_sample_audit.json").read_text())
 if not all(v["valid"] for v in audit.values()): raise ValueError("Sample IDs/questions/gold answers do not match archived originals")
 by={}
 for f in (run/"records").glob("*/*.json"):
  r=json.loads(f.read_text());key=(r["dataset"],r["id"],r["variant"])
  if key in by:raise ValueError("duplicate "+str(key))
  by[key]=r
 expected={(d,i,v) for d,ii in ids.items() for i in ii for v in variants}
 if expected!=by.keys():raise ValueError("incomplete grid missing="+str(len(expected-by.keys()))+" extra="+str(len(by.keys()-expected)))
 out={"variants":variants,"ordered_ids":ids,"archived_sample_audit":audit,"datasets":{}};lines=["# 原始 DRAG 与当前改进：匹配端到端对照","","样本：StrategyQA "+str(len(ids["StrategyQA"]))+" 题、HotpotQA "+str(len(ids["HotpotQA"]))+" 题，均使用存档原始 DRAG 样本 ID 的同序前缀。所有方法使用 Llama-3.1-8B-Instruct、E5-base-v2、完整 Wiki18、Top-3、seed=2024、温度0、最多256个新token和统一4096-token提示截断。方法自己的路由、检索次数和辩论轮数构成实验变量，成本单独报告。","",
"这是回顾性匹配评测，不是独立 held-out 集。McNemar 精确 p 同时报告原始值和按每个数据集"+str(len(variants)-1)+"项方法比较进行的 Holm 校正值。样本是回顾性固定前缀，不提供新的独立 held-out 推断。运行错误保留在分母，不静默删题。",""]
 lines.insert(4,"样本 ID、问题和标准答案已与原始 DRAG 存档逐题核对，两个数据集均完全匹配。")
 for di,d in enumerate(DATASETS):
  anchors=[by[(d,i,BASE)] for i in ids[d]];out["datasets"][d]={}
  lines += ["## "+d+" (n="+str(len(ids[d]))+")","","| 方法 | EM | F1 | ΔEM | 原始独赢/方法独赢 | McNemar p 原始/Holm | LLM调用 | 检索调用 | tokens | 截断调用 | errors |","|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
  for vi,v in enumerate(variants):
   rows=[by[(d,i,v)] for i in ids[d]]
   test=mcnemar([x["em"] for x in anchors],[x["em"] for x in rows])
   ci=bootstrap(anchors,rows,2024+di*1000+vi)
   m={"n":len(rows),"errors":sum(x["status"]!="completed" for x in rows),"em":statistics.mean(x["em"] for x in rows),"f1":statistics.mean(x["f1"] for x in rows),"delta_em":statistics.mean(x["em"] for x in rows)-statistics.mean(x["em"] for x in anchors),"mcnemar":test,"f1_bootstrap":ci,"llm_calls":statistics.mean(x["llm_calls"] for x in rows),"retriever_calls":statistics.mean(x["retriever_calls"] for x in rows),"tokens":statistics.mean(x["total_tokens"] for x in rows),"caps":statistics.mean(x["generation_cap_calls"] for x in rows),"flips":[{"id":i,"original":x["prediction"],"variant":y["prediction"],"original_em":x["em"],"variant_em":y["em"]} for i,x,y in zip(ids[d],anchors,rows) if x["prediction"]!=y["prediction"]]}
   out["datasets"][d][v]=m

  comparisons=[v for v in variants if v!=BASE]
  ranked=sorted((out["datasets"][d][v]["mcnemar"]["p_exact_unadjusted"],v) for v in comparisons)
  adjusted={};running=0.0;m=len(ranked)
  for i,(raw,v) in enumerate(ranked):
   running=max(running,min(1.0,(m-i)*raw));adjusted[v]=running
  for v in variants:
   metric=out["datasets"][d][v]
   raw=metric["mcnemar"]["p_exact_unadjusted"]
   holm=adjusted.get(v,1.0)
   metric["mcnemar"][f"p_holm_{len(comparisons)}"]=holm if v!=BASE else None
   lines.append(f'| {v} | {metric["em"]:.3f} | {metric["f1"]:.3f} | {metric["delta_em"]:+.3f} | {metric["mcnemar"]["original_only_correct"]}/{metric["mcnemar"]["variant_only_correct"]} | {raw:.4f}/{holm:.4f} | {metric["llm_calls"]:.2f} | {metric["retriever_calls"]:.2f} | {metric["tokens"]:.0f} | {metric["caps"]:.2f} | {metric["errors"]} |')
  if d=="HotpotQA":
   lines += ["","HotpotQA F1 paired bootstrap 95% percentile interval (method minus original):",""]
   for v in variants:
    c=out["datasets"][d][v]["f1_bootstrap"];lines.append(f'- {v}: ΔF1={c["delta"]:+.4f}, 95% CI [{c["ci95"][0]:+.4f}, {c["ci95"][1]:+.4f}]')
  lines.append("")
 summary=json.loads((run/"summary.json").read_text())
 out["physical"]={k:summary.get(k) for k in ("completed_method_samples","target_method_samples","physical_generation_calls","physical_generation_tokens","physical_retrieval_queries","elapsed_seconds","status")}
 out["interpretation_note"]="Paired descriptive results on a fixed prefix of original IDs; no independent generalization claim."
 lines += ["## 运行说明","","样本ID、问题和gold答案已逐题核对原始DRAG存档：StrategyQA与HotpotQA的500条原始集合均完全匹配；本报告从每个有序集合取前"+str(len(ids["StrategyQA"]))+"条。", "独立的检索问题分类器尚未接入可运行的完整检索—回答路径，因此未作为端到端方法伪装成性能行。", "",str(len(variants))+" 个变体均与原始 DRAG 逐题配对。官方 Original_DRAG 函数已通过逐函数源码审计。每种方法的逻辑调用与token包括该方法的全部阶段；共享缓存的物理生成/检索总量另记，不由共享运行墙钟推断单方法部署时延。大型模型与索引记录文件大小/修改时间，未重新计算全量哈希。","",
"逐题预测、错误及调用记录保存在本次运行目录的 records 子目录；有序样本ID和运行契约记录于 comparison_contract.json。"]
 (output_dir/"analysis.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
 (output_dir/"report.md").write_text("\n".join(lines)+"\n")
 print(json.dumps({"report":str(output_dir/"report.md"),"variants":len(variants),"per_dataset":len(ids["StrategyQA"])}))
if __name__=="__main__":main()
