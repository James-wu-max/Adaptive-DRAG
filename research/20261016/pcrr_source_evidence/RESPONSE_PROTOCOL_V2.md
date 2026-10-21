# Response format follow-up v2 — 2026-10-16

The v1 probe reached max_new_tokens=256 in 16/72 physical calls. In dev_2, the independent opponent produced no terminal answer, making the old consensus gate uninformative for that case.

The follow-up changes only the output interface for both evidence conditions: concise answer-first JSON for agents; at most two short supporting notes; short moderator reasons. Keep the same first-ten primary IDs, separate dev_45 posthoc case, retrieved passages, scoring, greedy local Llama-3.1-8B, seed 2024, max_new_tokens=256, and four-call Fixed-1 policy.
Record generation-cap events. Exact identical formatted contexts still reuse deterministic predictions.

This is a development follow-up after viewing v1, not an independent held-out replication. Both versions and the v1 gate replay remain available; do not select a preferred version solely by accuracy.
