# Llama协议恢复说明（2026-10-30）

用户最新明确停止DeepSeek后续实验，并要求接下来所有实验按原文件使用本地Llama。此说明取代protocol_deepseek_amendment.md的后端选择；用户原protocol_source.md保持不变。

- 四组全部使用本地Llama-3.1-8B-Instruct、FP16、vLLM0.6.6.post1，temperature0、模型seed2024、原始回答三轮九次调用。
- E5-base-v2、Wiki18、稳定RRF、冻结数据划分、控制4次/检索4次、全局8句/900证据预算、3800控制提示上限按原协议执行。
- 全组回答输出上限256；控制初始256，仅FORMAT阶段出现系统性length时允许两关系方法共同一次改512。512请求与256缓存键区分。
- 使用原生Llama tokenizer/chat模板和原始输入截断；无DeepSeek API调用、无DeepSeek生成缓存。
- 复用已核对的NativeRuntime，cache_identity()使用模型/语料/索引SHA及运行参数，保留digest/legacy与真实物理调用计数；只在完整请求相同且参数匹配时复用旧Llama请求缓存，方法流程重跑。
- 2026-10-30已完成的DeepSeek FORMAT/PILOT数据保留在独立目录experiments/relation_deepseek_validation_20261030，不混入Llama统计。
- 当前Llama结果目录experiments/relation_llama_validation_20261030。等待GPU空闲至少36000MiB、RAM可用至少90GiB，不干预其他账号任务。
- 按FORMAT20、FORMAT8、PILOT80、DEV400准入、再条件性TEST800/ABL400/AUDIT100推进；最多两版pilot，不根据测试分数调参。

启动前CPU接线审计发现新包装器错误地给NativeRuntime传了旧式(args,digest)，且重复包装会遗漏digest/legacy并错误计物理调用。该包装器未运行过模型，已归档为preflight_adapter_before_fix.py，改为直接复用已测试NativeRuntime，避免不必要重复实现。
