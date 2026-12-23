#!/usr/bin/env bash
# Phase 8A runs — ONLY after the owner approves the preparation report (docs/phase8a_i2v_preparation.md).
#   run_phase8a.sh pilot [A|B|A,B]  : P1_portrait only (one clip per variant), GPU log, then STOP for review
#   run_phase8a.sh rest  [A|B|A,B]  : P2_lifestyle + P3_cinematic with the approved variant(s)
# Needs: fetch_phase8a_models.py --execute done (P8A_MODELS_OK) and p8_preflight.py clean except nothing missing.
# No retries, no extra clips. Precision follows PREC (default fp16).
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PW=/workspace/pw-venv/bin/python; PY=/venv/main/bin/python
PREC=${PREC:-fp16}; P=$REPO/benchmarks/phase8a; W=$P/wf; E=$P/run_$PREC; mkdir -p "$E"; cd "$REPO"
MODE=${1:-}; VAR=${2:-A,B}
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run_phase8a.log"; }
"$PY" scripts/video/make_wan_8a_workflows.py --template workflows/reference/video_wan2_2_14B_i2v.json --out "$W" --precision "$PREC" | tee -a "$E/run_phase8a.log"
"$PY" scripts/video/p8_preflight.py > "$E/preflight.out" 2>&1
"$PY" -c "import json,sys;r=json.load(open(sys.argv[1]));sys.exit(any(x['missing_model_files'] or x['other_problems'] or x['missing_node_types'] for x in r))" "$P/preflight/preflight.json" || { say "STOP: model files still missing (see $P/preflight/preflight.json)"; exit 1; }
case "$MODE" in pilot) IDS=P1_portrait;; rest) IDS=P2_lifestyle,P3_cinematic;; *) echo "usage: $0 pilot|rest [A|B|A,B]"; exit 2;; esac
"$PY" - "$W/plan.json" "$IDS" "$VAR" "$PREC" "$E/plan_$MODE.json" <<'PY'
import json, sys
plan, ids, var, prec, out = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(","), sys.argv[4], sys.argv[5]
sel = [x for x in json.load(open(plan)) if x["id"] in ids and x["variant"] in var and x["precision"] == prec]
json.dump(sel, open(out, "w"), indent=1); print("PLAN", len(sel), [(x["id"], x["variant"]) for x in sel])
PY
(nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 > "$E/vram_$MODE.csv" 2>&1 &) ; sleep 1
"$PW" scripts/video/run_ui_video.py --plan "$E/plan_$MODE.json" --evidence "$E" | tee -a "$E/run_phase8a.log"
pkill -f "nvidia-smi --query-gpu=timestamp" || true
say "peak VRAM MiB: $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram_$MODE.csv")"
say "PHASE8A_${MODE^^}_DONE — stop for review; back up with hf_push_verify.py before anything else"
