# 竞争方法来源及对齐边界

确认日期为 2026 年 12 月 16 日。分析的是固定 DRAG 检索输入时，不同回答策略的质量、token 与额外调用。原论文各自报告的成绩没有混入配对统计。

## DRAG-Enhanced 应排在直接对照的第一位

Ming Mo 与 Qingbing Sang，[DRAG-Enhanced: Contradiction-Aware Multi-Candidate Verification for Robust Retrieval-Augmented Generation](https://doi.org/10.1109/SMC63593.2026.11789281)，IEEE SMC 2026，6555–6561 页。可交叉核对 [Crossref 元数据](https://api.crossref.org/works/10.1109/SMC63593.2026.11789281)、[OpenAlex 摘要](https://api.openalex.org/works/https://doi.org/10.1109/SMC63593.2026.11789281) 和 [Semantic Scholar](https://www.semanticscholar.org/paper/42a7960987f54dfe3861a67c918aba1797aa7ba8)。

该工作明确以原 DRAG 为起点，同时讨论单答案随机性、回答偏离原问题与矛盾检测。摘要提及提示风格和采样温度组成的 2×2 候选生成、token 级集成、矛盾感知验证及高冲突条件下的有限反馈。作者报告相对其 DRAG 在 NQ 和 HotpotQA 的 EM 分别增加 13.34 和 3.33 点，同时在 PopQA 保持竞争力。不能把这些点差与本项目不同题单的提升直接相减，摘要也不能确定相同成本下谁更优。

本次未取得可核验的方法全文或与论文相匹配的公开实现。[原始 DRAG](https://aclanthology.org/2025.acl-long.770/) 与 DRAG-Enhanced 均需在论文定位中讨论。取得全文后应核实两种提示、两个采样温度、分词及候选对齐、矛盾阈值、回退次数、基础模型、检索预算和样本选择。优先做共同覆盖的 HotpotQA、NQ 和 PopQA。若原文高冲突反馈会改变检索，须将原版端到端和固定检索的回答阶段适配分开列出。

## 本轮实跑的三项适配

| 方法 | 参考依据 | 保留的机制 | 不同点 |
|---|---|---|---|
| [Free-MAD](https://aclanthology.org/2026.findings-acl.1600/)，Findings ACL 2026 | 论文第 4.2–4.4 节、算法 1、第 5.1 节、附录 E；[作者致谢的实现](https://github.com/jonathansantilli/freemad) | 先独立作答，再同步做一轮反从众批评。按 20/25/30/20 和轮次衰减对立场改变打分。平票固定种子 | 只跑 Free-MAD-N。相同 Llama 的四种阅读视角替代异构模型，原任务以选择题和数学题为主。英文 QA 有额外归一化和无效项处理 |
| [Stay Focused](https://aclanthology.org/2026.findings-eacl.268/)，Findings EACL 2026 | 第 4.2 节，附录 D 图 7、8；[作者代码库](https://github.com/jonas-becker/problem-drift) | 比较相邻解答，检测偏离后生成政策反馈，再把反馈提供给后续辩手 | 采用 DRAG 的两辩手及裁判，只在第 2 轮后存在可干预的后续轮次。保留 DRAG 信息不对称与原裁判，不复现原研究的多轮动态人格和投票系统。结论只对应 DRAG＋DRIFTPolicy |
| [LASE](https://arxiv.org/abs/2610.16343)，2026 年预印本 | [第 3 节](https://arxiv.org/html/2610.16343v1#S3)、附录 D、F | 先由主答者独立回答，基于答案跨度的最低概率和最大熵逐级请求质疑、支持、专家帮助。所有修订都计入成本 | 从数值任务改为文本 QA，所有角色使用同一 Llama。第 3 节将最小量写作 log 概率，附录 F 使用正数阈值，故选择扫描表的 0.8 概率和 0.5 nat 熵。缺少答案跨度或触及输出上限时按不确定处理 |

## 论文写作底线

同题、同检索、同模型能减少混杂，但各方法的交互结构、文档访问权限、输出格式仍不相同。DRAG 正方看文档，反方依赖自身知识。Free-MAD-N 的四位读者和 LASE 的主答及辅助角色都能读取同一文档。DRIFTJudge 与政策反馈只看两个短答和问题。此处实跑的是接入 DRAG 证据条件的方案，不能表述为重新得出了原论文公布的分数。

三项工作与 DRAG-Enhanced 解决的问题有重叠。建议将本文贡献限定为在 DRAG 既定检索预算下，研究稳定答案、合法目标与复核时机之间的取舍。不要声称首创多候选、证据核验或反序聚合。