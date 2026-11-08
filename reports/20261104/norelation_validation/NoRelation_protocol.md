# NoRelation基础控制器DEV400对照契约

用户于2026-11-04要求在当前冻结配置与同一DEV400新增NoRelation，与已有NoGate逐题比较。本次只新增NoRelation400条，每数据集100题；已有NoGate/Full/D/NoRet、评分和既有六项及新增探索性三项结果均只读保留，不运行TEST、不修改完整方法。

## 一致部分

- 官方DeepSeek-Flash、temperature0、thinking disabled、seed=null，SDK隐藏重试0、HTTP并发最多8；同一离线tokenizer、角色保持输入格式和截断规则。
- 同一E5/Wiki18与稳定RRF：Dense Top20、局部词面/E5排名融合到Top3；同一原句切分、稳定全局ID、累计候选36句/每段12句。
- 全局最多8句/900token，按相同问题/标题渲染计数；原始控制输入3800，共同回答输入4096。最多4控制/4检索，控制输出512且仅控制JSON Output。
- 选句与充分性在同一次控制调用完成，原始两辩手+裁判三轮9次回答，各输出256，最后一轮裁判为预测。回答助手直接绑定同一个冻结Original源码，不增加回答/验证调用。
- JSON解析、重复冲突键、可见指针、8句上限、空包、token上限、充分性与非空gap矛盾等基础守卫保留；预算移除已选句时不得接受充分。

## NoRelation移除项与必要依赖变化

普通控制输出只含pick/enough/gap。gap为空或普通target/slot/where对象，where为search或pool；不输出或处理need、paths、bind、cover、state，不维护冻结关系计划、实体变量、关系覆盖、known_support或关系门槛、确定性关系重组。

控制提示必须随这些字段去除而变化；回答提示完全不变。普通STATE只含retained_ids和上一次普通gap反馈，不额外给NoGate没有的完整历史查询列表。缺口target须来自问题或已保留原句；未落地的target回退为原问题+slot，查询只作检索假设。查询去重与两个候选query的规则沿用原规范化逻辑。

预算不再以cover给出的关系组作为原子单位，也移除无有效组时将全部选句一起保护的回退。改用同一个预算函数的独立句子模式，按pick顺序尽量装入900token，单句超限不截断，移除项逐一记录；任何移除仍触发基础充分性守卫。这是显式关系及其依赖的联合消融，不能把效果全部归为关系表示本身。

无进展条件不再把绑定/known支持变化算作进展，仅新增保留ID重置计数，连续两次无新保留ID停止。显式关系移除也取消了绑定进展、覆盖组预算和由关系ID构造查询等依赖。原句上下文依靠普通控制器自行选取，不再有程序关系组保护。短控制提示可能在相同3800token规则下容纳更多候选，逐题记录候选裁剪变化，不冒称实际可见句数完全相同。

## 运行和缓存

唯一新运行experiments/norelation_dev400_20261104/norelation_records；NoRelation原始调用、预测、usage、候选/证据、配置和源码快照都保存。已有NoGate参考experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400只读。

独立requests.sqlite仅导入当前NoGate400条涉及的成功生成/静态检索key，不复制方法记录或TEST key。后端namespace保持deepseek_full_v1_20261102，以复用参数完全相同的回答请求。NoRelation控制提示不同，控制key必不同，不能复用关系控制响应。缓存命中全计逻辑成本；新增物理请求和实际费用另列。

本次不另发付费健康/格式预热请求，只运行授权400题。最多5200逻辑调用；预计新增API费用为数元，受共享回答和供应商缓存影响；按全部调用到上限、高峰无缓存的宽松理论边界约56.53元，非账单。按实际provider_created北京时间和已存官方分时价格计已知小计，未知usage不记零；本地检索计算未定价。

E5/FAISS资源门槛保持GPU空闲4096MiB、RAM可用90GiB。单队列每5秒等资源；仅未初始化/无本次正式记录且退出75可继续等待。模型/传输失败停止留档，不自动循环重试；24小时硬超时仅作用于自有进程。完整400条输出后才离线评测，不依据中途EM/F1调整提示、预算或方法。

## 统计与真实人工审阅

新比较方向统一为NoGate−NoRelation的宏EM/F1差、NoGate总token/NoRelation总token，按数据集分层配对bootstrap10000次、seed20261030，报告未校正95%区间和分阶段逻辑成本。EM精确McNemar、F1/token符号翻转仅新增探索性family3，不合并或修改此前任何校正结果。DEV已经被查看，不能当独立确认；非显著不等于等效。

现有30题AI初审（包括5题EM/F1变化）保持原始字段与依据，并新增真实人工确认、审阅者、日期、分类和依据列。只有来自真实用户/人工审阅者的明确记录才可标human_confirmed。没有收到确认时这些列留空/待确认，不冒称人类审阅。优先提供5题计分变化的原句审阅材料，区分事实修复与命名/范围变化。

known_support强制pool条件单独核查：只有gate_active且enough=true而门槛未通过才产生gate_veto；chosen_gap存在、known中有该gap且执行已到路由阶段时才覆盖where。NoGate关闭gate，不能触发该强制覆盖；显式where=pool或重组restored也可导致池内重选，不能混同。终止/4控制/无进展可能在路由前结束，不能仅凭条件满足或下一轮无query判断已执行强制。本轮仅记录修订建议，不修改该契约。

交付norelation_records/、nogate_vs_norelation.csv、gate_audit_human_reviewed.csv、analysis_report_v2.md，及必要统计/配置/哈希。服务器和本地reports/实际北京时间日期/norelation_validation保存并SHA256核验。真实人工确认未完成时，报告明确注明，候选取舍为统计与日志上的暂定建议。
