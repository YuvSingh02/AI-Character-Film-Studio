# Phase 7 image benchmark with the primary LoRA (checkpoint 1000) — READY TO RUN, not run (2026-12-22)

**Status:** prepared and verified offline. All tooling passes `scripts/tests/test_phase7_offline.sh` (log: `benchmarks/phase7-bench/offline_test.log`). No GPU, generation or downloads so far. PRIVATE run, licence risk R1 open.

**Owner revisions (2026-12-22):**
- E01 and E02 keep the original **close-up portrait** framing.
- O03 is an **empty ballroom with no background guests**.
- Everything else as planned.

## Run it (two commands on a fresh GPU box)
```
export HF_TOKEN=...        # set it yourself
git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs
bash /workspace/acfs/scripts/setup/restore_phase7.sh      # minimal restore + preflight; must end with PREFLIGHT_OK
bash /workspace/acfs/scripts/eval/run_phase7_bench.sh     # 26 images via the editor, validation, sheets, private backup
```
Then score manually: copy `benchmarks/phase7-bench/scores_template.json` to `scores.json`, fill it in, and run
`python3 scripts/eval/score_bench.py --scores benchmarks/phase7-bench/scores.json --baseline benchmarks/phase7-bench/phase6_baseline_1000.json --out benchmarks/phase7-bench/score`.

## Minimal restoration (`scripts/setup/restore_phase7.sh`): only what Phase 7 needs

