# 复现、文件与方法边界

在 node01 的 `/public/home/25wumingwei/ADRAG/Adaptive DRAG` 工作区运行，起点为 `feat/adaptive-drag` 上的 [结果联合优化 061d463](https://github.com/James-wu-max/Adaptive-DRAG/commit/061d46354cae3b2a168980accded3217153c65df)。本次追加结果保存在此提交之后的独立目录中。服务器模型、数据集、Wiki18 完整索引和历次归档是运行依赖。关键文件及哈希见 [seal.json](seal.json)。

## 如何读数据

- [protocol.md](protocol.md) 记录预设比较、抽样与统计口径。[questions.jsonl](questions.jsonl) 含新抽取的 2,000 道问题。[selection.json](selection.json) 与 [excluded_ids.json](excluded_ids.json) 记录已知历史使用和排除情况。字符归一化使用 NFKC 与大小写归一化。近重复筛选要求词集合 Jaccard 至少 0.90、序列相似度至少 0.92。部分未写明数据集的旧 ID 会在两个多跳库保守排除。无法保证所有释义题都被排除，也不能推断预训练暴露。
- [decisions.json](decisions.json) 保存方案和调用数，[paired.json](paired.json) 增加参考和分数。主指标只用新抽取的 HotpotQA、2Wiki 各 500 题。新抽的 TriviaQA、PopQA 各 500 题单报。NQ、StrategyQA、MuSiQue 各 500 为旧档案，禁止与新题合计冒称全新确认。历史对照只读取原始生成和已经保存的基线预测，引用旧分数的档案未作为规则输入。
- 每条 actions 的值依次为答案、全流程模型 token、回答 token、回答输入、回答输出、回答调用次数、检索辩论生成 token、检索次数。scores 中将首个答案字段替换为 EM 和 F1。StrategyQA 只报告 EM 及调用数，旧日志没有准确用量和停止信号，根据已有输出长度近似判定截断。带 rand 后缀的组仅在比较复核题用两项评分的平均值作为数学期望。单序、反序、对称及校准对照按各自所需的调用计费。Budget 为固定轮次混合的期望，无单一预测。
- h 为 1、2、3 时指直接取对应轮次裁判。h 为 0 时指第二轮结束后立即比较复核，仍计入该轮裁判开销。g 是旧 TG 选择的轮次。round2、round3 的 one、flip、symmetric、calibrated 对应题干中的候选索引 0 或 1。avg 中 T、D、Q 分别为完整材料、只保留文档与问题、只保留问题的实体对齐平均对数优势。原始问题内部的先后顺序未改变。
- [order_cases.json](order_cases.json) 列出实际在第二轮触发成对复核的题。[differences.json](differences.json) 为主样本中关键方法 EM 出现差异的题目、各轮答案和停止信息。原始材料按 key 在压缩包里定位。标注为案例推断时属于非盲 AI 复核，没有人工确认。
- [statistics.json](statistics.json) 是冻结统计，[audit.json](audit.json) 是独立复查。运行时完整生成了三轮，以同样本评估所有前缀。实际模型请求包括工程、基线、敏感性与未采用的对照调用。线上所需模型 token 是按实际请求长度复算的逻辑量，不代表单独部署的延迟，也不含 E5 嵌入与检索的硬件成本。

## 代码与运行步骤

在报告目录运行 `sha256sum -c delivery_sha256.txt` 可核对已交付文件。需要原始模型记录时，见 [raw_logs.zip](raw_logs.zip) 和服务器上的 `experiments/drag_order_stop_final_20261215`。为避免重复写入，运行脚本会拒绝重复使用实验目录。下列完整重跑命令创建另一个输出目录并使用相同题单，重新占用 GPU。原方法模块位于同级 drag_joint_validation、drag_target_factorial、drag_paper_transfer。复算归档还需保留原实验路径。

```bash
set -e
src=reports/20261215/drag_order_stop_final
d=reports/20261215/drag_order_stop_repeat
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
mkdir "$d"
cp "$src"/{run.py,analysis_run.py,launch.sh,protocol.md,freeze.py,selection.json,questions.jsonl,references.jsonl,engineering.jsonl,excluded_ids.json,verify_results.py,tables.py} "$d/"
sed -i "s|^d=$src$|d=$d|;s|experiments/drag_order_stop_final_20261215|experiments/drag_order_stop_repeat_20261215|g" "$d/launch.sh" "$d/run.py" "$d/verify_results.py"
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=8
"$py" -B "$d/run.py" check
bash "$d/launch.sh"
"$py" -B "$d/verify_results.py"
"$py" -B "$d/tables.py"
```

代码内文件位置、输出目录名参与摘要，改路径后的新摘要会不同。相同模型的并发批次和浮点实现也可能影响接近并列的选择。主方案已使用固定的新题单，不要以另一次生成替换本轮结果。