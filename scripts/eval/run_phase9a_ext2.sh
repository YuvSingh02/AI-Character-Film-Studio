#!/usr/bin/env bash
# Phase 9A extended-2 (owner 2026-12-24): 24 images = Elusarca 0.6/0.8/1.0 at 8 steps x 4 scenes x 2 seeds.
# No downloads: the Elusarca file already on disk is sha256-checked. VRAM/RAM logged. No upscaling, no training.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
CFG=configs/phase9a_ext2_prompts.json; P=$REPO/benchmarks/phase9a_ext2; E=$P/run; W=$P/wf; mkdir -p "$E"; cd "$REPO"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run.log"; }
echo "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce  $COMFY/models/loras/krea/style/krea-smartphone-photo-slider.safetensors" | sha256sum -c - | tee -a "$E/run.log" | grep -q ': OK' || { say "STOP: Elusarca sha"; exit 1; }
"$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$W" --config $CFG --tag phase9ay | tee -a "$E/run.log"
for f in "$W/9ay_E06s8_S1_1.json" "$W/9ay_E10s8_S8_2.json"; do "$PW" scripts/validation/editor_prompt_check.py --workflow "$f" --out "$P/preflight/$(basename "$f" .json)" | tail -1; done | tee -a "$E/run.log"
grep -q PROBLEM "$E/run.log" && { say "STOP: editor check"; exit 1; }
nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 >> "$E/vram.csv" 2>&1 & G=$!
( while true; do echo "$(date -u +%H:%M:%S),$(free -m | awk '/Mem:/{print $3","$7}'),$(free -m | awk '/Swap:/{print $3}')" >> "$E/ram.csv"; sleep 2; done ) & M=$!
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan.json" --evidence "$E" | tee -a "$E/run.log"
kill $G $M 2>/dev/null
say "peak VRAM MiB $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram.csv") | peak RAM used MiB $(awk -F, '{if($2+0>m)m=$2+0}END{print m}' "$E/ram.csv") | peak swap MiB $(awk -F, '{if($4+0>m)m=$4+0}END{print m}' "$E/ram.csv")"
"$PY" scripts/eval/p7a_post.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --config $CFG --tag phase9ay --allow-no-face | tail -6 | tee -a "$E/run.log"
"$PY" scripts/eval/p9ay_sheets.py --repo "$REPO" --comfy "$COMFY" --out "$P/sheets" | tee -a "$E/run.log"
say PHASE9A_EXT2_DONE
