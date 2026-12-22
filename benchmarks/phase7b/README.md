# Phase 7B — Instagram reference scenes, checkpoint 1000

Text-only evidence. The 12 PNGs, face crops, contact sheets, F05 face-comparison sheets and review pages are **private**:
HF `yuvraj1205/ai-character-film-studio-private` → `eval/phase7b_instagram_ckpt1000/` (`HF_OK 88 verified 0 bad`).

## Environment
- Reused the Phase 7A box, instance 67376661 (RTX 5070 Ti 16 GB). Nothing was installed or downloaded.
- ComfyUI was up, FP8 Turbo was present, LoRA sha `9ba5854f…` OK, original workflow sha `e36c85f2…` OK.
- The box repo was pulled to `e028b70`. The box's own 7A metadata (full paths) was kept as `phase7a/run/metadata_box_fullpaths.json`.

## Reference conditioning
- Mick's `260713_MICKMUMPITZ_KREA-2-IMG_1-0.json` is **text-to-image only**: UNETLoader → LoRA → CLIPTextEncode → KSampler on EmptyLatentImage → VAEDecode → ImageAddNoise → Save.
- It has no LoadImage, img2img, reference latent, ControlNet or IPAdapter node.
- Per the owner rule, the run is prompt-only. No models or nodes were added.
- The six reference photos arrived after the run (owner zip, 2026-12-23). The run itself was prompt-only. Display copies (≤380 px WebP) are on the box under `benchmarks/phase7b/refs_private/` and in private HF; they are **not** on GitHub.
- Reference sheets (Original | A | B): `make_ref_sheets_7b.py` → `run/sheets/reference_01..06.jpg` (private). Reference QC: `qc_reference.json`, `qc/reference_report.md`.

## Settings
- Krea 2 Turbo FP8, `Z3lv4F05_krea2_v1_000001000.safetensors` at 0.96, 10 steps, CFG 1, er_sde/simple, batch 1.
- Portrait 896×1152 for refs 01, 02, 05 and 06; landscape 1152×896 for refs 03 and 04.
- Seeds 72001–72012: two per reference, A then B.
- Prompt = character prefix + scene + style paragraph, verbatim (`configs/phase7b_instagram_prompts.json`).
- Working copies change the same 8 fields as 7A, asserted by structural diff. Queued through the real ComfyUI editor.

## Run
```
WORKFLOWS_7B_OK 12 changed fields per file: 8
20:09:36 7b_ref01_outdoor_black_A success 16.1 s   -> image 01 gate: GATE_OK
20:12:30 7b_ref06_premium_gym_B success 12.1 s
lora-key-not-loaded lines in ComfyUI log: 0
ADVISORY ref05_night_garden_A more than one face detected 2   (2nd = dress fabric, checked visually)
P7B_POST_OK 12
HF_OK 88 verified 0 bad
20:14:12 PHASE7B_RUN_DONE
```
- **Results:** 12/12 success, 0 OOM. Validation confirmed the sent prompt, seed, latent size, LoRA and settings for every image.
- **Speed:** sum of per-image times 149.7 s, mean 12.5 s (16.1 s first, about 12.1 s after). Wall time 20:09:10–20:12:30 (3 min 20 s).
- **Peak VRAM:** 15,869 MiB. No `--lowvram` needed.
- **Box time:** about 5 min including post-processing and backup (20:09–20:14 UTC).

## QC (`qc_scores.json`, `qc/qc_report.md`)
Identity is judged against F05 only.

| | PASS | REVIEW | FAIL |
|---|---|---|---|
| Character identity | **2** | 7 | 3 |
| Overall | **2** | 5 | 5 |

Main findings:
- **Identity:** the identity drifts toward each scene's "Instagram" look: glam makeup at night, an older face in the satin shots, a different woman at the café. Only 01 A and 06 B clearly read as F05.
- **Continuity 01 → 02 failed:** both ref-02 images moved to a street café in a black button-up shirt. Text-to-image cannot see image 01; "same as reference 01" carries no information to the model.
- **Car selfie:** both renders are third-person shots of her holding a phone, not her own front-camera view.
- **Flash:** the gold-gown and gym shots lack the direct-flash look. Night garden got it right.
- **What worked:** clothing (9/12) and camera (10/12) mostly followed the text, and smartphone realism was 12/12.

## Reference match (vs the private reference photos; identity still vs F05 only)

| | PASS | REVIEW | FAIL |
|---|---|---|---|
| Reference match | **2** | 6 | 4 |

- Only **12 (gym B)** passes both identity and reference match.
- Best matches: gym (06 A/B, near match) and gold gown (03, garment near-identical; flash look and offset framing missing).
- Night garden (05): pose and flash light match; the sequinned halter became smooth satin.
- Black outfit (01): setting matches, but the deep forward lean is missing.
- Table second pose (02): wrong outfit and setting. Car selfie (04): wrong perspective.
