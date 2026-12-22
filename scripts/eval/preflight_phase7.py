#!/usr/bin/env python3
"""Phase 7 preflight on the GPU box, BEFORE anything is queued (stdlib only).
Checks: every node type of Mick's Krea 2 IMG workflow + AutoCropFaces is registered; the exact model, text
encoder, VAE and LoRA names are selectable; ComfyUI runs with HF_HUB_OFFLINE=1 and USE_HUB_KERNELS=0; the
reference data is present; the 26 benchmark workflows build and pass the diff check; and the editor's own
graphToPrompt() accepts one of them (editor_prompt_check.py, no queue). Prints PREFLIGHT_OK or exits 1."""
import argparse, glob, json, os, subprocess, sys, urllib.request
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--port", type=int, default=8388); ap.add_argument("--evidence", required=True)
ap.add_argument("--pw-python", default="/workspace/pw-venv/bin/python")
ap.add_argument("--mode", default="bench", choices=["bench", "7a"])
a = ap.parse_args()
R, C, E = Path(a.repo), Path(a.comfy), Path(a.evidence); E.mkdir(parents=True, exist_ok=True)
base = f"http://127.0.0.1:{a.port}"
get = lambda p: json.loads(urllib.request.urlopen(base + p, timeout=60).read())
prim = json.load(open(R / "configs/primary_lora.json"))["primary"]
fails, notes = [], []
def check(ok, msg):
    (notes if ok else fails).append(("ok   " if ok else "FAIL ") + msg)

info = get("/object_info")
wf = json.load(open(R / "workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"))
FRONTEND_ONLY = {"MarkdownNote", "Note", "MickmumpitzLabel"}  # MickmumpitzLabel = Mickmumpitz-Nodes web/js/label.js, no server class
need = sorted({n["type"] for n in wf["nodes"]} - FRONTEND_ONLY | {"AutoCropFaces", "LoadImage"})
for t in need:
    check(t in info, f"node type {t}")
exts = get("/extensions")
check(any(e.endswith("ComfyUI-Mickmumpitz-Nodes/js/label.js") or "Mickmumpitz" in e and e.endswith("label.js") for e in exts), "frontend extension MickmumpitzLabel (label.js) served")
opt = lambda cls, inp: info.get(cls, {}).get("input", {}).get("required", {}).get(inp, [[]])[0]
check("krea2_turbo_fp8_scaled.safetensors" in opt("UNETLoader", "unet_name"), "UNET krea2_turbo_fp8_scaled")
check("qwen3vl_4b_fp8_scaled.safetensors" in opt("CLIPLoader", "clip_name"), "CLIP qwen3vl_4b_fp8_scaled")
check("krea2" in opt("CLIPLoader", "type"), "CLIPLoader type krea2")
check("wan_2.1_vae.safetensors" in opt("VAELoader", "vae_name"), "VAE wan_2.1_vae")
check(prim["lora_name_in_workflow"] in opt("LoraLoaderModelOnly", "lora_name"), "LoRA " + prim["lora_name_in_workflow"])

pids = [p for p in os.listdir("/proc") if p.isdigit()]
env_ok = False
for p in pids:
    try:
        cmd = open(f"/proc/{p}/cmdline", "rb").read().replace(b"\0", b" ").decode()
        if "main.py" in cmd and f"--port {a.port}" in cmd:
            env = open(f"/proc/{p}/environ", "rb").read().split(b"\0")
            env_ok = b"HF_HUB_OFFLINE=1" in env and b"USE_HUB_KERNELS=0" in env
    except OSError:
        pass
check(env_ok, "ComfyUI process has HF_HUB_OFFLINE=1 and USE_HUB_KERNELS=0")

check((R / "character/approved/master_F05_s2603051.png").exists(), "master F05 image")
if a.mode == "bench":
    for p in ("p1", "p2"):
        n = len(glob.glob(str(C / f"output/eval_krea2/{p}/1000/*.png")))
        check(n == 13, f"Phase 6 baseline {p}/1000 images: {n}/13")

for pas, seed in ((("b1", 101), ("b2", 202)) if a.mode == "bench" else ()):
    out = E / f"wf_{pas}"
    r = subprocess.run([sys.executable, str(R / "scripts/eval/make_krea_eval_workflows.py"), "--repo", str(R), "--pass-name", pas,
                        "--steps", "1000", "--seed", str(seed), "--prompts-file", "configs/phase7_bench_prompts.json", "--out", str(out)],
                       capture_output=True, text=True)
    check(r.returncode == 0 and "WORKFLOWS_OK 13" in r.stdout, f"build {pas} workflows: {r.stdout.strip() or r.stderr.strip()[-200:]}")
if a.mode == "7a":
    r = subprocess.run([sys.executable, str(R / "scripts/eval/make_krea_7a_workflows.py"), "--repo", str(R), "--out", str(E / "wf_7a")], capture_output=True, text=True)
    check(r.returncode == 0 and "WORKFLOWS_7A_OK 20" in r.stdout, "build 7A workflows: " + (r.stdout.strip() or r.stderr.strip()[-200:]))
first = sorted(glob.glob(str(E / ("wf_b1/b1_1000_*.json" if a.mode == "bench" else "wf_7a/7a_01_*.json"))))[0]
r = subprocess.run([a.pw_python, str(R / "scripts/validation/editor_prompt_check.py"), "--workflow", first, "--out", str(E / "editor_check"),
                    "--port", str(a.port)], capture_output=True, text=True)
check("EDITOR_PROMPT_OK" in r.stdout, "editor graphToPrompt check on " + Path(first).name)

(E / "preflight.txt").write_text("\n".join(notes + fails) + "\n")
print("\n".join(notes + fails))
print("PREFLIGHT_OK" if not fails else f"PREFLIGHT_FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
