#!/usr/bin/env python3
"""Pre-download the Tagger VLM (ComfyUI runs with HF_HUB_OFFLINE=1, so the
AILab_QwenVL auto-download cannot run) and verify every file against the Hub.

LFS files: sha256 vs Hub lfs.sha256. Small files: git blob sha1 vs Hub blob_id.
Writes a JSON report; prints VLM_OK or VLM_BAD.
"""
import argparse, fnmatch, hashlib, json, os, sys, time
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, snapshot_download

REPO = "Qwen/Qwen3-VL-4B-Instruct"
REV = "ebb281ec70b05090aa6165b016eac8ec08e71b17"
IGNORE = ["*.md", ".git*"]  # same ignore rule as the AILab_QwenVL node


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def gitblob(p):
    d = open(p, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--dest", default="/workspace/acfs-env/ComfyUI/models/LLM/Qwen-VL/Qwen3-VL-4B-Instruct")
ap.add_argument("--report", required=True)
a = ap.parse_args()

t0 = time.time()
snapshot_download(REPO, revision=REV, local_dir=a.dest, ignore_patterns=IGNORE)
dl = time.time() - t0
info = HfApi().model_info(REPO, revision=REV, files_metadata=True)
rows, bad = [], 0
for s in info.siblings:
    if any(fnmatch.fnmatch(s.rfilename, g) for g in IGNORE):
        continue
    p = os.path.join(a.dest, s.rfilename)
    if not os.path.isfile(p):
        rows.append({"file": s.rfilename, "ok": False, "why": "missing"}); bad += 1; continue
    if s.lfs:
        got, exp, kind = sha256(p), s.lfs.sha256, "sha256"
    else:
        got, exp, kind = gitblob(p), s.blob_id, "git-blob-sha1"
    ok = got == exp and os.path.getsize(p) == s.size
    bad += not ok
    rows.append({"file": s.rfilename, "bytes": s.size, kind: got, "ok": ok})
rep = {"repo": REPO, "revision": REV, "dest": a.dest, "download_s": round(dl, 1),
       "files": len(rows), "bytes": sum(r.get("bytes", 0) for r in rows), "bad": bad, "rows": rows}
os.makedirs(os.path.dirname(a.report), exist_ok=True)
json.dump(rep, open(a.report, "w"), indent=1)
print("VLM_OK" if bad == 0 else "VLM_BAD", len(rows), "files", rep["bytes"], "bytes", rep["download_s"], "s")
sys.exit(bad != 0)
