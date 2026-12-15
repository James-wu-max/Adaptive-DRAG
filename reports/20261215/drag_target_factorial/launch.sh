#!/usr/bin/env bash
set -euo pipefail
b=reports/20261215/drag_target_factorial
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
test -f "$b/freeze.json"
test "$(cat reports/20261214/drag_judge_order_ablation/exit_code)" = 0
test ! -e "$b/engineering.jsonl"
test ! -e "$b/formal.jsonl"
mkdir "$b/launch.lock"
echo "$$" > "$b/queue.pid"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 MKL_NUM_THREADS=8
start=$SECONDS
ready=-1
while ((SECONDS-start<86400)); do
 gpu=$(nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits)
 ram=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
 if ((gpu>=36000 && ram>=94371840)); then
   if ((ready<0)); then ready=$SECONDS; fi
 else ready=-1
 fi
 printf '{"gpu_free_MiB":%s,"ram_KiB":%s,"ready_since_s":%s,"wait_s":%s}\n' "$gpu" "$ram" "$ready" "$((SECONDS-start))" >> "$b/admission.jsonl"
 if ((ready>=0 && SECONDS-ready>=90)); then
   set +e
   timeout --kill-after=30s 3600s "$py" -u "$b/run.py" run > "$b/run.log" 2>&1
   code=$?
   if ((code==0)); then
     "$py" "$b/score.py" > "$b/score.log" 2>&1
     code=$?
   fi
   set -e
   if ((code==75)) && [[ ! -e "$b/engineering.jsonl" ]]; then ready=-1
   else echo "$code" > "$b/exit_code"; exit "$code"
   fi
 fi
 sleep 10
done
echo 75 > "$b/exit_code"
exit 75
