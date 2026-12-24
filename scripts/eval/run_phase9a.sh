#!/usr/bin/env bash
# Phase 9A benchmark (owner-approved: 64 images = arms A, A8, B, C x 8 shots x 2 seeds). No other models, no upscaling.
#   run_phase9a.sh pilot : build the 64 working copies, real-editor check, then ONLY the highest-resolution image
#                          (C_S3_1, 1072x1904) with VRAM + RAM logging -> stop and look
#   run_phase9a.sh batch : the other 63 (finished ones are skipped), same logging
#   run_phase9a.sh post  : validation + AutoCropFaces face crops (p7a_post.py) + comparison sheets (p9a_sheets.py)
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
CFG=configs/phase9a_benchmark_prompts.json; P=$REPO/benchmarks/phase9a; E=$P/run; W=$P/wf; mkdir -p "$E"; cd "$REPO"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run_phase9a.log"; }
mon_start() { nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 >> "$E/vram_$1.csv" 2>&1 & echo $! > "$E/.mon_gpu"
  ( while true; do echo "$(date -u +%H:%M:%S),$(free -m | awk '/Mem:/{print $3","$7}'),$(free -m | awk '/Swap:/{print $3}'),$(ps -o rss= -p "$(pgrep -f 'main.py --listen 127.0.0.1 --port 8388' | head -1)" 2>/dev/null | awk '{print int($1/1024)}')" >> "$E/ram_$1.csv"; sleep 2; done ) & echo $! > "$E/.mon_ram"; }
mon_stop() { kill "$(cat "$E/.mon_gpu")" "$(cat "$E/.mon_ram")" 2>/dev/null || true
  say "$1 peak VRAM MiB $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram_$1.csv") | peak RAM used MiB $(awk -F, '{if($2+0>m)m=$2+0}END{print m}' "$E/ram_$1.csv") | min RAM available MiB $(awk -F, 'NR==1{m=$3}{if($3+0<m)m=$3+0}END{print m}' "$E/ram_$1.csv") | peak swap MiB $(awk -F, '{if($4+0>m)m=$4+0}END{print m}' "$E/ram_$1.csv") | peak ComfyUI RSS MiB $(awk -F, '{if($5+0>m)m=$5+0}END{print m}' "$E/ram_$1.csv")"; }
case "${1:-}" in
pilot)
  "$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$W" --config $CFG --tag phase9a | tee -a "$E/run_phase9a.log"
  for f in "$W/9a_C_S3_1.json" "$W/9a_A8_S1_1.json" "$W/9a_B_S5_1.json"; do "$PW" scripts/validation/editor_prompt_check.py --workflow "$f" --out "$P/preflight/$(basename "$f" .json)" | tail -1; done | tee -a "$E/run_phase9a.log"
  grep -q PROBLEM "$E/run_phase9a.log" && { say "STOP: editor check"; exit 1; }
  mon_start pilot; sleep 1; "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_pilot.json" --evidence "$E" | tee -a "$E/run_phase9a.log"; mon_stop pilot; say PHASE9A_PILOT_DONE;;
batch)
  mon_start batch; sleep 1; "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_batch.json" --evidence "$E" | tee -a "$E/run_phase9a.log"; mon_stop batch; say PHASE9A_BATCH_DONE;;
post)
  "$PY" scripts/eval/p7a_post.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --config $CFG --tag phase9a --allow-no-face | tail -8 | tee -a "$E/run_phase9a.log"
  "$PY" scripts/eval/p9a_sheets.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --out "$P/sheets" | tee -a "$E/run_phase9a.log";;
*) echo "usage: run_phase9a.sh pilot|batch|post"; exit 2;;
esac
