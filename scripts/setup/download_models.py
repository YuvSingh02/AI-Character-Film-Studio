#!/usr/bin/env python3
"""Download model files listed in a TSV and verify each against Hugging Face's own LFS SHA-256.

TSV columns: hf_repo  path_in_repo  models_subdir  expected_bytes
Uses huggingface_hub (handles gated repos via the logged-in token, redirects of renamed repos,
and resume). A file whose size or SHA-256 does not match is renamed *.BAD and the run fails.

Usage: python download_models.py configs/models_phase3.tsv --comfy /workspace/acfs-env/ComfyUI --report benchmarks/phase3-downloads/downloads.md
"""
import argparse, hashlib, shutil, sys, time
from pathlib import Path
from huggingface_hub import HfApi, hf_hub_download


def sha256(p, buf=16 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(buf):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tsv")
    ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
    ap.add_argument("--report", required=True)
    a = ap.parse_args()
    api, comfy = HfApi(), Path(a.comfy)
    rows = [l.split("\t") for l in Path(a.tsv).read_text().splitlines() if l.strip() and not l.startswith("#")]
    rep = ["| File | Repo (as resolved) | Bytes | Expected | SHA-256 (HF lfs) | Result | Seconds |", "|---|---|---|---|---|---|---|"]
    ok = True
    for repo, path, sub, want in rows:
        want = int(want)
        info = api.model_info(repo, files_metadata=True)
        sib = next(s for s in info.siblings if s.rfilename == path)
        hf_sha = sib.lfs.sha256
        dest = comfy / "models" / sub / Path(path).name
        dest.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        if not (dest.exists() and dest.stat().st_size == want):
            print(f"== downloading {path} from {info.id} ({want} bytes)", flush=True)
            tmp = comfy / "models" / ".dl"
            got = hf_hub_download(info.id, path, local_dir=tmp)
            shutil.move(got, dest)
        else:
            print(f"== {dest.name} present, verifying", flush=True)
        size, digest = dest.stat().st_size, sha256(dest)
        res = "OK" if size == want and digest == hf_sha else "MISMATCH"
        if res != "OK":
            ok = False
            dest.rename(dest.with_suffix(dest.suffix + ".BAD"))
        rep.append(f"| `{dest.name}` | {info.id} | {size} | {want} | `{digest}` | {res} | {int(time.time() - t0)} |")
        print(res, dest.name, flush=True)
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text("\n".join(rep) + "\n")
    print("\n".join(rep))
    print("DOWNLOADS_OK" if ok else "DOWNLOADS_FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
