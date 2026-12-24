#!/usr/bin/env python3
"""Phase 9A comparison sheets (images are never modified). Uses p7a_post.py metadata.json (image + face crop paths).
  shots/S<n>.jpg     one per shot: rows = seed 1 / seed 2, columns = arms A | A8 | B | C, all at the same height
  faces/S<n>.jpg     face crops of the same 8 images at the same size, F05 master face first (identity + skin)
  contact_sheet.jpg  all 64, numbered, rows = arms
  stats.json         per image: time, size, face-crop high-frequency energy (Laplacian variance on the grey face crop,
                     resized to 512 px) and mean saturation - aids only, verdicts are by eye"""
import argparse, json
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--ev", required=True); ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--out", required=True); a = ap.parse_args()
R, C, E, O = map(Path, (a.repo, a.comfy, a.ev, a.out)); [(O / d).mkdir(parents=True, exist_ok=True) for d in ("shots", "faces")]
cfg = json.load(open(R / "configs/phase9a_benchmark_prompts.json")); MD = json.load(open(E / "metadata.json")); meta = {m["id"]: m for m in MD["images"]}
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()
rp = lambda p: None if not p else (Path(p) if Path(p).is_absolute() else C / "output" / p)
ARMS = ["A", "A8", "B", "C"]
def fit(p, w, h):
    t = Image.new("RGB", (w, h), (20, 20, 20))
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else: ImageDraw.Draw(t).text((8, h // 2), "missing / no face", fill=(255, 90, 90), font=F(18))
    return t
def lab(t, s):
    d = ImageDraw.Draw(t); d.rectangle((0, 0, t.width, 26), fill=(0, 0, 0)); d.text((6, 4), s, fill=(255, 220, 0), font=F(17)); return t
stats = {}
for it in cfg["images"]:
    m = meta.get(it["id"], {}); f = rp(m.get("face")); s = {}
    if f and f.exists():
        g = cv2.cvtColor(cv2.resize(cv2.imread(str(f)), (512, 512), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); s["face_hf_laplacian_var"] = round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 1)
    i = rp(m.get("image"))
    if i and i.exists():
        hsv = cv2.cvtColor(cv2.imread(str(i)), cv2.COLOR_BGR2HSV); s["mean_saturation"] = round(float(hsv[..., 1].mean()), 1)
    stats[it["id"]] = dict(arm=it["arm"], shot=it["shot"], seed=it["seed"], size=f"{it['width']}x{it['height']}", seconds=m.get("seconds"), **s)
json.dump(stats, open(O / "stats.json", "w"), indent=1)
by = {(i["arm"], i["shot"], i["seed"] % 10): i for i in cfg["images"]}
mface = rp(MD.get("master_face"))
for shot in range(1, 9):
    ar = by[("A", shot, 1)]["aspect"]; tw, th = (360, 640) if ar == "9:16" else (400, 500)
    sh = Image.new("RGB", (4 * tw, 2 * th), (10, 10, 10)); fs = 320; fa = Image.new("RGB", (5 * fs, 2 * fs), (10, 10, 10))
    for r, k in enumerate((1, 2)):
        fa.paste(lab(fit(mface, fs, fs), "F05 master"), (0, r * fs))
        for c, arm in enumerate(ARMS):
            it = by[(arm, shot, k)]; m = meta.get(it["id"], {})
            sh.paste(lab(fit(rp(m.get("image")), tw, th), f"{arm}  s{it['seed']}  {it['width']}x{it['height']}"), (c * tw, r * th))
            hf = stats[it["id"]].get("face_hf_laplacian_var"); fa.paste(lab(fit(rp(m.get("face")), fs, fs), f"{arm} s{it['seed']} hf {hf}"), ((c + 1) * fs, r * fs))
    sh.save(O / "shots" / f"S{shot}.jpg", quality=92); fa.save(O / "faces" / f"S{shot}.jpg", quality=92)
tw, th = 180, 240; cs = Image.new("RGB", (16 * tw, 4 * th), (10, 10, 10))
for r, arm in enumerate(ARMS):
    for c, it in enumerate([i for i in cfg["images"] if i["arm"] == arm]):
        cs.paste(lab(fit(rp(meta.get(it["id"], {}).get("image")), tw, th), f"{r * 16 + c + 1}. {it['id']}"), (c * tw, r * th))
cs.save(O / "contact_sheet.jpg", quality=90)
print("P9A_SHEETS_OK", len(meta), "of", len(cfg["images"]))
