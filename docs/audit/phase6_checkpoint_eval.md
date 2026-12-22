# Phase 6 — checkpoint evaluation of Z3lv4F05_krea2_v1 (2026-12-22) · PRIVATE, licence risk R1 open

## Method
- **Workflow:** Mick's original Krea 2 IMG (`260713_MICKMUMPITZ_KREA-2-IMG_1-0.json`, sha256 `e36c85f2…`), one working copy per image (`scripts/eval/make_krea_eval_workflows.py`). Changed only:
  - UNET → `krea2_turbo_fp8_scaled` (D1, already installed);
  - LoRA file → our checkpoint, with **Mick's strength 0.96 kept**;
  - prompt;
  - seed → fixed;
  - save prefix.
  
  A structural diff of every file allowed only those fields. Mick's 1920×1080, 10 steps, er_sde/simple, cfg 1 and ImageAddNoise 0.02 are unchanged.
- **Run:** through the real ComfyUI editor (`scripts/eval/run_ui_batch.py`, one headless session). For every image the job the editor sent was recorded, and it was checked that it used the right checkpoint and seed: **104/104 correct**.
- **Pass 1:** checkpoints 1000, 1250, 1500, 1750, 2000 and 2500 × the 12 prompts + leak check from `configs/phase6_eval_prompts.json`, seed 101 → 78 images.
- **Pass 2:** the two best by pass-1 pass rate (1000 and 1500), same prompts, seed 202 → 26 images.
- **Audit:**
  - Manual visual review of every full image, plus a face crop made by CCC's AutoCropFaces (as in all earlier audits) next to the master F05 face.
  - Criteria: facial identity vs F05, realism, body consistency, expression, camera angle, clothing, prompt accuracy.
  - PASS = all criteria met. REVIEW = usable but one criterion weak. FAIL = wrong person or gender, a duplicated character, the face missing, or strong identity drift.
- **Limits:** a single reviewer, judging by eye at screen size, with no face-similarity model (that download was never approved). The scores show trends; they are not measurements.

## Pass rates (12 prompts per checkpoint, leak check scored separately)

| Checkpoint | Pass 1 (seed 101) PASS / REVIEW / FAIL | Pass 1 rate | Pass 2 (seed 202) | Combined (24) | Leak check (101 / 202) |
|---|---|---|---|---|---|
| **1000** | 8 / 3 / 1 | **67%** | 7 / 4 / 1 (58%) | **15/24 = 62%** | REVIEW / PASS |
| 1250 | 6 / 3 / 3 | 50% | — | — | PASS |
| **1500** | 7 / 3 / 2 | **58%** | 6 / 4 / 2 (50%) | **13/24 = 54%** | REVIEW / REVIEW |
| 1750 | 6 / 2 / 4 | 50% | — | — | FAIL |
| 2000 | 5 / 3 / 4 | 42% | — | — | PASS |
| 2500 | 6 / 5 / 1 | 50% | — | — | FAIL |

Per-image verdicts and notes: `benchmarks/phase6-eval/p1_scores.json`, `p2_scores.json`.

## Findings
1. **Strong for:** low angles (L01: 6/6 PASS; L02 mostly), outfits (suit 6/6, winter 4/6, swim 2/6), running (from 1500 on), fear and sad expressions. Identity holds well at medium and far distance.
2. **Gender flip at 1750 and 2000.** With hair hidden (beanie) or in profile, these checkpoints drew a **bearded man** for winter (1750, 2000) and running (1750). None of the prompts say "woman", because the identity is meant to come from the trigger alone.
   - The likely cause is that the Krea 2 captions never name gender (Mick's preset).
   - This is **not seen at 1000, 1250, 1500 or 2500**.
3. **Ageing and skin drift in tight frontal close-ups** (angry, disgust). Faces read older (forehead lines, heavier texture) and sometimes paler than F05. It is worse at 1250 and 2000, and appears on both seeds.
4. **"Disgust" reads as a frown** at every checkpoint (prompt accuracy REVIEW). Tears for "sad" appear on seed 101 but not on seed 202.
5. **Evening gown: three copies of the character in every image** at every checkpoint and on both seeds.
   - This happens in Mick's 1920×1080 landscape frame with a full-body gala prompt, so it looks prompt- and frame-related, not checkpoint-related.
   - Untested, because no extra experiments were run.
6. **Swimsuit framing:** 1250–2000 (and 1500 on seed 202) crop the head off the top of the frame.
7. **Leak into other people** (blonde woman with no trigger): curls leak at 1000 (seed 101) and 1500. At 1750 and 2500 the dataset's white tee and curls appear. 1250 and 2000 are clean.
8. **Extra people** appear in the fear scene at 1500–2500 (the prompt asks for a single flashlight).

## Recommendation (owner decides)
- **Best overall: checkpoint 1000** (62% PASS over 2 seeds, no gender flips, fewest FAILs, best swimsuit framing). It is just **below** Mick's 1250–2000 window.
- **Best inside Mick's window: checkpoint 1500** (54%, no gender flips, used in his demo).
- 1750 and 2000 are not recommended (gender flips, leak); 2500 leaks the dataset look.
- For production prompts: add "woman" and avoid full-body landscape gala shots in 16:9 until the triplication is understood (Mick says to use detailed prompts in production).

## Deliverables (private)
- Side-by-side sheets (master F05 face | one column per checkpoint, full image + face): `eval/Z3lv4F05_krea2_v1/evidence/p1/sheets/<prompt>.jpg` and `…/p2/sheets/<prompt>.jpg` in the private HF repo. They are not in git, because the GitHub repo is public.
- All 104 images, the face crops, the editor-sent jobs, the working copies and the logs: private HF `eval/Z3lv4F05_krea2_v1/`.

## Backup check
- Private HF `eval/Z3lv4F05_krea2_v1/` holds `images/` (104), `faces/`, and `evidence/` (working copies, editor-sent jobs, results, sheets, review pages, scores).
- `hf_push_verify.py` downloaded every file again and checked its hash: **514/514 verified, 0 bad**.
- Nothing from the eval is in git except text (scores, this report).
