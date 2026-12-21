# Phase 3 — Strict audit of Mick's original CCC 4.01 run (working copy, editor-queued) · 2026-12-21

## What was run

- **Workflow:** `workflows/working/260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal.json`. A structural diff against the original lists exactly two changed values:
  - #535 Load Image → `master_F05_s2603051.png`;
  - #547 STYLE → `Photorealistic photograph, natural human skin texture, realistic anatomy.`
  See `workflows/working/README.md`.
- **How it ran:** the pinned ComfyUI 0.28.2 on 127.0.0.1:8388 inside the GPU box, opened by headless Chromium (Playwright 1.49.1, `scripts/generation/run_ccc_original_ui.py`).
  - The workflow was loaded with the editor's own "Open workflow" file input, and the visible Run button was pressed.
  - No graph was converted or built by our code. The editor itself turned the 451-node UI graph with its 24 subgraphs into a 749-node job.
  - The job is saved as `prompt_sent_by_editor.json` (sha256 a9daab92…; full file in the private HF backup).
- **Verified in the job the editor sent:**
  - 24 SamplerCustomAdvanced and 24 SaveImage nodes;
  - Load Image set to the master, and the new STYLE text;
  - nine distinct seeds, identical to the `fixed` seeds in Mick's file.
  - No node uses the QwenVL GGUF module that failed to load at server start.
- **Result:** status `success`, 2,266 s for 24 images (about 94 s each at 4.9 s/step × 20 steps), all 1024×1024.

## Deviations and incidents (all documented, none affects the graph)

1. **Image filename.** v1 of the working copy used `acfs/master_F05_s2603051.png`. In 0.28.2 the editor lists only top-level `input/` files, so it raised "Some nodes are missing required inputs (Load Image)". The same file (sha256 7b497080…) was placed at the top level and the value changed to match. This is still approved change 1.
2. **rgthree "corrupt linking data" warning.** It appears for the **untouched original** as well, so it comes with Mick's file. Not "fixed", because that would modify the workflow.
3. **First Run attempt queued nothing.** The selector matched a hidden legacy "Queue Prompt" button. The selector was fixed and the run retried; the attempt's log is kept.
4. **CLOSE-FRONT seed.** Mick's file uses seed 886, so this run used 886, **not** the approved alternative 2608003. This follows the instruction to preserve seeds exactly, and it matters for the findings below.
5. **Pass names.** Group titles are Mick's labels and do not always describe the prompt: FLYING-LAVA is "leaning against a car at night"; LOW-ANGLE is "lying on a couch". Each image was judged against its actual prompt (`benchmarks/phase3-ccc-original/pass_prompts_from_original.json`).

## Results (criteria identical to `phase3_pilot_audit.md`)

| Verdict | Count | Images |
|---|---|---|
| PASS | **11** | T-POSE, BACK-VIEW, CANYON, CLOSE-PROFILE, DECKCHAIR, FLYING, FLYING-LAVA, FOREST, HIGH-ANGLE, PARK-SMOKE, SIDE-WALK |
| REVIEW | 11 | CLOSE-FRONT, BACKLIT, CLOSE-ANGRY, CLOSE-SAD, CLOSE-SMILE, BEACH, BED, COFFEE, LOW-ANGLE, OFFICE, SKY-LOOKUP |
| REJECT | 2 | NIGHTCLUB, RUNNING |

The reason for each image is in `character/ccc_original/audit.json`, and its panel is in `character/ccc_original/audit_preview/`.

**Duplicates:** none excluded. aHash flags seven near-duplicate pairs: the four close-up emotion passes and CLOSE-FRONT, plus BACK-VIEW~T-POSE. None is pixel-identical, and visually every pair differs in expression or view. The flag reflects the shared white-background framing.

## Before → after

| Run | Unique images | PASS | Pass rate | REJECT rate |
|---|---|---|---|---|
| Pilots 1 + 2 + 2b (our simplified graph, our prompts) | 25 | 9 | 36% | 28% (7) |
| Pilots, best image per scene | 20 | 9 | 45% | — |
| **Mick's CCC 4.01, original graph and prompts** | 24 | **11** | **46%** | **8% (2)** |
| Same, face-visible images only | 21 | 9 | 43% | — |

**Caveat:** these are **different scenes**. The pilots used our 20 prompts; this run used Mick's 24. The numbers compare two pipelines on their own scene sets, not the same scenes. The large drop in REJECTs (28% → 8%) is the clearest improvement. The PASS rate improves only modestly.

The chain rerun (our 20 scenes through the reconstructed reference chain) was generated earlier today but **was not audited**: the owner paused it at 12/20 panels viewed.

## Recurring failure patterns

1. **Skin over-texturing in close-ups (6 of 11 REVIEWs).** CLOSE-FRONT (seed 886) is already more freckled and rougher-skinned than the master. Every pass that uses CLOSE-FRONT as its reference inherits this and amplifies it, making her read older: BACKLIT, CLOSE-ANGRY, CLOSE-SAD, CLOSE-SMILE. The STYLE line "natural human skin texture" may push the same way. This run cannot separate the two causes.
2. **Strain and harsh scene lighting age the face.** RUNNING (strain) and NIGHTCLUB (club lighting, medium shot) are the two REJECTs. This is the same pattern as pilot REJECTs P06 and Q01–Q03.
3. **Medium shots with the face turned or down drift in identity:** OFFICE, LOW-ANGLE.
4. **Clothing drift.** CLOTHES (#549) is empty in Mick's file, so legwear varies: leggings → jeans in BACK-VIEW and CANYON; footwear varies.
5. **Small faces in wide shots** (about 70 px at 1024²): FLYING, FLYING-LAVA, SKY-LOOKUP. The identity signal is weak for LoRA training, even where the face is clean.

## Options (each would be a further change, so each needs approval; none tested)

- **A.** Use the approved CLOSE-FRONT (seed 2608003) in place of seed 886. This targets pattern 1. It changes one seed value in the working copy.
- **B.** Fill Mick's CLOTHES field (#549) with the master outfit ("white t-shirt, black leggings"). This uses a field the workflow provides and targets pattern 4.
- **C.** Shorten STYLE to "Photorealistic photograph." to test whether "natural human skin texture" drives pattern 1. Best tested together with A, one change at a time.
- **D.** Drop or replace NIGHTCLUB and RUNNING for the dataset, and keep REVIEW images only after a face-similarity check. A face-similarity model would be a new download and needs approval.

No LoRA training and no further generation were done.
