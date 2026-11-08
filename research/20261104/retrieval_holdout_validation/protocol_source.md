# 冻结检索方法的独立留出质量验证

## Material Passport

- 日期：2026-11-04，北京时间；状态：模型调用前预注册。
- 授权范围：新留出问题，同题比较NoGate、NoRelation、NoRetDebate，并加入DRAG-Full确认相对原方法收益；回答阶段固定三轮9次调用。
- 服务器项目根：/public/home/25wumingwei/ADRAG/Adaptive DRAG。
- 编排目录：research/20261104/retrieval_holdout_validation；唯一实验目录：experiments/retrieval_holdout_validation_20261104。
- 预注册源文件在编排目录保存为protocol_source.md；交付名validation_protocol.md，二者字节一致。launch_freeze.json固定本协议、样本/配置与执行源码的SHA256。

## 1. 研究问题与冻结版本

研究问题为：在新的项目留出问题上，当前冻结的显式关系表示NoGate是否提高质量，普通控制器NoRelation是否以更低成本达到可确认的质量收益，两者是否超过仅删除检索辩论的NoRetDebate，以及相对原始DRAG-Full是否同时提升质量和减少token。

既有方法源码以2026-11-04 NoRelation启动冻结为基准（launch_freeze SHA256 a15631dc8e3a1186924eab4bdae18d7f3161efffc8b458f5af394cfb4ef11810）。新运行逐文件验证继承的48份文件不变；仅新增留出编排、统计、抽样及CPU检查，不修改方法、提示、答案抽取、评分或既有结果。新launch_freeze.json列出完整源码/配置哈希；predictions_and_calls/source/保存执行快照。

## 2. 新留出样本与独立性

- HOLDOUT1600：四数据集各400题，共1600个不同问题，四方法共6400条方法记录。
- 来源：项目已有转换版dataset/{StrategyQA,HotpotQA,TriviaQA,2wiki}/dev.jsonl；其哈希与原冻结数据源一致。这是项目独立留出，不能称官方测试或模型预训练未见。StrategyQA来源为2290条转换训练材料。
- 排除范围：历史research/experiments/reports中可追溯的样本ID、问题、冻结清单、诊断、审计、代码问题常量及可恢复的生成缓存问题。DEV400、旧TEST800及其ABL400/AUDIT100子集全部排除。
- 历史ID排除数：StrategyQA801、HotpotQA827、TriviaQA796、2wiki810。排除后可选池分别1489、6578、8038、11766；另外排除TriviaQA的3个完全重复问题。详见exposure_census.json和data/exposure_files.json。
- 规范化：Unicode NFKC、casefold、非word标点转空格、合并空白。近重复为token集合Jaccard≥0.90且SequenceMatcher字符比率≥0.92；同时与历史问题及新选问题检查。不是穷尽语义等价检测。
- 抽样seed=20261104；固定数据集顺序StrategyQA/HotpotQA/TriviaQA/2wiki，先按字符串ID排序再使用同一Random洗牌，依次接受通过近重复检查的首400题。未按答案、难度、支持充分性或模型结果过滤。
- 执行问题顺序seed=20261108；方法顺序seed=20261107，冻结为NoRetDebate、NoGate、NoRelation、Full，按题交织提交，32个问题任务线程、HTTP最多8并发。
- 完整ID清单与顺序在data/sample_manifest.json；线上只允许dataset/id/question/split四字段。
- 线上问题SHA256：6cc639721b865ff8ebff8cede726393fc02f6be7d81f4e17670d7d8a58b4a93f。
- 离线标签SHA256：2311164aa1aa1e5fb768a6e88356e28b72374a1868f72d69d573bb8339da2def；权限0600。全部6400条输出且正式进程退出0后才在独立进程解析标签，不在运行中看质量。

独立性基于可审计项目记录；不声称能排除未记录的人工/外部接触。检索缓存只有结果但未存query时，无法从该条缓存独立重建暴露问题；已追溯的实验ID/问题仍全部排除。近重复约束的贪心选择不是所有合法联合子集上的均匀抽样。

## 3. 样本量依据

