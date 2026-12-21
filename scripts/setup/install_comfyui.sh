#!/usr/bin/env bash
# Install ComfyUI and the custom node packs pinned in configs/comfyui.lock.tsv.
# Installs CODE ONLY. It never downloads model weights.
#
# Usage: scripts/setup/install_comfyui.sh --dir /workspace/ComfyUI [--phases 2,3,5] [--cpu] [--all]
#   --phases  comma list. Installs packs whose "phases" column matches, or "all"
#   --all     install every pack (used for the Phase 1 load test of all six workflows)
#   --cpu     sandbox dry-run (same pinned wheels, ComfyUI then started with --cpu)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
LOCK="$HERE/configs/comfyui.lock.tsv"
DIR=""; PHASES=""; CPU=0; ALL=0
while [ $# -gt 0 ]; do case "$1" in
  --dir) DIR="$2"; shift 2;; --phases) PHASES="$2"; shift 2;;
  --cpu) CPU=1; shift;; --all) ALL=1; shift;; *) echo "unknown arg $1"; exit 2;; esac; done
[ -n "$DIR" ] || { echo "--dir required"; exit 2; }

fetch_pinned() {  # url commit dest
  local url="$1" commit="$2" dest="$3"
  if [ ! -d "$dest/.git" ]; then git init -q "$dest"; git -C "$dest" remote add origin "$url"; fi
  GIT_TERMINAL_PROMPT=0 git -C "$dest" fetch -q --depth 1 origin "$commit"
  git -C "$dest" -c advice.detachedHead=false checkout -q FETCH_HEAD
  local got; got="$(git -C "$dest" rev-parse HEAD)"
  [ "$got" = "$commit" ] || { echo "PIN MISMATCH $dest: $got != $commit"; exit 1; }
  echo "ok  $(basename "$dest") @ ${commit:0:7}"
}

wanted() {  # phases-column
  [ "$ALL" = 1 ] && return 0; [ "$1" = all ] && return 0
  local p; for p in ${PHASES//,/ }; do [[ ",$1," == *",$p,"* ]] && return 0; done; return 1
}

COMFY_LINE="$(grep -P '^ComfyUI\t' "$LOCK")"
fetch_pinned "$(cut -f2 <<<"$COMFY_LINE")" "$(cut -f3 <<<"$COMFY_LINE")" "$DIR"

PY="${PYTHON:-python3}"
[ -d "$DIR/venv" ] || "$PY" -m venv "$DIR/venv"
VPIP="$DIR/venv/bin/pip"
"$VPIP" install -q --upgrade pip
# Torch pinned to the release current when ComfyUI v0.28.2 shipped (torch 2.13.0, 2026-07-08).
# PyPI Linux wheels of torch 2.13.0 are CUDA 13.0 builds, matching ComfyUI v0.28.2's README
# ("--extra-index-url https://download.pytorch.org/whl/cu130"). Ada (sm_89) is supported; needs NVIDIA driver >= 580.
# torchaudio stopped at 2.11.x (requires torch>=2.11).
TORCH_PINS="torch==2.13.0 torchvision==0.28.0 torchaudio==2.11.1"
if [ "$CPU" = 1 ]; then
  "$VPIP" install -q $TORCH_PINS        # CUDA libs install but are unused; ComfyUI runs with --cpu
else
  "$VPIP" install -q $TORCH_PINS --extra-index-url https://download.pytorch.org/whl/cu130
fi
"$VPIP" install -q -r "$DIR/requirements.txt" $TORCH_PINS   # keep torch pins when resolving

mkdir -p "$DIR/custom_nodes"
while IFS=$'\t' read -r name url commit phases note; do
  [[ -z "$name" || "$name" == \#* || "$name" == ComfyUI ]] && continue
  wanted "$phases" || continue
  fetch_pinned "$url" "$commit" "$DIR/custom_nodes/$name"
  if [ -f "$DIR/custom_nodes/$name/requirements.txt" ]; then
    "$VPIP" install -q -r "$DIR/custom_nodes/$name/requirements.txt" $TORCH_PINS || echo "WARN requirements failed for $name"
  fi
done < "$LOCK"

# Flux2Klein-Enhancer comes from a fork: verify content is byte-identical to the pinned original commit.
F2K="$DIR/custom_nodes/ComfyUI-Flux2Klein-Enhancer"
if [ -d "$F2K" ]; then
  t="$(git -C "$F2K" rev-parse HEAD^{tree})"
  [ "$t" = 9a0238ad57594aaee69e4b28924906f3c16a6bb8 ] || { echo "Flux2Klein tree mismatch: $t"; exit 1; }
  echo "ok  Flux2Klein-Enhancer tree verified"
fi

"$HERE/scripts/setup/record_versions.sh" "$DIR"
