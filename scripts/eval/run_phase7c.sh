#!/usr/bin/env bash
# Phase 7C pose pilot (owner-approved, 4 images): ref01 (7B 01A s72001) and ref06 (7B 06B s72012) at pose strength 0.8 / 1.0.
# Image 1 first through the real editor -> gate -> remaining 3. No retries; on OOM ONLY: --lowvram once for image 1.
# Requires: verified skeletons in ComfyUI/input/acfs/p7c_pose_ref{01,06}.png (p7c_pose.py), ComfyUI up with the new nodes.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
V=${VARIANT:-}  # "" = 7C (face landmarks) | "_nf" = 7C-nf (face landmarks off)
E=$REPO/benchmarks/phase7c$V/run; W=$REPO/benchmarks/phase7c$V/wf; RL=$REPO/benchmarks/phase7c; mkdir -p "$E"; cd "$REPO"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run_phase7c$V.log"; }
for r in 01 06; do [ -s "$COMFY/input/acfs/p7c_pose${V}_ref$r.png" ] || { say "STOP: skeleton ref$r missing"; exit 1; }; done
"$PY" scripts/eval/make_krea_7c_workflows.py --repo "$REPO" --upstream "$RL/upstream/krea2_controlnet_pose.json" --out "$W" --skel "p7c_pose$V" --tag "$V" | tee -a "$E/run_phase7c$V.log" || exit 1
(nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 1 > "$E/vram.csv" 2>&1 &) ; sleep 1
comfylog() { ls -t "$RL"/comfy_start_*.log | head -1; }
gate() {
  local t; t=$(tail -c +"$1" "$(comfylog)")
  grep -qiE "out of memory|OutOfMemoryError" <<<"$t" && { echo OOM; return; }
  grep -qi "lora key not loaded" <<<"$t" && { echo LORA_KEYS_NOT_LOADED; return; }
  "$PY" - "$E" <<'PY'
import json, sys
from pathlib import Path
from PIL import Image, ImageStat
E = Path(sys.argv[1]); r = [json.loads(l) for l in (E / "results.jsonl").read_text().splitlines() if l.strip()][-1]
if r["status"] != "success" or len(r["outputs"]) != 1: print("JOB_" + str(r["status"]).upper()); sys.exit()
o = r["outputs"][0]; im = Image.open(Path("/workspace/acfs-env/ComfyUI/output") / o["subfolder"] / o["filename"]); im.load()
print("GATE_OK" if im.size == (896, 1152) and max(ImageStat.Stat(im.convert("L")).stddev) >= 3 else f"IMAGE_BAD {im.size}")
PY
}
off=$(( $(stat -c %s "$(comfylog)") + 1 ))
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_01.json" --evidence "$E" | tail -2 | tee -a "$E/run_phase7c$V.log"
G=$(gate "$off"); say "image 1 gate: $G"
if [ "$G" = OOM ]; then
  say "OOM -> restart ComfyUI with --lowvram (precision/strength/settings unchanged), image 1 once more"
  COMFY_ARGS=--lowvram COMFY=$COMFY PORT=8388 LOG=$RL bash scripts/setup/start_comfyui.sh | tee -a "$E/run_phase7c$V.log"
  off=$(( $(stat -c %s "$(comfylog)") + 1 ))
  "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_01.json" --evidence "$E" | tail -2 | tee -a "$E/run_phase7c$V.log"
  G=$(gate "$off"); say "image 1 gate (lowvram): $G"
fi
[ "$G" = GATE_OK ] || { say "STOP: gate failed ($G)"; pkill -f "nvidia-smi --query-gpu=timestamp" || true; exit 1; }
say "continuing with images 2-4"
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_rest.json" --evidence "$E" | tail -2 | tee -a "$E/run_phase7c$V.log"
pkill -f "nvidia-smi --query-gpu=timestamp" || true
say "oom lines: $(grep -ciE 'out of memory' "$(comfylog)" || true); lora-key-not-loaded: $(grep -ciE 'lora key not loaded' "$(comfylog)" || true)"
grep -E "loaded (completely|partially)|lowvram|Requested to load|patches attached" "$(comfylog)" | tail -12 > "$E/memory_mode.txt"
"$PY" scripts/eval/p7c_post.py --ev "$E" --wf "$W" --repo "$REPO" --comfy "$COMFY" --skel "p7c_pose$V" --tag "$V" ${V:+--with7c $REPO/benchmarks/phase7c/run/metadata_box.json} | tail -4 | tee -a "$E/run_phase7c$V.log"
say "PHASE7C_RUN_DONE"
