#!/usr/bin/env python3
"""Phase 9B sheets (private: they contain the owner's reference photos; never commit the output).
  compare/NN.jpg  reference | F05 master | generated image     faces/NN.jpg  F05 master face | generated face
  Reference is optional (--refs dir with refNN.*); missing -> placeholder."""
import argparse, json, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--out", required=True); ap.add_argument("--refs", default="/workspace/p9b_private/references"); ap.add_argument("--runs", nargs="+", required=True)
a = ap.parse_args(); R, C, O = Path(a.repo), Path(a.comfy), Path(a.out); [(O / d).mkdir(parents=True, exist_ok=True) for d in ("compare", "faces")]
meta, mface = {}, None
for r in a.runs:
    M = json.load(open(R / r / "metadata.json")); meta.update({m["id"]: m for m in M["images"]}); mface = mface or M.get("master_face")
rp = lambda p: None if not p else (Path(p) if Path(p).is_absolute() else C / "output" / p)
master = [str(R / "character/approved/master_F05_s2603051.png")]
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = ImageFont.truetype(FP, 20)
def fit(p, w, h, txt):
    t = Image.new("RGB", (w, h), (20, 20, 20)); d = ImageDraw.Draw(t)
    if p and Path(p).exists(): im = Image.open(p).convert("RGB"); im.thumbnail((w, h - 30), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, 30))
    else: d.text((10, h // 2), "not available", fill=(255, 90, 90), font=F)
    d.rectangle((0, 0, w, 28), fill=(0, 0, 0)); d.text((8, 4), txt, fill=(255, 220, 0), font=F); return t
out = []
for i, m in sorted(meta.items()):
    nn = i.split("_")[1]; ref = (glob.glob(f"{a.refs}/ref{nn}.*") or [None])[0]; W, H = 640, 900
    s = Image.new("RGB", (3 * W, H)); s.paste(fit(ref, W, H, f"reference {nn} (private guide)"), (0, 0))
    s.paste(fit(master[0] if master else rp(mface), W, H, "F05 master"), (W, 0)); s.paste(fit(rp(m.get("image")), W, H, f"F05 generated {nn}  seed {m.get('seed')}"), (2 * W, 0))
    s.save(O / "compare" / f"{nn}.jpg", quality=90)
    f = Image.new("RGB", (2 * 420, 450)); f.paste(fit(rp(mface), 420, 450, "F05 master face"), (0, 0)); f.paste(fit(rp(m.get("face")), 420, 450, f"generated {nn} face"), (420, 0))
    f.save(O / "faces" / f"{nn}.jpg", quality=90); out.append(nn)
print("P9B_SHEETS_OK", len(out), "refs present:", sum(1 for nn in out if glob.glob(f"{a.refs}/ref{nn}.*")))
