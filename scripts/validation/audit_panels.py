#!/usr/bin/env python3
"""Build per-image audit panels (master vs candidate) and a duplicate report for the Phase 3 pilots.

Panel = master full frame | candidate full frame | master face crop over candidate face crop (same size),
so identity can be compared at equal scale. Also writes crops of requested regions at full resolution
(--regions JSON: {"P01": [[x0,y0,x1,y1], ...]}) for hand/artifact inspection.
Duplicates: exact pixel equality and an 8x8 average-hash distance between every pair.

No generation, no models. Usage:
  python audit_panels.py --runs character/pilot character/pilot2 character/pilot2b --out character/audit
  python audit_panels.py ... --regions character/audit/regions.json   # adds full-res region crops
"""
import argparse, itertools, json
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


def ahash(p):
    a = np.asarray(Image.open(p).convert("L").resize((8, 8), Image.LANCZOS)).astype(float)
    return (a > a.mean()).flatten()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--regions")
    a = ap.parse_args()
    out = Path(a.out); (out / "panels").mkdir(parents=True, exist_ok=True)
    items = []
    master_face = None
    for run in a.runs:
        m = json.loads((Path(run) / "manifest.json").read_text())
        tag = Path(run).name
        master_face = master_face or m["face_crops"]["ORIGINAL"]
        for r in m["results"]:
            items.append({"key": f"{tag}:{r['id']}", "run": tag, "id": r["id"], "name": r["name"], "seed": r["seed"],
                          "file": r["file"], "face": m["face_crops"].get(r["id"]), "w": r["w"], "h": r["h"]})
    # duplicates
    hashes = {it["key"]: ahash(it["file"]) for it in items}
    dups = []
    for x, y in itertools.combinations(items, 2):
        hd = int((hashes[x["key"]] != hashes[y["key"]]).sum())
        exact = False
        if hd <= 6 and (x["w"], x["h"]) == (y["w"], y["h"]):
            exact = bool(np.array_equal(np.asarray(Image.open(x["file"])), np.asarray(Image.open(y["file"]))))
        if hd <= 6:
            dups.append({"a": x["key"], "b": y["key"], "ahash_distance": hd, "pixel_identical": exact})
    (out / "duplicates.json").write_text(json.dumps(dups, indent=2))
    # panels
    f1, f2 = font(30), font(22)
    master = Image.open(MASTER).convert("RGB")
    mf = Image.open(master_face).convert("RGB").resize((420, 420))
    H = 900
    for it in items:
        im = Image.open(it["file"]).convert("RGB")
        a_ = master.copy(); a_.thumbnail((10_000, H))
        b_ = im.copy(); b_.thumbnail((int(H * 1.6), H))
        cf = Image.open(it["face"]).convert("RGB").resize((420, 420)) if it["face"] else None
        W = a_.width + b_.width + 420 + 40
        pan = Image.new("RGB", (W, H + 50), (24, 24, 24)); d = ImageDraw.Draw(pan)
        d.text((10, 10), f"{it['key']}  {it['name']}  seed {it['seed']}  ({it['w']}x{it['h']})", fill=(255, 210, 0), font=f1)
        pan.paste(a_, (0, 50)); pan.paste(b_, (a_.width + 20, 50))
        x = a_.width + b_.width + 40
        pan.paste(mf, (x, 50)); d.text((x + 6, 56), "master face", fill=(170, 200, 255), font=f2)
        if cf:
            pan.paste(cf, (x, 50 + 440)); d.text((x + 6, 496), "this image", fill=(170, 200, 255), font=f2)
        pan.save(out / "panels" / f"{it['run']}_{it['id']}.jpg", quality=90)
    (out / "items.json").write_text(json.dumps(items, indent=2))
    # optional full-res region crops
    if a.regions:
        reg = json.loads(Path(a.regions).read_text())
        (out / "regions").mkdir(exist_ok=True)
        for key, boxes in reg.items():
            it = next(i for i in items if i["key"] == key)
            im = Image.open(it["file"]).convert("RGB")
            for k, b in enumerate(boxes):
                c = im.crop(tuple(b)); s = 700 / max(c.size)
                c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS).save(out / "regions" / f"{key.replace(':', '_')}_{k}.jpg", quality=92)
    print(len(items), "panels;", len(dups), "near-duplicate pairs")
    for d_ in dups:
        print("DUP", d_)


if __name__ == "__main__":
    main()
