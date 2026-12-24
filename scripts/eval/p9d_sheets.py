#!/usr/bin/env python3
"""Phase 9D PRIVATE sheets (contain the owner's references; never commit the output):
  compare/NN.jpg : Reference | F05 generated | F05 master, with face crops (generated | master) underneath
  contact.jpg    : all 13 generated images.   Inputs: text + pose metadata.json."""
import argparse, glob, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--refs", default="/workspace/p9b_private/references"); ap.add_argument("--out", required=True); ap.add_argument("--runs", nargs="+", required=True)
a = ap.parse_args(); R, C, O = Path(a.repo), Path(a.comfy), Path(a.out); (O / "compare").mkdir(parents=True, exist_ok=True)
cfg = {i["id"]: i for i in json.load(open(R / "configs/phase9d_prompts.json"))["images"]}; meta = {}
for r in a.runs:
    M = json.load(open(R / r / "metadata.json"))
    for m in M["images"]: meta[m["id"]] = m
rp = lambda p: None if not p else (Path(p) if Path(p).is_absolute() else C / "output" / p)
master = R / "character/approved/master_F05_s2603051.png"; mface = C / "output/phase9b_faces/MASTER_00001_.png"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (24, 24, 24))
    if p and Path(p).exists(): im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else: ImageDraw.Draw(t).text((10, h // 2), "not available", fill=(255, 90, 90), font=F)
    return t
W, H, FW, L = 600, 780, 300, 36; tiles = []
for i in sorted(cfg):
    nn = i.split("_")[1]; m = meta.get(i, {}); ref = (glob.glob(f"{a.refs}/ref{nn}.*") or [None])[0]; img = rp(m.get("image")); mode = cfg[i]["arm"].replace("P9D_", "")
    sh = Image.new("RGB", (3 * (W + 8), L + H + FW + 8), (12, 12, 12)); d = ImageDraw.Draw(sh)
    for k, (lab, p) in enumerate([(f"Reference {nn} (private)", ref), (f"F05 generated {nn}  seed {cfg[i]['seed']}  [{mode}]", img), ("F05 master", master)]):
        d.text((k * (W + 8) + 6, 8), lab, fill=(255, 210, 0), font=F); sh.paste(tile(p, W, H), (k * (W + 8), L))
    sh.paste(tile(rp(m.get("face")), FW, FW), ((W + 8) + (W - FW) // 2, L + H + 8)); sh.paste(tile(mface, FW, FW), (2 * (W + 8) + (W - FW) // 2, L + H + 8))
    sh.save(O / "compare" / f"{nn}.jpg", quality=92); tiles.append((nn, img))
cs = Image.new("RGB", (7 * 300, 2 * 430), (12, 12, 12)); d = ImageDraw.Draw(cs)
for k, (nn, p) in enumerate(tiles): x, y = (k % 7) * 300, (k // 7) * 430; cs.paste(tile(p, 296, 396), (x, y + 30)); d.text((x + 6, y + 4), nn, fill=(255, 210, 0), font=F)
cs.save(O / "contact.jpg", quality=92); print("P9D_SHEETS_OK", len(tiles), "with image:", sum(1 for _, p in tiles if p and Path(p).exists()))
