#!/usr/bin/env bash
# Phase 8B video run (owner approved 2026-12-24): the 7 Workflow-B clips + the Reel.
#   run_phase8b_video.sh <sel>   e.g. 01a,02a,03c,04c,05a,06c,07a
# Restarts ComfyUI first (frees the Krea models), rebuilds + preflights the 7 copies, queues them through the real editor,
# logs VRAM, then QC sheets/metrics and the Reel (the 7 clips in scene order, hard cuts, stream copy). No retries.
set -uo pipefail
REPO=${REPO:-/workspace/acfs}; COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; PY=/venv/main/bin/python; CPY=$COMFY/venv/bin/python; PW=/workspace/pw-venv/bin/python
P=$REPO/benchmarks/phase8b; E=$P/video_run; mkdir -p "$E"; cd "$REPO"; SEL=${1:?selection}
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$E/run.log"; }
COMFY=$COMFY PORT=8388 LOG=$E bash scripts/setup/start_comfyui.sh | tee -a "$E/run.log"
"$PY" scripts/video/p8b_video_prep.py --select "$SEL" --images "$COMFY/output/phase8b" --out "$P/video_sources" | tee -a "$E/run.log"
rm -rf "$P/video_wf"; "$PY" scripts/video/make_wan_8a_workflows.py --template workflows/reference/video_wan2_2_14B_i2v.json --config configs/phase8b_video.json --variants B --tag phase8b --image-prefix acfs8b_ --out "$P/video_wf" --precision fp16 | tee -a "$E/run.log"
"$PY" scripts/video/p8_preflight.py --phase phase8b --image-prefix acfs8b_ | tail -1 | tee -a "$E/run.log" | grep -q P8_PREFLIGHT_OK || { say "STOP: preflight"; exit 1; }
(nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu,power.draw --format=csv -l 2 > "$E/vram.csv" 2>&1 &); sleep 1
"$PW" scripts/video/run_ui_video.py --plan "$P/video_wf/plan.json" --evidence "$E" | tee -a "$E/run.log"
pkill -f "nvidia-smi --query-gpu=timestamp" || true
say "peak VRAM MiB: $(awk -F', ' 'NR>1{gsub(/ MiB/,"",$2); if($2+0>m)m=$2+0}END{print m}' "$E/vram.csv")"
curl -s 127.0.0.1:8388/internal/logs/raw > "$E/comfy_internal_log.json" || true
"$CPY" scripts/video/p8b_video_qc.py --results "$E/results.jsonl" --sources "$P/video_sources" --out "$E" | tee -a "$E/run.log"
"$CPY" - "$E/results.jsonl" "$COMFY" "$E/concat.txt" <<'PY'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]; rows.sort(key=lambda r: r["id"])
open(sys.argv[3], "w").write("".join(f"file '{sys.argv[2]}/output/{r['outputs'][0]['subfolder']}/{r['outputs'][0]['filename']}'\n" for r in rows if r["status"] == "success"))
PY
mkdir -p "$P/reel"; ffmpeg -v error -y -f concat -safe 0 -i "$E/concat.txt" -c copy -movflags +faststart "$P/reel/F05_aspen_hot_springs_reel_v1.mp4" && \
  ffprobe -v error -show_entries format=duration,size -of compact "$P/reel/F05_aspen_hot_springs_reel_v1.mp4" | tee -a "$E/run.log"
# v2: drop the first 3 frames of every clip (WAN start-frame exposure pop: frame 0 = the photo, frames 1-2 brighten) and re-encode once
I=(); F=""; n=0; while read -r l; do f=${l#file \'}; f=${f%\'}; I+=(-i "$f"); F="$F[$n:v]trim=start_frame=3,setpts=PTS-STARTPTS[v$n];"; n=$((n+1)); done < "$E/concat.txt"
C=""; for i in $(seq 0 $((n-1))); do C="$C[v$i]"; done
ffmpeg -v error -y "${I[@]}" -filter_complex "$F${C}concat=n=$n:v=1:a=0,format=yuv420p[out]" -map "[out]" -r 16 -c:v libx264 -preset veryfast -crf 8 -movflags +faststart "$P/reel/F05_aspen_hot_springs_reel_v2_trim3.mp4"
say PHASE8B_VIDEO_DONE
