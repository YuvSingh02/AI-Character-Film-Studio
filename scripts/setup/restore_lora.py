#!/usr/bin/env python3
"""Restore our private Krea 2 character LoRA checkpoints from the private HF repo into ComfyUI's
models/loras/krea/ and verify each sha256 against benchmarks/phase6-train/run1/CHECKPOINTS.sha256.
Default: only the primary (configs/primary_lora.json). --all restores all 12. HF_TOKEN from env.
Prints LORA_RESTORE_OK n / LORA_RESTORE_BAD."""
import argparse, hashlib, json, os, shutil, sys
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import hf_hub_download

REPO, TYPE, PREFIX = "yuvraj1205/ai-character-film-studio-private", "model", "training/Z3lv4F05_krea2_v1/run1/output"
ap = argparse.ArgumentParser()
ap.add_argument("--repo-dir", default="/workspace/acfs")
ap.add_argument("--dest", default="/workspace/acfs-env/ComfyUI/models/loras/krea")
ap.add_argument("--all", action="store_true")
a = ap.parse_args()
sums = {l.split("  ")[1]: l.split("  ")[0] for l in open(f"{a.repo_dir}/benchmarks/phase6-train/run1/CHECKPOINTS.sha256").read().splitlines() if l}
want = sorted(sums) if a.all else [json.load(open(f"{a.repo_dir}/configs/primary_lora.json"))["primary"]["file"]]
os.makedirs(a.dest, exist_ok=True); bad = 0
for f in want:
    p = hf_hub_download(REPO, f"{PREFIX}/{f}", repo_type=TYPE)
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    ok = h == sums[f]; bad += not ok
    if ok:
        shutil.copyfile(p, os.path.join(a.dest, f))
    print(("OK  " if ok else "BAD ") + f, flush=True)
print(("LORA_RESTORE_OK" if not bad else "LORA_RESTORE_BAD"), len(want) - bad)
sys.exit(bad != 0)
