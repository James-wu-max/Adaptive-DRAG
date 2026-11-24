#!/usr/bin/env bash
# Resume only from committed results. One controller and one physical GPU experiment at a time.
set -euo pipefail
cd "/public/home/25wumingwei/ADRAG/Adaptive DRAG"
exec 9>tmp/ecad_checked_study.lock
flock -n 9 || { echo "Another ECAD controller is active"; exit 3; }
py="$HOME/anaconda3/envs/drag/bin/python"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
done_step() { git cat-file -e "HEAD:research/ecad_rag/$1.json" 2>/dev/null; }
if [[ -n "${1:-}" ]]; then tail --pid="$1" -s 5 -f /dev/null; fi
for arm in B4 A3 A4 A5 A1 A2 A6 A7; do
  base=b4_dev32; if [[ "$arm" == B4 ]]; then base=b3_dev32; fi
  for n in 4 32; do
    key="${arm,,}_smoke4"; seed="$base"
    if [[ "$n" == 32 ]]; then seed="$key"; key="${arm,,}_dev32"; fi
    if ! done_step "$key"; then "$py" -u research/ecad_rag/run_stage4.py "$arm" "$n" "$seed" "$base"; fi
  done
done
for ds in 2wiki NQ MuSiQue; do
  for n in 4 32; do
    if ! done_step "${ds}_comparison${n}"; then "$py" -u research/ecad_rag/run_other_dev.py "$ds" "$n"; fi
  done
  if ! done_step "${ds}_gate500"; then "$py" -u research/ecad_rag/select500.py "$ds"; fi
done
for n in 7 35; do
  if ! done_step "stress${n}_result"; then "$py" -u research/ecad_rag/run_stress.py "$n"; fi
done
for ds in HotpotQA 2wiki NQ MuSiQue; do done_step "${ds}_gate500"; done
exec bash research/ecad_rag/run_qualified500.sh
