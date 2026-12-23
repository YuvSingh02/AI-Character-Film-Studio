#!/usr/bin/env python3
"""Final instance audit (no downloads). Lists the private HF repo tree with metadata (LFS sha256 for large
files, git blob id for small files) and checks, BY CONTENT, that every file in the audited instance paths
exists somewhere in the private repo. Files not found are classified:
  official  - a pinned public model re-downloadable from its official repo (sha256 in configs/*.lock / restore scripts)
  derived   - a working copy that a script regenerates (ComfyUI/input/acfs copies, workflow working copies)
  MISSING   - important and only on the instance  -> NOT safe to destroy
Writes benchmarks/backup-final-audit/audit.json and prints AUDIT_OK / AUDIT_MISSING n.
HF_TOKEN from the environment."""
import hashlib, json, os, sys
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi
REPO = "yuvraj1205/ai-character-film-studio-private"; C = Path("/workspace/acfs-env/ComfyUI"); A = Path("/workspace/acfs")
AUDIT = [C / "output", C / "models/loras", C / "custom_nodes/comfyui_controlnet_aux/ckpts", A / "benchmarks", A / "character", A / "datasets",
         C / "models/diffusion_models", C / "models/text_encoders", C / "models/vae", C / "input/acfs"]
OFFICIAL = {"krea2_turbo_fp8_scaled.safetensors", "qwen3vl_4b_fp8_scaled.safetensors", "wan_2.1_vae.safetensors"}
# Phase 8A/8B: the WAN 2.2 I2V files, text encoder, lightx2v and Instareal LoRAs (official repos, sha256 in configs/phase8a_models.json)
_m = A / "configs/phase8a_models.json"
if _m.exists(): OFFICIAL |= {Path(f["file"]).name for s in json.load(open(_m))["sets"].values() for f in s}
AUDIT += [Path("/workspace/instance-evidence")]
SKIP_PARTS = {".cache", "__pycache__", ".git", "backup-final-audit", "backup-final-audit-67571204"}  # the audit output itself is uploaded after the run
api = HfApi(); hf256, hfblob, n = {}, {}, 0
for f in api.list_repo_tree(REPO, recursive=True, expand=True):
    if not hasattr(f, "size"): continue
    n += 1
    if f.lfs: hf256[f.lfs.sha256] = f.path
    if getattr(f, "blob_id", None): hfblob[f.blob_id] = f.path
def hashes(p):
    h = hashlib.sha256(); g = hashlib.sha1(); size = p.stat().st_size; g.update(f"blob {size}\0".encode())
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""): h.update(b); g.update(b)
    return h.hexdigest(), g.hexdigest(), size
import subprocess
# files committed to GitHub and unmodified on the instance are backed up there (public repo: text and previews only)
tracked = set(subprocess.run(["git", "-C", str(A), "ls-files"], capture_output=True, text=True).stdout.split("\n"))
dirty = {l[3:] for l in subprocess.run(["git", "-C", str(A), "status", "--porcelain"], capture_output=True, text=True).stdout.split("\n") if l and not l.startswith("??")}
gh_clean = {str(A / t) for t in tracked - dirty if t}
rep = {"hf_files": n, "found": 0, "github": 0, "official": [], "derived": [], "missing": [], "bytes_checked": 0}
for root in AUDIT:
    if not root.exists(): continue
    for p in sorted(root.rglob("*")):
        if not p.is_file() or SKIP_PARTS & set(p.parts) or p.name in ("put_loras_here", "put_diffusion_model_files_here", "put_text_encoders_here", "put_vae_here"): continue
        s, b, size = hashes(p); rep["bytes_checked"] += size
        if s in hf256 or b in hfblob: rep["found"] += 1; continue
        rel = str(p)
        if rel in gh_clean: rep["github"] += 1
        elif p.name in OFFICIAL: rep["official"].append(rel)
        elif rel.startswith(str(C / "input/acfs")): rep["derived"].append(rel)  # copies made by scripts from backed-up files
        else: rep["missing"].append(dict(path=rel, bytes=size, sha256=s))
out = Path(os.environ.get("AUDIT_OUT", str(A / "benchmarks/backup-final-audit"))); out.mkdir(parents=True, exist_ok=True)
json.dump(rep, open(out / "audit.json", "w"), indent=1)
json.dump({k: (len(v) if isinstance(v, list) else v) for k, v in rep.items()} | {"official": rep["official"], "missing": rep["missing"]}, open(out / "audit_summary.json", "w"), indent=1)
print("HF files", n, "| local found", rep["found"], "| github", rep["github"], "| official", len(rep["official"]), "| derived", len(rep["derived"]), "| missing", len(rep["missing"]), "| GB checked", round(rep["bytes_checked"] / 1e9, 2))
for m in rep["missing"][:60]: print("MISSING", m["bytes"], m["path"])
print("AUDIT_OK" if not rep["missing"] else f"AUDIT_MISSING {len(rep['missing'])}")
