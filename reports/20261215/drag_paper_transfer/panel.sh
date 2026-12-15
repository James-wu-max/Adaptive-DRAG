#!/usr/bin/env bash
set -euo pipefail
d=reports/20261215/drag_paper_transfer
py=/public/home/25wumingwei/anaconda3/envs/drag/bin/python
test -s "$d/panel_freeze.json"
mkdir "$d/panel.lock"
echo "$$" > "$d/panel.pid"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 PYTHONHASHSEED=0
for ((i=0;i<8640;i++)); do
 if [[ -s "$d/exit_code" ]]; then
  test "$(cat "$d/exit_code")" = 0
  gpu=$(nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits)
  ram=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  echo "$SECONDS $gpu $ram" >> "$d/panel_admission.log"
  if ((gpu>=36000 && ram>=94371840)); then
   set +e
   timeout --kill-after=30s 14400s "$py" -u "$d/panel.py" run > "$d/panel.log" 2>&1
   code=$?
   echo "$code" > "$d/panel_exit"
   exit "$code"
  fi
 fi
 sleep 10
done
echo 75 > "$d/panel_exit"
exit 75