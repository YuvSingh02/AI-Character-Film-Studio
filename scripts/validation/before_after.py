#!/usr/bin/env python3
"""Before/after audit panels: master 09 | BEFORE (pilot) | AFTER (CCC chain) with three equal-size face crops.

Usage: python before_after.py --before character/pilot character/pilot2 --after character/chain --out character/chain/audit
Writes panels/<ID>.jpg and an overview sheet (before | after per scene, two scenes per row).
"""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "character/approved/master_F05_s2603051.png"


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", nargs="+", required=True); ap.add_argument("--after", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); (out / "panels").mkdir(parents=True, exist_ok=True)
    B, BF = {}, {}
    for run in a.before:
        m = json.loads((Path(run) / "manifest.json").read_text())
        for r in m["results"]:
            B[r["id"]] = r; BF[r["id"]] = m["face_crops"].get(r["id"])
        BF.setdefault("ORIGINAL", m["face_crops"]["ORIGINAL"])
    A = json.loads((Path(a.after) / "manifest.json").read_text())
    f1, f2 = font(30), font(22)
    master = Image.open(MASTER).convert("RGB")
    mface = Image.open(A["face_crops"]["ORIGINAL"]).convert("RGB").resize((330, 330))
    H = 800
    over = []
    for r in A["results"]:
        i = r["id"]; b = B[i]
        ims = [master, Image.open(b["file"]).convert("RGB"), Image.open(r["file"]).convert("RGB")]
        ims = [im.resize((int(im.width * H / im.height), H)) for im in ims]
        W = sum(im.width for im in ims) + 330 + 60
        pan = Image.new("RGB", (W, H + 60), (24, 24, 24)); d = ImageDraw.Draw(pan)
        d.text((10, 12), f"{i} {r['name']}  seed {r['seed']}  | AFTER refs: {r['primary']} + {' + '.join(r['extra_refs'])}", fill=(255, 210, 0), font=f1)
        x = 0
        for lab, im in zip(["master 09", "BEFORE (pilot)", "AFTER (CCC chain)"], ims):
            pan.paste(im, (x, 60)); d.text((x + 6, 64), lab, fill=(170, 200, 255), font=f2); x += im.width + 20
        for k, (lab, fp) in enumerate([("master", None), ("before", BF.get(i)), ("after", A["face_crops"].get(i))]):
            fc = mface if fp is None and lab == "master" else (Image.open(fp).convert("RGB").resize((330, 330)) if fp else None)
            y = 60 + k * 248
            if fc:
                pan.paste(fc.resize((240, 240)), (x, y)); d.text((x + 248, y + 4), lab, fill=(170, 200, 255), font=f2)
        pan.save(out / "panels" / f"{i}.jpg", quality=90)
        over.append((i, b["file"], r["file"]))
    # overview: before|after thumbnails
    tw, th, lab = 300, 380, 34
    cols = 2
    rows = (len(over) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (2 * tw + 30), rows * (th + lab)), (24, 24, 24)); d = ImageDraw.Draw(sh)
    for k, (i, bf, af) in enumerate(over):
        x0, y0 = (k % cols) * (2 * tw + 30), (k // cols) * (th + lab)
        d.text((x0 + 6, y0 + 6), f"{i}: before | after", fill=(255, 210, 0), font=f2)
        for j, p in enumerate((bf, af)):
            im = Image.open(p).convert("RGB"); im.thumbnail((tw - 6, th - 6))
            sh.paste(im, (x0 + j * tw + (tw - im.width) // 2, y0 + lab + (th - im.height) // 2))
    sh.save(out / "before_after_overview.jpg", quality=88)
    print("BEFORE_AFTER_OK", len(over))


if __name__ == "__main__":
    main()
