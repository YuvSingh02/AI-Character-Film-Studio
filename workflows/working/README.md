# Working copies

Edited copies of the originals, created only in the phase that needs them. Each file is named `<original-stem>__<phase>-<change>.json` and has its diff recorded in `docs/progress.md`. None exist yet (Phase 0 made no changes).

## `260713_MICKMUMPITZ_KREA-2-IMG_1-0__phase2-candidates.json` (Phase 2)
Copy of the original Krea 2 workflow with only these changes:

| Node | Field | Original | Working copy | Why |
|---|---|---|---|---|
| #1 UNETLoader | unet_name | `krea2_turbo_nvfp4.safetensors` | `krea2_turbo_fp8_scaled.safetensors` | D1: NVFP4 needs Blackwell; RTX 6000 Ada supports FP8 |
| #28 LoraLoaderModelOnly | mode | 0 (active) | 4 (bypassed) | D6: creator's private character LoRA, bypassed for candidate creation |
| #4 CLIPTextEncode | text | creator's 3-character prompt | candidate F01 prompt (the others are set per run from `configs/phase2_candidates.json`) | D5 |
| #6 EmptyLatentImage | width × height | 1920 × 1080 | 1088 × 1440 | owner decision: portrait, head-to-mid-thigh |
| #7 KSampler | seed / control | random / `randomize` | 2603011 / `fixed` (per-image seeds in config) | reproducibility |
| #20 SaveImage | filename_prefix | `krea_2pass` | `phase2/<nn>_<id>_s<seed>` | output naming |

Everything else (10 steps, cfg 1, er_sde, simple, qwen3vl_4b_fp8_scaled, wan_2.1_vae, ImageAddNoise 0.02) is unchanged.
