#!/usr/bin/env python3
"""Consolidate every generated identity image (pilots, chain rerun, CCC runs) for dataset selection.

Read-only on all originals: images are never moved or modified; outputs go to --out.

  inventory  : list every image (run, scene, file, size), hash its decoded RGB pixels (exact duplicates even when PNG
               metadata differs) and a 64-bit difference hash (near duplicates), write inventory.json + dup report.
  sheet      : given selection.json ({"selected": [{"key":..., "label":...}, ...]}), build a numbered contact sheet,
               a numbered face sheet, and re-check the selection for exact / near duplicates.

No models, no generation. Usage:
  consolidate.py inventory --out character/dataset_candidates
  consolidate.py sheet --out character/dataset_candidates --selection character/dataset_candidates/selection.json
"""
import argparse, hashlib, itertools, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
RUNS = [("pilot", "character/pilot"), ("pilot2", "character/pilot2"), ("pilot2b", "character/pilot2b"),
        ("chain", "character/chain"), ("ccc_original", "character/ccc_original"), ("ccc_optionA", "character/ccc_optionA"),
        ("ccc_optionA_bw", "character/ccc_optionA_bw"), ("ccc_optionC", "character/ccc_optionC"),
        ("ccc_batch2", "character/ccc_batch2")]
NEAR = 10  # dhash hamming distance (of 64) treated as a near duplicate


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except TypeError:
        return ImageFont.load_default()


def dhash(im):
    g = np.asarray(im.convert("L").resize((9, 8), Image.LANCZOS), dtype=np.int16)
    return (g[:, 1:] > g[:, :-1]).flatten()


def load_runs():
    items = []
    for run, d in RUNS:
        m = json.loads((REPO / d / "manifest.json").read_text())
        for r in m["results"]:
            f = Path(r["file"])
            if not f.exists():
                f = REPO / d / Path(r["file"]).name
            items.append({"key": f"{run}:{r['id']}", "run": run, "scene": r["id"], "name": r.get("name", r["id"]),
                          "seed": r.get("seed"), "file": str(f), "face": m["face_crops"].get(r["id"])})
    return items


def inventory(out):
    items = load_runs()
    H = {}
    for it in items:
        im = Image.open(it["file"]).convert("RGB")
        it["w"], it["h"] = im.size
        it["pixel_sha256"] = hashlib.sha256(np.asarray(im).tobytes() + bytes(str(im.size), "ascii")).hexdigest()
        H[it["key"]] = dhash(im)
    exact = {}
    for it in items:
        exact.setdefault(it["pixel_sha256"], []).append(it["key"])
    exact_groups = [v for v in exact.values() if len(v) > 1]
    near = []
    for a, b in itertools.combinations(items, 2):
        if a["pixel_sha256"] == b["pixel_sha256"]:
            continue
        d = int((H[a["key"]] != H[b["key"]]).sum())
        if d <= NEAR:
            near.append({"a": a["key"], "b": b["key"], "dhash": d})
    (out / "inventory.json").write_text(json.dumps(items, indent=1))
    (out / "duplicates.json").write_text(json.dumps({"exact_groups": exact_groups, "near_pairs": near}, indent=1))
    print("images", len(items), "unique pixel contents", len(exact), "exact groups", len(exact_groups), "near pairs", len(near))


def sheet(out, selection):
    inv = {i["key"]: i for i in json.loads((out / "inventory.json").read_text())}
    sel = json.loads(Path(selection).read_text())["selected"]
    f1, f2 = font(26), font(20)
    tw, lab, cols = 300, 64, 6
    rows = (len(sel) + cols - 1) // cols
    for kind in ("full", "face"):
        sh = Image.new("RGB", (cols * tw, rows * (tw + lab)), (24, 24, 24)); d = ImageDraw.Draw(sh)
        for n, s in enumerate(sel, 1):
            it = inv[s["key"]]; x, y = ((n - 1) % cols) * tw, ((n - 1) // cols) * (tw + lab)
            p = it["file"] if kind == "full" else (it["face"] or it["file"])
            im = Image.open(p).convert("RGB"); im.thumbnail((tw - 8, tw - 8))
            sh.paste(im, (x + (tw - im.width) // 2, y + lab))
            d.text((x + 6, y + 4), f"#{n}", fill=(255, 210, 0), font=f1)
            d.text((x + 60, y + 6), s["key"], fill=(170, 200, 255), font=f2)
            d.text((x + 6, y + 36), s.get("label", "")[:30], fill=(220, 220, 220), font=f2)
        sh.save(out / f"selected_contact_sheet_{kind}.jpg", quality=88)
    H = {s["key"]: dhash(Image.open(inv[s["key"]]["file"])) for s in sel}
    shas = [inv[s["key"]]["pixel_sha256"] for s in sel]
    near = [(a["key"], b["key"], int((H[a["key"]] != H[b["key"]]).sum())) for a, b in itertools.combinations(sel, 2)
            if int((H[a["key"]] != H[b["key"]]).sum()) <= NEAR]
    rep = {"selected": len(sel), "exact_duplicates": len(shas) - len(set(shas)), "near_pairs_in_selection": near}
    (out / "selection_check.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["inventory", "sheet"])
    ap.add_argument("--out", required=True); ap.add_argument("--selection")
    a = ap.parse_args(); out = REPO / a.out; out.mkdir(parents=True, exist_ok=True)
    inventory(out) if a.mode == "inventory" else sheet(out, a.selection)
