# Phase 3 — Blackwell reproduction of Option A, then Option C (short STYLE) · 2026-12-22

Instance 67286960, RTX PRO 5000 Blackwell (sm_120). Both runs were queued through the real ComfyUI editor (Playwright). All models are still FP8.

## 1. Reproduce Option A on Blackwell (A-repro)

- **Workflow:** the Option A working copy, unchanged. The job the editor sent equals the Ada Option A job exactly (749/749 nodes).
- **Result:** 24 images in 707 s (Ada took 1,152 s).
- **Pixels: 0/24 bit-identical to Ada** (`benchmarks/phase3-ccc-optionA-bw/ada_vs_blackwell.json`).
  - CLOSE-FRONT: mean abs diff 1.15, max 53.
  - Across all passes the mean diff ranges 0.8 (T-POSE) to 20.5 (DECKCHAIR).
- **Visually:** same scene, pose, outfit and identity in all 24. The larger drifts are small pose and hair shifts. DECKCHAIR moved most: the head is turned more and hair covers more of the face. Preview: `character/ccc_optionC/audit_preview/ada_vs_blackwell_optionA_overview.jpg`.
- **Conclusion:** Ada → Ada was bit-exact, but **Ada → Blackwell is not**. Same seeds give near-identical, not identical, images. Pixel-exact comparisons are only valid on the same GPU architecture. Here, both runs below are on Blackwell.

## 2. Option C

- **Change:** only #547 STYLE `Photorealistic photograph, natural human skin texture, realistic anatomy.` → `Photorealistic photograph.` CLOSE-FRONT seed 2608003 kept.
- **Proof:** the working-copy diff and the editor job diff against A-repro both show exactly 1 node (547) changed.
- **Effect** (C vs A-repro, same GPU; `pixel_diff_mean_vs_Arepro.json`):
  - close-ups barely change (mean diff 2–3: CLOSE-FRONT, ANGRY, SAD, SMILE);
  - several scene passes change composition (DECKCHAIR 54, FOREST 55, PARK-SMOKE 37, OFFICE 32, NIGHTCLUB 30, FLYING-LAVA 28).
  STYLE is part of every pass prompt, so it changes all 24 images.

### Strict audit (same criteria; face sheets master | A-repro | C in `character/ccc_optionC/audit_preview/`)

| Run | PASS | REVIEW | REJECT | Pass rate |
|---|---|---|---|---|
| Option A (Ada) | 12 | 10 | 2 | 50% |
| **Option C (Blackwell)** | **11** | **11** | **2** | **46%** |

- **Changed verdict:** FOREST, PASS → REVIEW. The new composition puts her face down into hard backlight and mostly behind hair, so identity can't be verified.
- **Improved but no verdict change:**
  - DECKCHAIR and FLYING-LAVA faces are clearer;
  - BACKLIT freckling is slightly lighter, still heavy.
- **Unchanged problems:**
  - CLOSE-SAD and CLOSE-SMILE: dense freckles;
  - RUNNING: strain ages her (REJECT);
  - NIGHTCLUB: face shape differs (REJECT);
  - COFFEE: large, older-looking hands.

Per-image reasons: `character/ccc_optionC/audit.json`.

## Findings

1. **Option C does not fix the close-up freckling.** Dropping "natural human skin texture" changed CLOSE-SAD and CLOSE-SMILE by only 2–3 mean levels. So the cause is mainly the passes' own lighting prompts (rain, hard sun, backlight) in Mick's file, not the STYLE wording. This is now tested, not inferred.
2. **Option C costs one PASS** through a composition change (FOREST). The net is 46% vs 50%. Keep Option A's STYLE.
3. Fixing the close-ups further would mean editing Mick's per-pass prompts, which is not approved. The alternative is curating: drop or replace REVIEW/REJECT images (option D).

Backups (private HF, re-download verified: 213 files, 0 bad): `phase3/ccc_optionA_bw/`, `phase3/ccc_optionC/`.
The Option A face crops were regenerated on Blackwell from the restored PNGs, because the originals lived only in the Ada box's ComfyUI `output/`. Its manifest copy is `phase3/ccc_optionA/images/manifest_blackwell_regen.json`.

No training was done.
