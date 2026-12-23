#!/usr/bin/env bash
# Phase 8B FULL restore on a fresh (or existing) GPU box: everything needed to continue video work from Phase 8B.
#   bash scripts/setup/restore_phase8b_full.sh            # restore (skips anything already present + sha-correct)
#   bash scripts/setup/restore_phase8b_full.sh --check    # no downloads: verify what is present, and that every
#                                                         # file to fetch exists on HF with the expected sha256
# Needs: HF_TOKEN (read access to the private repo) in the environment; NVIDIA driver >= 580; ~110 GB free disk.
# Steps: 1 software (restore_phase8.sh: pinned ComfyUI v0.28.2 + WAN packs + Playwright)
#        2 Krea side (restore_phase8b.sh: phase-7 packs, Krea Turbo FP8 + Qwen3-VL TE, LoRA ckpt 1000, master F05)
#        3 WAN 2.2 I2V FP16 + TE + VAE + lightx2v I2V + Instareal (fetch_phase8a_models.py, live sha checks), 65.75 GB
#        4 Phase 8B data: 20 photos, 7 clips, 2 Reels, 7D references (fetch_phase8b_data.py)
#        5 rebuild all working copies and prove they are byte-identical to the committed ones (Krea 20, video 7, 8A 6)
#        6 video start images + real-editor preflight of the 7 video copies (no queue)  -> RESTORE_PHASE8B_FULL_OK
# Never generates, trains or queues anything.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=/workspace/acfs-env/ComfyUI; PY=/venv/main/bin/python; [ -x "$PY" ] || PY=python3
CHECK=0; [ "${1:-}" = --check ] && CHECK=1
LOG=$REPO/benchmarks/restore-phase8b-full; mkdir -p "$LOG"; exec > >(tee "$LOG/restore_$(date -u +%Y%m%dT%H%M%SZ)$( [ $CHECK = 1 ] && echo _check).log") 2>&1
step() { echo; echo "== $*"; }; FAIL=0; fail() { echo "FAIL: $*"; FAIL=1; }
[ -n "${HF_TOKEN:-}" ] || { echo "HF_TOKEN not set"; exit 1; }
step "0 host"; nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader; df -B1G /workspace | tail -1
[ -d "$REPO/.git" ] || git clone -q https://github.com/YuvSingh02/AI-Character-Film-Studio.git "$REPO"
git -C "$REPO" log --oneline -1 | cat; bash "$REPO/scripts/validation/verify_originals.sh" || fail originals
if [ $CHECK = 0 ]; then
  step "1 software"; bash "$REPO/scripts/setup/restore_phase8.sh" | grep -E "pin ok|PIN|RESTORE_PHASE8|node types" || fail software
  step "2 Krea side"; bash "$REPO/scripts/setup/restore_phase8b.sh" | grep -E "OK$|LORA_RESTORE_OK|P7_DATA_OK|missing|RESTORE_PHASE8B_DONE" || fail krea
else
  step "1+2 check: pins, Krea models, LoRA, master"
  awk -F'\t' '!/^#/ && ($4=="all" || $4 ~ /(^|,)(7|9)(,|$)/) {print $1"\t"$3}' "$REPO/configs/comfyui.lock.tsv" | sort -u | while IFS=$'\t' read -r n c; do
    d="$COMFY/custom_nodes/$n"; [ "$n" = ComfyUI ] && d="$COMFY"; g=$(git -C "$d" rev-parse HEAD 2>/dev/null || echo missing)
    [ "$g" = "$c" ] && echo "pin ok  $n" || echo "PIN MISMATCH/ABSENT $n"; done
  (cd "$COMFY/models" 2>/dev/null && sha256sum -c <<'S'
eb4dd8c612cfd10f64f25b057e6e6bbcb5737c94a7372177e456dbf7579502f1  diffusion_models/krea2_turbo_fp8_scaled.safetensors
54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094  text_encoders/qwen3vl_4b_fp8_scaled.safetensors
2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b  vae/wan_2.1_vae.safetensors
S
) || echo "Krea models absent/mismatch (restore would download)"
  grep -q 9ba5854f <(sha256sum "$COMFY/models/loras/krea/Z3lv4F05_krea2_v1_000001000.safetensors" 2>/dev/null) && echo "LoRA ckpt 1000 ok" || echo "LoRA absent (restore would download)"