| Downloaded | Size | Check |
|---|---|---|
| Repo + ComfyUI v0.28.2 + only the packs with phase 7 in `configs/comfyui.lock.tsv`: Manager, Mickmumpitz-Nodes (for the workflow's `MickmumpitzLabel`), AutoCropFaces (face crops; detector weights ship in the repo) + torch 2.13.0 cu130 + Playwright 1.49.1 | code + wheels | pinned commits verified |
| 3 Krea 2 files: `krea2_turbo_fp8_scaled`, `qwen3vl_4b_fp8_scaled`, `wan_2.1_vae` | **18.64 GB** | size + HF lfs sha256 + the first-instance SHA-256 |
| LoRA checkpoint 1000 from the private repo | 229 MB | sha256 vs `CHECKPOINTS.sha256` |
| Master F05 + the 26 Phase 6 baseline images and face crops for checkpoint 1000, from the final backup | ≈ 50 MB (estimate) | sha256 vs the backup manifest |

Not downloaded: FLUX.2 klein, Qwen3-8B, flux2 VAE, the consistency LoRA, Qwen3-VL-4B, Krea-2-Raw, AI Toolkit, the other 11 checkpoints. That is 18.9 GB instead of the full restore's 37.4 GB + data.

The restore ends with a **no-queue preflight** (`preflight_phase7.py`):
- every node type is present;
- the exact UNET, CLIP, VAE and LoRA names are selectable;
- ComfyUI runs with `HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0`;
- the reference data is present;
- the 26 workflows build and pass the diff check;
- the editor's `graphToPrompt()` accepts one of them.

## Automated validation (`validate_bench.py`, before any manual scoring)
For every one of the 26 jobs, from the prompt the editor actually sent:
- success and one output;
- the image is 1920×1080 and not blank;
- LoRA = checkpoint 1000 at 0.96, seed 101 or 202, prompt text = config;
- Mick's settings: UNET, CLIP + type, VAE, latent size, 10 steps, cfg 1, er_sde, simple, denoise 1, ImageAddNoise 0.02;
- a face crop exists.

**Automated single-subject flag:** AutoCropFaces counts up to 8 faces per image, and more than one is flagged (this would have caught the Phase 6 gown triplets).

The offline test proves it catches a wrong seed, a wrong LoRA and a changed prompt (3 of 3).

## Comparison sheets (`paired_sheets.py`)
- One sheet per prompt: master F05 face | Phase 6 seed 101 | Phase 7 seed 101 | Phase 6 seed 202 | Phase 7 seed 202, with the full image on top and the face crop below.
- Plus `_overview.jpg`.
- They are built unlabeled for scoring, then labeled after the scores are written.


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
1. **Ageing and heavy skin in tight frontal close-ups** (E01 on both seeds). → Say "young adult woman in her mid-twenties", "smooth youthful skin", use soft diffused key light and an eye-level camera. The **close-up portrait framing is kept** (owner).
2. **Weak expression cues.** Disgust read as a frown (E04, both seeds); tears were missing on seed 202 (E02). → Spell out the facial cues (wrinkled nose, curled upper lip, a single tear on the left cheek). Add a story prop: a carton of spoiled milk.
3. **Character triplicated** in the gown shot (O03 FAIL on both seeds and every checkpoint). → "The only person in the image, standing alone on the left third of the frame" in an **empty** ballroom with **no guests** (owner). Full length is kept, so the difficulty stays.
4. **Not airborne** (R02 seed 202). → "Both feet clearly off the ground … a visible gap of grass beneath her shoes", fast shutter.
5. **Gender flip** at later checkpoints when hair is hidden or in profile (O02, R01). → Explicit "woman" in every prompt, "a few curls showing at the edges of the beanie", "loose curls bouncing", face turned slightly toward the camera.
6. **Extra people** (E03 at later checkpoints). → "Alone in a dark empty hallway; she holds the flashlight herself".
7. **Head cropped off** (O04 at later checkpoints). → "Framed from mid-thigh up with her whole head and some space above it".
8. **Arm stretching** at the worm's-eye angle (L02 at later checkpoints). → "Arms relaxed at her sides".

The prompts describe identity only as "Z3lv4F05, a young adult woman in her mid-twenties". Following the Krea 2 caption preset, they do not re-describe her face or eyes. The curls are mentioned only where hair would otherwise be hidden or out of view.

## Original vs improved prompts
See the reply / `configs/phase7_bench_prompts.json` (`original_prompts` beside `prompts`, plus `phase6_issue` for each).

## Scoring: identity and prompt accuracy reported separately (`score_bench.py`)
- Each image gets three verdicts: **identity**, **prompt**, **realism**.
- Overall = PASS only if all three are PASS; FAIL if any is FAIL; otherwise REVIEW.
- Reported: overall PASS vs the target, **identity consistency (x/24)**, **prompt accuracy (x/24)**, realism, and the change per image vs Phase 6.
- **Phase 6 baseline at checkpoint 1000** (`benchmarks/phase7-bench/phase6_baseline_1000.json`, split retrospectively from the Phase 6 notes):
  - overall 15/24;
  - identity PASS 21/24 (3 REVIEW: ageing on E01 ×2, older profile on R01 seed 101);
  - prompt PASS 18/24 (E04 ×2 frown, E02 seed 202 no tear, R02 seed 202 grounded, O03 ×2 triplets);
  - realism 24/24.

## Evaluation criteria (same reviewer and rubric as Phase 6, made explicit)
A 24-image PASS requires **all** of:
1. **Identity:** matches master F05 (face shape, features, curls) and reads as an **adult woman about mid-twenties**: no ageing drift, no gender flip.
2. **Single subject:** exactly one instance of her and no one else, except E03's original "single flashlight" scene, which now also asks for her alone.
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
| New instance: `restore_phase7.sh` (code + 18.9 GB of models, LoRA and data, preflight) | ≈ 0.25–0.35 h |
| 26 images through the editor (≈ 18 s each, measured in Phase 6) | ≈ 0.15 h |
| Face crops, sheets, audit, private backup + verify | ≈ 0.4 h |
| **Total** | **≈ 0.8–0.9 h ≈ $0.55–0.60** |

Instance 67286960 has been destroyed (owner), so a new box is needed. Downloads are only already-pinned public models and our own private files; nothing new.

## Stop points
- Restore: stop unless it ends with `PREFLIGHT_OK`.
- Run: `run_phase7_bench.sh` stops on any editor dialog, a missing job, a failed job or `VALIDATION_FAIL`.
- After the private backup (re-download verified): manual scoring, then a text-only push to GitHub. Stop; nothing else runs.
- Viewing the sheets needs Jupyter access to the new box (the same portal steps as before).
