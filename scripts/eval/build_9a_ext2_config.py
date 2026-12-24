#!/usr/bin/env python3
"""Phase 9A extended-2 config (owner, 2026-12-24): 24 new images = Elusarca 0.6 / 0.8 / 1.0 at 8 steps
x scenes S1 close portrait, S2 candid cafe, S5 night flash, S8 poolside x the same 2 seeds.
Prompts, sizes and seeds = the B images of phase9a, unchanged. F05 checkpoint 1000 stays at 0.96; the Elusarca
slider is chained after it (no colour-correct node). Baseline = the existing B8 images from phase9a_ext."""
import json
base = json.load(open("configs/phase9a_benchmark_prompts.json")); B = {(i["shot"], i["seed"] % 10): i for i in base["images"] if i["arm"] == "B"}
EL = "krea/style/krea-smartphone-photo-slider.safetensors"
imgs = []
for arm, s in (("E06s8", 0.6), ("E08s8", 0.8), ("E10s8", 1.0)):
    for shot in (1, 2, 5, 8):
        for k in (1, 2):
            b = B[(shot, k)]; it = {x: b[x] for x in ("shot", "aspect", "seed", "width", "height", "megapixels", "prompt", "character")}
            it.update(id=f"{arm}_S{shot}_{k}", n=f"{arm}_S{shot}_{k}", title=f"arm {arm} shot {shot} seed {k}", arm=arm, prompt_style="b",
                      baseline=f"B8_S{shot}_{k}", steps=8, extra_lora={"name": EL, "strength": s})
            imgs.append(it)
assert len(imgs) == 24
cfg = {k: base[k] for k in ("checkpoint", "lora_file", "lora_strength", "trigger", "unet", "width", "height", "steps", "cfg", "sampler", "scheduler", "batch_size", "identity", "quality_B")}
cfg.update(phase="9A extended-2: Elusarca 0.6/0.8/1.0 at 8 steps x S1,S2,S5,S8 x 2 seeds = 24", budget=24, images=imgs,
           style_loras={"elusarca": {"file": "krea-smartphone-photo-slider.safetensors", "repo": "reverentelusarca/elusarcas-krea2-smartphone-photography-lora", "bytes": 28627768,
                                     "sha256": "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce", "licence": "krea-2-community-license (card)"}})
json.dump(cfg, open("configs/phase9a_ext2_prompts.json", "w"), indent=1, ensure_ascii=False); print("9A_EXT2_CONFIG_OK", len(imgs))
