# Phase 7 image benchmark with the primary LoRA (checkpoint 1000) — PLAN, not run (2026-12-22)

**Status:** plan only. No GPU, generation, downloads or training until approved. PRIVATE run, licence risk R1 open.

## What changes and what stays

| Item | Value | Source |
|---|---|---|
| LoRA | `krea/Z3lv4F05_krea2_v1_000001000.safetensors` at **0.96** | owner selection (`configs/primary_lora.json`); 0.96 is Mick's #28 value |
| Workflow | Mick's Krea 2 IMG working copies (`scripts/eval/make_krea_eval_workflows.py`). Only UNET fp8, LoRA file, prompt, fixed seed and save prefix differ; a diff check enforces this | Phase 6 eval |
| Mick settings, unchanged | 1920×1080, 10 steps, cfg 1, er_sde / simple, qwen3vl_4b_fp8_scaled, wan_2.1_vae, ImageAddNoise 0.02 | original JSON |
| Seeds | **101 and 202**, the same as Phase 6, so every image has a paired baseline | owner |
| Prompts | the **same 12 scenarios**, rewritten (`configs/phase7_bench_prompts.json`); leak check unchanged | this plan |
| Images | 12 × 2 seeds = **24 scored**, plus 2 leak checks (scored separately) | |

## Why the prompts change (Phase 6 failures at checkpoint 1000 and nearby)
1. **Ageing and heavy skin in tight frontal close-ups** (E01 on both seeds). → Say "young adult woman in her mid-twenties", "smooth youthful skin", use soft diffused key light and an 85 mm eye-level lens.
2. **Weak expression cues.** Disgust read as a frown (E04, both seeds); tears were missing on seed 202 (E02). → Spell out the facial cues (wrinkled nose, curled upper lip, a single tear on the left cheek). Add a story prop: a carton of spoiled milk.
3. **Character triplicated** in the gown shot (O03 FAIL on both seeds and every checkpoint). → "Single subject, standing alone on the left third of the frame", background guests far and out of focus. Full length is kept, so the difficulty stays.
4. **Not airborne** (R02 seed 202). → "Both feet clearly off the ground … a visible gap of grass beneath her shoes", fast shutter.
5. **Gender flip** at later checkpoints when hair is hidden or in profile (O02, R01). → Explicit "woman" in every prompt, "a few curls showing at the edges of the beanie", "loose curls bouncing", face turned slightly toward the camera.
6. **Extra people** (E03 at later checkpoints). → "Alone in a dark empty hallway; she holds the flashlight herself".
7. **Head cropped off** (O04 at later checkpoints). → "Framed from mid-thigh up with her whole head and some space above it".
8. **Arm stretching** at the worm's-eye angle (L02 at later checkpoints). → "Arms relaxed at her sides".

The prompts describe identity only as "Z3lv4F05, a young adult woman in her mid-twenties". Following the Krea 2 caption preset, they do not re-describe her face or eyes. The curls are mentioned only where hair would otherwise be hidden or out of view.

## Original vs improved prompts
See the reply / `configs/phase7_bench_prompts.json` (`original_prompts` beside `prompts`, plus `phase6_issue` for each).

## Evaluation criteria (same reviewer and rubric as Phase 6, made explicit)
A 24-image PASS requires **all** of:
1. **Identity:** matches master F05 (face shape, features, curls) and reads as an **adult woman about mid-twenties**: no ageing drift, no gender flip.
2. **Single subject:** exactly one instance of her. Others only where the prompt allows (blurred guests in O03).
3. **Framing / angle:** the requested shot size and camera angle; her whole head in frame.
4. **Prompt-specific cue:**
   - E01: brows down, lips pressed;
   - E02: a visible tear;
   - E03: wide eyes and open mouth, one flashlight beam;
   - E04: wrinkled nose and raised lip;
   - L01: camera at ground level, full body;
   - L02: worm's-eye view, looking down;
   - R01: mid-stride, side view;
   - R02: both feet off the ground;
   - O01–O04: the outfit and setting as written.
5. **Realism:** skin, hands, anatomy and lighting are believable.

- **REVIEW:** usable, but one criterion is weak.
- **FAIL:** wrong person or gender, a duplicated subject, the face missing, or strong identity drift.
- **Leak check:** scored separately and not part of the 24.

**Target: ≥ 17/24 PASS.** The Phase 6 baseline for checkpoint 1000 on the same seeds is **15/24**. Results are reported prompt by prompt next to the paired Phase 6 image, with a side-by-side sheet for each prompt (Phase 6 | Phase 7, both seeds, plus the F05 face).

**To limit bias:** all 24 are scored from the new sheets first; the Phase 6 pairs are opened only after the verdicts are written down. It is still a single visual reviewer with no face-similarity model, as in Phase 6.

**No-tuning rule:** one run only. No retries, extra seeds, setting changes or prompt edits after viewing. If the result is below 17/24, I report which criteria failed and stop.

## Expected cost (estimate, $0.677/h as on the last host; Vast price varies)

| Step | Time |
|---|---|
| New instance: `restore_instance.sh --exact-lock` (37.4 GB pinned models), then `restore_lora.py` (229 MB) | ≈ 0.4–0.5 h |
| 26 images through the editor (≈ 18 s each, measured in Phase 6) | ≈ 0.15 h |
| Face crops, sheets, audit, private backup + verify | ≈ 0.4 h |
| **Total** | **≈ 1.0–1.1 h ≈ $0.70–0.75** |

If instance 67286960 is still running, skip the restore: about 0.6 h ≈ $0.40. Downloads are only the restore of already-pinned models and our own LoRA from the private repo; nothing new.

## Run order after approval
1. Restore (or reuse the box) and verify (`verify_restore`). Run `restore_lora.py` (sha check).
2. `make_krea_eval_workflows.py --prompts-file configs/phase7_bench_prompts.json --steps 1000 --seed 101` (and again with `--seed 202`). The diff check must pass.
3. `run_ui_batch.py` for both seeds, through the editor. Check that every sent job has the right LoRA file and seed.
4. `eval_sheets.py`; score; build the paired Phase 6 / Phase 7 sheets.
5. Private HF backup with a re-download check; push text evidence (no images) to GitHub. Stop.
