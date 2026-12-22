# Phase 3 — Consolidated selection of genuine PASS images · 2026-12-22

No generation, downloads or training. All originals are untouched: the selection only **references** files.
Tool: `scripts/validation/consolidate.py`. Selection: `character/dataset_candidates/selection.json`.

## Pool

| Run | Images | PASS (strict audit) |
|---|---|---|
| pilot (P01–P12) | 12 | 6 |
| pilot2 (Q01–Q08) | 8 | 2 |
| pilot2b (hair isolation) | 8 (3 are pixel-identical controls) | 1 new |
| chain rerun (reconstructed reference chain) | 20 | **6, audited now** (`character/chain/audit.json`) |
| CCC original | 24 | 11 |
| Option A | 24 (17 pixel-identical to CCC original) | 12 |
| A-repro (Blackwell) | 24 (near-identical to Option A) | not counted (duplicate scenes) |
| Option C | 24 | 11 |
| **Total** | **144 images, 124 unique pixel contents** | |

Exact duplicates are detected on decoded pixels, so PNG metadata is ignored. There are 20 groups: Option A = CCC original for 17 passes, plus 3 pilot2b controls (`exact_groups.json`).

## Rule

- Keep **one** PASS image per scene.
- A scene counts as a duplicate when it uses the same prompt or the same angle and framing as an already chosen image, across runs:
  - chain P01 ≈ T-POSE;
  - Option A CLOSE-PROFILE ≈ pilot P02 (both left profile);
  - second PASS versions of P04, P05, Q07, Q08 and the CCC passes.
- Chain verdicts were audited now. All other verdicts are the existing ones under the same criteria.
- A final side-by-side check of all chosen faces confirmed every one.

## Result: **21 usable images**

Numbered contact sheets: `selected_contact_sheet_full.jpg` and `selected_contact_sheet_face.jpg` (previews: `*_preview.jpg`).

| # | Image | Angle | Emotion | Pose | Outfit | Distance |
|---|---|---|---|---|---|---|
| 1 | ccc_optionA:T-POSE | front | neutral | standing A-pose | tee+leggings | full body |
| 2 | ccc_optionA:BACK-VIEW | back | – | standing | tee+jeans | full body |
| 3 | ccc_optionA:CANYON | back | – | arms raised | tee+jeans | wide |
| 4 | ccc_optionA:CLOSE-FRONT | front | neutral | head | tee | extreme close-up |
| 5 | ccc_optionC:DECKCHAIR | 3/4 from above | smile | reclining | tee+leggings | full body |
| 6 | ccc_optionA:FLYING | front | neutral | flying | tee+leggings | wide |
| 7 | ccc_optionC:FLYING-LAVA | front | neutral | leaning on car (night) | tee+leggings | full body |
| 8 | ccc_optionA:FOREST | front, looking down | neutral | squatting | tee+leggings | full body |
| 9 | ccc_optionA:HIGH-ANGLE | high angle | surprised | standing | tee+leggings | full body |
| 10 | ccc_optionA:PARK-SMOKE | front | smile | sitting on bench | tee+leggings | full body |
| 11 | ccc_optionA:SIDE-WALK | side | neutral | walking | tee+leggings | full body |
| 12 | pilot:P02 | left profile | neutral | head+shoulders | tee | close-up |
| 13 | pilot:P03 | right profile | neutral | head+shoulders | tee | close-up |
| 14 | pilot:P04 | three-quarter | neutral | standing | tee+leggings | medium |
| 15 | pilot:P05 | high angle | neutral | standing | tee+leggings | medium |
| 16 | pilot:P07 | front | laughing | head | tee | close-up |
| 17 | pilot:P10 | front | surprised | head | tee | close-up |
| 18 | chain:P11 | front, looking down | neutral | sitting at table | tee | medium-wide |
| 19 | pilot2b:Q02 | three-quarter | calm | sitting in café | cream sweater, low bun | medium |
| 20 | pilot2:Q07 | back / over-shoulder | smile | cooking | white blouse+jeans | medium |
| 21 | pilot2:Q08 | top-down | smile | lying on grass | yellow dress | full body |

The selection check finds 0 exact duplicates. Two hash-flagged pairs (#1/#2 front vs back, #16/#17 laugh vs surprise) were checked by eye: they differ, and the hash similarity comes from the shared white-studio framing.

## Coverage gaps

- **Count:** 21, against the ≈ 60 planned for LoRA training.
- **Angles:** no low-angle shot (P06 and SKY-LOOKUP failed). Only one true three-quarter close-up (Q02).
- **Emotions:** no angry, no sad, no eyes-closed or calm close-up (all REVIEW/REJECT due to aged skin). Surprised appears twice; neutral dominates.
- **Poses:** no running or dynamic action, no sport.
- **Outfits:** 17/21 are the white tee with leggings or jeans. Missing: swimwear, outerwear and coats, evening wear, sportswear (all failed).
- **Hair:** curls only, plus one low bun. The hairstyle variations caused identity drift.
- **Distance:** good spread. Faces are small (≈ 70 px) in wide shots #3, #6, #7, #11.
- **Lighting:** one night scene; no harsh-sun or backlit close-up passed.

Backup: private HF `phase3/dataset_candidates/` (11 files, re-download verified 0 bad). The image originals stay in their existing run folders and HF backups.