使用保守成对EM分歧率10%、最小关注宏EM差3个百分点、双侧15项检验的Bonferroni界alpha=0.05/15及80%功效规划：n≈0.10×(z[1−0.05/(2×15)]+z[0.80])²/0.03²≈1585，向上取1600并均衡四数据集。Holm实际通常较此界宽松。

这不是保证每个对比或F1具有80%功效；分歧率可能更高，四数据集结构也影响精度。尤其不能据此确认既有约0.5个百分点的NoGate/NoRelation差距。样本量在输出前固定，出现不显著时不追加样本或改用别的检验。

## 4. 一致条件与方法自身差异

共同使用官方deepseek-flash、thinking disabled、temperature0、seed=null、无Search/Fetch/tools、SDK隐藏重试0；同一E5-base-v2、Wiki18、索引和官方离线tokenizer。托管别名无法严格锁定权重，逐请求记录provider_model/fingerprint/id/created并检查跨方法/时间变化。

全部方法保持原始两辩手+裁判三轮9次回答，每次输出256、共同输入4096、末轮裁判为预测，使用同一原始回答提示与冻结抽取/评分。不得加入Adaptive、早停、答案短写、别名修补或新规范化。

| 方法 | 冻结检索流程 | 检索/控制上限 | 证据与控制预算 |
|---|---|---|---|
| DRAG-NoRetDebate | 原问题E5 DenseTop3，关闭原检索辩论 | 1次检索、0控制LLM | 原始文档输入，按共同4096截断；不新加8句/900约束 |
| DRAG-Full | 原始E5 DenseTop3及原检索辩论 | 最多4检索、3轮各3角色=9检索辩论调用 | 原始文档输入；检索辩论输出256、输入4096 |
| Relation-D-NoGate | DenseTop20→局部词面/E5 RRF Top3；关系表示与基础守卫，新增关系门槛关闭 | ≤4检索、≤4合并控制 | 8句/900token，控制输入3800、输出512，仅控制JSON Output；保留关系组预算/依赖 |
| NoRelation | 同Top20→Top3及普通pick/enough/gap控制 | ≤4检索、≤4合并控制 | 相同8句/900与3800/512；移除显式关系和依赖、用独立句子预算模式 |

因此底层检索器相同，但TopK候选处理、压缩和控制本就是待比较方法差异；不得把Full/NoRet额外改成关系检索流程。NoRelation控制提示/schema与关系版本必然不同，属于表示及其依赖联合消融，不能把差异孤立归因一个字段。实际候选裁剪、预算删除、空包、规划不确定、停止原因与已保留证据均记录。

## 5. 缓存、费用与失败

独立空生成缓存research/20261104/retrieval_holdout_validation/requests.sqlite，namespace=retrieval_holdout_v1_20261104，不导入任何旧生成或方法记录。允许静态检索缓存和本次内部完全相同参数的生成共享；所有逻辑usage全计，物理发送及供应商缓存另列。

按旧DEV逻辑usage外推约6697万token、75540次逻辑调用。若供应商输入命中率70%–90%且不计本地共享，空闲约29–41元、全峰约58–83元；零供应商缓存的同usage外推约83–167元。仅作规划，样本与实际缓存会改变费用。理论全部调用到上限、无缓存全峰约886.99元，绝非账单。费率使用已存官方CNY/百万：空闲input hit0.02/miss1/output4，高峰0.04/2/8，按逐请求created换北京时间计费；账户账单为准，本地计算不定价。

每条HTTP只发送一次，不因答案错误或格式问题重试；模型/传输错误停止留档，不自动重启。失败保留样本分母与已知usage，未知usage不得记0。若失败导致未完成9回答或费用未知，交付工程诊断与保留的部分记录，不发布完整成功推断或擅自换样本。纯离线分析故障可留档后修复，不发模型请求、不改预测。

E5/FAISS使用本地资源，单等待器每5秒检查GPU空闲≥4096MiB、RAM可用≥90GiB；仅退出75、未初始化且无正式记录可继续等待。正式子进程24小时硬超时仅终止自有进程。禁止重复启动或修改活跃源码。

## 6. 主比较和统计

