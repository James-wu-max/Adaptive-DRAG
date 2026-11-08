# 当前冻结版本 DEV400 两组补充消融契约

## Material Passport

- 日期：2026-11-03（北京时间）。用户明确授权在当前DEV400补齐DRAG-NoRetDebate、Relation-D-NoGate，先不修改完整方法。
- 参考运行：experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400。
- 新运行：experiments/relation_deepseek_dev400_ablations_20261103/deepseek_dev400_ablations_v1。
- 两个新增方法各400题，每数据集100题，共800条新增方法记录；与已有Full和Relation-D构成四组同题DEV比较。

## 只改变两个已存在的开关

DRAG-NoRetDebate使用冻结Original类，只令max_query_debate_rounds=0：原问题E5 DenseTop3，一次检索，零检索控制LLM调用，原始三轮9次回答。检索器、Wiki18、角色信息不对称、输入格式/截断与回答规则均保持不变。

Relation-D-NoGate使用与Relation-D完全相同的RelationMappedDRAG类和运行器，只令gate_enabled=False。保留问题关系表示、JSON控制提示、E5 Top20、局部词面/E5 RRF→Top3、原句指针、逐题状态、4控制/4检索、8句/900token、解析/指针/预算基础守卫。关闭新增关系门槛的否决、由门槛触发的重组和缺口反馈；仍可记录不参与决策的shadow gate检查。

“相同候选”指同一查询下的召回与重排结果一致、候选构造规则一致。关门槛后产生的停止轮数、后续查询和候选变化是消融效果，不强制复制完整D的未来检索轨迹。通过当前DEV请求缓存使分叉前相同请求复用同一响应。

完整D及Full的原800条DEV记录仅只读引用，不重跑、不改预测；不修改关系计划、提示、decoder、预算、答案提取、别名或评分；不加入Adaptive，不扩展TEST800、ABL400或AUDIT100。

## 模型、缓存与资源

全部LLM角色沿用官方DeepSeek-Flash API、thinking.type=disabled、temperature=0、seed=null；9次回答各输出上限256，NoGate控制512且仅该控制启用JSON Output。共同输入4096、控制输入3800，同一token估计和角色保持格式；SDK隐藏重试0、HTTP并发最多8。

首先逐文件核对旧DEV契约中的25个冻结源码SHA256与当前文件一致；数据、旧记录与参考身份另行冻结。仅新增编排、CPU测试、队列和离线报告代码。启动前及阶段后再次校验冻结文件；不覆盖已有改动。

新增独立可写缓存research/20261103/dev400_ablations/requests.sqlite。只从旧DEV800条原始记录涉及的确切请求key导入已完成生成与检索缓存，不复制方法记录、不导入TEST缓存key。生成namespace故意沿用deepseek_full_v1_20261102以严格匹配同一冻结身份；参数、输入和JSON模式不同必为不同key。共享请求照计全逻辑token；复用的旧请求不重复计新增API费用。新发请求逐次保留模型/fingerprint/id/created/usage，比较托管后端指纹并公开时间差异。

原始在线行仅dataset/id/question/split。完成全部新增800条后才统一离线评测，gold不进入检索或模型。新增请求不做预热/健康检查付费调用。模型/传输错误留档停止，不循环重试、不因答案不正确重试。

E5/FAISS最低资源沿用GPU空闲4096MiB、RAM可用90GiB。单个加锁等待器每5秒检查，不干预其他账号。只有退出75、runtime_initialized=false且当前新运行无正式记录才可继续等待。正式运行24小时硬超时，超时/异常先诊断，不自动重跑。

预计新增API费约5–10元，受当前DEV缓存命中和供应商缓存影响；高峰、无任何缓存、所有8800次逻辑调用均达输入输出上限的宽松理论上界约93.39元，不是账单。沿用已有官方分时价格快照，逐物理新增请求按provider_created转换北京时间计费；本地E5/FAISS计算未定价。

## 输出核验和统计

核对新增两组准确网格、400个相同ID/问题、每题9回答、输入/证据预算、usage求和、JSON作用范围。NoRet必须原问题DenseTop3、一次检索、零控制；NoGate的relation_gate_enabled/gate_active/gate_veto/确定性门槛重组应全部关闭，基础守卫保留。逐题核对NoGate第一次控制key/响应与旧D相同、首次Top20/Top3相同；NoRet首次检索与旧Full原问题DenseTop3相同。

四组分别报告逐数据集与宏EM/F1、总/均值token、输入输出与控制/回答分解、调用、复用/新增物理成本。与已有完整D比较的方向统一为D−参照的质量差、D/参照的总token比；不平均逐题成本比。

这是已查看DEV后的探索性消融，不能当独立TEST确认。预先固定两项比较：D对NoRet、D对NoGate；各有EM提高、F1提高、token降低三个单侧检验，合计6项作为一个Holm family，alpha=0.05。每比较的family3仅附列，不选择更有利的口径。EM精确单侧McNemar，F1/token配对符号翻转，数据集分层配对bootstrap10000次、seed20261030；区间未多重校正。固定数据集顺序StrategyQA、HotpotQA、TriviaQA、2wiki。无等效/非劣效预设，不以不显著宣称无损。

保留全部失败和未知usage；完整新增输出及工程核验通过后再作解释。不凭既有TEST29题诊断改法。报告、逐题记录、契约和源码包保存服务器及本地reports/实际北京时间日期目录，SHA256核验。等待或普通健康进度保持安静，完成、重要异常或需要操作时通知。
