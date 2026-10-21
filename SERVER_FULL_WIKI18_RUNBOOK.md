# Full Wiki18 / E5 Server Experiment Runbook

## 1. Current decision before spending more API budget

Do **not** scale the current verifier or five-type retrieval detector.

- On the same 20 StrategyQA Wiki18-20w samples, `Agreement-only` and `Fixed-3` produced identical predictions and accuracy (`0.55`), while average response-stage LLM calls were `4.75` versus `10.00`.
- The current full controller used the verifier on 18/20 samples and reduced accuracy from `0.55` to `0.45` by changing two correct answers to wrong answers.
- On the 30-case controlled retrieval-issue set, the five-type detector reached only `0.1076` Macro-F1, below direct action prediction (`0.4244`).
- In the saved evidence-rich runs, `Raw + Notes Fixed-1` already matched the current controller's quality with fewer calls and tokens on both StrategyQA and HotpotQA.

The first server objective is therefore:

> Under the full 2018 Wikipedia index, determine whether any response policy improves the quality-cost trade-off over **Fixed-1 and Agreement-only**, not merely over Fixed-3.

## 2. Frozen experimental contract

Keep the following identical for every comparable method:

- corpus: `wiki_corpus/wiki18_100w.jsonl` (2018 Wikipedia);
- E5 model: `models/e5-base-v2`;
- index: `wiki_corpus/e5_flat_inner.index`;
- retrieval: inner-product E5, `topk=3`, no reranker;
- generator: `deepseek-chat`, temperature `0.0`, `max_tokens=256`;
- dataset split, sample IDs, order, and seed (`2024`);
- answer post-processing and metrics;
- prompts and thresholds frozen before the final held-out run.

`wiki18_20w` is development-only and must never be mixed into the final main table.

## 3. Hardware and asset preflight

The current full assets are approximately 14.39 GB for the JSONL corpus and 64.56 GB for the flat index. The serialized index represents 21,015,324 vectors of dimension 768. Use CPU FAISS (`faiss_gpu=false`); the full index does not fit on a normal single GPU.

Recommended server headroom:

- RAM: 128 GB minimum, 160 GB or more preferred;
- free disk: at least 120 GB, 200 GB preferred because Hugging Face may create an Arrow cache;
- GPU: 8 GB or more is sufficient for E5 query encoding; DeepSeek generation is remote;
- stable network and a persistent `tmux`/`screen` session.

Run read-only checks before any API call:

```bash
nvidia-smi
free -h
df -h .

python scripts/verify_wiki18_assets.py \
  --corpus wiki_corpus/wiki18_100w.jsonl \
  --index wiki_corpus/e5_flat_inner.index \
  --dimension 768 \
  --expected-count 21015324
```

Run the full corpus scan once after transferring the assets. It checks every JSON row and confirms that corpus rows equal index vectors:

```bash
python scripts/verify_wiki18_assets.py \
  --corpus wiki_corpus/wiki18_100w.jsonl \
  --index wiki_corpus/e5_flat_inner.index \
  --dimension 768 \
  --expected-count 21015324 \
  --count-corpus | tee wiki18_asset_manifest.json
```

Also record immutable file hashes once; do not recompute them for every run:

```bash
sha256sum wiki_corpus/wiki18_100w.jsonl \
          wiki_corpus/e5_flat_inner.index \
          > wiki18_sha256.txt
```

Stop if the corpus/index counts differ, memory is insufficient, or the E5 model path cannot load.

## 4. Environment preflight

```bash
export CUDA_VISIBLE_DEVICES=0
export HF_DATASETS_CACHE="$PWD/.cache/hf_datasets"
export TOKENIZERS_PARALLELISM=false

python -m pytest -q
python -m compileall -q main.py config model scripts tests
python -c "import faiss, torch, flashrag; print('faiss', faiss.__version__); print('cuda', torch.cuda.is_available())"
```

Put `DEEPSEEK_API_KEY` in `.env`. Do not print it or include `.env` in experiment artifacts.

## 5. Phase A — full-index smoke test (10 samples)

