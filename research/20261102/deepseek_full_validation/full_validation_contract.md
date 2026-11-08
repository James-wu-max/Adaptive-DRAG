# DeepSeek DEV400与TEST800完整验证契约（2026-11-02）

用户最新明确要求完整DEV400和TEST800，并解释Relation-D。沿用已完成DeepSeek PILOT80的两个比较对象：DRAG-Full与Relation-D。每方法DEV400（每数据集100题）及TEST800（每数据集200题），总计2400条方法记录。

## 最新授权与旧门槛的关系

原协议要求DEV联合目标达标再进入TEST。本次用户在已知PILOT结果后明确要求两集合完整运行，因此本次执行门槛改为：DEV完整且工程有效后，直接运行同一冻结版本TEST，不依据DEV的EM/F1筛选是否测试。该变更发生在TEST输出前，必须公开，不声称原准入协议未变。

两个阶段全部输出完成后，才在独立离线进程中打开对应标签并统一评分。DEV不用于中途调参；TEST开始后更不得修改方法、提示、答案提取或评分。不重抽样、不逐数据集挑预算、不新增方法/搜索。

## 冻结内容

- 方法、提示、排序、门槛和回答助手源码与DeepSeek PILOT80冻结版逐文件核对；仅新增大规模编排与离线分析入口。保留已知mother-in-law规划错误、答案表述敏感性等当前行为，不在本次更换版本。
- 全部角色官方https://api.deepseek.com、deepseek-flash，thinking.type=disabled、temperature0，SDK隐藏重试0，最多8个HTTP并发，无Search/Fetch/tools。
- 同一原始两辩手+裁判三轮、9次回答，最终取第三轮裁判；回答256。Full原检索辩论控制256；Relation-D合并控制512，JSON Output仅用于该控制。
- E5-base-v2、Wiki18、Full DenseTop3、Relation-D Top20局部词项/E5顺序RRF→Top3、每题最多4检索/4控制、全局8句/900token、原始控制输入3800、共同输入4096均不变。
- 使用官方DeepSeek tokenizer估计和同一角色保持格式；API usage为实际计数。模型seed不支持，记录null；采样/统计seed维持20261030。托管别名不可强制固定权重版本，逐请求保存model/fingerprint/id/created。
- 新生成缓存research/20261102/deepseek_full_validation/requests.sqlite，新namespace=deepseek_full_v1_20261102，不复用旧PILOT/旧模型生成；只复用身份匹配的静态检索缓存。本次内部相同完整请求可共享，仍计逻辑token，不复制方法记录。
- 在线数据仅dataset/id/question/split。DEV、TEST问题清单沿用2026-10-30预冻结manifest；TEST与DEV不重叠、排除已知历史样本，称项目独立留出验证，不冒称官方测试集或模型预训练未见集。
- TEST标签在全部TEST1600条完成前不打开；离线评分前核对原冻结标签哈希。实际错误/未知usage留档，不记零成本或删题；模型/传输错误先停止诊断，不循环重试。
- 资源等待仅E5/FAISS：GPU空闲>=4096MiB、RAM可用>=90GiB；不加载Llama生成权重，不干预其他账号。仅未初始化/无记录且退出75时继续单个等待器。

## 统计与交付

每数据集报告EM/F1、总/平均token、控制/回答分项、调用/重试/缓存及实际费用；宏质量对四数据集等权，token比率用同批总和之比。DEV和TEST分别报告，不混算。

TEST主比较固定Relation-D对Full：质量提高、token下降的单侧方向；EM精确McNemar，F1/token配对符号翻转；三检验一个Holm family。分层配对bootstrap10000次、seed20261030，区间未校正。联合点目标为EM/F1均升、token比<=0.80，统计方向证据与点目标分开。未设等效/非劣效界值，不以不显著证明无损。

本次不额外运行NoRet/NoGate、ABL400或AUDIT100消融；不能对未跑组件声称机制因果收益。原始记录和冻结源码、本地中文方法说明、完整结果Markdown/JSON/包保存服务器与本地reports/实际日期目录并SHA256核验。

API费用按PILOT实测外推约24元（空闲价）/48元（全程高峰价），上下文缓存和数据难度会改变费用；按最大调用/输入输出上限及高峰无缓存计理论上界约388元。该值是规划边界，不是实际账单。逐请求使用实际usage及官方时段价格估算，账户账单为准。
