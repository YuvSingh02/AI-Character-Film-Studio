#!/usr/bin/env python3
"""Phase 7B reference comparison sheets: Original reference | Generated A | Generated B (one sheet per reference).
Usage: make_ref_sheets_7b.py --refs DIR_WITH_ref01..ref06.(jpg|png) --images COMFY_OUTPUT/phase7b --out benchmarks/phase7b/run/sheets
Images are only resized for display; originals are untouched."""
import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--refs", required=True); ap.add_argument("--images", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--config", default="configs/phase7b_instagram_prompts.json"); a = ap.parse_args()
cfg = json.load(open(a.config)); FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = ImageFont.truetype(FP, 22) if Path(FP).exists() else ImageFont.load_default()
def find(d, stem):
    hits = [p for p in Path(d).iterdir() if p.stem.lower().startswith(stem.lower()) and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    return hits[0] if hits else None
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28)); im = Image.open(p).convert("RGB"); k = min(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)  # fit, enlarging small display copies
    t.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return t
Path(a.out).mkdir(parents=True, exist_ok=True); miss = []
for r in sorted({i["ref"] for i in cfg["images"]}):
    its = [i for i in cfg["images"] if i["ref"] == r]; ref = find(a.refs, f"ref{r}")
    gens = [find(a.images, f"{i['id']}_s{i['seed']}") for i in its]
    if not ref or not all(gens): miss.append(r); continue
    W, H, L = 640, 820, 44; sh = Image.new("RGB", (3 * W + 20, H + L), (14, 14, 14)); d = ImageDraw.Draw(sh)
    for j, (lab, p) in enumerate([("Original reference", ref)] + [(f"Generated {i['variant']}  s{i['seed']}", g) for i, g in zip(its, gens)]):
        x = j * (W + 10); d.text((x + 8, 10), f"{r} {lab}", fill=(255, 210, 0), font=F); sh.paste(tile(p, W, H), (x, L))
    sh.save(Path(a.out) / f"reference_{r}.jpg", quality=92)
print("REF_SHEETS_OK" if not miss else f"REF_SHEETS_MISSING {miss}", 6 - len(miss)); sys.exit(1 if miss else 0)
