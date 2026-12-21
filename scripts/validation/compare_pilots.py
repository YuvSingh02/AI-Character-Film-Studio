#!/usr/bin/env python3
"""Side-by-side comparison of two pilot runs that share shot ids and seeds.

Writes compare_full.jpg (A | B per shot), compare_faces.jpg (face crop A | B per shot, original 09 first) and
compare.txt (prompt change per shot; for unchanged controls the pixel difference, which must be ~0 if the
pipeline is deterministic).

Usage: python compare_pilots.py --a character/pilot2 --b character/pilot2b --config-b configs/phase3_pilot2b.json --out character/pilot2b
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def font(n=24):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def fit(path, w, h):
    if not path:
        return None
    im = Image.open(path).convert("RGB"); im.thumbnail((w, h)); return im


def sheet(rows, out, tw, th, labels, title_font):
    """rows: list of (row_label, [path_a, path_b]) ; two pairs per sheet row."""
    lab, pair_cols = 34, 2
    cell_w = tw * 2 + 20
    nrows = (len(rows) + pair_cols - 1) // pair_cols
    W, H = pair_cols * cell_w, nrows * (th + lab * 2)
    sh = Image.new("RGB", (W, H), (24, 24, 24)); d = ImageDraw.Draw(sh)
    for k, (rl, paths) in enumerate(rows):
        x0, y0 = (k % pair_cols) * cell_w, (k // pair_cols) * (th + lab * 2)
        d.text((x0 + 8, y0 + 4), rl, fill=(255, 210, 0), font=title_font)
        for j, p in enumerate(paths):
            x = x0 + j * tw
            d.text((x + 8, y0 + lab + 2), labels[j], fill=(170, 200, 255), font=title_font)
            im = fit(p, tw - 8, th - 8)
            if im:
                sh.paste(im, (x + (tw - im.width) // 2, y0 + lab * 2 + (th - im.height) // 2))
            else:
                d.text((x + 20, y0 + lab * 2 + th // 2), "no face", fill=(220, 90, 90), font=title_font)
    sh.save(out, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--config-b", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    A = json.loads((Path(a.a) / "manifest.json").read_text()); B = json.loads((Path(a.b) / "manifest.json").read_text())
    cb = {s["id"]: s for s in json.loads(Path(a.config_b).read_text())["shots"]}
    ra = {r["id"]: r for r in A["results"]}; rb = {r["id"]: r for r in B["results"]}
    out = Path(a.out); f = font(24)
    ids = [r["id"] for r in A["results"]]
    lines = []
    for i in ids:
        assert ra[i]["seed"] == rb[i]["seed"], f"seed mismatch {i}"
        line = f"{i} seed {ra[i]['seed']} | change: {cb[i]['change']}"
        if cb[i]["change"].startswith("none"):
            x = np.asarray(Image.open(ra[i]["file"]).convert("RGB")).astype(int)
            y = np.asarray(Image.open(rb[i]["file"]).convert("RGB")).astype(int)
            dif = np.abs(x - y)
            line += f" | control pixel diff max {dif.max()} mean {dif.mean():.3f}"
        lines.append(line)
    (out / "compare.txt").write_text("\n".join(lines) + "\n")
    labels = ["A: pilot 2 (as briefed)", "B: curls restored"]
    sheet([(f"{i} {ra[i]['name']}", [ra[i]["file"], rb[i]["file"]]) for i in ids], out / "compare_full.jpg", 380, 470, labels, f)
    rows = [("ORIGINAL 09 face", [A["face_crops"]["ORIGINAL"], B["face_crops"]["ORIGINAL"]])]
    rows += [(f"{i} {ra[i]['name']}", [A["face_crops"].get(i), B["face_crops"].get(i)]) for i in ids]
    sheet(rows, out / "compare_faces.jpg", 300, 330, labels, f)
    print("\n".join(lines)); print("COMPARE_OK")


if __name__ == "__main__":
    main()
