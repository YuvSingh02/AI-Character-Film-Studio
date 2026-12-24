# Phase 9A — realism benchmark, arms A / A8 / B / C (2026-12-24)

**Scope:** 64 images: 4 arms × 8 shots × 2 seeds, owner-approved. No extra models, no upscaling, no training.

**Instance:** Vast 67700466, RTX 5070 Ti 16 GB (Blackwell), driver 620.73, CUDA UMD 13.5, 12 cores.
- Memory: the container memory limit is 30.1 GiB (`memory.max`; the owner expected 16 GB), plus 8 GB swap.
- Disk: 156 GB.
- Price: $0.204/h.

## Setup
- **Restore:** `restore_phase7.sh --mode=7a`, the image-only restore: pinned ComfyUI v0.28.2 plus the phase-7 packs.
- **Models:** Krea 2 Turbo FP8 + Qwen3-VL-4B FP8 TE + wan_2.1_vae, 18.64 GB, all three sha256 OK.
- **LoRA:** checkpoint 1000.
- **Preflight:** PREFLIGHT_OK.
- **Not installed:** WAN, SeedVR2 and any extra LoRA.

## Settings
Mick's original Krea 2 workflow, sha-checked. F05 checkpoint 1000 at 0.96, CFG 1, er_sde/simple, batch 1, FP8, ImageAddNoise 0.02. The identity paragraph is identical in every arm. Seeds are 91000 + 10×shot + k, the same in every arm.

| Arm | Prompt | Size | Steps |
|---|---|---|---|
| A | current style (identity + scene + the 8B "hyperrealistic" quality paragraph) | 1024×1280 (4:5) / 864×1536 (9:16), 1.3 MP | 10 (Mick) |
| A8 | = A | = A | **8** (official Turbo) |
| B | photographic (camera-roll language, one action, named light source, camera position, one imperfection; no hyperrealistic/8k/CGI) | = A | 10 |
| C | = B | **1264×1584 / 1072×1904, 2.0 MP** | 10 |

Prompts: `configs/phase9a_benchmark_prompts.json` (built by `scripts/eval/build_9a_config.py`).

**Validation:** `P9A_POST_OK 64`. Every job the editor sent matched the arm's settings, including 8 steps for A8. One advisory: A8_S5_2 has two faces detected (a passer-by).

## Memory and speed (measured)
- **Pilot (highest resolution, C_S3_1 at 1072×1904):** success in 76.5 s, including the first model load. Peak VRAM 15,091 MiB; peak RAM 8.8 GB.
- **Batch (63 images):** peak **VRAM 15,871 / 16,303 MiB**, peak RAM 12.0 GB used, min RAM available 52 GB, swap 80 MiB, ComfyUI RSS 3.7 GB.
- **Load handling:** ComfyUI used "dynamic VRAM loading" (weights staged and streamed). The weights are the same FP8 files; no quality setting was changed.
- **Per image (editor run, mean):** A 27.6 s · **A8 23.5 s (−15 %)** · B 28.2 s · **C 48.2 s (+75 %)**.
- **Total:** generation 08:29–09:08 UTC, about 39 min for 64 images.

## Results (by eye: full images on per-shot sheets plus face crops next to the F05 master; aids in `stats.json`)
| | A (current) | A8 (8 steps) | B (photo prompts) | C (B at 2 MP) |
|---|---|---|---|---|
| Difference vs A | — | **visually almost identical** to A (same seed, same composition) | different composition: candid, tilted framing, background people, directional light | same look as B with more fine detail |
| Skin at 100 % | smooth, even, slightly "glam" | = A | some pores and freckles, directional light | **clearly the most texture**: pores, freckles, small blemishes (face-crop high-frequency energy 228 vs about 150 for A, A8 and B; partly because the crops have more pixels) |
| Identity vs F05 | **closest**: rounder, softer face like the master | = A | slightly longer and leaner face | slightly older and harsher in S1 and S5; leaner face |
| Lighting | soft and even; S5 "flash" looks like street ambient light | = A | **window light from one side (S1), a real flash look (S5), sun rim light (S6), lamp-only room (S7)** | = B |
| Pose / candidness | centred, frontal, catalogue-like | = A | candid (mid-laugh with a tilt, walking, cross-legged, hand in hair) | = B; S6 seed 2 changed the dress |
| Framing vs brief | **S8 cut at the knees** (asked full body); S4 half-body (asked full body in the mirror) | = A | **S8 full body with feet ✓**; S4 still half-body | = B |
| Text / logos | readable shop sign in S3 | = A | plain shop fronts (as prompted) | = B |
| Not achieved in any arm | wet hair (S8); full-body mirror selfie (S4) | | | |

## Verdict (one variable per arm)
1. **A8 vs A:** no visible quality change and 15 % faster. **Adopt 8 steps** (the official Turbo count), unless you want to keep exactly Mick's 10.
2. **B vs A:** a clear gain in photographic look (light, candidness, framing, fewer readable signs), with **a mild identity cost**: a leaner face. **Adopt the B prompt style**, and watch identity.
3. **C vs B:** more skin detail at 100 %, but **+75 % time** and a slightly older, harsher face in two shots. Not a clear win at Instagram viewing size. **Higher resolution is not adopted by default**; use it for selected finals only, if at all.
4. **Next, if approved:** arm D (a photo LoRA), or a small identity check of B at LoRA strength 1.0, to win back the face shape. Not run: no extra models were approved.

## Files
- **Private HF** `eval/phase9a_realism_bench/`:
  - `images/`: 64 PNGs, sha256 list in `images.sha256` here;
  - `faces/`;
  - `evidence/` (sheets: `shots/S1–S8.jpg`, `faces/S1–S8.jpg`, `contact_sheet.jpg`, `stats.json`; run logs, VRAM and RAM CSVs, editor jobs);
  - `restore/`.
- **GitHub:** text only. Config, scripts, this report and the checksums.

## Time and cost
- **Instance:** about 2.2 h from rental to verified backup. Restore took about 25 min (mostly the 18.6 GB model download at about 18 MB/s), generation 39 min, then QC, and the backup verification about 30 min (616 files re-downloaded one by one).
- **Cost:** ≈ $0.204 × 2.2 h ≈ **$0.45** (estimate; the exact rental start is not visible on the box).

**Backup:** private HF `eval/phase9a_realism_bench/`: **HF_OK 616 verified, 0 bad**.
