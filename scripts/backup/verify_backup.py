#!/usr/bin/env python3
"""Verify an uploaded instance backup: download the prefix into an EMPTY dir and re-hash every file
against the manifest that was built from the local files BEFORE upload.

Also checks, without trusting the download alone:
  - the manifest stored in the repo equals the local one,
  - Hugging Face's own LFS SHA-256 (get_paths_info) equals the manifest for every LFS file.
Writes benchmarks/backup/{backup_report.json, MANIFEST.sha256.json, env snapshot files} into the repo clone.

Usage: verify_backup.py --repo <private repo> --prefix backup/instance-2026-12-21 --manifest <local MANIFEST.sha256.json> --stage <stage dir>
"""
import argparse, hashlib, json, os, shutil, sys, tempfile, time
from pathlib import Path
from huggingface_hub import HfApi, snapshot_download

REPO = Path("/workspace/acfs")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--prefix", required=True)
    ap.add_argument("--manifest", required=True); ap.add_argument("--stage")
    a = ap.parse_args()
    tok = os.environ["HF_TOKEN"]; api = HfApi(token=tok)
    private = api.repo_info(a.repo).private
    man = json.loads(Path(a.manifest).read_text())
    print("manifest files", len(man), "private", private, flush=True)
    # 1. HF-side LFS hashes (independent of our download)
    paths = [f"{a.prefix}/{r}" for r in man]
    lfs_ok = lfs_bad = non_lfs = 0; lfs_mismatch = []
    for i in range(0, len(paths), 200):
        for info in api.get_paths_info(a.repo, paths[i:i + 200], expand=True):
            rel = info.path[len(a.prefix) + 1:]
            if getattr(info, "lfs", None):
                if info.lfs.sha256 == man[rel]["sha256"]:
                    lfs_ok += 1
                else:
                    lfs_bad += 1; lfs_mismatch.append(rel)
            else:
                non_lfs += 1
    listed = {p[len(a.prefix) + 1:] for p in api.list_repo_files(a.repo) if p.startswith(a.prefix + "/")}
    not_listed = sorted(set(man) - listed)
    print("HF lfs ok", lfs_ok, "lfs bad", lfs_bad, "non-lfs", non_lfs, "not listed", len(not_listed), flush=True)
    # 2. full re-download into an empty dir and re-hash
    ver = Path(tempfile.mkdtemp(prefix="verify_", dir="/workspace"))
    snapshot_download(repo_id=a.repo, allow_patterns=[f"{a.prefix}/*"], local_dir=str(ver), token=tok, max_workers=4)
    got = ver / a.prefix
    missing = [r for r in man if not (got / r).exists()]
    bad = [r for r in man if (got / r).exists() and sha(got / r) != man[r]["sha256"]]
    remote_man = json.loads((got / "MANIFEST.sha256.json").read_text())
    report = {"repo": a.repo, "repo_private": private, "prefix": a.prefix, "files": len(man),
              "bytes": sum(v["bytes"] for v in man.values()),
              "hf_lfs_sha256_match": lfs_ok, "hf_lfs_sha256_mismatch": lfs_mismatch, "hf_non_lfs_files": non_lfs,
              "not_listed_on_hf": not_listed, "redownload_missing": missing, "redownload_hash_mismatch": bad,
              "remote_manifest_equals_local": remote_man == man,
              "verified_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    out = REPO / "benchmarks/backup"; out.mkdir(parents=True, exist_ok=True)
    (out / "backup_report.json").write_text(json.dumps(report, indent=2))
    if Path(a.manifest).resolve() != (out / "MANIFEST.sha256.json").resolve():
        shutil.copy(a.manifest, out / "MANIFEST.sha256.json")
    for f in ([] if not a.stage else ("comfyui_venv_pip_freeze.txt", "versions.txt", "custom_nodes_commits.tsv", "models_present.tsv")):
        shutil.copy(Path(a.stage) / "env" / f, out / f)
    shutil.rmtree(ver, ignore_errors=True)
    ok = private and not lfs_mismatch and not not_listed and not missing and not bad and report["remote_manifest_equals_local"]
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()}), flush=True)
    print("BACKUP_VERIFIED" if ok else "BACKUP_FAILED", flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
