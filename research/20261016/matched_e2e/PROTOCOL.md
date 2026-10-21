# Matched end-to-end DRAG comparison — 2026-10-16

User requests all current improvements versus original DRAG under matched end-to-end conditions, superseding the earlier development-only stop before 500 samples.

Primary datasets: StrategyQA and HotpotQA, the same ordered 500 IDs per dataset as the archived original-DRAG runs. These are a retrospective matched evaluation, not a new held-out benchmark. Report overlap with earlier development records.

Common assets: local Llama-3.1-8B-Instruct; full 21,015,324-vector Wiki18 E5 index; E5-base-v2 mean pooling, float32 query encoding; Top-3 per search; seed=2024; greedy temperature=0; 256 maximum new tokens for every call; original FlashRAG prompt formatting and 4096-input-token truncation; maximum three query/answer debate rounds. Algorithm-specific routing, stopping, query count and document fusion are part of the method and their costs are counted.

Compare:
1 Original_DRAG: repository HEAD model/drag.py, preserving baseline prompts/algorithm.
2 DRAG_ParserFix: current DRAG, including the existing query-parser robustness changes.
3 Adaptive_DRAG: existing complete adaptive implementation.
4 Notes_Fixed1; 5 Notes_Fixed3; 6 Notes_Agreement; 7 Notes_Controller_NoVerifier; 8 Notes_Controller_Verifier; 9 Notes_Gated.
10 Naive_Notes_Fixed1: question-only retrieval, explicitly a separate cost baseline.
11 PCRR_Legacy_Fixed1: three upfront premise queries and the existing query-membership document selector.
12 PCRR_Anchored_Fixed1: same upfront queries, anchored title RRF.
13 PCRR_SourceBound_Fixed1: at most two source-bound follow-up queries, anchored title RRF.
14 PCRR_SourceBound_Protected: question-only first answer plus source-bound candidate and the existing conservative answer-change gate.

PCRR uses Top-3 per search too; the earlier Top-50/Top-10 probe is not mixed into the primary comparison. Fused document budgets are the union of the allowed searches, at most 12 documents for three upfront premises or 9 for two follow-ups, and all LLM prompts share the 4096-token cap.

Classifiers without integrated QA action loops, title-only/BM25 reranking diagnostics, and gold-fact/oracle response experiments are catalogued as auxiliary components, not mislabelled as complete methods. No gold support facts, titles, sentence labels or answers enter generation/retrieval.

Shared deterministic model requests and exact identical E5 queries may reuse a response within this new run. All per-method logical generation and retrieval calls, tokens and truncation events include the entire pipeline, including shared query stages. Physical GPU work/cache hits are reported separately. Do not claim counterfactual wall-clock latency improvements from a shared/batched run.

Each method stores every final prediction, scores, source/decision traces, logical cost and explicit failures for all requested IDs. No silent sample dropping. Shared prompt/cache keys include the complete frozen runtime contract. Stage checks: native engine/asset preflight; a small all-method smoke run; then all 1000 samples after smoke/output integrity checks. Runtime failures are retained; prompts are not tuned to improve observed scores.
