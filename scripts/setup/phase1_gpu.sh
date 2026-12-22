#!/usr/bin/env bash
# Phase 1 on the rented GPU box: isolated Python 3.13 env + pinned ComfyUI + gates G1-G8.
# CODE ONLY. Never downloads model weights (HF_HUB_OFFLINE=1, no model fetches) and never
# queues a prompt. Leaves the template's preinstalled ComfyUI / venv untouched.
#
# Usage (from a clone of this repo):  bash scripts/setup/phase1_gpu.sh [/workspace/acfs-env]
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
BASE="${1:-/workspace/acfs-env}"          # everything we install lives here
COMFY="$BASE/ComfyUI"
PORT="${ACFS_PORT:-}"                      # empty = pick the first free port from 8388 up
# (8288 was a bad default: on Vast.ai templates Caddy already listens on 8188/8288 and
#  fronts the template's own ComfyUI, so a busy port silently pointed the checks at it)
port_busy() { ss -ltn "( sport = :$1 )" 2>/dev/null | grep -q LISTEN; }
if [ -z "$PORT" ]; then for p in $(seq 8388 8399); do port_busy "$p" || { PORT=$p; break; }; done; fi
[ -n "$PORT" ] || { echo "no free port in 8388-8399"; exit 1; }
EV="$REPO/benchmarks/phase1-gpu"           # evidence folder (committed to git)
mkdir -p "$EV" "$BASE"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
exec > >(tee "$EV/phase1_gpu.log") 2>&1
RESULT="$EV/gates.md"; : > "$RESULT"
gate() { echo "| $1 | $2 | $3 |" >> "$RESULT"; echo "GATE $1: $2 - $3"; }

echo "== host"; date -u; uname -a; cat /etc/os-release | head -3
nproc; free -g | head -2; df -h / /workspace 2>/dev/null | sort -u
{ echo "## Host"; echo '```'; nvidia-smi; echo; free -g; df -h / /workspace 2>/dev/null; echo '```'; } > "$EV/host.md"

# --- G0 driver (>= 580 needed for CUDA 13.0 wheels)
DRV="$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)"
GPU="$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1)"
if [ "${DRV%%.*}" -ge 580 ]; then gate G0 PASS "driver $DRV, $GPU"; else gate G0 FAIL "driver $DRV < 580 ($GPU)"; fi

# --- preinstalled environment snapshot (to prove we leave it alone)
{ echo "## Preinstalled environment (before)"; ls -la /workspace 2>/dev/null; which -a python python3 2>/dev/null; python3 --version;
  for d in /opt/workspace-internal/ComfyUI /workspace/ComfyUI /ComfyUI; do [ -d "$d/.git" ] && echo "$d: $(git -C "$d" rev-parse HEAD 2>/dev/null)"; done; } > "$EV/preinstalled_before.txt" 2>&1

# --- G1 originals unchanged
bash "$REPO/scripts/validation/verify_originals.sh" > "$EV/G1_sha256.txt" 2>&1 && gate G1 PASS "6/6 SHA-256 OK" || gate G1 FAIL "see G1_sha256.txt"

# --- isolated Python 3.13 via uv (standalone build, does not touch system/template Python)
# uv lives in its own venv under $BASE so the template's Python and ~/.local stay untouched
python3 -m venv "$BASE/uv-venv" && "$BASE/uv-venv/bin/pip" install -q uv
UV="$BASE/uv-venv/bin/uv"
export UV_PYTHON_INSTALL_DIR="$BASE/python" UV_CACHE_DIR="$BASE/uv-cache"
"$UV" python install 3.13 >/dev/null
PY313="$("$UV" python find 3.13)"
echo "python 3.13 at $PY313 ($("$PY313" --version))"

