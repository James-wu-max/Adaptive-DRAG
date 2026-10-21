# PCRR source-bound retrieval development protocol — 2026-10-16

Authorization: user requested implementation and experimental verification of the previously proposed priority order.
Scope: local Llama-3.1-8B-Instruct / E5-base-v2 / full Wiki18; no paid or external model API.
The existing 30 records remain draft_requires_human_review. Their reference contexts omit at least one support page for 12 records; only 18 are eligible for complete-reference-span metrics. Do not relabel these as human reviewed or held-out.

1. Audit cached question-only, reranked and legacy PCRR document sets against actual corpus body text.
2. Freeze a retrieval-only comparison on all 30 existing development IDs: question-only, two upfront premise queries + anchored title RRF, and at most two source-bound sequential queries + identical anchored title RRF.
3. Each repair strategy has the same ceiling of 3 E5 queries (including the original question), candidate_k=50, final topk=10, context budget=2200 Llama tokens. Report actual budgets and planning token/latency separately. No gold titles, answers or reference sentences enter planning, retrieval or selection.
4. A sequential query is admitted only if its anchor occurs in the cited body sentence and in the query. This validates provenance only; evidence_verified remains false.
5. Primary diagnostic: complete supplied reference-sentence coverage on the 18 reference-complete records. Also report all-30 title recall, complete-title recall, candidate-pool upper bound, and per-question wins/losses. Reference-span matching is a conservative proxy, not entailment verification; corpus-version and passage-boundary mismatches can lower it.
6. Advance to a small answer-update experiment only if new retrieval has a positive paired complete-reference signal against both question-only and the matched-budget upfront-query baseline, and after reviewing returned source traces. Otherwise stop answer-stage expansion and document the failure.
7. No full-corpus BM25 index or knowledge graph is built in this first stage; no conclusions about those methods follow from this experiment.
8. Every experiment uses run_versioned_experiment.py, saves --source snapshots of all local script dependencies, and preserves existing worktree changes. Live retrieval has a 60-minute hard timeout.
