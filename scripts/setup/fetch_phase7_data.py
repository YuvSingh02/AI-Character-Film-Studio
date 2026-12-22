#!/usr/bin/env python3
"""Phase 7 minimal data restore: fetch ONLY the files the benchmark needs from the verified final backup,
check each against the backup's own MANIFEST.sha256.json, and place them where the scripts expect them.

  repo_untracked/character/approved/master_F05_s2603051.png        -> <repo>/character/approved/   (face reference)
  comfyui/output/eval_krea2/p1/1000/*.png, .../p2/1000/*.png         -> ComfyUI/output/...           (Phase 6 baseline, ckpt 1000)
  comfyui/output/eval_faces/p1/1000_*.png, .../p2/1000_*.png, */MASTER_*  -> ComfyUI/output/...    (baseline face crops)

--mirror DIR reads from a local folder laid out like the HF prefix (offline tests) instead of Hugging Face.
Prints P7_DATA_OK n or exits non-zero.
"""
import argparse, fnmatch, hashlib, json, os, shutil, sys
from pathlib import Path

PRIV, PREFIX = "yuvraj1205/ai-character-film-studio-private", "backup/instance-2026-12-22-final"
PATTERNS = ["repo_untracked/character/approved/master_F05_s2603051.png",
            "comfyui/output/eval_krea2/p1/1000/*.png", "comfyui/output/eval_krea2/p2/1000/*.png",
            "comfyui/output/eval_faces/p1/1000_*.png", "comfyui/output/eval_faces/p2/1000_*.png",
            "comfyui/output/eval_faces/p1/MASTER_*.png"]
EXPECT = {"comfyui/output/eval_krea2/p1/1000/*.png": 13, "comfyui/output/eval_krea2/p2/1000/*.png": 13}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--mirror", help="offline test: local copy of the backup prefix")
ap.add_argument("--master-only", action="store_true", help="Phase 7A: only the master F05 image")
a = ap.parse_args()
if a.master_only:
    PATTERNS = PATTERNS[:1]; EXPECT = {}

if a.mirror:
    fetch = lambda rel: str(Path(a.mirror) / rel)
else:
    os.environ.pop("HF_HUB_OFFLINE", None)
    from huggingface_hub import hf_hub_download
    tok = os.environ["HF_TOKEN"]
    fetch = lambda rel: hf_hub_download(PRIV, f"{PREFIX}/{rel}", token=tok)
man = json.loads(Path(fetch("MANIFEST.sha256.json")).read_text())
sel = sorted(r for r in man if any(fnmatch.fnmatch(r, p) for p in PATTERNS))
for pat, n in EXPECT.items():
    got = sum(fnmatch.fnmatch(r, pat) for r in sel)
    if got != n:
        sys.exit(f"STOP: manifest has {got} files for {pat}, expected {n}")
if not any(r.endswith("master_F05_s2603051.png") for r in sel):
    sys.exit("STOP: master image not in manifest")
dest = {"repo_untracked/": Path(a.repo), "comfyui/output/": Path(a.comfy) / "output"}
bad = 0
for rel in sel:
    src = fetch(rel)
    ok = sha(src) == man[rel]["sha256"]
    root = next(k for k in dest if rel.startswith(k))
    t = dest[root] / rel[len(root):]
    if ok:
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, t)
        ok = sha(t) == man[rel]["sha256"]
    bad += not ok
    if not ok:
        print("BAD", rel)
total = sum(man[r]["bytes"] for r in sel)
print(("P7_DATA_OK" if not bad else "P7_DATA_BAD"), len(sel) - bad, "files,", total, "bytes")
sys.exit(bad != 0)
