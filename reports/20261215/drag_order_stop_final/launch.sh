#!/usr/bin/env bash
set -euo pipefail
d=reports/20261215/drag_order_stop_final
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
test -s "$d/seal.json"
test ! -e experiments/drag_order_stop_final_20261215
mkdir "$d/launch.lock"
echo "$$" > "$d/queue.pid"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
for ((i=0;i<8640;i++)); do
 gpu=$(nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits)
 ram=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 echo "$SECONDS $gpu $ram" >> "$d/admission.log"
 if ((gpu>=36000 && ram>=94371840)); then
   set +e
   timeout --kill-after=30s 24h "$py" -u "$d/run.py" run > "$d/run.log" 2>&1
   code=$?
   if ((code==0)); then
      "$py" -u "$d/analysis_run.py" > "$d/score.log" 2>&1
      code=$?
   fi
   set -e
   if ((code!=75)) || test -d experiments/drag_order_stop_final_20261215; then echo "$code" > "$d/exit_code"; exit "$code"; fi
 fi
 sleep 10
done
echo 75 > "$d/exit_code"
exit 75