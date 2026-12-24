# Phase 9A extended — 8 steps on B prompts + two style LoRAs (2026-12-24)

**Scope:** 40 new images, exactly the cap. 4 scenes (S1 close portrait, S2 candid café, S5 night flash, S8 poolside) × the same 2 seeds × 5 arms. Each arm is compared with the existing B images (same prompt, seed and size).
- **Instance:** RTX 5070 Ti 67700466, the same box as the 64-image benchmark.
- **Settings:** F05 checkpoint 1000 at 0.96 in every image. No upscaling, no training.

| Arm | Change vs B |
|---|---|
| B8 | 8 steps instead of 10 |
| E10 / E15 | + Elusarca Smartphone Photography slider at 1.0 / 1.5 (10 steps) |
| R07 / R10 | + Krea-2-Realism-LoRA at 0.7 / 1.0 (10 steps) |

## Style LoRA wiring
- The style LoRA is chained **after** the character LoRA: #28 F05 → new LoraLoaderModelOnly → KSampler. That one node is the only addition to Mick's graph; the builder and the validation both check the chain and the strength.
- **No Color Correct node was added.** The raw LoRA effect is measured instead.

## Downloads (pinned commit, size + HF LFS sha256 before download, local sha256 after → P9A_LORAS_OK)
| File | Repo @ commit | Bytes | sha256 |
|---|---|---|---|
| krea-smartphone-photo-slider.safetensors | reverentelusarca/elusarcas-krea2-smartphone-photography-lora @ de7c66a2f0 | 28,627,768 | 6468a577…a2ce (matches the Civitai hash 6468A57747) |
| krea2_realism_lora.safetensors | gokaygokay/Krea-2-Realism-LoRA @ 32f0436ac1 (bonticario is a byte-identical mirror) | 469,288,512 | 6c38a793…32d2 |

## Run
- **Result:** 40/40 success, `P9AX_POST_OK 40`. Each job the editor sent was checked for the step count, the style LoRA name and strength, and the chain 28 → X → 7.
- **Time per image (mean):** B8 24.3 s · E10 28.8 s · E15 28.3 s · R07 29.6 s · R10 28.5 s.
- **Total:** batch 10:07–10:28 UTC.
- **Peak VRAM** 15,869 / 16,303 MiB.
- **Peak RAM used 27.6 GB** of the 30.1 GiB container limit (swap 357 MiB). This is high: two extra LoRA files are held in RAM. Watch it if more LoRAs are stacked.

## Finding 1 — the Krea-2-Realism-LoRA was NOT applied (invalid arms R07 / R10)
- **Cause:** its keys are in diffusers/PEFT format (`base_model.model.blocks.N…lora_A/B`). ComfyUI v0.28.2 did not map them. The ComfyUI log has **1,056 "lora key not loaded" warnings, all `base_model.model.*`**: 528 keys × 2 strengths.
- **Effect:** R07 and R10 are pixel-identical to each other in 3 of 4 checked images (mean abs diff 0.0), and to B in 2 (0.0). Face-crop texture is 176.4 / 176.8 vs B 176.2.
- **What would fix it** (needs approval; not done): a key-renamed copy (`base_model.model.` → `diffusion_model.`), a ComfyUI version that maps PEFT keys for Krea 2, or a ComfyUI-format release of the LoRA. The Elusarca LoRA uses `diffusion_model.*` keys, the same as our F05 LoRA, and loaded fully.

## Finding 2 — B8 vs B
- Same look, prompt adherence and identity. The images differ in detail (mean abs diff 8–18/255), not in quality.
- Face-crop texture 168 vs 176. **About 12 % faster** (24.3 vs 27.7 s).
- This confirms the A8 vs A result: 8 steps is fine.

## Finding 3 — Elusarca slider (by eye, plus aids)
| | E10 (1.0) | E15 (1.5) |
|---|---|---|
| Skin texture (face-crop high-frequency energy; B 176) | **380**: visible pores, freckles, fine grain | **574**: strong grain, freckles everywhere, can look noisy |
| Brightness (mean V; B 116) | 129 (brighter, airier) | 137 (brighter still, highlights near clipping in S1) |
| Saturation (B 99) | 104 (+4 %); warmer skin | 102; **not** the heavy oversaturation the card warns about, at our settings |
| Lighting | more like a phone's auto-exposure: lifted shadows, flatter, bright flash in S5 | same, more so |
| Background / scene | busier, more lived-in rooms and cafés (clutter, real-world mess) | same |
| Hair | finer flyaways | same |
| Identity vs F05 | close in S2 and S5; S1 seed 2 turns her gaze away; **S8 body proportions soften** (wider waist and hips) | **face drifts younger and rounder in S5, more freckled than F05**; least like the master |
| Smartphone authenticity | **highest of all arms tested**: reads as an unedited phone photo | strong, but grain and brightness start to look like an effect |

## Verdict
1. **Adopt 8 steps** (B8): no visible loss and 12–15 % faster, confirmed twice.
2. **Elusarca at 1.0 is the realism candidate.** It gives the clearest smartphone authenticity and skin texture, at the cost of some identity and body-shape drift in full-body shots. At **1.5 it is too strong** for F05: face drift and noisy skin.
3. **Krea-2-Realism: untested.** The LoRA never loaded. Re-test only after a key conversion or a ComfyUI-format file, which needs approval.
4. **Still unsolved in every arm:** wet hair (S8).

## Files
- **Private HF** `eval/phase9a_ext_loras/`:
  - `images/` (40 PNGs; sha256 list in `images.sha256` here);
  - `faces/`;
  - `evidence/`: sheets `shots/S1,S2,S5,S8.jpg` with columns B | B8 | E1.0 | E1.5 | R0.7 | R1.0 and rows seed 1 / seed 2, `faces/S*.jpg` with the F05 master first, `stats.json`, run log, VRAM/RAM CSVs, editor jobs, and `run/lora_keys_not_loaded.log`.
- **GitHub:** config `configs/phase9a_ext_prompts.json`, scripts, this report, checksums.
- **Backup:** private HF `eval/phase9a_ext_loras/`: **HF_OK 283 verified, 0 bad**.
- **Not copied to HF:** the two LoRA files. They are public, pinned by commit and sha256, and re-downloadable with `scripts/setup/fetch_phase9a_loras.py`.

## Time and cost
- **Batch:** about 21 min of generation plus about 3 min of post-processing.
- **Instance:** this step about 0.7 h including downloads, review and backup → ≈ $0.15.
- **Running instance total today:** ≈ 2.9 h ≈ $0.60 (estimate).
