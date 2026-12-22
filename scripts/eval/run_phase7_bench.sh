#!/usr/bin/env bash
# Phase 7 benchmark, checkpoint 1000, after restore_phase7.sh (PREFLIGHT_OK). One run, no retries, no tuning.
#   1. build the 2 x 13 working copies of Mick's Krea 2 IMG (diff-checked), seeds 101 and 202
#   2. queue them through the real ComfyUI editor (run_ui_batch.py)
#   3. face crops + face counts + per-pass sheets (eval_sheets.py --count-faces)
#   4. automated validation (validate_bench.py) -> stop if it fails
#   5. paired Phase 6 / Phase 7 sheets (paired_sheets.py), unlabeled, for the manual scoring
#   6. private HF backup with re-download check
# Manual scoring then fills benchmarks/phase7-bench/scores.json (from scores_template.json) and runs score_bench.py.
set -euo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
D=$REPO/benchmarks/phase7-bench; mkdir -p "$D"; cd "$REPO"
for pair in "b1 101" "b2 202"; do
  set -- $pair
  "$PY" scripts/eval/make_krea_eval_workflows.py --repo "$REPO" --pass-name "$1" --steps 1000 --seed "$2" \
        --prompts-file configs/phase7_bench_prompts.json --out "$D/wf_$1" | tail -1
  "$PW" scripts/eval/run_ui_batch.py --plan "$D/wf_$1/plan.json" --evidence "$D/$1" | tail -2
  "$PY" scripts/eval/eval_sheets.py --pass-dir "$D/$1" --count-faces | tail -1
done
"$PY" scripts/eval/validate_bench.py --repo "$REPO" --comfy "$COMFY" --passes "$D/b1" "$D/b2" --out "$D/validation.json"
"$PY" scripts/eval/paired_sheets.py --comfy "$COMFY" --repo "$REPO" --p7 "$D/b1" "$D/b2" \
      --p6-scores benchmarks/phase6-eval/p1_scores.json benchmarks/phase6-eval/p2_scores.json --out "$D/paired_unlabeled"
S=/workspace/p7_stage; rm -rf "$S"; mkdir -p "$S"
cp -al "$COMFY/output/eval_krea2/b1" "$S/images_b1"; cp -al "$COMFY/output/eval_krea2/b2" "$S/images_b2"
cp -al "$COMFY/output/eval_faces" "$S/faces"; cp -a "$D" "$S/evidence"
"$PY" scripts/backup/hf_push_verify.py "$S:eval/phase7_bench_ckpt1000"
echo "PHASE7_RUN_DONE -> score manually: cp $D/scores_template.json $D/scores.json, fill, then score_bench.py"
