"""Build a final commit index only once every requested, checked result exists in HEAD."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path("research/ecad_rag")
DATA=("HotpotQA","2wiki","NQ","MuSiQue")

def checked(key):
    path=HERE/(key+".json")
    current=path.read_bytes()
    assert current==subprocess.check_output(["git","show","HEAD:"+str(path)]),path
    commit=subprocess.check_output(["git","log","-1","--format=%H","--",str(path)],text=True).strip()
    return json.loads(current),commit,hashlib.sha256(current).hexdigest()

def checked_runtime(run):
    folder=Path("experiments")/run
    manifest=json.loads((folder/"manifest.json").read_text())
    runtime=json.loads((folder/"comparison_contract.json").read_text())["runtime"]
    command=manifest["command"]
    model=Path(command[command.index("--model")+1])
    encoder=Path(command[command.index("--encoder")+1])
    assert manifest["status"]=="completed" and manifest["return_code"]==0
    assert model.resolve()==Path("models/Llama-3.1-8B-Instruct").resolve()==Path(runtime["model"]["path"]).parent
    assert encoder.resolve()==Path("models/e5-base-v2").resolve()==Path(runtime["encoder_files"]["config.json"]["path"]).parent
    return {"run":run,"generator":model.name,"retriever_encoder":encoder.name,"backend":runtime["backend"]}

def main():
    inference=[]
    stages=[("B0 原始实现小样","b0_smoke4"),("B1 论文基线","b1_dev32")]
    for arm in ("B2","B3","B4","A1","A2","A3","A4","A5","A6","A7"):
        stages.extend([(arm+" 4 题",arm.lower()+"_smoke4"),(arm+" 32 题",arm.lower()+"_dev32")])
    for ds in DATA[1:]:
        stages.extend([(ds+" 4 题",ds+"_comparison4"),(ds+" 32 题",ds+"_comparison32")])
    stages.extend([("压力测试 7 情境","stress7_result"),("压力测试 35 情境","stress35_result")])
    for ds in DATA:
        gate,_,_=checked(ds+"_gate500");final,_,_=checked(ds+"_500_result")
        chosen=set(gate["selected"])
        assert set(final["all500"]["methods"])==chosen and "B1" in chosen
        for group,n in (("all500",500),("new468",468),("prefix32",32)):
            assert all(r["n"]==n for r in final[group]["methods"].values())
        for i in range(1,6):
            block,_,_=checked(f"{ds}_500_block{i:02d}");inference.append(checked_runtime(block["run"]))
        stages.append((ds+" 入选决定",ds+"_gate500"))
        stages.extend([(f"{ds} 第 {i} 批 100 题",f"{ds}_500_block{i:02d}") for i in range(1,6)])
        stages.append((ds+" 完整 500 题",ds+"_500_result"))
    stages.extend([("句证与缺口审阅","b2_pilot_gap_alignment"),("B3 充分性审阅","b3_sufficiency32_review"),
                   ("B4 主张引文审阅","b4_claims32_review"),("固定轨迹阈值回放","dev_stop_prefix32"),
                   ("MuSiQue 32 题段落覆盖","MuSiQue_paragraph_metrics32"),("MuSiQue 500 题段落覆盖","MuSiQue_paragraph_metrics500")])
    stages.extend([
        ("历史同题轨迹回放","history_dev32"),("历史配对区间","history_paired_stats32"),
        ("B2 候选句覆盖","candidate_supply32"),("本轮 B1 证据复核","b1_evidence_recheck"),
        ("歧义检索裁判反事实重放","ambiguous_judge18"),("B1 至 B3 的 EM 翻转","b1_b2_b3_em_flips"),
        ("B3 全部 PASS 审阅","b3_pass8_review"),("B4 小样引用审阅","b4_smoke4_claim_review"),
        ("短答格式敏感性","answer_surface32"),("回答阶段角色输入核验","response_access_audit32"),
        ("辩手一致但共同未命中","response_agreement32"),("四个开发集等权汇总","development_macro128"),
        ("MuSiQue 段落来源对齐","MuSiQue_public_paragraph_alignment"),("MuSiQue 小样段落覆盖","MuSiQue_paragraph_metrics4"),
        ("扩容前缀复跑一致性","formal_prefix_recheck"),("HotpotQA 首批题型分层","HotpotQA_block01_strata"),
        ("A2 旧版格式试跑（已排除）","a2_formatcheck_v1_smoke4"),("A2 旧版中断记录（已排除）","a2_formatcheck_v1_partial")])
    lines=["# 实验结果提交索引","","每一行链接到该阶段的核验结果。提交列是保存或更正这份结果的 Git 提交，不是推理启动版本。","","| 步骤 | 结果文件 | 结果提交 |","|---|---|---|"]
    receipt=[]
    for title,k in stages:
        _,commit,digest=checked(k)
        lines.append(f"| {title} | [{k}.json]({k}.json) | `{commit[:10]}` |")
        receipt.append({"stage":k,"result_commit":commit,"sha256":digest})
    assert len({r["run"] for r in inference})==20
    (HERE/"MILESTONES.md").write_text("\n".join(lines)+"\n")
    (HERE/"final_verification.json").write_text(json.dumps({"branch":"codex/ecad-rag","expansion_model_verification":inference,"results":receipt,"scope":"All expected result files verified against HEAD, all four approved 500-question cohorts and reserved 468-question subsets complete."},indent=2)+"\n")
    print("Verified result stages:",len(stages))

if __name__=="__main__":main()
