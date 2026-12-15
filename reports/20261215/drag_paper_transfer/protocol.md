# DRAG 论文基线和跨数据集迁移

2026-12-15。优先验证实际可对齐的论文方案，沿用本地 Llama-3.1-8B-Instruct、E5 Wiki18 Top3，temperature 0，top_p 1，seed 2024，输入最多 4096，输出最多 256。Naive Gen 和 Naive RAG 使用项目原始 model/prompt.py 和单人解析规则，非 StrategyQA 的模板正文相同。Naive RAG 复用该题原始问题的首次 E5 结果，不取补检后的文档。StrategyQA 取首次检索辩手实际显示的三个文档。原始回答和 SHA 单独保存，不读取参考决定策略。受限候选裁判使用前轮已冻结的 A/B 格式和镜像列表。

主档案沿用 HotpotQA、2Wiki 各 500 题及已冻结结果。另纳入 NQ 500、MuSiQue 500、TriviaQA 100 和 StrategyQA 500 已有原版轨迹，不据分数换题调参。主候选为之前提出的精简 TG，完整 TLG 并列。复用同一停止函数，按前缀取合法稳定立场。新识别比较题以同样的替换裁判生成，未命中时 TG、TLG 与 G 相同。StrategyQA 旧档案未记录单调用 finish 和准确 token，按单独敏感性分析报告，不能宣称实测节省。只比较 EM，原始归档按项目 yes/no 提取与评分核验。其他数据集给出 EM、F1 和模型 token。复核正式日志数量、题号和哈希后计分。分库配对 bootstrap 10,000 次，seed 2026121505，报告边际 95% 区间；探索性比较，非独立预注册确认。原论文表 1 抄录值单列，绝不当作同题实跑。