#!/usr/bin/env python3
"""Side-by-side comparison of two collected CCC runs (manifest.json from collect_ccc_original.py).

Per pass: master | run A | run B, then the face crops master / A / B at equal size, so identity can be compared.
Also an overview sheet (A and B thumbnails per pass) and per-pass pixel difference (mean abs diff, 0-255),
which shows which passes the change actually affected. No generation.

Usage: compare_runs.py --a character/ccc_original --b character/ccc_optionA --out character/ccc_optionA/compare
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "character/approved/master_F05_s2603051.png"


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def load(run):
    m = json.loads((Path(run) / "manifest.json").read_text())
    return {r["id"]: r for r in m["results"]}, m["face_crops"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--label-a", default="previous (seed 886)"); ap.add_argument("--label-b", default="Option A (seed 2608003)")
    x = ap.parse_args()
    out = Path(x.out); (out / "panels").mkdir(parents=True, exist_ok=True)
    A, fa = load(x.a); B, fb = load(x.b)
    f1, f2 = font(30), font(22)
    master = Image.open(MASTER).convert("RGB"); master.thumbnail((10_000, 700))
    mface = Image.open(fa["ORIGINAL"]).convert("RGB").resize((330, 330))
    diffs = {}
    for pid in sorted(A):
        a = Image.open(A[pid]["file"]).convert("RGB"); b = Image.open(B[pid]["file"]).convert("RGB")
        diffs[pid] = round(float(np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16)).mean()), 2) if a.size == b.size else None
        ta, tb = a.copy(), b.copy(); ta.thumbnail((700, 700)); tb.thumbnail((700, 700))
        W = master.width + ta.width + tb.width + 330 + 60
        pan = Image.new("RGB", (W, 760 + 20), (24, 24, 24)); d = ImageDraw.Draw(pan)
        d.text((10, 10), f"{pid}   seed A {A[pid]['seed']}  seed B {B[pid]['seed']}   mean |A-B| = {diffs[pid]}", fill=(255, 210, 0), font=f1)
        xo = 0
        for im, lab in ((master, "master 09"), (ta, x.label_a), (tb, x.label_b)):
            pan.paste(im, (xo, 60)); d.text((xo + 6, 64), lab, fill=(170, 200, 255), font=f2); xo += im.width + 20
        for k, (crops, lab) in enumerate(((None, "master"), (fa, "A"), (fb, "B"))):
            p = None if crops is None else crops.get(pid)
            img = mface if crops is None else (Image.open(p).convert("RGB").resize((330, 330)) if p else None)
            y = 60 + k * 240
            if img:
                pan.paste(img.resize((230, 230)), (xo, y)); d.text((xo + 236, y + 4), lab, fill=(170, 200, 255), font=f2)
        pan.save(out / "panels" / f"{pid}.jpg", quality=88)
    ids = sorted(A); tw = 260; cols = 6; rows = (len(ids) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw * 2 + cols * 10, rows * (tw + 40)), (24, 24, 24)); d = ImageDraw.Draw(sh)
    for i, pid in enumerate(ids):
        cx, cy = (i % cols) * (tw * 2 + 10), (i // cols) * (tw + 40)
        d.text((cx + 6, cy + 6), f"{pid}  Δ{diffs[pid]}", fill=(255, 210, 0), font=f2)
        for j, run in enumerate((A, B)):
            t = Image.open(run[pid]["file"]).convert("RGB"); t.thumbnail((tw, tw)); sh.paste(t, (cx + j * tw, cy + 36))
    sh.save(out / "overview_A_vs_B.jpg", quality=85)
    (out / "pixel_diff.json").write_text(json.dumps(diffs, indent=1))
    print(json.dumps(diffs)); print("COMPARE_OK", len(ids))


if __name__ == "__main__":
    main()
