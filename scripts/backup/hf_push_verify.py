#!/usr/bin/env python3
"""Upload local folders to the private HF repo, then re-download every uploaded
file into a temp dir and compare sha256. Prints HF_OK n / HF_BAD n.
Usage: hf_push_verify.py LOCAL_DIR:REMOTE_PREFIX [...]
Token comes from HF_TOKEN in the environment (never passed on the command line).
"""
import hashlib, os, pathlib, sys, tempfile
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download

REPO, TYPE = "yuvraj1205/ai-character-film-studio-private", "model"
api = HfApi()


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


want = {}
for arg in sys.argv[1:]:
    loc, rem = arg.split(":", 1)
    # .cache/ (hf_hub_download local_dir metadata) is never uploaded by the Hub, so never expect it back.
    api.upload_folder(repo_id=REPO, repo_type=TYPE, folder_path=loc, path_in_repo=rem,
                      commit_message=f"backup {rem}", ignore_patterns=["**/.cache/**", ".cache/**"])
    for p in pathlib.Path(loc).rglob("*"):
        if p.is_file() and ".cache" not in p.relative_to(loc).parts:
            want[f"{rem}/{p.relative_to(loc).as_posix()}"] = sha(p)
bad = 0
with tempfile.TemporaryDirectory() as td:
    for r, s in sorted(want.items()):
        got = sha(hf_hub_download(REPO, r, repo_type=TYPE, local_dir=td))
        if got != s:
            bad += 1; print("BAD", r)
print(("HF_OK" if bad == 0 else "HF_BAD"), len(want) - bad, "verified", bad, "bad")
sys.exit(bad != 0)
