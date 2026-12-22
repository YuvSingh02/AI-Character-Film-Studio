#!/usr/bin/env python3
"""Build per-image working copies of Mick's original Krea 2 IMG workflow for the Phase 6 checkpoint eval.

Starts from workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json (sha256 e36c85f2…fbe8af, unchanged) and
changes ONLY:
  #1  UNETLoader           unet_name   krea2_turbo_nvfp4 -> krea2_turbo_fp8_scaled   (D1, same as Phase 2; already installed)
  #28 LoraLoaderModelOnly  lora_name   Mick's private LoRA -> krea/Z3lv4F05_krea2_v1_<step>.safetensors (strength 0.96 kept)
  #4  CLIPTextEncode       text        Mick's prompt -> eval prompt (configs/phase6_eval_prompts.json)
  #7  KSampler             seed/control random/randomize -> <seed>/fixed (identical seeds across checkpoints)
  #20 SaveImage            prefix      krea_2pass -> eval_krea2/<pass>/<step>/<prompt id>_s<seed>
Everything else (1920x1080, 10 steps, cfg 1, er_sde, simple, qwen3vl_4b_fp8_scaled, wan_2.1_vae, ImageAddNoise 0.02) is Mick's.
Each output file is verified by a structural diff against the original: only those 5 widget paths may differ.
"""
import argparse, copy, hashlib, json, pathlib

ORIG = "workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"
ORIG_SHA = "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"


def diff(a, b, p=""):
    if type(a) != type(b):
        return [p]
    if isinstance(a, dict):
        return [x for k in set(a) | set(b) for x in diff(a.get(k), b.get(k), f"{p}/{k}")]
    if isinstance(a, list):
        if len(a) != len(b):
            return [p]
        return [x for i, (u, v) in enumerate(zip(a, b)) for x in diff(u, v, f"{p}/{i}")]
    return [] if a == b else [p]


ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--pass-name", required=True)
ap.add_argument("--steps", nargs="+", type=int, required=True)
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--prompts-file", default="configs/phase6_eval_prompts.json")
a = ap.parse_args()
R = pathlib.Path(a.repo)
raw = (R / ORIG).read_bytes()
assert hashlib.sha256(raw).hexdigest() == ORIG_SHA, "original workflow changed"
orig = json.loads(raw)
ev = json.load(open(R / a.prompts_file))["checkpoint_eval"]
prompts = dict(ev["prompts"]); prompts["X_leak"] = ev["leak_check"]
idx = {n["id"]: i for i, n in enumerate(orig["nodes"])}
allowed = {f"/nodes/{idx[1]}/widgets_values/0", f"/nodes/{idx[28]}/widgets_values/0", f"/nodes/{idx[4]}/widgets_values/0",
           f"/nodes/{idx[7]}/widgets_values/0", f"/nodes/{idx[7]}/widgets_values/1", f"/nodes/{idx[20]}/widgets_values/0"}
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
plan = []
for st in a.steps:
    for pid, text in prompts.items():
        w = copy.deepcopy(orig); N = {n["id"]: n for n in w["nodes"]}
        N[1]["widgets_values"][0] = "krea2_turbo_fp8_scaled.safetensors"
        N[28]["widgets_values"][0] = f"krea/Z3lv4F05_krea2_v1_{st:09d}.safetensors"
        N[4]["widgets_values"][0] = text
        N[7]["widgets_values"][0] = a.seed; N[7]["widgets_values"][1] = "fixed"
        prefix = f"eval_krea2/{a.pass_name}/{st}/{pid}_s{a.seed}"
        N[20]["widgets_values"][0] = prefix
        d = set(diff(orig, w))
        assert d <= allowed, sorted(d - allowed)
        f = out / f"{a.pass_name}_{st}_{pid}_s{a.seed}.json"
        f.write_text(json.dumps(w, indent=2))
        plan.append({"file": str(f), "step": st, "prompt_id": pid, "seed": a.seed, "prefix": prefix, "changed": sorted(d)})
(out / "plan.json").write_text(json.dumps(plan, indent=1))
print("WORKFLOWS_OK", len(plan), "lora strength kept", orig["nodes"][idx[28]]["widgets_values"][1])
