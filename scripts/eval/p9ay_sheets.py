#!/usr/bin/env python3
"""Phase 9A extended-2 sheets. Columns: B8 (baseline, phase9a_ext) | Elusarca 0.6 | 0.8 | 1.0 (all 8 steps) | Elusarca 1.0 at 10 steps (phase9a_ext, reference).
  shots/S<n>.jpg  rows = seed 1 / seed 2      faces/S<n>.jpg  F05 master + 5 face crops, rows = seeds
  stats.json  per image: face_hf (face-crop Laplacian variance = texture), grain (std of image minus 3x3 median, whole image,
              = fine pixel noise), sat, lum, seconds. Aids only; the verdict is by eye."""
import argparse, json
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--out", required=True)
a = ap.parse_args(); R, C, O = Path(a.repo), Path(a.comfy), Path(a.out); [(O / d).mkdir(parents=True, exist_ok=True) for d in ("shots", "faces")]
M1 = json.load(open(R / "benchmarks/phase9a_ext/run/metadata.json")); M2 = json.load(open(R / "benchmarks/phase9a_ext2/run/metadata.json"))
meta = {m["id"]: m for m in M1["images"] + M2["images"]}; mface = M2.get("master_face") or M1.get("master_face")
rp = lambda p: None if not p else (Path(p) if Path(p).is_absolute() else C / "output" / p)
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()
def fit(p, w, h):
    t = Image.new("RGB", (w, h), (20, 20, 20))
    if p and Path(p).exists(): im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else: ImageDraw.Draw(t).text((8, h // 2), "missing / no face", fill=(255, 90, 90), font=F(18))
    return t
def lab(t, s):
    d = ImageDraw.Draw(t); d.rectangle((0, 0, t.width, 26), fill=(0, 0, 0)); d.text((6, 4), s, fill=(255, 220, 0), font=F(16)); return t
COLS = [("B8", "B8 (baseline)"), ("E06s8", "Elusarca 0.6"), ("E08s8", "Elusarca 0.8"), ("E10s8", "Elusarca 1.0"), ("E10", "E1.0 @10 steps (ref)")]
def st(i):
    m = meta.get(i, {}); s = {"seconds": m.get("seconds")}; f, im = rp(m.get("face")), rp(m.get("image"))
    if f and f.exists():
        g = cv2.cvtColor(cv2.resize(cv2.imread(str(f)), (512, 512), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); s["face_hf"] = round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 1)
    if im and im.exists():
        b = cv2.imread(str(im)); hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); s["sat"] = round(float(hsv[..., 1].mean()), 1); s["lum"] = round(float(hsv[..., 2].mean()), 1)
        g = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY); s["grain"] = round(float(cv2.absdiff(g, cv2.medianBlur(g, 3)).astype(np.float32).std()), 2)
    return s
stats = {}
for shot in (1, 2, 5, 8):
    ar = "9:16" if shot == 8 else "4:5"; tw, th = (360, 640) if ar == "9:16" else (400, 500); fs = 300
    sh = Image.new("RGB", (5 * tw, 2 * th), (10, 10, 10)); fa = Image.new("RGB", (6 * fs, 2 * fs), (10, 10, 10))
    for r, k in enumerate((1, 2)):
        fa.paste(lab(fit(rp(mface), fs, fs), "F05 master"), (0, r * fs))
        for c, (arm, name) in enumerate(COLS):
            i = f"{arm}_S{shot}_{k}"; stats[i] = st(i); m = meta.get(i, {})
            sh.paste(lab(fit(rp(m.get("image")), tw, th), f"{name} s{91000 + 10 * shot + k}"), (c * tw, r * th))
            fa.paste(lab(fit(rp(m.get("face")), fs, fs), f"{name.split(' (')[0]} hf {stats[i].get('face_hf')}"), ((c + 1) * fs, r * fs))
    sh.save(O / "shots" / f"S{shot}.jpg", quality=92); fa.save(O / "faces" / f"S{shot}.jpg", quality=92)
mean = {}
for arm, _ in COLS:
    v = [stats[f"{arm}_S{s}_{k}"] for s in (1, 2, 5, 8) for k in (1, 2)]
    mean[arm] = {q: round(sum(x[q] for x in v if x.get(q) is not None) / max(1, sum(1 for x in v if x.get(q) is not None)), 2) for q in ("face_hf", "grain", "sat", "lum", "seconds")}
json.dump({"per_image": stats, "per_arm_mean": mean}, open(O / "stats.json", "w"), indent=1); print(json.dumps(mean))
print("P9AY_SHEETS_OK", sum(1 for v in stats.values() if v.get("seconds") is not None), "of", len(stats))
