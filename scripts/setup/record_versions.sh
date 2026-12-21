#!/usr/bin/env bash
# Print exact versions + commit hashes of a ComfyUI install (for docs/progress.md).
set -euo pipefail
DIR="$1"; PYV="$DIR/venv/bin/python"
echo "## Environment record $(date -u +%Y-%m-%dT%H:%MZ)"
echo "- OS: $(uname -sr)"
echo "- Python: $($PYV --version 2>&1)"
"$PYV" - <<'PY'
import torch, platform
print(f"- torch: {torch.__version__} (CUDA build {torch.version.cuda})")
print(f"- CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    p = torch.cuda.get_device_properties(0)
    print(f"- GPU: {p.name}, {p.total_memory/2**30:.1f} GiB, sm_{p.major}{p.minor}")
PY
command -v nvidia-smi >/dev/null && echo "- Driver: $(nvidia-smi --query-gpu=driver_version --format=csv,noheader)" || true
echo "- ComfyUI: $(git -C "$DIR" rev-parse HEAD)"
for d in "$DIR"/custom_nodes/*/; do [ -d "$d/.git" ] && echo "- $(basename "$d"): $(git -C "$d" rev-parse HEAD)"; done
