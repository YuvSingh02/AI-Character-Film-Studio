# Phase 8A — P1 portrait, copy A vs copy B (FP16), 2026-12-23

These are the only two clips generated. Nothing else was generated or trained.
- **Instance:** 67571204, RTX 6000 Ada 48 GB.
- **Source:** Phase 7D Post10/10A_s74063, cropped to 9:16 (no stretch) → `P1_portrait_start_720x1280.png` (sha `e839e9e6…`).
- **Same for both clips:** seed 81001, 720×1280, 81 frames, 16 fps (5.06 s), the same positive prompt (B adds the trigger `Instareal`) and the same negative.

## Models (downloaded 18:27–18:42 UTC, 65.75 GB, every file sha256-checked against the live HF LFS hash → `P8A_MODELS_OK`)
- I2V high/low FP16 (Comfy-Org repack)
- umt5 fp8 text encoder
- wan_2.1_vae
- lightx2v I2V 480p rank32 (Kijai)
- Instareal high/low (Instara)

## Speed-LoRA check (done before B was run)
- **Resolution:** the official lightx2v 720P card states that their 720P distilled model is the 720P base plus the *480P* distillation delta, and that its LoRA is *identical* to the 480P LoRA. So the authors themselves apply this delta at 720p. It is not a native 720p training.
- **Architecture:** a header-only key and shape check (`scripts/video/lora_key_check.py`) against both WAN 2.2 experts:
  - **1053 of 1053 applicable tensors match**, with 0 shape mismatches.
  - 124 targets belong to WAN 2.1's CLIP-image cross-attention (`k_img`, `v_img`, `norm_k_img`, `img_emb`). WAN 2.2 I2V does not have this branch, so they cannot apply.
  - At runtime, ComfyUI skipped exactly those (290 "lora key not loaded" lines, all in that branch, 0 others).
- **Instareal:** 400/400 matched on both experts.
- **Verdict:** compatible. The only caveat is that the distillation was learned at 480p and on WAN 2.1.

## Measured
| | A — official template | B — Mick-style |
|---|---|---|
| Generation time (editor Run → finished) | **1985.9 s (33.1 min)**, including the first load of TE and both FP16 experts | **1001.6 s (16.7 min)** |
| Peak VRAM (nvidia-smi, every 2 s) | **47,223 MiB** of 49,140 | **45,927 MiB** |
| Out-of-memory / partial-load | none | none |
| File | 2.64 MB, h264 at ~4.2 Mbit/s (official SaveVideo "auto") | 30.6 MB, h264 at ~48 Mbit/s (VHS CRF 8) |
| Frames / fps / size | 81 / 16 / 720×1280 | 81 / 16 / 720×1280 |

**Peak VRAM** is what the process held, including ComfyUI's model cache. It is an upper bound on what the job needed.

## Visual comparison (by eye from the sheets, at 1:1 and at frame level; the metrics are only aids)
| Criterion | A | B |
|---|---|---|
| Facial identity across frames | **Holds throughout**: brows, nose, smile and face shape stay F05, including during the big tilt at f60–72 | Holds f0–f60. **From f64 she lifts her chin and opens her mouth as if talking (teeth show)**. Still recognisable, but the face reads less like the source at f76–80 |
| Skin realism / texture | Noticeably **smoother than the source**: freckles and pores fade by f40. Part of this is the low-bitrate official encode | **Closer to the source**: freckles, pores and grain are kept. CRF 8 plus Mick's film grain help |
| Blinking / expressions | Blinks are present but **asymmetric (wink-like) at f4**, plus a squinting smile at f60–72. The smile is natural | A one-eye blink at f56; a soft smile for 3.5 s; then the unrequested open-mouth expression |
| Hair / breathing | Curls move with the head; shoulder motion is visible | Curls move subtly; breathing is subtle |
| Motion vs prompt ("almost still, slight head turn") | **Too much**: she sways and rotates; the face moves 118 px; there is a strong head tilt mid-clip | **Closer to the brief**: the face moves 49 px and the camera is near-still. The end turn is larger than asked |
| Temporal consistency / flicker | No brightness jumps (max step 1.4/255); motion is continuous with no morphing seen | **A brightness lift over the first 3 frames** (+4.2, +2.4 levels ≈ 0.2 s); stable afterwards (mean step 0.26) |
| Background | Stable lake and foliage, no warping seen | Stable, no warping seen |
| Overall photographic realism | Natural light, but soft "AI-smooth" skin | **More photographic** (texture, grain), but the talking mouth at the end breaks the brief |

**Reading the face-NCC metric:** the per-frame NCC of the face against the start image (min A 0.25, B 0.59) mostly measures **pose change**, not identity. A rotates and tilts much more. It is not a face-recognition score.

## Files (private HF `eval/phase8a_i2v_prep/`)
- `videos/P1_portrait_A_fp16_00001_.mp4` (sha `ea56ef7d…`)
- `videos/P1_portrait_B_fp16_00001.mp4` (sha `2a3f72b0…`) and its workflow PNG
- `compare_P1/sheet_frames.jpg`, `sheet_faces.jpg`, `sheet_skin_1to1.jpg`, `strip_*.jpg`, `frames/*.png`
- `run_fp16/` (results, VRAM log, ComfyUI log, editor prompts)
- `compat/`

Text copies are on GitHub (this folder).
