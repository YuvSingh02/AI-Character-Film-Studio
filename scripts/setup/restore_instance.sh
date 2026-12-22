#!/usr/bin/env bash
# Restore the AI Character & Film Studio working state on a FRESH GPU instance.
#
# Rebuilds exactly what the destroyed instance had:
#   1. this repo (GitHub)                          -> /workspace/acfs
#   2. isolated Python 3.13 + ComfyUI v0.28.2 (306af3a) + 15 node packs at the commits in configs/comfyui.lock.tsv
#      + torch 2.13.0 cu130  (scripts/setup/install_comfyui.sh, the same installer as Phase 1)
#   3. optional exact package lock: the instance's `uv pip freeze` from the private backup (env/comfyui_venv_pip_freeze.txt)
#   4. the 7 model files, each checked against the SHA-256 recorded at first download
#      (FLUX.2-klein-9b-fp8 is gated: the HF account must have accepted the FLUX Non-Commercial licence)
#   5. the private data backup (generated images, master, anchors, masks, editor settings, evidence)
#      restored to ComfyUI output/ input/ user/ and the repo, then every file re-hashed against MANIFEST.sha256.json
#   6. Playwright 1.49.1 + Chromium headless shell in its own venv (for editor-driven runs)
#   7. starts ComfyUI on a free port >= 8388 and checks /system_stats
#
# Never prints HF_TOKEN. Never starts generation or training.
#
# Usage on the new instance:
#   export HF_TOKEN=...   (a token that can read the private repo and the gated FLUX repo; set it yourself)
#   git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs
#   bash /workspace/acfs/scripts/setup/restore_instance.sh [--exact-lock] [--skip-models] [--skip-data]
set -euo pipefail
BASE=/workspace/acfs-env; COMFY=$BASE/ComfyUI; REPO=/workspace/acfs
PRIV=yuvraj1205/ai-character-film-studio-private
PREFIX=${PREFIX:-backup/instance-2026-12-22-final}   # older: backup/instance-2026-12-22-blackwell, backup/instance-2026-12-21 (+ -supplement)
EXACT=0; MODELS=1; DATA=1
while [ $# -gt 0 ]; do case "$1" in
  --exact-lock) EXACT=1;; --skip-models) MODELS=0;; --skip-data) DATA=0;; *) echo "unknown arg $1"; exit 2;; esac; shift; done
[ -n "${HF_TOKEN:-}" ] || { echo "Set HF_TOKEN first (never commit it)."; exit 2; }
LOG=$REPO/benchmarks/restore; mkdir -p "$LOG"
exec > >(tee "$LOG/restore_$(date -u +%Y%m%dT%H%M%SZ).log") 2>&1
step() { echo; echo "== $*"; }

step "0 host"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
DRV=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
[ "${DRV%%.*}" -ge 580 ] || { echo "driver $DRV < 580: CUDA 13.0 wheels need >= 580"; exit 1; }
df -h /workspace | tail -1   # needs >= ~60 GB free (35 GB models + env + data)

step "1 repo"
[ -d "$REPO/.git" ] || git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git "$REPO"
git -C "$REPO" pull -q; git -C "$REPO" log --oneline -1
bash "$REPO/scripts/validation/verify_originals.sh"

step "2 pinned environment (Phase 1 installer)"
if [ ! -x "$COMFY/venv/bin/python" ]; then
  python3 -m venv "$BASE/uv-venv" && "$BASE/uv-venv/bin/pip" install -q uv
  export UV_PYTHON_INSTALL_DIR="$BASE/python" UV_CACHE_DIR="$BASE/uv-cache"
  "$BASE/uv-venv/bin/uv" python install 3.13 >/dev/null
  PYTHON="$("$BASE/uv-venv/bin/uv" python find 3.13)" bash "$REPO/scripts/setup/install_comfyui.sh" --dir "$COMFY" --all
fi
"$COMFY/venv/bin/python" -c "import torch;print('torch',torch.__version__,torch.version.cuda,torch.cuda.is_available())"
"$COMFY/venv/bin/python" -m pip install -q huggingface_hub 2>/dev/null || "$BASE/uv-venv/bin/uv" pip install -q --python "$COMFY/venv/bin/python" huggingface_hub
HFPY="$COMFY/venv/bin/python"

step "3 exact package lock (optional)"
"$HFPY" - <<PY
from huggingface_hub import hf_hub_download
import os, shutil
for f in ["comfyui_venv_pip_freeze.txt","versions.txt","custom_nodes_commits.tsv","models_present.tsv"]:
    p = hf_hub_download("$PRIV", "$PREFIX/env/"+f, token=os.environ["HF_TOKEN"])
    shutil.copy(p, "$LOG/backup_"+f)
print("env snapshot fetched")
PY
cat "$LOG/backup_versions.txt"
# node commits must equal the lock file
while IFS=$'\t' read -r name commit url; do
  got=$(git -C "$COMFY/custom_nodes/$name" rev-parse HEAD 2>/dev/null || echo missing)
  [ "$got" = "$commit" ] && echo "node ok  $name" || { echo "NODE MISMATCH $name: $got != $commit"; exit 1; }
