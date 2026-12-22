#!/usr/bin/env bash
# MINIMAL restore for the Phase 7 image benchmark only (checkpoint 1000 in Mick's Krea 2 IMG workflow).
# Downloads only what Phase 7 needs:
#   code   : this repo; ComfyUI v0.28.2 + the packs whose lock "phases" column has 7 (Mickmumpitz-Nodes for the
#            workflow's MickmumpitzLabel, AutoCropFaces for face crops; weights bundled) + torch 2.13.0 cu130;
#            Playwright 1.49.1 (editor runs)
#   models : 3 Krea 2 files, 18.64 GB (download_phase2.sh: size + HF lfs sha256), re-checked against the SHA-256
#            recorded on the first instance. NOT: FLUX.2 klein, Qwen3-8B, flux2 vae, consistency LoRA, Qwen3-VL-4B,
#            Krea-2-Raw (none are used by Phase 7)
#   LoRA   : only checkpoint 1000 from the private repo (restore_lora.py, sha256 vs CHECKPOINTS.sha256), 229 MB
#   data   : only the master F05 image + the 26 Phase 6 baseline images/face crops for checkpoint 1000
#            (fetch_phase7_data.py, sha256 vs the final backup manifest), a few tens of MB
# Then a no-queue preflight: required node types, model and LoRA names, editor graphToPrompt check.
# Never prints HF_TOKEN. Never queues a generation.
#
#   export HF_TOKEN=...      (read access to the private repo; set it yourself)
#   git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs
#   bash /workspace/acfs/scripts/setup/restore_phase7.sh [--mode=7a|--mode=bench] [--dry-run]
#   --mode=7a: Phase 7A lifestyle test, fetches only the master F05 (no Phase 6 baselines) and preflights the 7A workflows
set -euo pipefail
BASE=/workspace/acfs-env; COMFY=$BASE/ComfyUI; REPO=${REPO:-/workspace/acfs}
DRY=0; MODE=bench
for arg in "$@"; do case "$arg" in --dry-run) DRY=1;; --mode=7a) MODE=7a;; --mode=bench) MODE=bench;; *) echo "unknown arg $arg"; exit 2;; esac; done
if [ "$DRY" = 1 ]; then
  echo "DRY RUN: would install packs with phase 7:"; awk -F'\t' '!/^#/ && ($4=="all" || $4 ~ /(^|,)7(,|$)/) {print "  "$1" @ "substr($3,1,7)}' "$REPO/configs/comfyui.lock.tsv"
  echo "would download models:"; grep -o '"Comfy-Org[^"]*"' "$REPO/scripts/setup/download_phase2.sh" | sed 's/^/  /'
  echo "would download LoRA: $(python3 -c "import json;print(json.load(open('$REPO/configs/primary_lora.json'))['primary']['file'])")"
  echo "would download data: master F05 + Phase 6 ckpt-1000 baselines (fetch_phase7_data.py PATTERNS)"
  exit 0
fi
[ -n "${HF_TOKEN:-}" ] || { echo "Set HF_TOKEN first (never commit it)."; exit 2; }
LOG=$REPO/benchmarks/restore-phase7; mkdir -p "$LOG"
exec > >(tee "$LOG/restore_$(date -u +%Y%m%dT%H%M%SZ).log") 2>&1
step() { echo; echo "== $*"; }

step "0 host"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
DRV=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
[ "${DRV%%.*}" -ge 580 ] || { echo "driver $DRV < 580"; exit 1; }
df -h /workspace | tail -1   # needs >= ~40 GB free

step "1 repo"
[ -d "$REPO/.git" ] || git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git "$REPO"
git -C "$REPO" pull -q; git -C "$REPO" log --oneline -1
bash "$REPO/scripts/validation/verify_originals.sh"

