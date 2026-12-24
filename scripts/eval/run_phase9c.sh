#!/usr/bin/env bash
# Phase 9C: run_phase9c.sh pose | gen.  pose = DWPose skeletons (face landmarks on) + overlays for visual check (no generation).
# gen = 6 images (refs 02, 06, 13 x pose LoRA 0.4 / 0.6) through the real editor, then validation, faces, private sheets.
set -uo pipefail
S=$1; REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
P=$REPO/benchmarks/phase9c; E=$P/run; W=$P/wf; PO=$P/pose_private; mkdir -p "$E"; cd "$REPO"
LOG=$(ls -t benchmarks/restore-phase7/comfy_start_*.log | head -1); say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run.log"; }
say "start $S; comfy log $LOG"
if [ "$S" = pose ]; then "$PY" scripts/eval/p9c_pose.py --out "$PO" | tee -a "$E/run.log"; exit; fi
for r in 02 06 13; do [ -s "$COMFY/input/acfs/p9c_pose_ref$r.png" ] || { say "STOP: skeleton ref$r missing"; exit 1; }; done
while read -r h f; do echo "$h  $f" | sha256sum -c - | tee -a "$E/run.log" | grep -q ': OK' || { say "STOP: sha $f"; exit 1; }; done <<EOS
9ba5854f37e42ce97aa43b82199b858e8a8cd3228a8acfb13f088c9743b914b5 $COMFY/models/loras/krea/Z3lv4F05_krea2_v1_000001000.safetensors
6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce $COMFY/models/loras/krea/style/krea-smartphone-photo-slider.safetensors
0ddc3aafce4abdf7af3309b2f00c1bacdf15df1f2b4fb7adc9ff71795da90ecf $COMFY/models/loras/krea/pose/krea2_turbo_openpose_controlnet.safetensors
EOS
"$PY" scripts/eval/make_krea_9c_workflows.py --repo "$REPO" --upstream benchmarks/phase7c/upstream/krea2_controlnet_pose.json --out "$W" | tee -a "$E/run.log" || exit 1
"$PW" scripts/validation/editor_prompt_check.py --workflow "$W/9c_P9C_02_p040.json" --out "$P/preflight" | tail -1 | tee -a "$E/run.log"
# Accept exactly one known editor note: LoadImage's dropdown lists top-level input files only, so the skeleton in input/acfs/
# shows "not in combo"; the editor still sends that exact path (checked in prompt_editor_would_send.json). Anything else stops.
"$PY" - "$P/preflight" <<'PYC' | tee -a "$E/run.log" | grep -q EDITOR_OK || { say "STOP: editor check"; exit 1; }
import json, sys
d = sys.argv[1]; pr = json.load(open(f"{d}/editor_prompt_check.json"))["problems"]; sent = json.load(open(f"{d}/prompt_editor_would_send.json"))
ok = all(p[0] == "102" and "not in combo" in p[2] for p in pr) and sent["102"]["inputs"]["image"] == "acfs/p9c_pose_ref02.png" \
     and sent["7"]["inputs"]["model"] == ["101", 0] and sent["101"]["inputs"]["model"] == ["105", 0] and sent["105"]["inputs"]["model"] == ["28", 0]
print("EDITOR_OK (only the known skeleton-path combo note)" if ok else f"EDITOR_BAD {pr}")
PYC
L0=$(grep -c "lora key not loaded" "$LOG"); O0=$(grep -ciE "out of memory" "$LOG")
nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 >> "$E/vram.csv" 2>&1 & G=$!
( while true; do echo "$(date -u +%H:%M:%S),$(free -m | awk '/Mem:/{print $3","$7}'),$(free -m | awk '/Swap:/{print $3}')" >> "$E/ram.csv"; sleep 2; done ) & M=$!
"$PW" scripts/eval/run_ui_batch.py --plan "$W/plan.json" --evidence "$E" | tee -a "$E/run.log"
kill $G $M 2>/dev/null
L1=$(grep -c "lora key not loaded" "$LOG"); O1=$(grep -ciE "out of memory" "$LOG"); say "new 'lora key not loaded': $((L1-L0)); new OOM: $((O1-O0))"
[ $((L1-L0)) -eq 0 ] && say LORA_KEYS_ALL_LOADED
say "peak VRAM MiB $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram.csv") | peak RAM used MiB $(awk -F, '{if($2+0>m)m=$2+0}END{print m}' "$E/ram.csv")"
"$PY" scripts/eval/p9c_post.py --ev "$E" --wf "$W" --pose "$PO" --out "$P/sheets_private" | tail -3 | tee -a "$E/run.log"
say PHASE9C_GEN_DONE
