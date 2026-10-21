# 实验版本管理

从现在开始，每次由 Codex 启动的实验都通过 `scripts/run_versioned_experiment.py` 执行。它会生成一个独立、不可覆盖的 `experiments/<名称>_<UTC 时间戳>/` 目录。

目录至少包括：

- `manifest.json`：完整命令、开始/结束时间、退出码、随机种子、环境、配置/数据/索引的指纹及 Git 状态；
- `source_changes.patch`：相对当前 Git `HEAD` 的所有已跟踪代码改动；
- `untracked_files.txt`：运行时尚未被 Git 跟踪的文件清单；
- `stdout_stderr.log`：实验的完整输出；
- 实验脚本写入的 `results.json`、`summary.json` 等结果文件。

Git 工作区不必干净：补丁会把未提交的已跟踪改动一起保存。未跟踪的代码文件不会自动复制进实验目录，因此在运行关键实验前，应先将新增脚本 `git add` 并提交；由 Codex 启动的后续运行会提醒并协助完成这一步。

2026-10-09 起，也可使用可重复参数 `--source scripts/example.py` 显式保存源文件（含未跟踪文件）到 `source_snapshot/` 并记录 SHA-256。这种方式无需为实验快照提交既有工作区改动；实验所依赖的本地辅助模块也应逐一列入。

示例：

```bash
python scripts/run_versioned_experiment.py \
  --name dense_bm25_v2 \
  --description "Dense Top-50 后以标题和正文 BM25 重排" \
  --config config/base_config.yaml \
  --data dataset/decision_bridge_hotpotqa_v1.jsonl \
  --index tmp/flashrag_index/wiki18 \
  --seed 2024 -- \
  python scripts/run_decision_bridge_dense_bm25_rerank_probe.py \
    --output-dir '{run_dir}'
```

不要复用已有输出目录；始终用 `{run_dir}` 传递新目录。失败的运行同样保留，便于排查与避免重复尝试。