step "2 pinned environment, phase-7 packs only"
if [ ! -x "$COMFY/venv/bin/python" ]; then
  python3 -m venv "$BASE/uv-venv" && "$BASE/uv-venv/bin/pip" install -q uv
  export UV_PYTHON_INSTALL_DIR="$BASE/python" UV_CACHE_DIR="$BASE/uv-cache"
  "$BASE/uv-venv/bin/uv" python install 3.13 >/dev/null
  PYTHON="$("$BASE/uv-venv/bin/uv" python find 3.13)" bash "$REPO/scripts/setup/install_comfyui.sh" --dir "$COMFY" --phases 7
fi
"$COMFY/venv/bin/python" -c "import torch;print('torch',torch.__version__,torch.version.cuda,torch.cuda.is_available(),torch.cuda.get_device_name(0))"
"$COMFY/venv/bin/python" -m pip install -q huggingface_hub 2>/dev/null || "$BASE/uv-venv/bin/uv" pip install -q --python "$COMFY/venv/bin/python" huggingface_hub
awk -F'\t' '!/^#/ && ($4=="all" || $4 ~ /(^|,)7(,|$)/) {print $1"\t"$3}' "$REPO/configs/comfyui.lock.tsv" | while IFS=$'\t' read -r name commit; do
  d="$COMFY/custom_nodes/$name"; [ "$name" = ComfyUI ] && d="$COMFY"
  got=$(git -C "$d" rev-parse HEAD 2>/dev/null || echo missing)
  [ "$got" = "$commit" ] && echo "pin ok  $name" || { echo "PIN MISMATCH $name: $got != $commit"; exit 1; }
done

step "3 the 3 Krea 2 models (size + HF sha256), then the first-instance SHA-256"
bash "$REPO/scripts/setup/download_phase2.sh" "$COMFY"
git -C "$REPO" checkout -- benchmarks/phase2-downloads 2>/dev/null || true
cat > "$LOG/models.sha256" <<'EOF'
eb4dd8c612cfd10f64f25b057e6e6bbcb5737c94a7372177e456dbf7579502f1  diffusion_models/krea2_turbo_fp8_scaled.safetensors
54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094  text_encoders/qwen3vl_4b_fp8_scaled.safetensors
2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b  vae/wan_2.1_vae.safetensors
EOF
(cd "$COMFY/models" && sha256sum -c "$LOG/models.sha256")

step "4 primary LoRA (checkpoint 1000) from the private repo"
"$COMFY/venv/bin/python" "$REPO/scripts/setup/restore_lora.py" --repo-dir "$REPO" --dest "$COMFY/models/loras/krea"

step "5 benchmark reference data (master + Phase 6 ckpt-1000 baselines)"
if [ "$MODE" = 7a ]; then "$COMFY/venv/bin/python" "$REPO/scripts/setup/fetch_phase7_data.py" --repo "$REPO" --comfy "$COMFY" --master-only
else "$COMFY/venv/bin/python" "$REPO/scripts/setup/fetch_phase7_data.py" --repo "$REPO" --comfy "$COMFY"; fi

step "6 Playwright"
[ -x /workspace/pw-venv/bin/python ] || { python3 -m venv /workspace/pw-venv && /workspace/pw-venv/bin/pip install -q playwright==1.49.1 && /workspace/pw-venv/bin/playwright install --with-deps chromium; }
/workspace/pw-venv/bin/python -c "import playwright; print('playwright ok')"

step "7 start ComfyUI (offline, Fix F1)"
COMFY=$COMFY PORT=8388 LOG=$LOG bash "$REPO/scripts/setup/start_comfyui.sh"

step "8 preflight (no queue)"
"$COMFY/venv/bin/python" "$REPO/scripts/eval/preflight_phase7.py" --repo "$REPO" --port 8388 --evidence "$LOG/preflight" --mode "$MODE"
echo "RESTORE_PHASE7_DONE -> run: bash $REPO/scripts/eval/run_phase7_bench.sh"
