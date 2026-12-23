#!/usr/bin/env python3
"""Phase 8A comparison of two clips made from the same start image (no generation).
Reads both mp4s with ffmpeg (rgb24), then writes to --out:
  probe.json            ffprobe facts (codec, size, frames, fps, duration, bitrate, sha256)
  sheet_frames.jpg      start image + frames 0,10,...,80, row A / row B
  sheet_faces.jpg       tracked face crop every 4th frame (21 per row), row A / row B, start-image face first
  sheet_skin_1to1.jpg   full-resolution face crops at frames 0/40/80 (no scaling) A vs B, for skin texture
  frames/<v>_fNN.png    full-res frames 0, 20, 40, 60, 80 (private)
  metrics.json          per clip: face-track NCC vs start face (appearance drift), global luminance flicker,
                        background temporal noise (static corner patch), first-frame match to the start image.
The metrics are aids only; the verdicts come from looking at the sheets and the videos.
Usage: p8_compare.py --start S.png --a A.mp4 --b B.mp4 --out DIR [--face x,y,w,h]"""
import argparse, hashlib, json, subprocess
from pathlib import Path
import cv2, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("--start", required=True); ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
ap.add_argument("--out", required=True); ap.add_argument("--face", default=None); a = ap.parse_args()
O = Path(a.out); (O / "frames").mkdir(parents=True, exist_ok=True)
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
        "stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_read_frames,bit_rate:format=duration,bit_rate,size", "-of", "json", p]))
    return dict(file=Path(p).name, sha256=sha(p), **j["streams"][0], **{"format_" + k: v for k, v in j["format"].items()})
def frames(p, w, h):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
S = cv2.cvtColor(cv2.imread(a.start), cv2.COLOR_BGR2RGB); H, W = S.shape[:2]
P = {"A": probe(a.a), "B": probe(a.b)}; json.dump(P, open(O / "probe.json", "w"), indent=1)
V = {k: frames(p, P[k]["width"], P[k]["height"]) for k, p in (("A", a.a), ("B", a.b))}
for k in V: assert V[k].shape[1:3] == (H, W), (k, V[k].shape, (H, W))
# face box on the start image
if a.face: fx, fy, fw, fh = map(int, a.face.split(","))
else:
    assert hasattr(cv2, "CascadeClassifier"), "this OpenCV build has no Haar cascades (cv2 5.x): pass --face x,y,w,h"
    g = cv2.cvtColor(S, cv2.COLOR_RGB2GRAY); found = []
    for c, flip in (("haarcascade_frontalface_default.xml", 0), ("haarcascade_profileface.xml", 0), ("haarcascade_profileface.xml", 1)):
        cc = cv2.CascadeClassifier(cv2.data.haarcascades + c); gi = cv2.flip(g, 1) if flip else g
        for (x, y, w, h) in cc.detectMultiScale(gi, 1.1, 5, minSize=(80, 80)):
            found.append((w * h, W - x - w if flip else x, y, w, h))
        if found: break
    assert found, "no face found on the start image: pass --face x,y,w,h"
    _, fx, fy, fw, fh = max(found)
pad = int(0.35 * fw); bx, by = max(0, fx - pad), max(0, fy - pad); bw, bh = min(W - bx, fw + 2 * pad), min(H - by, fh + 2 * pad)
gs = lambda im: cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
ref = gs(S)[by:by + bh, bx:bx + bw]
def track(F):
    boxes, ncc = [], []; x, y = bx, by; tpl = ref
    for f in F:
        g = gs(f); r = 60; x0, y0 = max(0, x - r), max(0, y - r); win = g[y0:min(H, y + bh + r), x0:min(W, x + bw + r)]
        m = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, _, _, loc = cv2.minMaxLoc(m)
        x, y = x0 + loc[0], y0 + loc[1]; crop = g[y:y + bh, x:x + bw]; tpl = crop
        boxes.append((x, y)); ncc.append(float(cv2.matchTemplate(crop, ref, cv2.TM_CCOEFF_NORMED)[0, 0]))
    return boxes, ncc
