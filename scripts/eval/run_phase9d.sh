#!/usr/bin/env bash
# Phase 9D: 13 images, one per reference. Text-only shots (Mick's Krea 2 working copy + Elusarca) and pose-guided shots
# (Phase 7C/9C pose working copy, pose LoRA 0.4, skeleton checked). F05 0.96 -> Elusarca 0.6, 8 steps everywhere.
# No retries: every image is generated exactly once, failures are kept for the owner's review.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
P=$REPO/benchmarks/phase9d; mkdir -p "$P/run_text" "$P/run_pose"; cd "$REPO"
LOG=$(ls -t benchmarks/restore-phase7/comfy_start_*.log | head -1); say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$P/run.log"; }
say "start; comfy log $LOG"
while read -r h f; do echo "$h  $f" | sha256sum -c - | tee -a "$P/run.log" | grep -q ': OK' || { say "STOP: sha $f"; exit 1; }; done <<EOS
9ba5854f37e42ce97aa43b82199b858e8a8cd3228a8acfb13f088c9743b914b5 $COMFY/models/loras/krea/Z3lv4F05_krea2_v1_000001000.safetensors
6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce $COMFY/models/loras/krea/style/krea-smartphone-photo-slider.safetensors
0ddc3aafce4abdf7af3309b2f00c1bacdf15df1f2b4fb7adc9ff71795da90ecf $COMFY/models/loras/krea/pose/krea2_turbo_openpose_controlnet.safetensors
EOS
for r in $(python3 -c "import json;print(' '.join(f\"{i['shot']:02d}\" for i in json.load(open('configs/phase9d_pose_prompts.json'))['images']))"); do
  [ -s "$COMFY/input/acfs/p9d_pose_r512_ref$r.png" ] || { say "STOP: skeleton $r"; exit 1; }; done
"$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$P/wf_text" --config configs/phase9d_text_prompts.json --tag phase9d | tee -a "$P/run.log" || exit 1
"$PY" scripts/eval/make_krea_9c_workflows.py --repo "$REPO" --upstream benchmarks/phase7c/upstream/krea2_controlnet_pose.json --out "$P/wf_pose" \
   --config configs/phase9d_pose_prompts.json --strengths 0.4 --skel "acfs/p9d_pose_r512_ref{ref}.png" --tag phase9d --idp P9D | tee -a "$P/run.log" || exit 1
"$PW" scripts/validation/editor_prompt_check.py --workflow "$(ls $P/wf_text/9d_*.json | head -1)" --out "$P/preflight_text" | tail -1 | tee -a "$P/run.log" | grep -q EDITOR_PROMPT_OK || { say "STOP: editor text"; exit 1; }
PW1=$(ls $P/wf_pose/9d_*.json | head -1); "$PW" scripts/validation/editor_prompt_check.py --workflow "$PW1" --out "$P/preflight_pose" | tail -1 | tee -a "$P/run.log"
"$PY" - "$P/preflight_pose" <<'PYC' | tee -a "$P/run.log" | grep -q EDITOR_OK || { say "STOP: editor pose"; exit 1; }
import json, sys
d = sys.argv[1]; pr = json.load(open(f"{d}/editor_prompt_check.json"))["problems"]; s = json.load(open(f"{d}/prompt_editor_would_send.json"))
ok = all(p[0] == "102" and "not in combo" in p[2] for p in pr) and s["102"]["inputs"]["image"].startswith("acfs/p9d_pose_r512_ref") \
     and s["7"]["inputs"]["model"] == ["101", 0] and s["101"]["inputs"]["model"] == ["105", 0] and s["105"]["inputs"]["model"] == ["28", 0] and s["7"]["inputs"]["steps"] == 8
print("EDITOR_OK (only the known skeleton-path combo note)" if ok else f"EDITOR_BAD {pr}")
PYC
L0=$(grep -c "lora key not loaded" "$LOG"); O0=$(grep -ciE "out of memory" "$LOG")
nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 >> "$P/vram.csv" 2>&1 & G=$!
( while true; do echo "$(date -u +%H:%M:%S),$(free -m | awk '/Mem:/{print $3","$7}'),$(free -m | awk '/Swap:/{print $3}')" >> "$P/ram.csv"; sleep 2; done ) & M=$!
"$PW" scripts/eval/run_ui_batch.py --plan "$P/wf_text/plan.json" --evidence "$P/run_text" | tee -a "$P/run.log"
"$PW" scripts/eval/run_ui_batch.py --plan "$P/wf_pose/plan.json" --evidence "$P/run_pose" | tee -a "$P/run.log"
kill $G $M 2>/dev/null
L1=$(grep -c "lora key not loaded" "$LOG"); O1=$(grep -ciE "out of memory" "$LOG"); say "new 'lora key not loaded': $((L1-L0)); new OOM: $((O1-O0))"
[ $((L1-L0)) -eq 0 ] && say LORA_KEYS_ALL_LOADED
say "peak VRAM MiB $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$P/vram.csv") | peak RAM used MiB $(awk -F, '{if($2+0>m)m=$2+0}END{print m}' "$P/ram.csv")"
"$PY" scripts/eval/p7a_post.py --ev "$P/run_text" --repo "$REPO" --comfy "$COMFY" --config configs/phase9d_text_prompts.json --tag phase9d --allow-no-face | tail -4 | tee -a "$P/run.log"
"$PY" scripts/eval/p9d_post_pose.py --ev "$P/run_pose" --wf "$P/wf_pose" --config configs/phase9d_pose_prompts.json | tail -2 | tee -a "$P/run.log"
"$PY" scripts/eval/p9d_sheets.py --out "$P/sheets_private" --runs benchmarks/phase9d/run_text benchmarks/phase9d/run_pose | tee -a "$P/run.log"
(cd "$COMFY/output/phase9d" && sha256sum *.png) > "$P/images.sha256"; say "PHASE9D_DONE $(wc -l < "$P/images.sha256") images"
