#!/usr/bin/env python3
"""Phase 9B (owner, 2026-12-24): 13 F05 photographs guided by private reference posts (never fed to the model).
Prompts and seeds verbatim from the owner's private shots.json (kept off GitHub: it links the reference posts). Settings = the tested Phase 9A extended-2 graph:
Krea 2 Turbo FP8, Z3lv4F05 ckpt 1000 at 0.96 -> Elusarca slider 0.6, 8 steps, CFG 1, er_sde/simple, batch 1.
Size = nearest 16-multiple at about 1-1.3 MP: 3:4 960x1280 (1.23 MP), 4:5 1024x1280 (1.31), 1:1 1088x1088 (1.18).
Writes phase9b_pilot_prompts.json (02, 06, 13) and phase9b_rest_prompts.json (the other 10)."""
import json
base = json.load(open("configs/phase9a_ext2_prompts.json")); shots = json.load(open(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "/tmp/p9b_zip/shots.json"))  # private owner file, not in git
SIZE = {"3:4": (960, 1280), "4:5": (1024, 1280), "1:1": (1088, 1088)}
EL = "krea/style/krea-smartphone-photo-slider.safetensors"; PILOT = (2, 6, 13)
def item(s):
    w, h = SIZE[s["aspect"]]; n = f"P9B_{s['number']:02d}"
    return {"shot": s["number"], "aspect": s["aspect"], "seed": s["seed"], "width": w, "height": h, "megapixels": round(w * h / 1e6, 2),
            "prompt": s["prompt"], "character": True, "id": n, "n": n, "title": f"phase 9B shot {s['number']:02d}", "arm": "P9B",
            "prompt_style": "shots.json verbatim", "reference_sha256": s["sha256"], "steps": 8, "extra_lora": {"name": EL, "strength": 0.6}}
keep = {k: base[k] for k in ("checkpoint", "lora_file", "lora_strength", "trigger", "unet", "width", "height", "steps", "cfg", "sampler", "scheduler", "batch_size", "style_loras")}
assert keep["lora_strength"] == 0.96 and keep["cfg"] == 1 and keep["sampler"] == "er_sde" and keep["scheduler"] == "simple" and keep["batch_size"] == 1, keep
for name, sel in (("pilot", [s for s in shots if s["number"] in PILOT]), ("rest", [s for s in shots if s["number"] not in PILOT])):
    cfg = dict(keep, phase=f"9B {name}", budget=13, images=[item(s) for s in sel])
    json.dump(cfg, open(f"configs/phase9b_{name}_prompts.json", "w"), indent=1, ensure_ascii=False); print("9B_CONFIG_OK", name, len(sel))