# --- G2 pinned install (ComfyUI v0.28.2 + 14 packs + torch 2.13.0 cu130)
PYTHON="$PY313" bash "$REPO/scripts/setup/install_comfyui.sh" --dir "$COMFY" --all > "$EV/install.log" 2>&1
if [ $? -eq 0 ] && [ "$(grep -c '^ok ' "$EV/install.log")" -ge 16 ] && ! grep -q MISMATCH "$EV/install.log"; then
  gate G2 PASS "15 pins exact + Flux2Klein tree verified"; else gate G2 FAIL "see install.log"; fi
bash "$REPO/scripts/setup/record_versions.sh" "$COMFY" > "$EV/versions.md" 2>&1

# --- G3 GPU visible to the isolated env + FP8 kernel sanity (tiny tensors, no models)
"$COMFY/venv/bin/python" - > "$EV/G3_gpu.txt" 2>&1 <<'PY'
import torch, time
print("torch", torch.__version__, "cuda", torch.version.cuda, "available", torch.cuda.is_available())
p = torch.cuda.get_device_properties(0); print("device", p.name, f"{p.total_memory/2**30:.1f} GiB", f"sm_{p.major}{p.minor}")
a = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16); torch.cuda.synchronize(); t=time.time(); (a@a).sum().item(); print("bf16 matmul ok", round(time.time()-t,3), "s")
try:
    x = torch.randn(64, 64, device="cuda").to(torch.float8_e4m3fn); y = torch.randn(64, 64, device="cuda").to(torch.float8_e4m3fn).t()
    s = torch.tensor(1.0, device="cuda"); torch._scaled_mm(x, y, scale_a=s, scale_b=s, out_dtype=torch.bfloat16); print("fp8 _scaled_mm ok")
except Exception as e: print("fp8 _scaled_mm FAILED:", e)
PY
grep -q "available True" "$EV/G3_gpu.txt" && grep -q "sm_89" "$EV/G3_gpu.txt" && grep -q "fp8 _scaled_mm ok" "$EV/G3_gpu.txt" \
  && gate G3 PASS "$(grep device "$EV/G3_gpu.txt"), FP8 ok" || gate G3 FAIL "see G3_gpu.txt"

# --- start isolated ComfyUI (GPU) on $PORT, downloads blocked
port_busy "$PORT" && { gate G4 FAIL "port $PORT already in use before start"; }
cd "$COMFY"
HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0 nohup venv/bin/python main.py --listen 127.0.0.1 --port $PORT --disable-auto-launch > "$EV/comfy_start.log" 2>&1 &
CPID=$!
OURS=0   # ready = OUR process still alive, its log says it serves on $PORT, and /object_info answers 200
for i in $(seq 1 90); do
  kill -0 $CPID 2>/dev/null || break
  grep -q "127.0.0.1:$PORT" "$EV/comfy_start.log" && curl -sf -o /dev/null "http://127.0.0.1:$PORT/object_info" && { OURS=1; break; }
  sleep 4
done
# second proof the server is ours: /system_stats echoes the launching argv, which must carry our --port
curl -sf "http://127.0.0.1:$PORT/system_stats" > "$EV/system_stats.json" 2>/dev/null
grep -Eq "\"--port\", ?\"$PORT\"" "$EV/system_stats.json" 2>/dev/null || OURS=0
echo "isolated ComfyUI on port $PORT, pid $CPID, ours=$OURS"
cd "$REPO"

# --- G4 import failures (only meaningful if our server really started)
NMOD="$(grep -c 'seconds: .*custom_nodes' "$EV/comfy_start.log")"
grep -n "IMPORT FAILED" "$EV/comfy_start.log" > "$EV/G4_import_failed.txt"
if [ "$OURS" != 1 ]; then gate G4 FAIL "isolated ComfyUI did not start on $PORT (see comfy_start.log)"
elif [ -s "$EV/G4_import_failed.txt" ]; then gate G4 FAIL "see G4_import_failed.txt"
elif [ "$NMOD" -lt 15 ]; then gate G4 FAIL "only $NMOD custom-node import lines (expected >= 15)"
else gate G4 PASS "no IMPORT FAILED ($NMOD custom-node import lines, port $PORT)"; fi

