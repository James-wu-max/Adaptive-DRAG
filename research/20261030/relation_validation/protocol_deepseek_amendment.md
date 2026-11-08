# 实验协议补充：DeepSeek API 后端（2026-10-30）

本补充由本聊天中用户明确要求“四组全部改用自己的DeepSeek API”触发，覆盖原协议的本地Llama生成设置。原protocol_source.md保留不变。

## 已确认的选择

- 官方接口：https://api.deepseek.com。
- 用户新Key通过本地密码框和SSH stdin保存到服务器.env；凭据不进入聊天、命令行参数、文档或缓存键。
- 初选deepseek-chat已在官方2026-07-24截止后退役；用户随后明确选择deepseek-flash优先控制成本，实际模型列表已验证包含该名称。
- 四组DRAG-Full、DRAG-NoRetDebate、Relation-D、Relation-D-NoGate的全部在线LLM角色均使用同一deepseek-flash。
- 显式thinking.type=disabled，temperature=0，不开启托管搜索/工具。

## 保持的比较条件

- 冻结Original的相同回答系统提示、角色、交换顺序和三轮九次调用；最终取第三轮裁判，统一提取与评分。
- 回答上限每次256；Relation-D与NoGate控制上限共同初始256，仅格式阶段按可表达性共同一次改512，随后冻结。
- E5-base-v2、Wiki18和稳定Top20→RRF→Top3机制不变。NoRetDebate仍原问题一次DenseTop3、零检索控制LLM、不加900压缩。
- 900证据预算、全局8句、控制最多4次、检索最多4次、输入规则等其余协议约束保留。
- 数据划分/样本manifest/抽样seed和统计seed不变；新TEST800在任何新模型输出前已冻结。

## 必须公开的差异

1. 官方API没有可验证的模型seed字段；不发送未公开seed，不宣称模型随机seed=2024。采样/统计随机种子仍冻结，temperature0也不保证跨请求完全复现。
2. Hosted模型别名无法像本地权重那样固定不可变revision；保存模型列表验证结果、每次响应model/system_fingerprint（若有）、request id与时间，以及官方文档版本证据。
3. 不复用Llama生成结果/缓存作为DeepSeek输出。仅在E5、语料/索引、查询和TopK身份匹配时复用旧检索缓存。
4. 使用官方V4离线tokenizer，不使用旧Llama词表或未经验证的cl100k；离线聊天模板仍是估计器。API usage为最终prompt/completion计数权威。
5. 四组共同采用保持消息角色的输入处理。使用官方tokenizer估计并预留统一保守消息开销，在FORMAT阶段核对实际API usage；若实际超过4096输入或3800控制输入，记为超限，先修正和冻结格式，不带着问题跑pilot。
6. 控制器应按完整候选句裁减；禁止为新方法单独隐藏截断或改变生成信息不对称。
7. provider cache-hit输入token也计逻辑成本；本地请求缓存命中复用保存的完整usage。物理API新请求、供应商缓存命中/未命中、失败和未知usage分开报告。
8. SDK不做隐藏重试。无法恢复usage的传输失败应明确标记成本未知并停止受影响阶段，不按零成本/低token成功处理。

## 推进顺序

仍按原协议阶段0→FORMAT20/FORMAT8→PILOT80（最多两版）→DEV400→条件达标后TEST800及ABL400。不能因为更换API跳过开发准入，也不能混用旧Llama基线。

官方依据见deepseek_api_compatibility.json及其sources。该文件记录公共文档核验，最初的退役阻塞已由用户选择deepseek-flash并验证可用后解除。
