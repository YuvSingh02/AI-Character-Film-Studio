#!/usr/bin/env python3
"""Build the Phase 6 training copy of Dataset V1 without touching the original.

Byte-exact copies of the images and FINAL captions (datasets/dataset_v1/captions),
minus excluded stems. Checks every source hash against the frozen SHA256SUMS
files first and writes a manifest into the repo, never into the training folder.
Refuses to write into a non-empty folder. Prints TRAIN_COPY_OK n.
"""
import argparse, hashlib, json, pathlib, shutil, sys


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def sums(p):
    return {l.split("  ")[1]: l.split("  ")[0] for l in pathlib.Path(p).read_text().splitlines() if l}


ap = argparse.ArgumentParser()
ap.add_argument("--images", default="/workspace/acfs-env/ComfyUI/output/dataset_v1")
ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--out", default="/workspace/acfs-env/aitk-data/dataset_v1_train")
ap.add_argument("--exclude", nargs="*", default=["ds1_23"])
ap.add_argument("--manifest", default="datasets/dataset_v1_train/MANIFEST.json")
a = ap.parse_args()

R = pathlib.Path(a.repo); D = R / "datasets/dataset_v1"
img_sums, cap_sums = sums(D / "SHA256SUMS"), sums(D / "SHA256SUMS.captions")
out = pathlib.Path(a.out)
if out.exists() and any(out.iterdir()):
    sys.exit(f"STOP: {out} is not empty")
out.mkdir(parents=True, exist_ok=True)
rows = []
for name in sorted(img_sums):
    stem = name[:-4]
    if stem in a.exclude:
        continue
    src_i, src_c = pathlib.Path(a.images) / name, D / "captions" / f"{stem}.txt"
    assert sha(src_i) == img_sums[name], f"image hash mismatch {name}"
    assert sha(src_c) == cap_sums[f"{stem}.txt"], f"caption hash mismatch {stem}"
    shutil.copyfile(src_i, out / name); shutil.copyfile(src_c, out / f"{stem}.txt")
    assert sha(out / name) == img_sums[name] and sha(out / f"{stem}.txt") == cap_sums[f"{stem}.txt"]
    rows.append({"stem": stem, "png_sha256": img_sums[name], "txt_sha256": cap_sums[f"{stem}.txt"]})
files = sorted(p.name for p in out.iterdir())
assert len(files) == 2 * len(rows), files
m = R / a.manifest; m.parent.mkdir(parents=True, exist_ok=True)
m.write_text(json.dumps({"source": "datasets/dataset_v1 (images + final captions)", "excluded": a.exclude,
                         "count": len(rows), "path": str(out), "files": rows}, indent=1))
print("TRAIN_COPY_OK", len(rows))
