# 检索优化实验分支

更新：2026-11-08。

## 分支边界

| 分支 | 内容 |
|---|---|
| `feat/adaptive-drag` | 此前已推送的自适应回答、回答早停及当时的开发工作；保留原提交 `bbe12eb` |
| `codex/retrieval-optimization` | 后续检索优化、关系消融、独立留出与本地Llama抽样验证 |

本分支以 `bbe12eb` 为共同基础，复用此前的模型、运行器与评估设施。代码树中仍有早期Adaptive模块，但本分支的检索实验保持原始三轮9次回答；没有把回答早停合入当前检索方法。分支隔离的是后续提交和研究方向，不是删除所有共享代码。

远端已有的 `main`、`feat/adaptive-drag`、`codex/new-method-validation` 不属于本次修改目标。

## 方法与入口

- A：缺口查询、候选记忆、按原句位置去重，`model/gap_controlled_drag.py`。
- B：E5 Top20与局部词项RRF取Top3，`model/retrieval_reranking.py`。
- C：全局证据重选、8句/600或900-token预算与依赖组保护，`model/coverage_budget_drag.py`。
- D：合并选句、充分性与缺口控制，`model/merged_coverage_drag.py`。
- Relation-D：关系需求、覆盖/绑定与实际保留证据门槛，`model/relation_mapped_drag.py`。
- NoRelation：移除显式关系及依赖，保留普通选句/缺口控制，`model/norelation_controller.py`。
- NoGate/NoRet：额外关系门槛消融与一次检索零控制基线。

实验代码与协议按日期位于 `research/20261026` 至 `research/20261105`，CPU测试在 `tests/` 及对应实验目录。保留的 `source*` 目录用于历史冻结版本核对；原脚本中的服务器绝对路径和大资产依赖保持原样，没有为发布改写冻结实验源码。换机器运行前需配置模型、E5/Wiki18索引、路径与依赖；这不是不带资产即可重跑的安装包。

## 结果与证据

- [全部创新与证据总整理](reports/20261106/INNOVATIONS_SUMMARY_ZH.md)
- [A-D开发实验总结](reports/20261029/RETRIEVAL_OPTIMIZATION_SUMMARY_ZH.md)
- [Relation-D方法说明](reports/20261102/RELATION_D_METHOD_EXPLAINED_ZH.md)
- [DeepSeek DEV400/TEST800结果](reports/20261102/DEEPSEEK_DEV400_TEST800_RESULTS_ZH.md)
- [DEV400 NoRet/NoGate消融](reports/20261103/DEEPSEEK_DEV400_ABLATIONS_RESULTS_ZH.md)
- [新HOLDOUT1600独立留出验证](reports/20261104/retrieval_holdout_validation/validation_report.md)
- [最新Llama两数据集各500题](reports/20261105/llama_sampled_validation/sampled_validation_report.md)

DeepSeek HOLDOUT1600中NoRelation相对Full节省60.83%逻辑token，但EM/F1提高未同时通过Holm15；相对NoRet质量两项通过，token增加14.69%。最新Llama HotpotQA/2wiki各500题中，相对Full节省13.66%，质量未通过Holm6；相对NoRet的EM/F1点估计提高2.70/1.91个百分点，校正后均不显著，token增加35.97%。当前保留为工程候选，不宣称跨模型稳定质量领先、等效或非劣。

## Git中保存哪些材料

提交方法、运行/分析代码、测试、冻结协议/配置、抽样问题与离线标签、哈希清单、统计摘要、配对CSV和结果报告。离线标签不进入线上控制。历史失败、格式修订和AI审计的边界在报告中保留；AI审阅不代表人工确认。

模型/完整数据集与索引、SQLite生成缓存、原始逐调用记录目录、ZIP原包、日志、PID、依赖目录和凭据保留在实验服务器，不随Git提交。哈希清单可能引用这些外部归档；缺少它们时不能声称已经核验原始日志。详尽归档仍在原 `experiments/` 与 `reports/` 目录。报告中部分历史链接指向原服务器/本地绝对路径，浏览仓库时可用以上相对链接。

## CPU检查

使用原服务器 `drag` 环境，从项目根目录运行；不启动模型生成或API：

```bash
CUDA_VISIBLE_DEVICES='' HF_HUB_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 \
python -m pytest -q \
  tests/test_matched_e2e_pipeline.py tests/test_matched_e2e_runtime.py \
  tests/test_retrieval_reranking_reproducibility.py \
  tests/test_coverage_budget_drag.py tests/test_merged_coverage_drag.py \
  tests/test_relation_mapped_drag.py tests/test_norelation_controller.py \
  tests/test_relation_validation_statistics.py
```

新Llama适配的额外CPU测试为 `research/20261105/llama_sampled_validation/test_sampled.py`，其中真实tokenizer/outlines检查需要本地已部署的权重目录及对应依赖，但不会加载生成模型。历史launch脚本会启动实验，不应把它们当CPU检查运行。

## 后续在不同分支开发

先提交或暂存自己的修改，再切换研究分支：

```bash
git switch feat/adaptive-drag           # 回答早停方向
git switch codex/retrieval-optimization # 检索优化方向
```

两条路线可以分别提交和推送。需要同时保留两个工作目录时，当前目录继续检索方向，另建回答方向的worktree：

```bash
git worktree add '../Adaptive-DRAG-answer' feat/adaptive-drag
```

共享修复可按需要选择性cherry-pick；研究尚未确认时保持分支独立，不自动合并到main。
