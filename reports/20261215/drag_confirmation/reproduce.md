# DRAG 回答阶段确认实验的核验与复现

在服务器 node01 项目根目录 `/public/home/25wumingwei/ADRAG/Adaptive DRAG` 运行。回答分支 `feat/adaptive-drag` 的起始提交为 [实验雏形 9d278b2](https://github.com/James-wu-max/Adaptive-DRAG/commit/9d278b202066311d7c8dea0cff9aae98ee50a459)。输入依赖已有历史排除清单、上轮两个方法模块、项目环境 FlashRAG、本地 Llama 和 E5、Wiki18 全量索引以及语料偏移表。源路径与 SHA 见 [seal.json](seal.json)。

## 范围与题单

[questions.jsonl](questions.jsonl) 包含 1,000 个 ID 及问题。[selection.json](selection.json) 和 [excluded_ids.json](excluded_ids.json) 记录排除来源及数量。题干经 Unicode NFKC、大小写和词分隔规范化。排除题号与同规范题干后，按词集合 Jaccard 至少 .90 且字符序列相似度至少 .92 排近重复。历史文件按可识别的清单、目录、ID 和中间记录排查。部分无明确数据集的历史 ID 在两库一并保守剔除。这不保证全部语义重复都已过滤，无法判断模型预训练暴露。

题单与协议在本次生成前冻结，参考由单独的 references.jsonl 保存。统计前先固化 decisions.json。主程序不依赖评分结果选择样本或方法。新题单建立后会成为已用题，不应再次运行 freeze.py 为同一实验重新抽题。复算本次实验请保留题单及原始 SHA。

## 直接核验

原始大文件位于服务器 `experiments/drag_confirmation_20261215`。original.jsonl 为同题原版完整轨迹及选择器决策，baselines.jsonl 是五个论文基线，engineering.jsonl 为四题六流程的工程测试。prompts.jsonl.gz 用请求键保存实际模型 token IDs、停止符、最大生成量和受限选择标志。retrieval.sqlite 只缓存本轮实际调用的检索，不含旧生成。服务器结果对照 receipt.json 逐文件检查，audit.py 复查实际输入和成本。

```bash
d=reports/20261215/drag_confirmation
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
(cd "$d" && sha256sum -c delivery_sha256.txt)
"$py" -B "$d/audit.py"
```

[paired.json](paired.json) 的 actions 各列依次为答案、全流程 token、回答 token、回答输入、回答输出、回答调用、检索阶段生成 token、检索次数。各组 scores 的首两列是 EM 和 F1，后续七列为上述成本。无检索辩论的外部基线将其模型生成统一计入回答栏，向量检索次数单独计。RandomTail 表示进入末轮的比较题均匀选择的数学期望，保留前八次调用。Budget 仅有期望得分与成本，无虚构预测。冻结主比较及 95% 边际区间见 [statistics.json](statistics.json)。

## 重跑方法

完整重跑须新建同层级目录和独立输出目录，避免误覆原件。复制源码和封存输入，替换副本中的目录名后重新生成本地校验清单。源路径发生变化，封存摘要也将变化。以下命令对应相同题目的新一次生成，使用本地计算资源。

```bash
set -e
src=reports/20261215/drag_confirmation
d=reports/20261215/drag_confirmation_repeat
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
mkdir "$d"
cp "$src"/{run.py,analysis_run.py,freeze.py,launch.sh,protocol.md,selection.json,questions.jsonl,references.jsonl,engineering.jsonl,excluded_ids.json,audit.py,tables.py} "$d/"
sed -i "s|^d=$src$|d=$d|;s|experiments/drag_confirmation_20261215|experiments/drag_confirmation_repeat_20261215|g" "$d/launch.sh" "$d/run.py"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=4
"$py" -B "$d/run.py" check
bash "$d/launch.sh"
"$py" -B "$d/audit.py"
"$py" -B "$d/tables.py"
```

为控制重复计算，完全相同的请求共享物理生成。DRAG 与各消融用共同上游及相同前缀，按各自实际需要的模型调用计费。早停节省是对可执行策略的逻辑 token 估计；整批对照确实生成了完整三轮，不能把策略节省解释成这次运行的物理时间缩短。