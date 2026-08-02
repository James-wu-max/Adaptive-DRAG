# 新的方法验证：DRAG 辩论边际效用 Go/No-go 审计

## 验证目标

在训练 DUG-DRAG 路由器前，先验证“从第一轮回答继续执行一轮辩论”是否具有足够的实际收益和可学习标签。验证严格比较同一样本、同一条轨迹中的第一轮主持答案 `a1` 和第二轮主持答案 `a2`：

- `BENEFIT`：`a1` 错、`a2` 对；
- `HARM`：`a1` 对、`a2` 错；
- `NEUTRAL`：正确性不变。

默认 Go/No-go 门槛：

- oracle gain 至少 1 个百分点；
- BENEFIT 和 HARM 各至少 30 条；
- 实际净修复为正；
- `BENEFIT:HARM >= 3:1`。

## 现有轨迹结果

| 轨迹 | BENEFIT | HARM | NEUTRAL | 实际 EM 变化 | Oracle gain | 决策 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Original DRAG StrategyQA 100 | 6 | 5 | 89 | +1.00 pp | +6.00 pp | NO_GO |
| Original DRAG HotpotQA 100 | 1 | 2 | 97 | -1.00 pp | +1.00 pp | NO_GO |
| StrategyQA Gold-facts 80 Raw | 4 | 4 | 72 | 0.00 pp | +5.00 pp | NO_GO |
| StrategyQA Gold-facts 80 Notes | 0 | 2 | 78 | -2.50 pp | 0.00 pp | NO_GO |
| HotpotQA Wiki18 title-match 54 Raw | 1 | 1 | 52 | 0.00 pp | +1.85 pp | NO_GO |
| HotpotQA Wiki18 title-match 54 Notes | 0 | 0 | 54 | 0.00 pp | 0.00 pp | NO_GO |
| Wiki18-20w StrategyQA 20 Fixed-3 | 0 | 0 | 20 | 0.00 pp | 0.00 pp | NO_GO |

## 结论

当前证据不支持直接训练或部署辩论效用路由器：有益和有害标签都过少，现有自由辩论的 `BENEFIT:HARM` 未达到安全门槛，Evidence Notes 条件下第二轮没有产生可用的有益修复。

这不是对最终 DUG-DRAG 的永久否定，因为上述轨迹来自旧的自由辩论策略，而拟部署动作是新的“受限反证回合”。不同动作策略不能共用效用标签。下一步必须先实现并冻结受限反证动作，再用该动作自己的 `a1 -> a2` 轨迹重新运行本审计；只有得到 `GO_FOR_ROUTER_TRAINING` 后才进入路由器训练。

## 使用方式

```powershell
python scripts/analyze_debate_utility_oracle.py `
  --input "output/deepseek-chat/DRAG/StrategyQA_2026_07_07_17_05_DRAG/intermediate_data.json" `
  --output-dir "output/new_method_validation/original_drag_strategyqa100" `
  --label "Original DRAG StrategyQA 100" `
  --task strategyqa `
  --format drag
```

对于 cached response-ablation 文件，使用 `--format cached` 并指定 `--variant raw_fixed3` 或 `--variant raw_notes_fixed3`。验证器会生成逐样本 `result.json` 和可读的 `report.md`。
