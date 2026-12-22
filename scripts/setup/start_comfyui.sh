#!/usr/bin/env bash
# (Re)start the pinned ComfyUI exactly as restore_instance.sh does.
# COMFY_ARGS (optional): extra ComfyUI flags, e.g. --lowvram for CPU memory offloading on 16 GB cards (precision unchanged).
# HF_HUB_OFFLINE=1: no node may auto-download weights.
# USE_HUB_KERNELS=0: transformers >=5 otherwise kernelizes models by default when the
#   `kernels` package is installed and tries to fetch kernels-community/* from the Hub,
#   which fails offline (seen with AILab_QwenVL / Qwen3-VL-4B, Phase 5 run1). With 0 the
#   model uses stock PyTorch layers. See docs/phase5_tagger_plan.md "Fix F1".
set -euo pipefail
COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PORT=${PORT:-8388}; LOG=${LOG:-/workspace/acfs/benchmarks/restore}
pkill -f "main.py --listen 127.0.0.1 --port $PORT" || true
for i in $(seq 1 30); do ss -ltn "( sport = :$PORT )" | grep -q LISTEN || break; sleep 1; done
mkdir -p "$LOG"; cd "$COMFY"
HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0 setsid nohup venv/bin/python main.py --listen 127.0.0.1 --port "$PORT" --disable-auto-launch ${COMFY_ARGS:-} > "$LOG/comfy_start_$(date +%H%M%S).log" 2>&1 < /dev/null &
for i in $(seq 1 90); do curl -sf "127.0.0.1:$PORT/system_stats" >/dev/null && { echo COMFY_UP $PORT; exit 0; }; sleep 2; done
echo COMFY_DOWN; exit 1
