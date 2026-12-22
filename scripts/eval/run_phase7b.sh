#!/usr/bin/env bash
# Phase 7B run on the box (reuses the Phase 7A environment; prompt-only, configs/phase7b_instagram_prompts.json).
# Image 01 first, through the real editor -> gate (success, 896x1152 PNG, not blank, LoRA keys all loaded, no OOM)
# -> remaining 11 automatically. On an out-of-memory error ONLY: restart ComfyUI with --lowvram (CPU offloading;
# precision, LoRA strength and settings unchanged) and run image 01 once more. No other retries.
# Then post-processing (validation, face crops, sheets, metadata) and a private HF backup with re-download check.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
E=$REPO/benchmarks/phase7b/run; W=$REPO/benchmarks/phase7b/wf; RL=$REPO/benchmarks/restore-phase7; mkdir -p "$E"; cd "$REPO"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run_phase7b.log"; }
"$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$W" --config configs/phase7b_instagram_prompts.json --tag phase7b | tee -a "$E/run_phase7b.log"
(nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 > "$E/vram.csv" 2>&1 &) ; sleep 1
comfylog() { ls -t "$RL"/comfy_start_*.log | head -1; }
gate() {  # $1 = log offset (bytes) before the run
  local L; L=$(comfylog)
  local tailtxt; tailtxt=$(tail -c +"$1" "$L")
  if grep -qiE "out of memory|OutOfMemoryError|CUDA error: out of memory" <<<"$tailtxt"; then echo OOM; return; fi
  if grep -qi "lora key not loaded" <<<"$tailtxt"; then echo LORA_KEYS_NOT_LOADED; return; fi
  "$PY" - "$E" <<'PY'
import json, sys
from pathlib import Path
from PIL import Image, ImageStat
E = Path(sys.argv[1]); r = [json.loads(l) for l in (E / "results.jsonl").read_text().splitlines() if l.strip()][-1]
if r["status"] != "success" or len(r["outputs"]) != 1: print("JOB_" + str(r["status"]).upper()); sys.exit()
o = r["outputs"][0]; p = Path("/workspace/acfs-env/ComfyUI/output") / o["subfolder"] / o["filename"]
im = Image.open(p); im.load()
ok = im.size in ((896, 1152), (1152, 896)) and max(ImageStat.Stat(im.convert("L")).stddev) >= 3
print("GATE_OK" if ok else f"IMAGE_BAD size={im.size}")
PY
}
off=$(( $(stat -c %s "$(comfylog)") + 1 ))
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_01.json" --evidence "$E" | tail -2 | tee -a "$E/run_phase7b.log"
G=$(gate "$off"); say "image 01 gate: $G"
if [ "$G" = OOM ] || ! [ -s "$E/results.jsonl" ]; then
  say "memory failure -> restarting ComfyUI with --lowvram (CPU offloading), then image 01 once more"
  COMFY_ARGS=--lowvram COMFY=$COMFY PORT=8388 LOG=$RL bash scripts/setup/start_comfyui.sh | tee -a "$E/run_phase7b.log"
  off=$(( $(stat -c %s "$(comfylog)") + 1 ))
  "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_01.json" --evidence "$E" | tail -2 | tee -a "$E/run_phase7b.log"
  G=$(gate "$off"); say "image 01 gate (lowvram): $G"
fi
[ "$G" = GATE_OK ] || { say "STOP: image 01 gate failed ($G); not continuing"; exit 1; }
grep -E "loaded (completely|partially)|lowvram|Loading [0-9]+ new model|Requested to load" "$(comfylog)" | tail -8 > "$E/memory_mode_01.txt"
say "continuing with images 02-12"
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_rest.json" --evidence "$E" | tail -2 | tee -a "$E/run_phase7b.log"
pkill -f "nvidia-smi --query-gpu=timestamp" || true
say "lora-key-not-loaded lines in ComfyUI log: $(grep -ciE "lora key not loaded" "$(comfylog)" || true)"
"$PY" scripts/eval/p7a_post.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --config configs/phase7b_instagram_prompts.json --tag phase7b | tail -3 | tee -a "$E/run_phase7b.log"
S=/workspace/p7b_stage; rm -rf "$S"; mkdir -p "$S"
cp -al "$COMFY/output/phase7b" "$S/images"; cp -al "$COMFY/output/phase7b_faces" "$S/faces"; cp -a "$REPO/benchmarks/phase7b" "$S/evidence"
"$PY" scripts/backup/hf_push_verify.py "$S:eval/phase7b_instagram_ckpt1000" | tail -1 | tee -a "$E/run_phase7b.log"
say "PHASE7B_RUN_DONE"
