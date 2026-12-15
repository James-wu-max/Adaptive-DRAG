# 复现和核验

服务器项目目录为 `/public/home/25wumingwei/ADRAG/Adaptive DRAG`，本轮运行在 `feat/adaptive-drag` 的 `bbe12eb` 工作区。报告和脚本都是未跟踪文件，未修改该提交或分支历史。运行环境依赖服务器现有的模型、原实验日志、打分器以及 12 月 5 日的识别与来源解析模块。具体 SHA256 见 [freeze.json](freeze.json)。

在原项目根目录执行以下命令可从原始输入重新运行。为了保留已完成的结果，使用同样目录深度的新路径。完整运行将重新占用 GPU。已有评分和全部调用均已随报告提供。

```bash
src=reports/20261215/drag_target_factorial
d=reports/20261215/drag_target_reproduction
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
mkdir "$d"
cp "$src"/{run.py,score.py,protocol.md,launch.sh,tables.py,case_index.py,verify.py} "$d/"
sed -i "s|^b=.*|b=$d|" "$d/launch.sh"
"$py" -B "$d/run.py" prepare
bash "$d/launch.sh"
"$py" -B "$d/verify.py"
"$py" -B "$d/tables.py"
"$py" -B "$d/case_index.py"
```

主样本沿用原档案固定的 500+500 题，[records.json](records.json) 含全部题号、候选、早轮轨迹摘要和原始记录 SHA。新增处理仅在可识别的二选一比较题上运行。两档案共 375 道比较题，每题各有 A、F、Q/T/M/P 的两种顺序共 10 份输入。工程测试是四道合成格式题，不参与评分。[jobs.json](jobs.json) 保存每次模型输入的实际 token IDs，[formal.jsonl](formal.jsonl) 保存模型原始输出和 token 开销。生成引擎核对实际输入 token，主样本使用历史实际裁判 IDs，复核档案以历史模板重建并核对 token 数。输入顺序和区间种子为 2026121503，模型种子 2024。目录相对路径参与冻结，复制到新目录后冻结 SHA 会变化。

只检查已交付文件时，在服务器报告目录执行 `sha256sum -c delivery_sha256.txt`。若只需重建明细表，可以向新空目录复制 tables.py、case_index.py、stats.json、paired.json、actions.json、formal.jsonl、exit_code，然后依次运行 tables.py 与 case_index.py，不重新调用模型。verify.py 用于核对主档案中的原文和辩手引文，需要原归档。

表中 QG、TG、FG、PG、MG 的末尾 G 表示先完成原三轮，再只对越界样本调用一次裁判。T、M 在命中比较问句时替换原始末轮。A 的额外重放只用来验证是否与历史一致，不计为原策略线上必要成本。原始裁判只生成答案，没有记录其内在理由，案例分析不推测其隐含推理。