# --- G5 node + combo check of all six originals against the live server
"$COMFY/venv/bin/python" scripts/validation/check_workflow_nodes.py --url "http://127.0.0.1:$PORT" workflows/original/*.json > "$EV/G5_nodes.txt" 2>&1
G5RC=$?
NREP="$(grep -c 'missing_nodes=' "$EV/G5_nodes.txt")"   # one summary line per workflow, so 6 when it ran fully
MISS="$(grep -o 'missing_nodes=[0-9]*' "$EV/G5_nodes.txt" | cut -d= -f2 | awk '{s+=$1} END {print s+0}')"
if [ "$OURS" != 1 ]; then gate G5 FAIL "not run against our server"
elif grep -q Traceback "$EV/G5_nodes.txt" || [ "$NREP" != 6 ]; then gate G5 FAIL "check crashed or incomplete ($NREP/6 reports, rc=$G5RC)"
elif [ "$MISS" = 0 ]; then gate G5 PASS "missing_nodes=0 in 6/6 (MISSING_FILE expected, no weights)"
else gate G5 FAIL "missing_nodes=$MISS"; fi

# --- G6 frontend load of each workflow (headless Chromium, screenshots, missing-node dialog check; never queues)
"$COMFY/venv/bin/pip" install -q playwright==1.58.0 >/dev/null 2>&1 && "$COMFY/venv/bin/python" -m playwright install --with-deps chromium > "$EV/playwright_install.log" 2>&1
"$COMFY/venv/bin/python" scripts/validation/frontend_load_check.py --url "http://127.0.0.1:$PORT" --out "$EV/G6_frontend" workflows/original/*.json > "$EV/G6_frontend.txt" 2>&1
[ "$OURS" = 1 ] && grep -q "ALL_LOADED_NO_MISSING" "$EV/G6_frontend.txt" && gate G6 PASS "6/6 loaded in frontend, no missing-node dialog (screenshots)" || gate G6 FAIL "see G6_frontend.txt"

# --- G7 tagger naming
"$COMFY/venv/bin/python" scripts/validation/tagger_filename_dryrun.py > "$EV/G7_tagger_naming.txt" 2>&1 && gate G7 PASS "convention cases pass" || gate G7 FAIL "see G7_tagger_naming.txt"

# --- G8 freeze + no weights downloaded
"$COMFY/venv/bin/pip" freeze > "$EV/pip-freeze.txt"
find "$COMFY/models" -type f \( -name '*.safetensors' -o -name '*.ckpt' -o -name '*.gguf' -o -name '*.pt' -o -name '*.pth' -o -name '*.bin' \) > "$EV/G8_weight_files.txt"
du -sh "$COMFY/models" "$HOME/.cache/huggingface" 2>/dev/null >> "$EV/G8_weight_files.txt"
[ "$(grep -c -E '\.(safetensors|ckpt|gguf|pt|pth|bin)$' "$EV/G8_weight_files.txt")" = 0 ] && gate G8 PASS "pip freeze saved; 0 weight files under models/" || gate G8 FAIL "weight files present, see G8_weight_files.txt"

kill $CPID 2>/dev/null; sleep 2
{ echo "## Preinstalled environment (after)"; ls -la /workspace 2>/dev/null; for d in /opt/workspace-internal/ComfyUI /workspace/ComfyUI /ComfyUI; do [ -d "$d/.git" ] && echo "$d: $(git -C "$d" rev-parse HEAD 2>/dev/null)"; done; } > "$EV/preinstalled_after.txt" 2>&1

sed -i '1i | Gate | Result | Detail |\n|---|---|---|' "$RESULT"
echo; echo "===== SUMMARY ====="; cat "$RESULT"
tar -czf "$BASE/acfs-phase1-evidence.tar.gz" -C "$REPO" benchmarks/phase1-gpu
echo "Evidence archive: $BASE/acfs-phase1-evidence.tar.gz"
