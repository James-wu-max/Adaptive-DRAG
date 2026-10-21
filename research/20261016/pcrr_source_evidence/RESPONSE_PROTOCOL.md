# Paired answer-stage smoke protocol — 2026-10-16

Input: immutable retrieval run pcrr_source_bound_dev30_20261016_081944Z.
Primary sample set: first 10 input records in the frozen order (dev_2, dev_3, dev_8, dev_10, dev_13, dev_14, dev_16, dev_22, dev_24, dev_28), independent of answer outcomes.
Additional posthoc mechanism case: dev_45, reported separately and excluded from primary averages.
Reason to proceed: source-bound retrieval improves complete support-title sets from 17/30 to 20/30 and uniquely recovers both directly relevant Wiki18 passages for dev_45. Its exact supplied reference sentences match both retrieved passages. This is a development signal, not proof of semantic generalization.

Use the existing cached-response-ablation Raw+Notes Fixed-1 prompts, without controller or verifier. Compare identical response policy on question-only versus source-bound cached contexts. Local Llama-3.1-8B, greedy decoding, seed 2024, max_new_tokens=256. No gold facts or support titles are supplied to generation. Exact identical formatted contexts reuse the deterministic baseline prediction; record physical and logical calls separately.
Score Hotpot-style EM/F1 after both predictions finish. Report gains, harmful flips, usage, and separate posthoc case. Do not modify production answer routing or claim held-out superiority. One-hour hard timeout.