fi
step "3 WAN models"; if [ $CHECK = 0 ]; then "$PY" "$REPO/scripts/setup/fetch_phase8a_models.py" --sets core_fp16,shared,mick_style_loras --execute | tail -2 | grep -q P8A_MODELS_OK || "$PY" "$REPO/scripts/setup/fetch_phase8a_models.py" --sets core_fp16,shared,mick_style_loras | tail -1
else "$PY" "$REPO/scripts/setup/fetch_phase8a_models.py" --sets core_fp16,shared,mick_style_loras | tail -2; fi
step "4 Phase 8B data"; "$PY" "$REPO/scripts/setup/fetch_phase8b_data.py" --repo "$REPO" --comfy "$COMFY" $( [ $CHECK = 1 ] && echo --check ) | tail -4 | tee /dev/stderr | grep -q P8B_DATA_OK || fail data
step "5 rebuild working copies, byte-identical to GitHub"
T=$(mktemp -d); cd "$REPO"
"$PY" scripts/eval/make_krea_7a_workflows.py --config configs/phase8b_aspen_prompts.json --tag phase8b --out "$T/k" | tail -1
"$PY" scripts/video/make_wan_8a_workflows.py --template workflows/reference/video_wan2_2_14B_i2v.json --config configs/phase8b_video.json --variants B --tag phase8b --image-prefix acfs8b_ --out "$T/v" --precision fp16 | tail -1
"$PY" scripts/video/make_wan_8a_workflows.py --template workflows/reference/video_wan2_2_14B_i2v.json --out "$T/a" --precision fp16 | tail -1
for pair in "k:benchmarks/phase8b/wf:8b_*.json" "v:benchmarks/phase8b/video_wf:8b_*.json" "a:benchmarks/phase8a/wf:8a_*.json"; do
  IFS=: read -r d ref pat <<<"$pair"; n=0; for f in "$T/$d"/$pat; do n=$((n+1)); cmp -s "$f" "$(git -C "$REPO" rev-parse --show-toplevel)/$ref/$(basename "$f")" || fail "differs: $ref/$(basename "$f")"; done; echo "compared $n in $ref"
done
step "6 video start images + editor preflight (no queue)"
if [ $CHECK = 0 ] || ls "$COMFY/output/phase8b/"*.png >/dev/null 2>&1; then
  "$PY" scripts/video/p8b_video_prep.py --select "$("$PY" -c "import json;print(','.join(json.load(open('configs/phase8b_video.json'))['selection']))")" --images "$COMFY/output/phase8b" --out benchmarks/phase8b/video_sources | tail -1
  git -C "$REPO" checkout -- configs/phase8b_video.json 2>/dev/null || true
  "$PY" - <<'PY' || fail "video start images differ from the run"
import json, hashlib, sys
want = {"S01_01a": "dc4ffe2af7b6cb4efc3839a8495b8885f5e1fc22f0a1cee0c79cf55c757d106a", "S02_02a": "b9e512393029675ecf0916164bef15cc09b359541da61a2492a95e7d5b4522a8",
        "S03_03d": "6fe7de7ea21d944b9efc9baf532fc65a0a14a3cb855b2a86cddee80633196cb9", "S04_04c": "e013b83a21f245bc49554c1be0019ba0114a0aad90604c8c4af659b90f64fd17",
        "S05_05a": "08365876bb14fb41e787b89e840465ae228a8a9edabf7f69028fb69af630ee96", "S06_06c": "acc162dedaf5fa8ac330ef37bbd043d1f15312f610843999c44bb967775da125",
        "S07_07a": "37e8f08e229679fe8bee4636172d5268d8223a4cf4baced37db11be040c50be5"}
bad = [k for k, s in want.items() if hashlib.sha256(open(f"benchmarks/phase8b/video_sources/{k}_start_720x1280.png", "rb").read()).hexdigest() != s]
print("video start images identical to the 8B run:", not bad, bad); sys.exit(1 if bad else 0)
PY
  curl -sf 127.0.0.1:8388/system_stats >/dev/null || COMFY=$COMFY PORT=8388 LOG=$LOG bash scripts/setup/start_comfyui.sh
  "$PY" scripts/video/p8_preflight.py --phase phase8b --image-prefix acfs8b_ | tail -1 | grep -q P8_PREFLIGHT_OK || { [ $CHECK = 1 ] && echo "preflight not clean (expected in --check if models are absent)" || fail preflight; }
else echo "skipped (no photos locally in --check mode)"; fi
echo; [ $FAIL = 0 ] && echo "RESTORE_PHASE8B_FULL_OK$( [ $CHECK = 1 ] && echo ' (check mode)')" || { echo RESTORE_PHASE8B_FULL_PROBLEMS; exit 1; }
