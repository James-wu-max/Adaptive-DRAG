# DRAG 竞争实验复现说明

工作目录为 node01 上的 `/public/home/25wumingwei/ADRAG/Adaptive DRAG`。基准工作区为 feat/adaptive-drag，提交 357af92。原题单和主方法的预测均在上次实验中封存。旧输入依赖服务器 experiments/drag_order_stop_final_20261215 和 reports/20261215/drag_order_stop_final。当前目录标识为 20261216/drag_competitive。

- inputs.jsonl 包含 4 个工程输入与 1,000 个正式输入。context 为固定问题、查询和原检索材料。original 记录原始 9 次回答，r3_prompts 为由历史 token 反解的第三轮提示。生成进程只读这些无参考输入。
- raw_logs.zip 包含工程与正式调用 JSONL、请求键和实际输入 token 的压缩映射、回执和进度。读取任一事件的 key 即可在 prompts.jsonl.gz 中定位对应输入。DRIFT 的 archive_calls 列出复用前缀，不能将其当免费。LASE 的 leader 事件保存生成 token IDs 以及各 token 最高对数概率与完整词表熵，signals 给出判定跨度。
- decisions.json 先保存无参考预测和成本，之后再与上次主实验参考对齐生成 paired.json。methods 中 scores 为 EM 和 F1，io 为回答输入与输出，total 为加上固定原检索阶段后的逻辑用量。完整模型调用成本按策略分别计数，物理请求只算一次。统计种子 2026121601。输出限制和各方法配置见 protocol.md 和 compete.py。
- checks.json 记录请求、无效回答、触发和排序情况。score.py 的初版辅助读取引用了上次档案没有保存的 Vote；score_compat.py 唯一的计算修复是用原判恢复该列，直接重读无参考预测。exit_code=1 与 score.log 为初版离线失败记录，兼容评分和独立检查均成功。复算方法不再生成。
- 只检查交付件时在此目录运行 `sha256sum -c delivery_sha256.txt`。原运行器有防止覆盖的锁，不能在原目录重复启动。

若在原服务器复算评分，可复制脚本到同层新目录并用已封存的决策、统计检查文件及原始日志。下列过程不会调用模型。

```bash
set -e
d=reports/20261216/drag_competitive
dest=reports/20261216/drag_competitive_rescore
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
mkdir "$dest"
cp "$d"/{compete.py,score_compat.py,diagnostics.py,sensitivity.py,decisions.json,checks.json} "$dest/"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
"$py" -B "$dest/score_compat.py"
"$py" -B "$dest/diagnostics.py"
"$py" -B "$dest/sensitivity.py"
```

需要全新模型生成时，在同层空目录复制 compete.py、launch.sh、protocol.md、score.py、score_compat.py、diagnostics.py、sensitivity.py。修改副本中输出目录与启动脚本的 d，保留旧输入源路径。先执行 `python -B compete.py prepare` 并在项目根运行副本 launch.sh。为避开已知 Vote 读取问题，在新副本启动前把 score.py 的最后入口调整为先 decide()、再调用 score_compat.score()。必须在 prepare 前完成全部副本编辑，新的路径会改变冻结摘要。模型生成会使用本地 GPU。