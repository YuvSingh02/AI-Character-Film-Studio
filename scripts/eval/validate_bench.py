#!/usr/bin/env python3
"""Automated (technical) validation of the Phase 7 benchmark, run after generation and BEFORE manual scoring.
For each of the 26 jobs it checks, from the exact prompt the editor sent (sent/<name>.json) and the output:
  - status success, exactly one output image, which exists, is 1920x1080 and is not blank;
  - LoRA = checkpoint 1000 at 0.96, seed as planned (101/202) with 'fixed' semantics, prompt text = config;
  - Mick's remaining settings: UNET krea2_turbo_fp8_scaled, CLIP qwen3vl_4b_fp8_scaled/krea2, VAE wan_2.1_vae,
    1920x1080 latent, KSampler 10 steps / cfg 1 / er_sde / simple / denoise 1, ImageAddNoise strength 0.02;
  - a face crop exists (eval_sheets.py) and, if counted, how many faces were detected (advisory flag for
    duplicated subjects, e.g. the Phase 6 gown triplets).
Writes validation.json + sha256 of every image. Prints VALIDATION_OK or VALIDATION_FAIL n.
"""
import argparse, hashlib, json, sys
from pathlib import Path
from PIL import Image, ImageStat

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--passes", nargs="+", required=True, help="pass dirs, e.g. benchmarks/phase7-bench/b1 b2")
ap.add_argument("--out", required=True)
a = ap.parse_args()
R, C = Path(a.repo), Path(a.comfy)
cfg = json.load(open(R / "configs/phase7_bench_prompts.json"))["checkpoint_eval"]
prompts = dict(cfg["prompts"]); prompts["X_leak"] = cfg["leak_check"]
prim = json.load(open(R / "configs/primary_lora.json"))["primary"]
MICK = {"1": ("UNETLoader", {"unet_name": "krea2_turbo_fp8_scaled.safetensors"}),
        "2": ("CLIPLoader", {"clip_name": "qwen3vl_4b_fp8_scaled.safetensors", "type": "krea2"}),
        "3": ("VAELoader", {"vae_name": "wan_2.1_vae.safetensors"}),
        "6": ("EmptyLatentImage", {"width": 1920, "height": 1080, "batch_size": 1}),
        "7": ("KSampler", {"steps": 10, "cfg": 1, "sampler_name": "er_sde", "scheduler": "simple", "denoise": 1}),
        "28": ("LoraLoaderModelOnly", {"lora_name": prim["lora_name_in_workflow"], "strength_model": prim["strength"]}),
        "29": ("ImageAddNoise", {"strength": 0.02})}
rows, fails, seen = [], [], set()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for pd in a.passes:
    pd = Path(pd)
    seed = cfg["seed_pass1"] if pd.name == "b1" else cfg["seed_pass2"]
    idx = {(r["step"], r["prompt_id"]): r for r in json.load(open(pd / "eval_index.json"))} if (pd / "eval_index.json").exists() else {}
    for l in (pd / "results.jsonl").read_text().splitlines():
        if not l.strip():
            continue
        r = json.loads(l); probs = []
        key = (pd.name, r["prompt_id"]); seen.add(key)
        if r["status"] != "success": probs.append("status " + str(r["status"]))
        if len(r["outputs"]) != 1: probs.append(f"{len(r['outputs'])} outputs")
        sent = json.load(open(pd / "sent" / (Path(r["file"]).stem + ".json")))
        for nid, (cls, want) in MICK.items():
            n = sent.get(nid, {})
            if n.get("class_type") != cls: probs.append(f"node {nid} is {n.get('class_type')}, want {cls}")
            for k, v in want.items():
                if n.get("inputs", {}).get(k) != v: probs.append(f"{cls}.{k}={n.get('inputs', {}).get(k)!r} want {v!r}")
        if sent.get("7", {}).get("inputs", {}).get("seed") != seed: probs.append(f"seed {sent.get('7', {}).get('inputs', {}).get('seed')} want {seed}")
        if sent.get("4", {}).get("inputs", {}).get("text") != prompts[r["prompt_id"]]: probs.append("prompt text differs from config")
        img = None
        if r["outputs"]:
            o = r["outputs"][0]; img = C / "output" / o["subfolder"] / o["filename"]
            if not img.exists(): probs.append("output missing")
            else:
                im = Image.open(img)
                if im.size != (1920, 1080): probs.append(f"size {im.size}")
                if max(ImageStat.Stat(im.convert("L")).stddev) < 3: probs.append("blank image")
        ix = idx.get((r["step"], r["prompt_id"]), {})
        if not ix.get("face"): probs.append("no face crop")
        fc = ix.get("faces_detected")
        flag = "multiple faces detected" if (fc or 0) > 1 and r["prompt_id"] != "X_leak" else ""
        rows.append({"pass": pd.name, "prompt_id": r["prompt_id"], "seed": seed, "image": str(img) if img else None,
                     "sha256": sha(img) if img and img.exists() else None, "faces_detected": fc, "advisory": flag, "problems": probs})
        if probs: fails.append((pd.name, r["prompt_id"], probs))
expected = {(p, k) for p in [Path(x).name for x in a.passes] for k in prompts}
missing = sorted(expected - seen)
if missing: fails.append(("missing", missing, []))
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
json.dump({"images": rows, "missing": missing, "fail_count": len(fails)}, open(a.out, "w"), indent=1)
for f in fails: print("FAIL", f)
for r in rows:
    if r["advisory"]: print("ADVISORY", r["pass"], r["prompt_id"], r["advisory"], r["faces_detected"])
print("VALIDATION_OK", len(rows)) if not fails else print("VALIDATION_FAIL", len(fails))
sys.exit(1 if fails else 0)
