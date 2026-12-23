#!/usr/bin/env python3
"""Phase 8B clip QC (no generation): for each clip in --results (run_ui_video.py results.jsonl) writes
  sheets/<id>_frames.jpg  start image + frames 0,10,...,80 (one row)          sheets/all_clips.jpg  7 rows of the same
  sheets/<id>_f40_1to1.jpg  frame 40 at full resolution (skin / anatomy check)
  metrics.json  per clip: ffprobe facts, sha256, luminance per-frame steps (flicker), mean abs frame difference (motion)
Usage: p8b_video_qc.py --results R.jsonl --sources DIR --out DIR"""
import argparse, hashlib, json, subprocess
from pathlib import Path
import cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--results", required=True); ap.add_argument("--sources", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); a = ap.parse_args(); O = Path(a.out); (O / "sheets").mkdir(parents=True, exist_ok=True)
rows = [json.loads(l) for l in open(a.results) if l.strip()]; M = {}; strips = []
def lab(im, t):
    im = im.copy(); cv2.rectangle(im, (0, 0), (im.shape[1], 22), (0, 0, 0), -1); cv2.putText(im, t, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 220, 255), 1, cv2.LINE_AA); return im
for r in rows:
    o = r["outputs"][0]; p = Path(a.comfy) / "output" / o["subfolder"] / o["filename"]
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
        "stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration,bit_rate,size", "-of", "json", str(p)]))
    w, h = j["streams"][0]["width"], j["streams"][0]["height"]
    F = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]), np.uint8).reshape(-1, h, w, 3)
    g = np.stack([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]).astype(np.float32); lum = g.mean(axis=(1, 2)); st = np.diff(lum)
    md = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    S = cv2.imread(str(Path(a.sources) / f"{r['id']}_start_720x1280.png"))
    M[r["id"]] = dict(file=p.name, sha256=hashlib.sha256(p.read_bytes()).hexdigest(), seconds_generation=r["seconds"], **j["streams"][0], **{"format_" + k: v for k, v in j["format"].items()},
        frames=int(len(F)), first_frame_vs_start_psnr=round(float(cv2.PSNR(F[0], S)), 2),
        lum_step_mean=round(float(np.abs(st).mean()), 3), lum_step_max=round(float(np.abs(st).max()), 3), lum_step_max_at=int(np.abs(st).argmax()),
        lum_first3_steps=[round(float(x), 2) for x in st[:3]], frame_diff_median=round(float(np.median(md)), 2), frame_diff_max=round(float(md.max()), 2), frame_diff_max_at=int(md.argmax()))
    tw, th = 216, 384; tiles = [lab(cv2.resize(S, (tw, th), interpolation=cv2.INTER_AREA), f"{r['id']} start")]
    tiles += [lab(cv2.resize(F[i], (tw, th), interpolation=cv2.INTER_AREA), f"f{i} {i/16:.1f}s") for i in range(0, len(F), 10)]
    strip = np.hstack(tiles); strips.append(strip); cv2.imwrite(str(O / "sheets" / f"{r['id']}_frames.jpg"), strip, [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(str(O / "sheets" / f"{r['id']}_f40_1to1.jpg"), F[min(40, len(F) - 1)], [cv2.IMWRITE_JPEG_QUALITY, 95])
wmax = max(s.shape[1] for s in strips); cv2.imwrite(str(O / "sheets" / "all_clips.jpg"), np.vstack([np.pad(s, ((0, 0), (0, wmax - s.shape[1]), (0, 0))) for s in strips]), [cv2.IMWRITE_JPEG_QUALITY, 90])
json.dump(M, open(O / "metrics.json", "w"), indent=1); print(json.dumps({k: {x: v[x] for x in ("frames", "seconds_generation", "lum_step_max", "lum_first3_steps", "frame_diff_median")} for k, v in M.items()})); print("P8B_VIDEO_QC_OK", len(M))
