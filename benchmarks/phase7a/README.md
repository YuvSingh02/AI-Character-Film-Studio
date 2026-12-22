# Phase 7A — lifestyle generation, checkpoint 1000 (2026-12-22)

Text-only evidence. The 20 PNGs, face crops, contact sheets, face-comparison sheets and review sheets are **private**:
HF `yuvraj1205/ai-character-film-studio-private` → `eval/phase7a_lifestyle_ckpt1000/` (136 files, re-download verified, `HF_OK 136 verified 0 bad`).
The same files are also on the box under `/workspace/acfs/benchmarks/phase7a/run/` and `ComfyUI/output/phase7a*`.

## Setup
- Instance 67376661. **RTX 5070 Ti 16 GB** (the brief said 5060 Ti 16 GB). Driver 615.71.09, 31 GB RAM, torch 2.13.0+cu130.
- Restore: `restore_phase7.sh --mode=7a`. It fetched only the 3 Krea models (18.64 GB, SHA-256 match), LoRA 1000 (`9ba5854f…`) and the F05 master. No training or CCC models. The 26-image benchmark was not run.
- Mick's original `260713_MICKMUMPITZ_KREA-2-IMG_1-0.json` (sha `e36c85f2…`) was left unchanged. Working copies (`make_krea_7a_workflows.py`) change only unet, lora_name, prompt, width/height, seed and prefix; this is asserted by a structural diff.
- Settings: Krea 2 Turbo FP8, LoRA 0.96, 896×1152, 10 steps, CFG 1, er_sde/simple, batch 1, seeds 71001–71020. Prompts = character prefix + scene + quality suffix, verbatim (`configs/phase7a_lifestyle_prompts.json`).
- All 20 were queued through the real ComfyUI editor (Playwright, `run_ui_batch.py`).

## Run (`run_phase7a.log` excerpt)
```
WORKFLOWS_7A_OK 20 changed fields per file: 8
19:36:10 7a_01_swiss_alps success 32.2 s
19:36:10 image 01 gate: GATE_OK
19:41:04 7a_20_overhead_bedroom success 12.1 s
P7A_POST_OK 20
HF_OK 136 verified 0 bad
19:43:54 PHASE7A_RUN_DONE
```
- 20/20 success. ComfyUI log: 0 OOM, 0 "lora key not loaded", "256 patches attached" ×20.
- Speed: 32.2 s for image 01 (first model load), then **12.1 s per image** for 02–20. Mean 13.1 s; generation wall time 19:35:31–19:41:04 (5 min 33 s).
- **Peak VRAM 15,899 MiB** of 16,303 (nvidia-smi every 2 s, 169 samples). ComfyUI's dynamic VRAM loading handled the card. The `--lowvram` fallback was **not** needed, and precision, strength and quality were unchanged.
- Validation (`p7a_post.py`): sent prompts match the config, 896×1152, not blank, AutoCropFaces face count = 1 on all 20.
- Image hashes, seeds and prompts: `run/metadata.json`.

## QC
Manual comparison of each image against the F05 master face. Full verdicts with reasons: `qc_scores.json`, `qc/qc_report.md`.
Rules: uncertain identity is never PASS; usability PASS needs identity PASS and no FAIL.

| | PASS | target |
|---|---|---|
| Facial identity | **11/20** | 17 — NOT MET |
| Overall usability | **7/20** | 14 — NOT MET |

Main failure modes:
- Identity cannot be confirmed when the face is small, in profile, looking down or eyes closed (02, 04, 08, 10, 16, 18).
- Ageing or face drift (03, 17), and laughing distortion (06).
- Expressions too weak: angry is neutral (14 FAIL); sad has no tear (13); fear is mild (15).
- Extreme low angle rendered as a high angle (19 FAIL).
- Smaller prompt misses: rear view (01), sandal count (02), wet hair (07), suspended foot (10).

Every face that was frontal and reasonably large was a strong match.