done < "$LOG/backup_custom_nodes_commits.tsv"
if [ "$EXACT" = 1 ]; then
  grep -vE '^(-e |torch==|torchvision==|torchaudio==)' "$LOG/backup_comfyui_venv_pip_freeze.txt" > "$LOG/lock_no_torch.txt"
  "$BASE/uv-venv/bin/uv" pip install --python "$COMFY/venv/bin/python" -r "$LOG/lock_no_torch.txt"
  "$BASE/uv-venv/bin/uv" pip freeze --python "$COMFY/venv/bin/python" > "$LOG/freeze_after.txt"
  diff <(sort "$LOG/backup_comfyui_venv_pip_freeze.txt" | grep -v '^-e ') <(sort "$LOG/freeze_after.txt" | grep -v '^-e ') && echo "package lock: identical" || echo "package lock: differences listed above"
fi

step "4 models (SHA-256 from first download)"
if [ "$MODELS" = 1 ]; then
  bash "$REPO/scripts/setup/download_phase2.sh" "$COMFY"
  "$HFPY" "$REPO/scripts/setup/download_models.py" "$REPO/configs/models_phase3.tsv" --comfy "$COMFY" --report "$LOG/models_phase3.md"
  # download_phase2.sh writes its evidence into benchmarks/phase2-downloads/; keep THIS instance's copy under $LOG
  # and put the committed (original-instance) evidence back, so step 5 restores the old box's files unchanged
  mkdir -p "$LOG/phase2-downloads" && cp -a "$REPO/benchmarks/phase2-downloads/." "$LOG/phase2-downloads/"
  git -C "$REPO" checkout -- benchmarks/phase2-downloads
  git -C "$REPO" clean -fq -- benchmarks/phase2-downloads
fi
cat > "$LOG/models.sha256" <<'EOF'
eb4dd8c612cfd10f64f25b057e6e6bbcb5737c94a7372177e456dbf7579502f1  diffusion_models/krea2_turbo_fp8_scaled.safetensors
54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094  text_encoders/qwen3vl_4b_fp8_scaled.safetensors
2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b  vae/wan_2.1_vae.safetensors
865ba09f5b4c3cbd3468a4bd3acb9fcb2f8740c54317482f0bcd4ed1d3655cee  diffusion_models/flux-2-klein-9b-fp8.safetensors
abad16806e0cbabc54e0325d6565847443fe396d5f0be38bb3cd3fe75a1201d6  text_encoders/qwen_3_8b_fp8mixed.safetensors
d64f3a68e1cc4f9f4e29b6e0da38a0204fe9a49f2d4053f0ec1fa1ca02f9c4b5  vae/flux2-vae.safetensors
61db2017ce420b97bd5ef11984e5a894c90003a6bbf0dc9473f8d7b9ebb3ff93  loras/Flux2-Klein-9B-consistency-V2.safetensors
EOF
(cd "$COMFY/models" && sha256sum -c "$LOG/models.sha256")

step "5 private data backup -> output/ input/ user/ repo, verified"
if [ "$DATA" = 1 ]; then
  "$HFPY" - <<PY
import hashlib, json, os, shutil
from pathlib import Path
from huggingface_hub import snapshot_download
d = Path(snapshot_download("$PRIV", allow_patterns=["$PREFIX/*"], local_dir="/workspace/restore_dl", token=os.environ["HF_TOKEN"])) / "$PREFIX"
man = json.loads((d / "MANIFEST.sha256.json").read_text())
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
STALE = {"workspace_logs/backup_run.log"}  # backup's own log, hashed while still being written (benchmarks/backup/README.md)
bad = [r for r, v in man.items() if r not in STALE and (not (d / r).exists() or sha(d / r) != v["sha256"])]
print("downloaded", len(man), "files; bad:", len(bad))
assert not bad, bad[:20]
dest = {"comfyui/output": "$COMFY/output", "comfyui/input": "$COMFY/input", "comfyui/user": "$COMFY/user",
        "repo_untracked": "$REPO", "workspace_logs": "/workspace"}
n = 0
for rel in man:
    for k, root in dest.items():
        if rel.startswith(k + "/"):
            t = Path(root) / rel[len(k) + 1:]; t.parent.mkdir(parents=True, exist_ok=True)
            if t.exists() and rel not in STALE and sha(t) != man[rel]["sha256"]:
                # a file this restore generated collides with a backed-up one: keep ours under benchmarks/restore/collisions
                c = Path("$LOG") / "collisions" / rel; c.parent.mkdir(parents=True, exist_ok=True); shutil.move(t, c)
                print("collision kept as", c)
            if not t.exists(): shutil.copy2(d / rel, t)
            assert rel in STALE or sha(t) == man[rel]["sha256"], ("restored file differs", t)
            n += 1
print("RESTORED_AND_VERIFIED", n)
PY
fi

step "6 Playwright (editor-driven runs)"
[ -x /workspace/pw-venv/bin/python ] || { python3 -m venv /workspace/pw-venv && /workspace/pw-venv/bin/pip install -q playwright==1.49.1 && /workspace/pw-venv/bin/playwright install --with-deps chromium; }
/workspace/pw-venv/bin/python -c "import playwright; print('playwright ok')"

step "7 start ComfyUI (no generation)"
for p in $(seq 8388 8399); do ss -ltn "( sport = :$p )" | grep -q LISTEN || { PORT=$p; break; }; done
cd "$COMFY" && HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0 nohup venv/bin/python main.py --listen 127.0.0.1 --port "$PORT" --disable-auto-launch > "$LOG/comfy_start.log" 2>&1 &
for i in $(seq 1 60); do curl -sf "127.0.0.1:$PORT/system_stats" >/dev/null && break; sleep 2; done
curl -s "127.0.0.1:$PORT/system_stats" | head -c 300; echo
echo "RESTORE_DONE port=$PORT  -> next: docs/RESUME.md"
