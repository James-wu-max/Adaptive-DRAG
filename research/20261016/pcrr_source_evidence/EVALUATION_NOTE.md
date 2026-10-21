# Evaluation scope and correction note — 2026-10-16

The initial availability scan assumed quoted title lines. Wiki18 also contains unquoted titles, so that scan understated reference availability. A regression test reproduced the issue; the corrected v2 accepts both formats. The v1 output remains as a superseded process record.

The corrected full-corpus scan processes all 21,015,324 rows and finds 54 of the 60 exact supplied support titles. Among 18 records with reference sentences for every support title, 3 (dev_45, dev_49, dev_54) have all supplied reference sentences recoverable verbatim within corresponding passages.

Exact reference-span coverage is a conservative proxy with a low attainable ceiling, not semantic proof-chain coverage. Absence may reflect text versions, aliases or passage boundaries. Do not turn these observations into semantic failure claims.

The frozen retrieval experiment was not changed. It finds one new exact-reference-complete case, dev_45, and improves complete support-title sets. The retrieved dev_45 passages explicitly connect Dirleton Castle to Yellowcraig; the source was inspected. This supports a small response-stage mechanism probe, not automatic production answer updates or a 500-question quality claim.

The response protocol freezes the first ten retrieval IDs as the primary set and reports dev_45 only as a separate posthoc case. Annotations remain draft_requires_human_review. No human review is asserted.

Canonical availability result: experiments/pcrr_reference_availability30_v2_20261016_083413Z/
Cached body audit: experiments/pcrr_body_audit30_20261016_081459Z/
Frozen live retrieval: experiments/pcrr_source_bound_dev30_20261016_081944Z/
