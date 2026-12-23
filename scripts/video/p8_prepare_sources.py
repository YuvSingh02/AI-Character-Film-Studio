#!/usr/bin/env python3
"""Phase 8A: prepare WAN I2V start images from Phase 7D approved photographs.
Checks each source sha256 against configs/phase8a_i2v_pilots.json, crops a full-height 9:16 window
(648x1152 from 896x1152; no stretching, no padding) at crop_x0, scales with Lanczos to 720x1280,
writes the start PNG + a preview sheet (source with the crop box | start image). Photos stay private."""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True, help="dir with the downloaded HF tree (eval/...)")
ap.add_argument("--out", required=True); ap.add_argument("--config", default="configs/phase8a_i2v_pilots.json"); a = ap.parse_args()
cfg = json.load(open(a.config)); W, H = cfg["target"]["width"], cfg["target"]["height"]; O = Path(a.out); O.mkdir(parents=True, exist_ok=True); res = []
for p in cfg["pilots"]:
    f = Path(a.src) / p["source"]; h = hashlib.sha256(f.read_bytes()).hexdigest(); assert h == p["sha256"], (p["id"], h)
    im = Image.open(f).convert("RGB"); cw = round(im.height * W / H); x0 = max(0, min(p["crop_x0"], im.width - cw))
    start = im.crop((x0, 0, x0 + cw, im.height)).resize((W, H), Image.LANCZOS)
    sp = O / f"{p['id']}_start_{W}x{H}.png"; start.save(sp)
    prev = im.copy(); d = ImageDraw.Draw(prev); d.rectangle((x0, 0, x0 + cw - 1, im.height - 1), outline=(255, 210, 0), width=6)
    k = H / im.height; sheet = Image.new("RGB", (round(im.width * k) + W + 20, H), (14, 14, 14))
    sheet.paste(prev.resize((round(im.width * k), H), Image.LANCZOS), (0, 0)); sheet.paste(start, (round(im.width * k) + 20, 0))
    sheet.save(O / f"{p['id']}_crop_preview.jpg", quality=90)
    res.append(dict(id=p["id"], source_sha256=h, crop=[x0, 0, x0 + cw, im.height], kept_width_pct=round(100 * cw / im.width, 1), scale=round(W / cw, 4),
                    start=sp.name, start_sha256=hashlib.sha256(sp.read_bytes()).hexdigest()))
    print("START", p["id"], res[-1]["crop"], res[-1]["start_sha256"][:12])
json.dump(res, open(O / "sources.json", "w"), indent=1); print("P8_SOURCES_OK", len(res))
