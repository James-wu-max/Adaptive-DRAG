#!/usr/bin/env bash
set -euo pipefail
d=reports/20261216/drag_competitive
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
test -s "$d/freeze.json"
test ! -e experiments/drag_competitive_20261216
mkdir "$d/launch.lock"
echo "$$" > "$d/queue.pid"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 CUDA_VISIBLE_DEVICES=0
for ((i=0;i<8640;i++)); do
 gpu=$(nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits)
 ram=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 echo "$SECONDS $gpu $ram" >> "$d/admission.log"
 if ((gpu>=36000 && ram>=94371840)); then
   set +e
   timeout --kill-after=30s 12h "$py" -u "$d/compete.py" run > "$d/run.log" 2>&1
   code=$?
   if ((code==0)); then
      "$py" -u "$d/score.py" > "$d/score.log" 2>&1
      code=$?
   fi
   set -e
   if ((code!=75)) || test -d experiments/drag_competitive_20261216; then echo "$code" > "$d/exit_code"; exit "$code"; fi
 fi
 sleep 10
done
echo 75 > "$d/exit_code"
exit 75