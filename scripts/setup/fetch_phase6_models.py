#!/usr/bin/env python3
"""Download the Phase 6 training models at pinned revisions into local folders and verify
every LFS file's sha256 (and small files' git blob sha1) against the Hub. Prints P6_MODELS_OK/BAD.
HF_TOKEN must be in the environment (Krea-2-Raw is gated). Never prints the token."""
import argparse, hashlib, json, os, sys, time
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download

ROOT = "/workspace/acfs-env/models-train"
ITEMS = [  # (repo, revision, files, local dir)
    ("krea/Krea-2-Raw", "6b0ece7", ["raw.safetensors"], f"{ROOT}/krea-2-raw"),
    ("Qwen/Qwen-Image", "75e0b4b", ["vae/config.json", "vae/diffusion_pytorch_model.safetensors"], f"{ROOT}/qwen-image"),
]


def h(p, algo):
    x = hashlib.new(algo)
    if algo == "sha1":
        x.update(b"blob %d\0" % os.path.getsize(p))
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            x.update(b)
    return x.hexdigest()


ap = argparse.ArgumentParser(); ap.add_argument("--report", required=True); a = ap.parse_args()
api, rows, bad = HfApi(), [], 0
for repo, rev, files, dest in ITEMS:
    info = api.model_info(repo, revision=rev, files_metadata=True)
    meta = {s.rfilename: s for s in info.siblings}
    for f in files:
        t0 = time.time()
        p = hf_hub_download(repo, f, revision=info.sha, local_dir=dest)
        s = meta[f]
        if s.lfs:
            got, exp, kind = h(p, "sha256"), s.lfs.sha256, "sha256"
        else:
            got, exp, kind = h(p, "sha1"), s.blob_id, "git-blob-sha1"
        ok = got == exp and os.path.getsize(p) == s.size
        bad += not ok
        rows.append({"repo": repo, "revision": info.sha, "file": f, "path": p, "bytes": s.size,
                     kind: got, "ok": ok, "seconds": round(time.time() - t0, 1)})
        print(("OK " if ok else "BAD ") + f, s.size, flush=True)
json.dump({"rows": rows, "bad": bad}, open(a.report, "w"), indent=1)
print("P6_MODELS_OK" if bad == 0 else "P6_MODELS_BAD", len(rows))
sys.exit(bad != 0)
