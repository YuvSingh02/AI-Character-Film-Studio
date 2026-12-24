#!/usr/bin/env bash
# Phase 9B: run_phase9b.sh pilot|rest. Tested 9A ext-2 graph (F05 0.96 -> Elusarca 0.6, 8 steps), working copies only.
# Checks: Elusarca sha256; editor check; each sent job has both LoRAs (p7a_post); 0 new "lora key not loaded" lines in the ComfyUI log.
set -uo pipefail
S=$1; REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
CFG=configs/phase9b_${S}_prompts.json; P=$REPO/benchmarks/phase9b; E=$P/run_$S; W=$P/wf_$S; mkdir -p "$E"; cd "$REPO"
LOG=$(ls -t benchmarks/restore-phase7/comfy_start_*.log | head -1)
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run.log"; }
say "start $S; comfy log $LOG"
echo "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce  $COMFY/models/loras/krea/style/krea-smartphone-photo-slider.safetensors" | sha256sum -c - | tee -a "$E/run.log" | grep -q ': OK' || { say "STOP: Elusarca sha"; exit 1; }
echo "9ba5854f37e42ce97aa43b82199b858e8a8cd3228a8acfb13f088c9743b914b5  $COMFY/models/loras/krea/Z3lv4F05_krea2_v1_000001000.safetensors" | sha256sum -c - | tee -a "$E/run.log" | grep -q ': OK' || { say "STOP: F05 LoRA sha"; exit 1; }
"$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$W" --config $CFG --tag phase9b | tee -a "$E/run.log"
"$PW" scripts/validation/editor_prompt_check.py --workflow "$(ls $W/9b_*.json | head -1)" --out "$P/preflight_$S" | tail -1 | tee -a "$E/run.log"
grep -q PROBLEM "$E/run.log" && { say "STOP: editor check"; exit 1; }
L0=$(grep -c "lora key not loaded" "$LOG")
nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 >> "$E/vram.csv" 2>&1 & G=$!
( while true; do echo "$(date -u +%H:%M:%S),$(free -m | awk '/Mem:/{print $3","$7}'),$(free -m | awk '/Swap:/{print $3}')" >> "$E/ram.csv"; sleep 2; done ) & M=$!
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan.json" --evidence "$E" | tee -a "$E/run.log"
kill $G $M 2>/dev/null
L1=$(grep -c "lora key not loaded" "$LOG"); say "new 'lora key not loaded' lines: $((L1-L0))"
[ $((L1-L0)) -eq 0 ] && say LORA_KEYS_ALL_LOADED || say "LORA_KEY_WARNINGS $((L1-L0))"
say "peak VRAM MiB $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram.csv") | peak RAM used MiB $(awk -F, '{if($2+0>m)m=$2+0}END{print m}' "$E/ram.csv")"
"$PY" scripts/eval/p7a_post.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --config $CFG --tag phase9b --allow-no-face | tail -6 | tee -a "$E/run.log"
RUNS="benchmarks/phase9b/run_pilot"; [ "$S" = rest ] && RUNS="$RUNS benchmarks/phase9b/run_rest"
"$PY" scripts/eval/p9b_sheets.py --repo "$REPO" --comfy "$COMFY" --out "$P/sheets_private" --runs $RUNS | tee -a "$E/run.log"
say PHASE9B_${S^^}_DONE
