# DEV400补充消融：API故障诊断与未完成清单

## Material Passport

- 诊断时间：2026-11-03T17:47:30.506986+08:00。
- 仅离线查看已保存记录，不发新请求、不重试、不修改完整方法或评分。
- 源码32份及旧参考/数据806份哈希均不变；800条首次检索及NoGate首控制前缀核对通过。

## 已发生的异常

冻结客户端首先记录一次DeepSeek HTTP 503（InternalServerError），随后触发全局故障锁。另有一个已发送请求以AttributeError结束；该冻结客户端只保留安全的异常类别，未保存SDK原始异常文本，因此无法据现有记录进一步确认其内部原因。两次请求的usage均未知，不能记零费用。其余272个错误事件是故障锁主动拦截、未发送的调用，不是272次独立服务器失败。

## 完成情况

| 方法 | 已完整完成 | 未完成 | 原计划分母 |
|---|---:|---:|---:|
| DRAG-NoRetDebate | 141 | 259 | 400 |
| Relation-D-NoGate | 385 | 15 | 400 |

800/800指状态记录已经写齐，不代表800次方法运行成功。完整完成的526条均有原9次回答；失败记录含被阻断或中断轨迹，全部保留。没有删除失败题，也没有把已完成子集当作完整DEV做质量比较。

## 费用与完整性

新增实际发送391次，其中389次usage已知，已知token小计284,335；另2次usage未知。已知请求费用小计约0.425939元，另2次请求费用未知；该小计不是完整账单，账户账单为准。本地E5/FAISS开销未定价。旧缓存逻辑token没有重复计费。

缓存quick_check=ok。记录的成功新增响应指纹为{"bc19ba97cbe016479903222bb1578db6": 389}。没有根据错误答案重试，也未对其他账号进程发信号。原等待器和运行子进程已退出，退出码4。

## 当前可以与不可以作出的结论

本次是API/客户端请求异常导致工程未完成，不是对NoRet或NoGate方法质量的失败判定。未运行新的离线EM/F1或Holm分析，不能交付完整400题配对结论。已存在的Full/D DEV和TEST结果不变。

## 可供确认的续跑范围

未完成清单DEEPSEEK_DEV400_ABLATIONS_UNFINISHED_MANIFEST.json逐项列出NoRet的259题和NoGate的15题，以及原记录路径、哈希、失败事件和已完成526条的只读引用。它只是续跑目标清单，尚未启动续跑。

若用户授权继续，应保留本次失败版本与全部缓存，已有526条完整结果不重跑，方法/提示/评分不变，单独记录新尝试及额外用量；未知usage的2次旧请求仍保留未知。服务恢复后的再次发送属于需要确认的正式请求，不通过循环重试掩盖失败。

停止依据是本轮冻结契约contract.md：**“模型/传输错误留档停止，不循环重试、不因答案不正确重试。”** 当前未进行任何新健康探测或模型调用。

## 逐数据集状态

| 数据集 | 方法/状态 | 数量 |
|---|---|---:|
| 2wiki | DRAG-NoRetDebate|error | 88 |
| 2wiki | DRAG-NoRetDebate|completed | 12 |
| 2wiki | Relation-D-NoGate|completed | 96 |
| 2wiki | Relation-D-NoGate|error | 4 |
| HotpotQA | DRAG-NoRetDebate|error | 73 |
| HotpotQA | DRAG-NoRetDebate|completed | 27 |
| HotpotQA | Relation-D-NoGate|completed | 95 |
| HotpotQA | Relation-D-NoGate|error | 5 |
| StrategyQA | DRAG-NoRetDebate|error | 53 |
| StrategyQA | DRAG-NoRetDebate|completed | 47 |
| StrategyQA | Relation-D-NoGate|completed | 99 |
| StrategyQA | Relation-D-NoGate|error | 1 |
| TriviaQA | DRAG-NoRetDebate|error | 45 |
| TriviaQA | DRAG-NoRetDebate|completed | 55 |
| TriviaQA | Relation-D-NoGate|completed | 95 |
| TriviaQA | Relation-D-NoGate|error | 5 |