Run Original DRAG with live full-index retrieval:

```bash
python main.py \
  --method_name "DRAG" \
  --config_path config/configs/DeepSeek-Full-E5.json \
  --dataset_name StrategyQA \
  --test_sample_num 10 \
  --generator_batch_size 1 \
  --gpu_id 0 \
  --save_dir output/server_smoke
```

Accept the smoke test only if:

- all 10 IDs finish without missing predictions;
- `QueryStage_QueryPool` is non-empty for every sample;
- `Retriever_Call_Count >= 1` and token fields are present;
- no prompt exceeds the configured input limit;
- the process does not approach RAM/disk exhaustion;
- saved output can be reopened and evaluated.

If a network failure occurs, rerun only after confirming that the saved intermediate file is intact. Do not silently count a partial run as 10 samples.

## 6. Phase B — frozen 100-sample development trajectories

Run one Original DRAG trajectory set per dataset. Start with StrategyQA, then HotpotQA:

```bash
python main.py \
  --method_name "DRAG" \
  --config_path config/configs/DeepSeek-Full-E5.json \
  --dataset_name StrategyQA \
  --test_sample_num 100 \
  --generator_batch_size 1 \
  --gpu_id 0 \
  --save_dir output/server_dev100
```

Locate the resulting `intermediate_data.json` and set it explicitly:

```bash
export DRAG_CACHE="/absolute/path/to/intermediate_data.json"
```

The cache freezes the exact query pools and removes E5/query-stage variance from the response-policy comparison.

Run the response policies on those exact IDs/query pools:

```bash
# Fixed-1: mandatory cheapest baseline
python main.py \
  --method_name "Evidence-Controlled DRAG" \
  --config_path config/configs/DeepSeek-Full-E5.json \
  --dataset_name StrategyQA --test_sample_num 100 \
  --response_controller_mode fixed --max_answer_debate_rounds 1 \
  --cached_query_pool_path "$DRAG_CACHE" \
  --generator_batch_size 1 --gpu_id 0 --save_dir output/server_dev100

# Fixed-3: saves the complete three-round trajectory for offline policy reconstruction
python main.py \
  --method_name "Evidence-Controlled DRAG" \
  --config_path config/configs/DeepSeek-Full-E5.json \
  --dataset_name StrategyQA --test_sample_num 100 \
  --response_controller_mode fixed --max_answer_debate_rounds 3 \
  --cached_query_pool_path "$DRAG_CACHE" \
  --generator_batch_size 1 --gpu_id 0 --save_dir output/server_dev100

# Agreement-only: mandatory simple adaptive baseline
python main.py \
  --method_name "Evidence-Controlled DRAG" \
  --config_path config/configs/DeepSeek-Full-E5.json \
  --dataset_name StrategyQA --test_sample_num 100 \
  --response_controller_mode agreement --max_answer_debate_rounds 3 \
  --cached_query_pool_path "$DRAG_CACHE" \
  --generator_batch_size 1 --gpu_id 0 --save_dir output/server_dev100

# Evidence controller without the rejected verifier: development ablation only
python main.py \
  --method_name "Evidence-Controlled DRAG" \
  --config_path config/configs/DeepSeek-Full-E5.json \
  --dataset_name StrategyQA --test_sample_num 100 \
  --response_controller_mode evidence --max_answer_debate_rounds 3 \
  --disable_response_verifier \
  --cached_query_pool_path "$DRAG_CACHE" \
  --generator_batch_size 1 --gpu_id 0 --save_dir output/server_dev100
```

Repeat the same sequence for `HotpotQA`. Do not run the rejected full verifier at this stage.

## 7. Development go/no-go rules

Use paired IDs only. Report EM/F1, exact McNemar, paired bootstrap confidence intervals, LLM calls, successful API calls, attempts, provider prompt/completion/total tokens, latency, retriever calls, selected rounds, and answer flips.

Decisions are made in this order:

