#!/usr/bin/env python3
"""Freeze a dataset version: byte-exact COPIES of the selected images (sources are never touched) under
ComfyUI/output/<name>/ with Tagger-safe names, plus a manifest with SHA-256 of source and copy.

Tagger-safe (D13 / P1-W2): .png only, stems without '.' or 'png'; the expected caption path is checked with the
same replica of the tagger's naming chain as scripts/validation/tagger_filename_dryrun.py.

Usage: freeze_dataset.py --selection character/dataset_candidates/selection.json --name dataset_v1 --prefix ds1
"""
import argparse, hashlib, json, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COMFY = Path("/workspace/acfs-env/ComfyUI")
sys.path.insert(0, str(REPO / "scripts/validation"))
from tagger_filename_dryrun import caption_path, expected  # noqa: E402


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selection", required=True); ap.add_argument("--name", required=True); ap.add_argument("--prefix", required=True)
    a = ap.parse_args()
    inv = {i["key"]: i for i in json.loads((REPO / "character/dataset_candidates/inventory.json").read_text())}
    sel = json.loads((REPO / a.selection).read_text())["selected"]
    out = COMFY / "output" / a.name
    if out.exists() and any(out.iterdir()):
        sys.exit(f"STOP: {out} already exists and is not empty (frozen datasets are never overwritten)")
    out.mkdir(parents=True)
    rows = []
    for n, s in enumerate(sel, 1):
        src = Path(inv[s["key"]]["file"])
        assert src.suffix.lower() == ".png", src
        fn = f"{a.prefix}_{n:02d}.png"
        stem = fn[:-4]; assert "." not in stem and "png" not in stem
        dst = out / fn
        shutil.copy2(src, dst)
        hs, hd = sha(src), sha(dst); assert hs == hd, (src, dst)
        cap = caption_path(str(out), fn, str(out) + "/")
        assert cap == expected(str(out), fn), (cap, expected(str(out), fn))
        rows.append({"n": n, "file": fn, "source_key": s["key"], "source_file": str(src), "sha256": hd,
                     "caption_file": Path(cap).name, **{k: s[k] for k in ("angle", "emotion", "pose", "outfit", "distance")}})
    man = {"dataset": a.name, "count": len(rows), "path": str(out) + "/", "images": rows}
    # manifest kept OUT of the dataset folder so loaders/trainers only see images (+ captions later)
    rd = REPO / "datasets" / a.name; rd.mkdir(parents=True, exist_ok=True)
    (rd / "MANIFEST.json").write_text(json.dumps(man, indent=1))
    (rd / "SHA256SUMS").write_text("".join(f"{r['sha256']}  {r['file']}\n" for r in rows))
    print("FROZEN", len(rows), "->", out)


if __name__ == "__main__":
    main()
