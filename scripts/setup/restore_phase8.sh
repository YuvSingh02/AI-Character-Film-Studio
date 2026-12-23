#!/usr/bin/env bash
# Phase 8A: SOFTWARE-ONLY restore for WAN 2.2 image-to-video preparation.
# Installs the pinned ComfyUI (v0.28.2, configs/comfyui.lock.tsv) + the phase-9 (WAN video) packs only:
# KJNodes (WanVideoNAG), rgthree (Power Lora Loader), RES4LYF (res_2s, beta57, Film Grain), VideoHelperSuite.
# Downloads NO model weights (the owner approves those separately). Never prints HF_TOKEN. Never queues.
# The template ComfyUI in /workspace/ComfyUI is left untouched.
set -euo pipefail
BASE=/workspace/acfs-env; COMFY=$BASE/ComfyUI; REPO=${REPO:-/workspace/acfs}
LOG=$REPO/benchmarks/restore-phase8; mkdir -p "$LOG"
exec > >(tee "$LOG/restore_$(date -u +%Y%m%dT%H%M%SZ).log") 2>&1
step() { echo; echo "== $*"; }
step "0 host"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
DRV=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1); [ "${DRV%%.*}" -ge 580 ] || { echo "driver $DRV < 580"; exit 1; }
df -h /workspace | tail -1; free -g | head -2; nproc
step "1 repo + originals"
[ -d "$REPO/.git" ] || git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git "$REPO"
git -C "$REPO" pull -q --ff-only || true; git -C "$REPO" log --oneline -1 | cat
bash "$REPO/scripts/validation/verify_originals.sh"
step "2 pinned environment, phase-9 (WAN video) packs only"
if [ ! -x "$COMFY/venv/bin/python" ]; then
  python3 -m venv "$BASE/uv-venv" && "$BASE/uv-venv/bin/pip" install -q uv
  export UV_PYTHON_INSTALL_DIR="$BASE/python" UV_CACHE_DIR="$BASE/uv-cache"
  "$BASE/uv-venv/bin/uv" python install 3.13 >/dev/null
  PYTHON="$("$BASE/uv-venv/bin/uv" python find 3.13)" bash "$REPO/scripts/setup/install_comfyui.sh" --dir "$COMFY" --phases 9
fi
"$COMFY/venv/bin/python" -c "import torch;print('torch',torch.__version__,torch.version.cuda,torch.cuda.is_available(),torch.cuda.get_device_name(0))"
"$COMFY/venv/bin/python" -m pip install -q huggingface_hub 2>/dev/null || true
awk -F'\t' '!/^#/ && ($4=="all" || $4 ~ /(^|,)9(,|$)/) {print $1"\t"$3}' "$REPO/configs/comfyui.lock.tsv" | sort -u | while IFS=$'\t' read -r name commit; do
  d="$COMFY/custom_nodes/$name"; [ "$name" = ComfyUI ] && d="$COMFY"
  got=$(git -C "$d" rev-parse HEAD 2>/dev/null || echo missing)
  [ "$got" = "$commit" ] && echo "pin ok  $name" || { echo "PIN MISMATCH $name: $got != $commit"; exit 1; }
done
"$COMFY/venv/bin/python" -m pip freeze > "$LOG/pip_freeze.txt"
step "3 Playwright (real-editor runs)"
[ -x /workspace/pw-venv/bin/python ] || { python3 -m venv /workspace/pw-venv && /workspace/pw-venv/bin/pip install -q playwright==1.49.1 && /workspace/pw-venv/bin/playwright install --with-deps chromium >/dev/null; }
/workspace/pw-venv/bin/python -c "import playwright; print('playwright ok')"
step "4 start ComfyUI (offline, Fix F1) and list node types"
COMFY=$COMFY PORT=8388 LOG=$LOG bash "$REPO/scripts/setup/start_comfyui.sh"
curl -s 127.0.0.1:8388/object_info | "$COMFY/venv/bin/python" -c "import json,sys;d=json.load(sys.stdin);print('node types',len(d));[print(k, k in d) for k in ['WanImageToVideo','WanVideoNAG','KSamplerAdvanced','Film Grain','VHS_VideoCombine','Power Lora Loader (rgthree)','CLIPVisionLoader','CLIPVisionEncode','EmptyHunyuanLatentVideo','LoadImage','ImageScale','CreateVideo','SaveVideo']]" | tee "$LOG/node_check.txt"
echo "RESTORE_PHASE8_SOFTWARE_DONE (no model weights downloaded)"
