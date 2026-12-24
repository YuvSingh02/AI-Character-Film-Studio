#!/usr/bin/env python3
"""Phase 9A extended config (owner, 2026-12-24): 40 new images = 5 arms x 4 scenes x the same 2 seeds.
Scenes: S1 close portrait, S2 candid cafe, S5 night flash, S8 poolside. Prompts = the B prompts from phase9a, unchanged.
  B8   B at 8 steps (no style LoRA)
  E10  B, 10 steps + Elusarca smartphone slider 1.0      E15  ... 1.5   (no colour-correct node: raw LoRA effect,
  R07  B, 10 steps + Krea-2-Realism-LoRA 0.7             R10  ... 1.0    saturation is measured instead)
F05 checkpoint 1000 stays at 0.96 in every image; the style LoRA is chained after it. The comparison baseline is the
existing B images (same prompt, seed, size)."""
import json
base = json.load(open("configs/phase9a_benchmark_prompts.json")); B = {(i["shot"], i["seed"] % 10): i for i in base["images"] if i["arm"] == "B"}
EL, RE = "krea/style/krea-smartphone-photo-slider.safetensors", "krea/style/krea2_realism_lora.safetensors"
arms = [("B8", None, 8), ("E10", (EL, 1.0), 10), ("E15", (EL, 1.5), 10), ("R07", (RE, 0.7), 10), ("R10", (RE, 1.0), 10)]
imgs = []
for arm, ex, steps in arms:
    for shot in (1, 2, 5, 8):
        for k in (1, 2):
            b = B[(shot, k)]; it = {x: b[x] for x in ("shot", "aspect", "seed", "width", "height", "megapixels", "prompt", "character")}
            it.update(id=f"{arm}_S{shot}_{k}", n=f"{arm}_S{shot}_{k}", title=f"arm {arm} shot {shot} seed {k}", arm=arm, prompt_style="b", baseline=b["id"])
            if steps != 10: it["steps"] = steps
            if ex: it["extra_lora"] = {"name": ex[0], "strength": ex[1]}
            imgs.append(it)
assert len(imgs) == 40
cfg = {k: base[k] for k in ("checkpoint", "lora_file", "lora_strength", "trigger", "unet", "width", "height", "steps", "cfg", "sampler", "scheduler", "batch_size", "identity", "quality_B")}
cfg.update(phase="9A extended: B8, Elusarca 1.0/1.5, Realism 0.7/1.0 x S1,S2,S5,S8 x 2 seeds = 40", budget=40, images=imgs,
           style_loras={"elusarca": {"file": "krea-smartphone-photo-slider.safetensors", "repo": "reverentelusarca/elusarcas-krea2-smartphone-photography-lora", "bytes": 28627768,
                                     "sha256": "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce", "licence": "krea-2-community-license (card)"},
                        "realism": {"file": "krea2_realism_lora.safetensors", "repo": "gokaygokay/Krea-2-Realism-LoRA", "bytes": 469288512,
                                    "sha256": "6c38a7934c54a56e0f67753660a4500a094d6dce28a0ee4a0d1dc9f4975d32d2", "licence": "krea-2-community-license (card)"}})
json.dump(cfg, open("configs/phase9a_ext_prompts.json", "w"), indent=1, ensure_ascii=False); print("9A_EXT_CONFIG_OK", len(imgs))
