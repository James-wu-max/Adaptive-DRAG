# 复现及数据字典

运行位置为 node01 的 `/public/home/25wumingwei/ADRAG/Adaptive DRAG`。使用原有 drag Python 3.10 环境。当前调用不加载模型。主样本来自 11 月 5 日归档，复核用 ECAD B1。上一轮的输入、逐题档案及响应清单位于同级 `drag_target_factorial`。需要原始服务器目录和归档才能复算。旧封存记录及脚本不覆盖。

如需在服务器上重新运行，在原项目根执行下列命令，确保新建目录尚不存在。

```bash
set -e
src=reports/20261215/drag_joint_validation
d=reports/20261215/drag_joint_replay
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
mkdir "$d"
cp "$src"/{protocol.md,replay.py,score.py,checks.py,tables.py} "$d/"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$py" -B "$d/replay.py"
"$py" -B "$d/score.py"
"$py" -B "$d/checks.py"
"$py" -B "$d/tables.py"
```

先冻结再评分。freeze.json 包含相对路径，新建目录会改变冻结文件自身的 SHA；checks.py 校验的是与路径无关的逐题 paired.json 的 SHA。图由本地 Python 3、matplotlib 与 Microsoft YaHei 运行 plot.py 生成。若只检查已交付目录，在服务器报告目录用 `sha256sum -c delivery_sha256.txt`。

- [预测文件](predictions.json) 不含参考，逐题保存每个策略的实际输出、使用成本和停止证据。pred 每个数组依次为文本答案、回答输入、回答输出、回答调用数、检索辩论 token、检索辩论调用数、检索次数。stage1 与 stage2 是当时可见的信号，首轮已停时 stage2 为 null。end 指所选回答轮次。off3 是原 R3 是否越界的事后诊断字段，不传给早停函数。
- [逐题评分](paired.json) 在预测基础上增加 refs 与 results，后者依次为 EM、F1、全流程 token、回答 token、回答输入、回答输出、回答调用数、检索控制 token、控制调用数、检索次数。U 类随机对照和预算混合用期望值，没有虚构一次随机抽取。RandomTail 对相同进入第三轮的比较题，保留前八次调用、随机选择并省去最后裁判，作为相同样本的质量对照。RandomOff 是上轮原判越界后均匀选择的数学期望。
- [汇总统计](stats.json) 记录均值和总和、比较区间、16 项预设检验的校正结果、分库固定混合权重和每轮结果。EM 二值配对使用精确 McNemar，F1 与期望分用两侧绝对值符号翻转。95% 区间按库分层重采样，seed 2026121504。成本差使用总和比。
- [补充检验](posthoc.json) 和 [补充决策](agreement_actions.json) 对比裁判连续两轮同答早停。名称 agree、agree_T、agree_TL 分别接普通末轮、目标约束、目标约束加追踪。补充比较均在主分析之后进行，未改预设方法。
- [案例索引](cases.json) 含与原版或去追踪组发生 EM 改变的题，附档案路径、哈希、参考与各轮判决。可在 [上轮输入材料](../drag_target_factorial/records.json) 按 key 查比较题的实际候选、跨轮片段和来源。
- [基线与消融表](tables.md) 给出全部缩写。程序内部 grounded_agreement 只指首轮一致且短答文字可在文档找到，并不等于语义蕴含。拒答识别、短答规则、格式标记均见 [回放实现](replay.py)。