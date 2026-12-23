#!/usr/bin/env python3
"""Phase 8B data restore from the private HF repo (HF_TOKEN from the environment; never printed).
Restores into the places the Phase 8B scripts expect, sha256-checked against the manifests committed on GitHub:
  20 photographs   eval/phase8b_aspen_ckpt1000/images/*.png  -> ComfyUI/output/phase8b/   (benchmarks/phase8b/images.sha256)
  7 clips          evidence/videos/*.mp4                       -> ComfyUI/output/phase8b/   (benchmarks/phase8b/video_results.json)
  2 Reels          evidence/reel/*.mp4                         -> <repo>/benchmarks/phase8b/reel/
  7D references    phase7d images/faces 01Ab + 03Bb            -> /workspace/p8b_refs/      (QC sheets only)
A file already present with the right sha256 is skipped. --check: download nothing; confirm that every file exists
on HF with the expected LFS sha256 (metadata only) and report which local files are present. Prints P8B_DATA_OK."""
import argparse, hashlib, json, os, shutil, sys
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download
REPO = "yuvraj1205/ai-character-film-studio-private"; P = "eval/phase8b_aspen_ckpt1000"; D7 = "eval/phase7d_instagram_ckpt1000"
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--check", action="store_true"); a = ap.parse_args(); R, C = Path(a.repo), Path(a.comfy)
want = []  # (remote, local, sha256 or None)
for l in (R / "benchmarks/phase8b/images.sha256").read_text().split("\n"):
    if l.strip(): s, n = l.split("  "); want.append((f"{P}/images/{n}", C / "output/phase8b" / n, s))
vr = json.load(open(R / "benchmarks/phase8b/video_results.json"))
for k, v in vr["clips"].items(): want.append((f"{P}/evidence/videos/{v['file']}", C / "output/phase8b" / v["file"], v["sha256"]))
for v in vr["reel"].values(): want.append((f"{P}/evidence/reel/{v['file']}", R / "benchmarks/phase8b/reel" / v["file"], v["sha256"]))
REF = {"images/01Ab_s74002_00001_.png": "7b0c014457dc04769b0b7a2f17d37281e2e82efe8bbef8ef1062e0ea11ac32e1", "images/03Bb_s74018_00001_.png": "c2f6c2c042d23fc1bc365fc34835a2cdb402f2e74eb027c4657a934e4b9d200b",
       "faces/01Ab_00001_.png": None, "faces/03Bb_00001_.png": None}
for r, s in REF.items(): want.append((f"{D7}/{r}", Path("/workspace/p8b_refs") / r, s))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
api = HfApi(); info = {x.path: x for x in api.get_paths_info(REPO, [w[0] for w in want], expand=True)}
bad = []; got = skip = 0
for rem, loc, s in want:
    x = info.get(rem)
    if x is None: bad.append(("not on HF", rem)); continue
    if s and x.lfs and x.lfs.sha256 != s: bad.append(("HF sha differs", rem)); continue
    if loc.exists() and (s is None or sha(loc) == s): skip += 1; continue
    if a.check: print("would fetch", rem); continue
    loc.parent.mkdir(parents=True, exist_ok=True); p = hf_hub_download(REPO, rem, local_dir="/workspace/p8b_dl"); shutil.copy(p, loc)
    if s and sha(loc) != s: bad.append(("downloaded sha differs", rem))
    else: got += 1
print(f"files {len(want)} | present+ok {skip} | fetched {got} | problems {len(bad)}"); [print("BAD", *b) for b in bad]
print("P8B_DATA_OK" if not bad else "P8B_DATA_BAD"); sys.exit(1 if bad else 0)
