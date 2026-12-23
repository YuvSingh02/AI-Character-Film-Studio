#!/usr/bin/env bash
# Phase 8B images (after restore_phase8b.sh ends with RESTORE_PHASE8B_DONE).
#   run_phase8b.sh gen    : build the 14 working copies of Mick's original Krea 2 workflow, editor check of all 14
#                           (no queue), then queue all 14 through the real editor's Run button; VRAM log
#   run_phase8b.sh post   : validation + AutoCropFaces face crops (p7a_post.py), then the QC sheets (p8b_sheets.py)
# Hard limit: 14 images + the 6 owner-approved round-2 images (ONLY=03c,03d,... checks just those; finished images are skipped).
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
CFG=configs/phase8b_aspen_prompts.json; P=$REPO/benchmarks/phase8b; E=$P/run; W=$P/wf; mkdir -p "$E"; cd "$REPO"
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run_phase8b.log"; }
case "${1:-}" in
gen)
  "$PY" scripts/eval/make_krea_7a_workflows.py --repo "$REPO" --out "$W" --config $CFG --tag phase8b | tee -a "$E/run_phase8b.log"
  for f in $(if [ -n "${ONLY:-}" ]; then for i in ${ONLY//,/ }; do echo "$W/8b_$i.json"; done; else ls "$W"/8b_*.json; fi); do "$PW" scripts/validation/editor_prompt_check.py --workflow "$f" --out "$P/preflight/$(basename "$f" .json)" | tail -1; done | sort | uniq -c | tee -a "$E/run_phase8b.log"
  "$PY" -c "import json,glob,sys;b=[f for f in glob.glob('$P/preflight/*/editor_prompt_check.json') if json.load(open(f))['problems']];print('editor checks',len(glob.glob('$P/preflight/*/editor_prompt_check.json')),'with problems',b);sys.exit(1 if b else 0)" || { say "STOP: editor check problems"; exit 1; }
  (nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 > "$E/vram.csv" 2>&1 &); sleep 1
  "$PW" scripts/eval/run_ui_batch.py --plan "$W/plan.json" --evidence "$E" | tee -a "$E/run_phase8b.log"
  pkill -f "nvidia-smi --query-gpu=timestamp" || true
  say "peak VRAM MiB: $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram.csv")"; say PHASE8B_GEN_DONE;;
post)
  "$PY" scripts/eval/p7a_post.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --config $CFG --tag phase8b --allow-no-face | tail -20 | tee -a "$E/run_phase8b.log"
  "$PY" scripts/eval/p8b_sheets.py --ev "$E" --repo "$REPO" --comfy "$COMFY" --refs /workspace/p8b_refs --out "$P/sheets" | tee -a "$E/run_phase8b.log";;
*) echo "usage: run_phase8b.sh gen|post"; exit 2;;
esac
