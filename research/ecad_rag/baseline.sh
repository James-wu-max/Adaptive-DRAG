#!/usr/bin/env bash
# Run from the checkout root. Each invocation gets its own records and cache.
set -euo pipefail
n=${1:-4}
stage=${2:-B0}
case "$stage" in
  B0|B1) variant=Original_DRAG ;;
  B2) variant=ECAD_B2 ;;
  B3) variant=ECAD_B3 ;;
  B4|A[1-7]) variant="ECAD_$stage" ;;
  *) echo "Unknown ECAD stage" >&2; exit 2 ;;
esac
cache_args=()
if [[ $# -ge 3 ]]; then
  cache_args=(--seed-cache-from "$3")
  case "$stage" in B4|A3|A4|A5|A7) cache_args+=(--frozen-retrieval) ;; esac
fi
dir=research/ecad_rag
py="$HOME/anaconda3/envs/drag/bin/python"
export CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 MKL_NUM_THREADS=8
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 VLLM_NO_USAGE_STATS=1 PYTHONHASHSEED=0
exec "$py" scripts/run_versioned_experiment.py \
  --name "ecad_${stage}_hotpot_dev${n}" --seed 2024 \
  --config "$dir/baseline.json" --data "$dir/hotpot_dev32.jsonl" \
  --data dataset/HotpotQA/dev.jsonl --index wiki_corpus/e5_flat_inner.index -- \
  "$py" -u scripts/run_matched_end_to_end.py --samples "$dir/hotpot_dev32.jsonl" \
  "${cache_args[@]}" --per-dataset "$n" --variants "$variant" --workers 1 --output-dir '{run_dir}'