M = {"face_box_start": [bx, by, bw, bh]}; T = {}
for k, F in V.items():
    boxes, ncc = track(F); T[k] = boxes
    lum = F.reshape(len(F), -1, 3).mean(axis=(1, 2)) if False else np.array([gs(f).mean() for f in F])
    cy, cx = (40, 40) if bx > W // 2 else (40, W - 140)  # static-ish top corner away from the face
    pt = np.stack([gs(f)[cy:cy + 100, cx:cx + 100].astype(np.int16) for f in F])
    M[k] = dict(frames=int(len(F)), seconds=round(len(F) / 16, 3),
        first_frame_vs_start_psnr=round(float(cv2.PSNR(F[0], S)), 2),
        face_ncc_vs_start=dict(min=round(min(ncc), 3), mean=round(float(np.mean(ncc)), 3), last=round(ncc[-1], 3), per_frame=[round(v, 3) for v in ncc]),
        face_track_motion_px=round(float(np.hypot(*np.subtract(boxes[-1], boxes[0]))), 1),
        luminance_flicker=dict(mean_abs_step=round(float(np.abs(np.diff(lum)).mean()), 3), max_abs_step=round(float(np.abs(np.diff(lum)).max()), 3)),
        corner_temporal_noise=round(float(np.abs(np.diff(pt, axis=0)).mean()), 3))
json.dump(M, open(O / "metrics.json", "w"), indent=1)
def lab(im, t):
    im = im.copy(); cv2.rectangle(im, (0, 0), (im.shape[1], 26), (0, 0, 0), -1)
    cv2.putText(im, t, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 220, 0), 1, cv2.LINE_AA); return im
idx = list(range(0, 81, 10)); tw, th = 270, 480
rows = []
for k in ("A", "B"):
    tiles = [lab(cv2.resize(S, (tw, th), interpolation=cv2.INTER_AREA), "start image")]
    tiles += [lab(cv2.resize(V[k][i], (tw, th), interpolation=cv2.INTER_AREA), f"{k} f{i} t={i/16:.2f}s") for i in idx if i < len(V[k])]
    rows.append(np.hstack(tiles))
cv2.imwrite(str(O / "sheet_frames.jpg"), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
fs = 150; rows = []
for k in ("A", "B"):
    tiles = [lab(cv2.resize(S[by:by + bh, bx:bx + bw], (fs, fs)), "start")]
    for i in range(0, len(V[k]), 4):
        x, y = T[k][i]; tiles.append(lab(cv2.resize(V[k][i][y:y + bh, x:x + bw], (fs, fs), interpolation=cv2.INTER_AREA), f"{k}{i}"))
    rows.append(np.hstack(tiles))
wmax = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 0), (0, wmax - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(str(O / "sheet_faces.jpg"), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
rows = []
for k in ("A", "B"):
    tiles = [lab(S[by:by + bh, bx:bx + bw], "start 1:1")]
    for i in (0, 40, 80):
        if i < len(V[k]): x, y = T[k][i]; tiles.append(lab(V[k][i][y:y + bh, x:x + bw], f"{k} f{i} 1:1"))
    rows.append(np.hstack(tiles))
cv2.imwrite(str(O / "sheet_skin_1to1.jpg"), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
for k in V:
    for i in (0, 20, 40, 60, 80):
        if i < len(V[k]): cv2.imwrite(str(O / "frames" / f"{k}_f{i:02d}.png"), cv2.cvtColor(V[k][i], cv2.COLOR_RGB2BGR))
print(json.dumps({k: {x: y for x, y in v.items() if x != "face_ncc_vs_start"} | {"face_ncc": {q: v["face_ncc_vs_start"][q] for q in ("min", "mean", "last")}} if isinstance(v, dict) and "frames" in v else v for k, v in M.items()}))
print("P8_COMPARE_OK")
