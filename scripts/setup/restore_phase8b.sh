#!/usr/bin/env bash
# Phase 8B: add ONLY what the Krea image pipeline needs to the existing Phase 8A box. Nothing already present is
# re-downloaded; WAN models and the video packs are left as they are.
#   packs : the phase-7 packs missing from the 8A env (Mickmumpitz-Nodes for MickmumpitzLabel, AutoCropFaces for face
#           crops) at their locked commits, via install_comfyui.sh --phases 7,9 (pinned, idempotent for the 8A packs)
#   models: download_phase2.sh skips any file already present at the right size (wan_2.1_vae is shared with WAN),
#           so only Krea 2 Turbo FP8 and the Qwen3-VL-4B FP8 text encoder come down; all 3 are sha256-checked
#   LoRA  : checkpoint 1000 only (restore_lora.py, sha256 vs CHECKPOINTS.sha256); master F05 face reference
#   (MickmumpitzLabel is frontend-only: web/js/label.js, not in object_info)
#   then a ComfyUI restart (this also unloads the WAN models from the GPU) and a node / pin check.
set -euo pipefail
BASE=/workspace/acfs-env; COMFY=$BASE/ComfyUI; REPO=${REPO:-/workspace/acfs}; LOG=$REPO/benchmarks/restore-phase8b; mkdir -p "$LOG"
exec > >(tee "$LOG/restore_$(date -u +%Y%m%dT%H%M%SZ).log") 2>&1
step() { echo; echo "== $*"; }
step "0 disk before"; df -B1G /workspace | tail -1
NEED=$(( 18 + 2 )); FREE=$(df -B1G --output=avail /workspace | tail -1 | tr -d ' '); [ "$FREE" -gt "$NEED" ] || { echo "not enough disk: $FREE GB free"; exit 1; }
step "1 originals"; bash "$REPO/scripts/validation/verify_originals.sh"
step "2 packs (phase 7 + 9, pinned)"
bash "$REPO/scripts/setup/install_comfyui.sh" --dir "$COMFY" --phases 7,9 2>&1 | grep -E "^ok|PIN|WARN|ERROR" || true
awk -F'\t' '!/^#/ && ($4=="all" || $4 ~ /(^|,)(7|9)(,|$)/) {print $1"\t"$3}' "$REPO/configs/comfyui.lock.tsv" | sort -u | while IFS=$'\t' read -r name commit; do
  d="$COMFY/custom_nodes/$name"; [ "$name" = ComfyUI ] && d="$COMFY"
  got=$(git -C "$d" rev-parse HEAD 2>/dev/null || echo missing); [ "$got" = "$commit" ] && echo "pin ok  $name" || { echo "PIN MISMATCH $name: $got != $commit"; exit 1; }
done
step "3 Krea models (skips present files)"; bash "$REPO/scripts/setup/download_phase2.sh" "$COMFY"; git -C "$REPO" checkout -- benchmarks/phase2-downloads 2>/dev/null || true
cat > "$LOG/models.sha256" <<'S'
eb4dd8c612cfd10f64f25b057e6e6bbcb5737c94a7372177e456dbf7579502f1  diffusion_models/krea2_turbo_fp8_scaled.safetensors
54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094  text_encoders/qwen3vl_4b_fp8_scaled.safetensors
2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b  vae/wan_2.1_vae.safetensors
S
(cd "$COMFY/models" && sha256sum -c "$LOG/models.sha256")
step "4 LoRA checkpoint 1000 + master F05"
"$COMFY/venv/bin/python" "$REPO/scripts/setup/restore_lora.py" --repo-dir "$REPO" --dest "$COMFY/models/loras/krea"
"$COMFY/venv/bin/python" "$REPO/scripts/setup/fetch_phase7_data.py" --repo "$REPO" --comfy "$COMFY" --master-only
step "5 restart ComfyUI (unloads WAN) + node check"
COMFY=$COMFY PORT=8388 LOG=$LOG bash "$REPO/scripts/setup/start_comfyui.sh"
curl -s 127.0.0.1:8388/object_info | "$COMFY/venv/bin/python" -c "import json,sys;d=json.load(sys.stdin);print('node types',len(d));m=[k for k in ['UNETLoader','LoraLoaderModelOnly','EmptyLatentImage','KSampler','SaveImage','AutoCropFaces','WanImageToVideo','WanVideoNAG','VHS_VideoCombine','Film Grain'] if k not in d];print('missing',m);sys.exit(1 if m else 0)"
step "6 disk after"; df -B1G /workspace | tail -1
echo RESTORE_PHASE8B_DONE
