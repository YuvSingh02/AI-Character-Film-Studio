#!/usr/bin/env python3
"""Phase 8A model fetch. DEFAULT IS A DRY RUN (prints the plan, sizes, disk check). Downloads only with --execute,
which the owner must approve first. Each file is re-checked against the LIVE HF LFS sha256 before download
and its local sha256 after download. Usage: fetch_phase8a_models.py --sets core_fp16,shared,mick_style_loras [--execute]"""
import argparse, hashlib, json, os, shutil, sys
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--sets", default="core_fp16,shared,mick_style_loras"); ap.add_argument("--execute", action="store_true")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--config", default=str(Path(__file__).resolve().parents[2] / "configs/phase8a_models.json"))
a = ap.parse_args(); cfg = json.load(open(a.config)); C = Path(a.comfy) / "models"
files = [f for s in a.sets.split(",") for f in cfg["sets"][s]]; total = sum(f["bytes"] for f in files)
todo = [f for f in files if not (C / f["dest"] / Path(f["file"]).name).exists()]
free = shutil.disk_usage(str(C if C.exists() else "/")).free
for f in files: print(("have " if f not in todo else "need ") + f"{f['bytes']/1e9:7.2f} GB  {f['repo']}:{f['file']} -> {f['dest']}/")
print(f"TOTAL {total/1e9:.2f} GB, to download {sum(f['bytes'] for f in todo)/1e9:.2f} GB, disk free {free/1e9:.1f} GB")
if not a.execute: print("DRY_RUN (no download). Re-run with --execute after owner approval."); sys.exit(0)
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download
api = HfApi(); bad = 0
for f in todo:
    live = [x for x in api.get_paths_info(f["repo"], [f["file"]], expand=True)][0]
    assert live.size == f["bytes"] and live.lfs.sha256.startswith(f["sha256"]), f"HF file changed: {f['file']}"
    d = C / f["dest"]; d.mkdir(parents=True, exist_ok=True)
    p = hf_hub_download(f["repo"], f["file"], local_dir=str(d / ".dl")); t = d / Path(f["file"]).name; shutil.move(p, t)
    h = hashlib.sha256(); fh = open(t, "rb")
    for b in iter(lambda: fh.read(1 << 24), b""): h.update(b)
    ok = h.hexdigest() == live.lfs.sha256; bad += not ok; print(("OK  " if ok else "BAD ") + t.name, h.hexdigest()[:16])
print("P8A_MODELS_OK" if not bad else f"P8A_MODELS_BAD {bad}"); sys.exit(1 if bad else 0)
