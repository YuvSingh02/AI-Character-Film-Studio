#!/usr/bin/env bash
# Phase 7D run on the box (after restore_phase7.sh --mode=7a ends with PREFLIGHT_OK).
#   run_phase7d.sh pilot  : build + check the 68 working copies, queue the 4 pilot images, automatic gate, then STOP for a look
#   run_phase7d.sh batch  : the other 64 images (already finished ones are skipped, never regenerated)
#   run_phase7d.sh post   : validation, face crops, review pages, metadata
#   run_phase7d.sh backup : private HF upload + re-download SHA-256 check
# Hard limit: 68 images. No retries except one --lowvram restart on an out-of-memory error in the pilot.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
CFG=configs/phase7d_instagram_prompts.json; P=$REPO/benchmarks/phase7d; E=$P/run; W=$P/wf; RL=$REPO/benchmarks/restore-phase7; mkdir -p "$E"; cd "$REPO"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run_phase7d.log"; }
comfylog() { ls -t "$RL"/comfy_start_*.log | head -1; }
gate() {  # $1 = log offset, $2 = expected finished images
  local t; t=$(tail -c +"$1" "$(comfylog)")
  if grep -qiE "out of memory|OutOfMemoryError" <<<"$t"; then echo OOM; return; fi
  if grep -qi "lora key not loaded" <<<"$t"; then echo LORA_KEYS_NOT_LOADED; return; fi
  "$PY" - "$E" "$COMFY" "$2" <<'PY'
import json, sys
from pathlib import Path
from PIL import Image, ImageStat
E, C, n = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
f = E / "results.jsonl"; rows = [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
bad = [r["prompt_id"] for r in rows if r["status"] != "success" or len(r["outputs"]) != 1]
for r in rows:
    if r["prompt_id"] in bad: continue
    o = r["outputs"][0]; im = Image.open(C / "output" / o["subfolder"] / o["filename"]); im.load()
    if im.size != (896, 1152) or max(ImageStat.Stat(im.convert("L")).stddev) < 3: bad.append(r["prompt_id"])
print("GATE_OK" if not bad and len(rows) == n else f"GATE_BAD {bad} {len(rows)}/{n}")
PY
}
case "${1:-}" in
pilot)
  "$PY" scripts/eval/build_7d_config.py --check | tail -1 | tee -a "$E/run_phase7d.log" | grep -q CONFIG_7D_OK || { say "STOP: config check failed"; exit 1; }
  "$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$W" --config $CFG --tag phase7d | tee -a "$E/run_phase7d.log"
  (nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 > "$E/vram.csv" 2>&1 &); sleep 1
  off=$(( $(stat -c %s "$(comfylog)") + 1 ))
  "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_pilot.json" --evidence "$E" | tee -a "$E/run_phase7d.log"
  G=$(gate "$off" 4)
  if [ "$G" = OOM ]; then
    say "out of memory -> one restart with --lowvram"
    COMFY_ARGS=--lowvram COMFY=$COMFY PORT=8388 LOG=$RL bash scripts/setup/start_comfyui.sh; off=1
    "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_pilot.json" --evidence "$E" | tee -a "$E/run_phase7d.log"; G=$(gate "$off" 4)
  fi
  say "pilot gate: $G";;
batch)
  [ "$(gate 999999999 4)" = GATE_OK ] || { say "STOP: pilot not finished"; exit 1; }
  off=$(( $(stat -c %s "$(comfylog)") + 1 ))
  "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan_batch.json" --evidence "$E" | tee -a "$E/run_phase7d.log"
  say "batch gate: $(gate "$off" 68)"; pkill -f "nvidia-smi --query-gpu=timestamp" || true;;
post)
  "$PY" scripts/eval/p7a_post.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --config $CFG --tag phase7d --allow-no-face | tail -30 | tee -a "$E/run_phase7d.log";;
backup)
  S=/workspace/p7d_stage; rm -rf "$S"; mkdir -p "$S"
  cp -al "$COMFY/output/phase7d" "$S/images"; cp -al "$COMFY/output/phase7d_faces" "$S/faces"; cp -a "$P" "$S/evidence"
  [ -d /workspace/p7d_out/approved ] && cp -al /workspace/p7d_out/approved /workspace/p7d_out/sheets /workspace/p7d_out/candidates "$S/"
  "$PY" scripts/backup/hf_push_verify.py "$S:eval/phase7d_instagram_ckpt1000" | tail -3 | tee -a "$E/run_phase7d.log";;
*) echo "usage: run_phase7d.sh pilot|batch|post|backup"; exit 2;;
esac
