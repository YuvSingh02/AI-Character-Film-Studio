#!/usr/bin/env bash
# Install Ostris AI Toolkit pinned at 5686b55 in its own venv (ComfyUI is untouched),
# following the official README "Manual installation" (torch 2.13.0 cu130, then requirements.txt),
# plus the UI (npm). Records versions to $EV. No model downloads here.
set -euo pipefail
PIN=5686b55461cec35efbb7a7cec601df99f327076e
ROOT=/workspace/acfs-env/ai-toolkit
EV=${EV:-/workspace/acfs/benchmarks/phase6-train/install}
UV=/workspace/acfs-env/uv-venv/bin/uv
mkdir -p "$EV"
if [ ! -d "$ROOT/.git" ]; then git clone -q https://github.com/ostris/ai-toolkit.git "$ROOT"; fi
cd "$ROOT"
git fetch -q origin "$PIN" 2>/dev/null || git fetch -q origin
git checkout -q "$PIN"
test "$(git rev-parse HEAD)" = "$PIN"
git submodule update --init --recursive -q || true
[ -x venv/bin/python ] || "$UV" venv -q --python 3.12 venv
"$UV" pip install -q --python venv/bin/python torch==2.13.0 torchvision==0.28.0 torchaudio==2.11.0 --index-url https://download.pytorch.org/whl/cu130
"$UV" pip install -q --python venv/bin/python -r requirements.txt
venv/bin/python - <<'PY' > "$EV/versions.txt"
import torch, transformers, diffusers, huggingface_hub, sys
print("python", sys.version.split()[0]); print("torch", torch.__version__, torch.version.cuda, torch.cuda.get_arch_list())
print("cuda_ok", torch.cuda.is_available(), torch.cuda.get_device_name(0))
print("transformers", transformers.__version__); print("diffusers", diffusers.__version__); print("hf_hub", huggingface_hub.__version__)
try:
    import kernels; print("kernels", kernels.__version__)
except Exception: print("kernels not installed")
PY
"$UV" pip freeze --python venv/bin/python > "$EV/aitk_pip_freeze.txt"
echo "ai-toolkit $(git rev-parse HEAD)" >> "$EV/versions.txt"
cd ui && npm run install_deps > "$EV/npm_install.log" 2>&1 && npm run update_db >> "$EV/npm_install.log" 2>&1 && npm run build >> "$EV/npm_build.log" 2>&1
echo "node $(node -v)" >> "$EV/versions.txt"
echo AITK_INSTALL_OK