五组主比较：NoGate−NoRelation、NoGate−NoRet、NoRelation−NoRet、NoGate−Full、NoRelation−Full。每组宏EM、宏F1、总token三项双侧检验，共15项组成唯一Holm family，alpha0.05；不混入旧实验家族。Full−NoRet若展示只作描述，不新增检验或挑选最有利家族。

EM用精确双侧McNemar；F1与token用配对符号翻转10000次。复用冻结paired_test的前/反向单侧p，以min(1,2×min(p正,p反))构造双侧p，再全15项Holm校正。统计seed=20261030、数据集顺序固定。候选差方向为前述左方法减右方法，token比为左方法总和/右方法总和。

按数据集分层的配对bootstrap10000次给出未校正95%区间；同一重采样索引同时用于两方法。各数据集EM/F1与差值、宏平均、总及平均token、输入/输出、分阶段调用与物理发送、失败全部报告。逐数据集区间是描述性/探索性，不以其挑选主结论；不得把差异不显著解释为等效，不平均逐题成本比。

## 7. 固定证据审计

audit seed=20261105，在各数据集所选400题的排序ID上洗牌，先取10题，共40题，每方法相同40包，共160个证据包；完整ID在data/audit_ids.json，SHA256 4791fe904673f094bc8b12ca8878d0a2bd8b3d4f53339656076069e5f1480baf。抽样在输出前完成，失败/空包不换样本。

首先尽量隐藏方法名与总体分数，用seed20261106生成匿名package_id；包内提供问题、原预测、参考答案及实际发送给第一轮回答的原句文档。输出截断、最终包、其余回答可见范围等通过原始调用核对；不把仅检索Top20中存在但未保留的句子当已提供证据。不保证长度/结构完全隐藏方法身份。

逐包分别标记“支持实际预测”“支持参考答案”：充分、部分、不支持、原句矛盾、拒答/空包/标签歧义；同时检查实体同一性、时间/范围、关系链和来源指针，引用原句及日志哈希。不得因命中gold就判证据充分。单AI助手初审/复核必须标reviewer_type=AI、human_confirmed=false；人类确认仅来自真实审阅者的明确记录，本轮不等待人审、不伪造确认。

报告固定样本支持比例及配对差95%区间（audit bootstrap seed=20261106、10000次、按数据集分层），仅为AI审计诊断，不充当独立人类真值或额外质量主检验。额外典型案例如展示，单列定向诊断，不并入随机审计比例。

## 8. 预设取舍标准

1. 工程有效、完整同题数据及费用已知是定版前提。
2. 拟选候选须在相对NoRet和Full的宏EM/F1差为正且对应Holm15 p<0.05；相对Full的总token比95%区间上限≤0.80，才称达到本轮质量/成本联合准入。
3. 若NoGate与NoRelation直接比较的EM/F1均显著且同向，则仅把质量领先且通过上述参照准入者作为拟选方法；不要求其token少于较便宜的NoRet，但必须完整报告这一权衡。若直接质量差异不确定/方向冲突，保留不确定结论，不因另一方法便宜就推定质量等效。
4. 固定审计若对拟选方法呈现明确反向支持证据（充分支持率的成对差95%区间完全不利），或在≥3个不同审计问题出现严重同名实体串接/原句明确矛盾，则不定版、保留不确定并记录问题。普通“缺少证据”与“原句矛盾”分开，不改判别标准。无反向显著差异不证明证据支持等效；即使拟选，仍标AI审计限制与暂定性质。
5. 若无人满足全部准入，不强选、不改检验、不追加样本。本轮不修方法；检索定版后再另行研究回答早停。

## 9. 交付与运行纪律

交付validation_protocol.md、predictions_and_calls/、holdout_paired_results.csv、quality_audit.csv、validation_report.md及必要样本、统计、配置和哈希。服务器和本地D:/Codex/server-10.10.100.99/reports/实际完成北京时间日期/retrieval_holdout_validation保存并核对SHA256。

运行期间只检查进程、资源、进度、工程错误和预算，不打开新标签、不看中途EM/F1、不改变方法或样本。普通等待/健康进度保持安静，仅阶段完成、重大失败、需操作或最终交付通知。
