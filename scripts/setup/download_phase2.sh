#!/usr/bin/env bash
# Phase 2 weights: exactly the three Krea 2 files from docs/dependency-audit.md (18,638,014,070 bytes).
# Each file is checked against the byte size in the audit AND the SHA-256 that Hugging Face
# publishes for the LFS object (tree API "lfs.oid"). A file that fails either check is renamed
# *.BAD and the script exits non-zero.
#
# Usage: bash scripts/setup/download_phase2.sh [/workspace/acfs-env/ComfyUI]
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
COMFY="${1:-/workspace/acfs-env/ComfyUI}"
EV="$REPO/benchmarks/phase2-downloads"; mkdir -p "$EV"
OUT="$EV/downloads.md"
PY="$COMFY/venv/bin/python"

# hf_repo | path in repo | local dir under models/ | expected bytes (audit)
FILES=(
  "Comfy-Org/Krea-2|diffusion_models/krea2_turbo_fp8_scaled.safetensors|diffusion_models|13141730784"
  "Comfy-Org/Krea-2|text_encoders/qwen3vl_4b_fp8_scaled.safetensors|text_encoders|5242467968"
  "Comfy-Org/Wan-2.2|split_files/vae/wan_2.1_vae.safetensors|vae|253815318"   # HF renamed it from Wan_2.2_ComfyUI_Repackaged (307 redirect, seen 2026-12-21)
)

echo "| File | Bytes | Expected | SHA-256 (HF lfs.oid) | Result | Seconds |" > "$OUT"
echo "|---|---|---|---|---|---|" >> "$OUT"
FAIL=0
for f in "${FILES[@]}"; do
  IFS='|' read -r hf path sub want <<< "$f"
  name="$(basename "$path")"; dest="$COMFY/models/$sub/$name"; mkdir -p "$(dirname "$dest")"
  dir="$(dirname "$path")"
  sha="$(curl -sfL "https://huggingface.co/api/models/$hf/tree/main/$dir" | "$PY" -c "
import json,sys; n=sys.argv[1]
for e in json.load(sys.stdin):
    if e.get('path')==n: print((e.get('lfs') or {}).get('oid','')); break" "$path")"
  [ -n "$sha" ] || { echo "no sha256 from HF for $path"; FAIL=1; continue; }
  t0=$(date +%s)
  if [ -f "$dest" ] && [ "$(stat -c %s "$dest")" = "$want" ]; then
    echo "== $name already present, verifying only"
  else
    echo "== downloading $name ($want bytes)"
    curl -fL --retry 5 --retry-delay 5 -C - -o "$dest.part" "https://huggingface.co/$hf/resolve/main/$path" || { echo "download failed: $name"; FAIL=1; continue; }
    mv "$dest.part" "$dest"
  fi
  got="$(stat -c %s "$dest")"; have="$(sha256sum "$dest" | cut -d' ' -f1)"
  if [ "$got" = "$want" ] && [ "$have" = "$sha" ]; then res=OK; else res=MISMATCH; mv "$dest" "$dest.BAD"; FAIL=1; fi
  echo "| \`$name\` | $got | $want | \`$have\` | $res | $(( $(date +%s) - t0 )) |" >> "$OUT"
  echo "$res $name"
done
du -sh "$COMFY/models" >> "$EV/models_du.txt"
cat "$OUT"
[ $FAIL = 0 ] && echo "PHASE2_DOWNLOADS_OK" || { echo "PHASE2_DOWNLOADS_FAILED"; exit 1; }
