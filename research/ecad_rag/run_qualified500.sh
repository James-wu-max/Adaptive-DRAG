#!/usr/bin/env bash
# Invoke from the research checkout after the per-dataset development gates are committed.
set -euo pipefail
py="$HOME/anaconda3/envs/drag/bin/python"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
for n in 1 2 3 4 5; do
  for ds in HotpotQA 2wiki NQ MuSiQue; do
    result=$(printf 'research/ecad_rag/%s_500_block%02d.json' "$ds" "$n")
    git ls-files --error-unmatch "research/ecad_rag/${ds}_gate500.json" >/dev/null
    if ! git ls-files --error-unmatch "$result" >/dev/null 2>&1; then
      "$py" -u research/ecad_rag/run_expansion500.py "$ds" "$n"
    fi
    if [[ "$n" == 5 ]] && ! git ls-files --error-unmatch "research/ecad_rag/${ds}_500_result.json" >/dev/null 2>&1; then
      "$py" -u research/ecad_rag/run_expansion500.py "$ds" pool
    fi
  done
done
