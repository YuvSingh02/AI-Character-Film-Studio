#!/usr/bin/env python3
"""Back up everything that exists only on the GPU instance to the private Hugging Face repo, then verify it.

What is backed up (under <prefix>/ in the private repo):
  comfyui/output/   every generated image (candidates, body edits, pilots, anchors, chain, CCC dataset, face crops)
  comfyui/input/    master, anchors, masks, crop sources
  comfyui/user/     editor settings / saved workflows
  repo_untracked/   files in the repo clone that git ignores or does not track (full-res PNGs, panels, evidence)
  workspace_logs/   /workspace/*.log and /workspace/instance-evidence
  env/              exact environment snapshot (pip freeze, versions) written by this script
Not backed up: model weights (public, re-downloadable, SHA-256 pinned in configs/), venvs (rebuilt from pins).

Verification: a SHA-256 manifest is built from the local files BEFORE upload, uploaded with them, then the whole
prefix is downloaded into an empty temp dir and every file is re-hashed against the manifest.

Usage (on the box): HF_TOKEN must be set in the environment (never printed).
  python backup_instance.py --repo yuvraj1205/ai-character-film-studio-private --prefix backup/instance-2026-12-21
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from huggingface_hub import HfApi, snapshot_download

COMFY = Path("/workspace/acfs-env/ComfyUI")
REPO = Path("/workspace/acfs")
WS = Path("/workspace")
SKIP = {"__pycache__", ".ipynb_checkpoints"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def stage(root):
    """Build a staging dir of hard links / copies laid out as the backup tree."""
    st = root / "stage"
    def add(src, rel):
        dst = st / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)
    for name in ("output", "input", "user"):
        base = COMFY / name
        for p in base.rglob("*"):
            if p.is_file() and not (set(p.parts) & SKIP):
                add(p, Path("comfyui") / name / p.relative_to(base))
    out = sh(f"git -C {REPO} status --porcelain --ignored --untracked-files=all")
    for line in out.splitlines():
        rel = line[3:].strip()
        p = REPO / rel
        if p.is_file() and not (set(p.parts) & SKIP):
            add(p, Path("repo_untracked") / rel)
    for p in list(WS.glob("*.log")) + [q for q in (WS / "instance-evidence").rglob("*") if q.is_file()]:
        add(p, Path("workspace_logs") / p.relative_to(WS))
    env = st / "env"; env.mkdir(parents=True, exist_ok=True)
    (env / "comfyui_venv_pip_freeze.txt").write_text(sh(f"/workspace/acfs-env/uv-venv/bin/uv pip freeze --python {COMFY}/venv/bin/python 2>/dev/null || {COMFY}/venv/bin/python -m pip freeze --all"))
    (env / "versions.txt").write_text("\n".join([
        "date_utc: " + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "python: " + sh(f"{COMFY}/venv/bin/python --version").strip(),
        "torch: " + sh(f"{COMFY}/venv/bin/python -c 'import torch;print(torch.__version__, torch.version.cuda)'").strip(),
        "driver/gpu: " + sh("nvidia-smi --query-gpu=driver_version,name,memory.total --format=csv,noheader").strip(),
        "comfyui: " + sh(f"git -C {COMFY} describe --tags --always; git -C {COMFY} rev-parse HEAD").replace("\n", " ").strip(),
        "playwright: " + sh("/workspace/pw-venv/bin/python -m pip show playwright 2>/dev/null | grep -i ^version").strip(),
        "repo HEAD: " + sh(f"git -C {REPO} rev-parse HEAD").strip(),
    ]) + "\n")
    nodes = []
    for d in sorted((COMFY / "custom_nodes").iterdir()):
        if (d / ".git").exists():
            nodes.append(f"{d.name}\t{sh(f'git -C {d} rev-parse HEAD').strip()}\t{sh(f'git -C {d} remote get-url origin').strip()}")
    (env / "custom_nodes_commits.tsv").write_text("\n".join(nodes) + "\n")
    models = [f"{p.relative_to(COMFY / 'models')}\t{p.stat().st_size}" for p in sorted((COMFY / "models").rglob("*.safetensors"))]
    (env / "models_present.tsv").write_text("\n".join(models) + "\n")
    return st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--prefix", required=True)
    ap.add_argument("--workdir", default="/workspace/backup_tmp")
    a = ap.parse_args()
    tok = os.environ.get("HF_TOKEN")
    if not tok:
        sys.exit("HF_TOKEN not set")
    api = HfApi(token=tok)
    if not api.repo_info(a.repo).private:
        sys.exit("STOP: target repo is not private")
    root = Path(a.workdir); shutil.rmtree(root, ignore_errors=True); root.mkdir(parents=True)
    st = stage(root)
    files = sorted(p for p in st.rglob("*") if p.is_file())
    manifest = {str(p.relative_to(st)): {"sha256": sha(p), "bytes": p.stat().st_size} for p in files}
    (st / "MANIFEST.sha256.json").write_text(json.dumps(manifest, indent=1))
    total = sum(v["bytes"] for v in manifest.values())
    print(f"staged {len(manifest)} files, {total/1e6:.1f} MB", flush=True)
    api.upload_folder(repo_id=a.repo, folder_path=str(st), path_in_repo=a.prefix,
                          commit_message=f"Instance backup {a.prefix} ({len(manifest)} files)")
    print("uploaded", flush=True)
    # verify: fresh download of the prefix into an empty dir, re-hash every file
    ver = Path(tempfile.mkdtemp(dir=root))
    snapshot_download(repo_id=a.repo, allow_patterns=[f"{a.prefix}/*"], local_dir=str(ver), token=tok)
    got = ver / a.prefix
    bad, missing = [], []
    for rel, v in manifest.items():
        p = got / rel
        if not p.exists():
            missing.append(rel)
        elif sha(p) != v["sha256"]:
            bad.append(rel)
    remote_manifest = json.loads((got / "MANIFEST.sha256.json").read_text())
    report = {"repo": a.repo, "prefix": a.prefix, "files": len(manifest), "bytes": total,
              "missing": missing, "hash_mismatch": bad, "remote_manifest_matches": remote_manifest == manifest,
              "verified_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (REPO / "benchmarks/backup").mkdir(parents=True, exist_ok=True)
    (REPO / "benchmarks/backup/backup_report.json").write_text(json.dumps(report, indent=2))
    shutil.copy(st / "MANIFEST.sha256.json", REPO / "benchmarks/backup/MANIFEST.sha256.json")
    for f in ("comfyui_venv_pip_freeze.txt", "versions.txt", "custom_nodes_commits.tsv", "models_present.tsv"):
        shutil.copy(st / "env" / f, REPO / "benchmarks/backup" / f)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()}))
    print("BACKUP_VERIFIED" if not bad and not missing and report["remote_manifest_matches"] else "BACKUP_FAILED")
    shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
