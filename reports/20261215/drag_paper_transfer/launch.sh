#!/usr/bin/env bash
set -euo pipefail
d=reports/20261215/drag_paper_transfer
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
test -s "$d/freeze.json"
test ! -e "$d/generations.jsonl"
mkdir "$d/launch.lock"
echo "$$" > "$d/queue.pid"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 PYTHONHASHSEED=0
for ((i=0;i<8640;i++)); do
 gpu=$(nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits)
 ram=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 echo "$SECONDS $gpu $ram" >> "$d/admission.log"
 if ((gpu>=36000 && ram>=94371840)); then
  set +e
  timeout --kill-after=30s 14400s "$py" -u "$d/run_transfer.py" run > "$d/run.log" 2>&1
  code=$?
  set -e
  if ((code!=75)) || test -e "$d/generations.jsonl"; then echo "$code" > "$d/exit_code"; exit "$code"; fi
 fi
 sleep 10
done
echo 75 > "$d/exit_code"
exit 75