# 复现与结果边界

2026 年 12 月 15 日，node01，回答分支 feat/adaptive-drag。上轮工作已由 [83fceac](https://github.com/James-wu-max/Adaptive-DRAG/commit/83fceac00fd013cde63b5c22c29e515fa545677b) 提交。当前目录是追加实验。复算完整模型实验需要服务器现有的 Llama、E5、Wiki18、FlashRAG、三个历史批次的 DRAG 记录及检索缓存。没有将模型或整个语料传到 GitHub。

## 先确认比较对象

- [论文 Table 1](https://arxiv.org/html/2505.18581v1#S4.T1) 的值单独保存在 [paper_table.json](paper_table.json)，与本地数字分开。原论文六个数据集为 NQ、TriviaQA、PopQA、2Wiki、HotpotQA、StrategyQA。MuSiQue 作为额外多跳迁移集。
- 主候选 TG 用原轮次中三方明确共识、裁判稳定性、短答合法性和首轮原文出现信号决定是否提前停。进入第三轮且命中显式二选一时，替换最后一次裁判，只输出一个选项字母。TLG 另外按实体和属性组织文档与历史发言。沿用 [上轮代码](../drag_joint_validation/replay.py) 和 [约束裁判代码](../drag_target_factorial/run.py)，本轮没有按新增数据的成绩调整策略。
- HotpotQA、2Wiki 各 500 题沿用 11 月 5 日档案，NQ、MuSiQue 各 500 题来自 11 月 24—25 日 ECAD Original_DRAG，TriviaQA 100 题来自 10 月 18 日 S2G 比较中的 Original_DRAG。StrategyQA 500 题来自 7 月原版归档，ID 为 train 开头。新 PopQA 32 题按 2026121506 和 ID 的 SHA 排序抽取。所有对照均保留对应题单的分母。已有轨迹属于开发材料，不能视为项目从未使用过的独立确认集。
- Naive Gen 与 Naive RAG 用原项目的 model/prompt.py 提示和 model/utils.py 解析。对于没有特定官方模板的 MuSiQue，使用与 HotpotQA、NQ 和 2Wiki 相同的非判断题模板。原始问题第一次 E5 Top3 分别从已核验检索记录、SQLite 或首次辩论输入重建，完全不取后续查询改写的文档。FlashRAG 框架之外批量调度 vLLM。输入上限 4096，输出上限 256，FP16、temperature 0、top_p 1、seed 2024。
- 另抽取 HotpotQA 与 2Wiki 各 32 题的小样本，运行当前代码库 model/mad.py 和服务器已安装 FlashRAG 的 IRCoT、Iter-RetGen、FLARE、SuRe。两名辩手、一个裁判；MAD 和 IRCoT 最多三轮，Iter-RetGen 三轮，FLARE 前瞻长度 64，阈值 0.2，最多五轮。首次已有文档复用原召回，其他查询在原 E5 全索引搜索。并发批处理以精确请求共享，比较按逻辑用量核算。Self-RAG 所需 [Retrieval]、[Relevant] 等专用词表及权重不在本地，未用通用 Llama 冒充该方法。不是对原论文八条基线的全量复现。
- 新增档案的 R3 和 G 均按既有三轮原始生成回放。NQ 只有两道命中形式规则，其中一题提前停止，另一题被不完善的解析器拆为 “super bowls afc” 和 “nfc”。保持原规则，未事后改成绩。其他新增档案没有可用二选一触发。StrategyQA 缺逐调用停止原因和 token，按 Llama 对输出文本重分词，长度到 256 的发言不用于停止。此处只是停止原因的近似，成本只报回答调用。其他数据集使用原有逐调用用量。回答和检索生成合计为全流程模型 token，不含向量检索算力或共享运行时间。

## 运行顺序

在服务器项目根建立同层级新目录，复制下列脚本和协议，修改两个启动脚本内的首行目录变量。新目录会改变文件路径及冻结 SHA。完整运行占用本地 GPU 和约 61 GiB 的 CPU 索引内存。为防止覆盖，所有结果均按新建文件写入。

```bash
set -e
src=reports/20261215/drag_paper_transfer
d=reports/20261215/drag_paper_replay
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
mkdir "$d"
cp "$src"/{protocol.md,run_transfer.py,launch.sh,evaluate.py,panel.md,panel.py,panel.sh,panel_eval.py,make_tables.py,robustness.py,paper_table.json} "$d/"
sed -i "s|^d=.*|d=$d|" "$d/launch.sh" "$d/panel.sh"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
"$py" -B "$d/run_transfer.py" prepare
bash "$d/launch.sh"
"$py" -B "$d/evaluate.py" predict
"$py" -B "$d/evaluate.py" score
"$py" -B "$d/panel.py" prepare
bash "$d/panel.sh"
"$py" -B "$d/panel_eval.py"
"$py" -B "$d/robustness.py"
"$py" -B "$d/make_tables.py"
```

核心逐题记录在 transfer_scored.json 和 panel_scored.json，按 key 和 methods 定位。methods 中 pred 为答案，scores 按 EM、F1 排列，StrategyQA 的 F1 留空。answer_io 为生成输入和输出 token，ctrl 为检索辩论生成 token，calls 为回答阶段调用数，search 为检索次数，total 为全流程 token。IRCoT、FLARE 等没有原版明确的两阶段划分，因此在 answer_io 列计入该方法所有生成。归档 SHA 与题号见 sample.json，工程冻结见 freeze.json 和 panel_freeze.json。模型实耗与策略模拟节省分开。最后可在本报告目录运行 `sha256sum -c delivery_sha256.txt` 核对源文件与日志。