#!/usr/bin/env python3
"""Phase 9A extended sheets. Columns: B (existing baseline image, same prompt/seed/size) | B8 | E10 | E15 | R07 | R10.
  shots/S<n>.jpg  rows = seed 1 / seed 2        faces/S<n>.jpg  F05 master + the 6 face crops, rows = seeds
  stats.json      per image: face-crop high-frequency energy, mean saturation, mean luminance, seconds (aids only)"""
import argparse, json
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--out", required=True)
a = ap.parse_args(); R, C, O = Path(a.repo), Path(a.comfy), Path(a.out); [(O / d).mkdir(parents=True, exist_ok=True) for d in ("shots", "faces")]
cfg = json.load(open(R / "configs/phase9a_ext_prompts.json"))
M0 = json.load(open(R / "benchmarks/phase9a/run/metadata.json")); M1 = json.load(open(R / "benchmarks/phase9a_ext/run/metadata.json"))
meta = {m["id"]: m for m in M0["images"] + M1["images"]}; mface = M1.get("master_face") or M0.get("master_face")
rp = lambda p: None if not p else (Path(p) if Path(p).is_absolute() else C / "output" / p)
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()
def fit(p, w, h):
    t = Image.new("RGB", (w, h), (20, 20, 20))
    if p and Path(p).exists(): im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else: ImageDraw.Draw(t).text((8, h // 2), "missing / no face", fill=(255, 90, 90), font=F(18))
    return t
def lab(t, s):
    d = ImageDraw.Draw(t); d.rectangle((0, 0, t.width, 26), fill=(0, 0, 0)); d.text((6, 4), s, fill=(255, 220, 0), font=F(16)); return t
COLS = [("B", "B (baseline)"), ("B8", "B8  8 steps"), ("E10", "Elusarca 1.0"), ("E15", "Elusarca 1.5"), ("R07", "Realism 0.7"), ("R10", "Realism 1.0")]
stats = {}
def st(i):
    m = meta.get(i, {}); s = {"seconds": m.get("seconds")}; f, im = rp(m.get("face")), rp(m.get("image"))
    if f and f.exists():
        g = cv2.cvtColor(cv2.resize(cv2.imread(str(f)), (512, 512), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); s["face_hf"] = round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 1)
    if im and im.exists():
        hsv = cv2.cvtColor(cv2.imread(str(im)), cv2.COLOR_BGR2HSV); s["sat"] = round(float(hsv[..., 1].mean()), 1); s["lum"] = round(float(hsv[..., 2].mean()), 1)
    return s
for shot in (1, 2, 5, 8):
    ar = "9:16" if shot == 8 else "4:5"; tw, th = (300, 533) if ar == "9:16" else (340, 425); fs = 280
    sh = Image.new("RGB", (6 * tw, 2 * th), (10, 10, 10)); fa = Image.new("RGB", (7 * fs, 2 * fs), (10, 10, 10))
    for r, k in enumerate((1, 2)):
        fa.paste(lab(fit(rp(mface), fs, fs), "F05 master"), (0, r * fs))
        for c, (arm, name) in enumerate(COLS):
            i = f"{arm}_S{shot}_{k}"; stats[i] = st(i); m = meta.get(i, {})
            sh.paste(lab(fit(rp(m.get("image")), tw, th), f"{name} s{91000 + 10 * shot + k}"), (c * tw, r * th))
            fa.paste(lab(fit(rp(m.get("face")), fs, fs), f"{name} hf {stats[i].get('face_hf')}"), ((c + 1) * fs, r * fs))
    sh.save(O / "shots" / f"S{shot}.jpg", quality=92); fa.save(O / "faces" / f"S{shot}.jpg", quality=92)
json.dump(stats, open(O / "stats.json", "w"), indent=1); print("P9AX_SHEETS_OK", sum(1 for v in stats.values() if v.get("seconds") is not None), "of", len(stats))