1. If Fixed-1 matches or exceeds a candidate while using fewer calls/tokens, reject the candidate.
2. If Agreement-only matches or exceeds the evidence controller while using fewer calls/tokens, reject the LLM controller prompt.
3. Any verifier that changes more correct answers to wrong than wrong to correct is rejected.
4. A revised policy may advance only if it either:
   - improves paired quality over Fixed-1/Agreement-only without a material cost increase; or
   - preserves their quality while producing a clear, reproducible cost reduction on cases where they continue.
5. Do not use `n=100` to claim statistical non-inferiority. It is a development gate only.

Prefer reconstructing candidate stop/revision policies offline from the saved Fixed-3 trajectories before making more API calls. Only rerun the selected policy to confirm that the offline reconstruction matches actual execution.

## 8. Phase C — 300-sample frozen development confirmation

Only policies that pass Phase B advance. Run the same full-index/cached-QueryPool protocol on 300 samples, with prompts and rules frozen before execution. Do not tune on individual failures from this set.

If no policy beats Fixed-1 or Agreement-only, stop scaling the response-controller claim. Redesign the contribution around evidence-gated answer revision or hard-case routing, then use a fresh development split. Do not relabel Agreement-only as a novel evidence controller.

The five-type retrieval detector remains paused until it beats Direct Action Prediction on a fresh, human-reviewed stress set. It must not be inserted into Phase C merely because server compute is available.

## 9. Phase D — final held-out main table

After code, prompts, thresholds, sample IDs, and analysis scripts are frozen, run at least 500 held-out samples for StrategyQA and HotpotQA. NQ/TriviaQA are secondary breadth datasets if budget permits.

Mandatory final baselines:

- Naive RAG;
- MAD-RAG (`MAD` with one RAG agent);
- IRCoT;
- Original DRAG;
- Raw/Notes Fixed-1;
- Raw/Notes Fixed-3;
- Agreement-only;
- the final revised method, only if it passed Phases B and C.

Example external baselines:

```bash
python main.py --method_name "Naive RAG" --config_path config/configs/DeepSeek-Full-E5.json --dataset_name StrategyQA --test_sample_num 500 --gpu_id 0 --save_dir output/server_final
python main.py --method_name "MAD" --config_path config/configs/DeepSeek-Full-E5.json --dataset_name StrategyQA --test_sample_num 500 --agents 2 --rag_agents 1 --gpu_id 0 --save_dir output/server_final
python main.py --method_name "IRCoT" --config_path config/configs/DeepSeek-Full-E5.json --dataset_name StrategyQA --test_sample_num 500 --gpu_id 0 --save_dir output/server_final
python main.py --method_name "DRAG" --config_path config/configs/DeepSeek-Full-E5.json --dataset_name StrategyQA --test_sample_num 500 --gpu_id 0 --save_dir output/server_final
```

Do not compare methods from different corpus sizes, generators, prompts, sample IDs, or answer parsers in one main table. Historical Wiki18-20w results may appear only in a separate development appendix.

## 10. Required thesis artifacts

For every final run preserve:

- full command and resolved `config.yaml`;
- code commit, Python/package versions, corpus/index hashes;
- ordered sample IDs and QueryPool cache source;
- raw agent/moderator/controller/verifier outputs;
- per-sample quality and cost fields;
- failures/retries rather than silently dropping samples;
- paired comparison tables and every harmful/helpful answer flip.

The current implementation now saves provider token counts and successful-call latency for DRAG and Evidence-Controlled DRAG. For external FlashRAG baselines, add equivalent provider-usage capture or clearly label token counts as unavailable; do not mix estimates with actual provider counts in the same column.

## 11. Immediate server sequence

Execute only these steps now:

1. run asset and hardware preflight;
2. run the 10-sample full-index Original DRAG smoke test;
3. verify saved QueryPools and token fields;
4. run StrategyQA 100-sample Original DRAG once;
5. reuse that cache for Fixed-1, Fixed-3, Agreement-only, and no-verifier controller;
6. analyze the paired result before starting HotpotQA or any 300/500-sample run.

This sequence gives the earliest reliable stop signal and avoids paying for a full run of an already rejected verifier.
