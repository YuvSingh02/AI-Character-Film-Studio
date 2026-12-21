# Phase 3 — Option A: CLOSE-FRONT seed 886 → 2608003 · strict audit · 2026-12-21

## What changed (and nothing else)

- **Workflow:** `workflows/working/260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal__closefront-s2608003.json`.
  - Structural diff against the previous run's working copy: only `/definitions/subgraphs[0]/nodes[2]/widgets_values[0]`, 886 → 2608003.
  - That is RandomNoise #616, inside the subgraph used only by pass #2651 (CLOSE-FRONT). Its mode stays `fixed`.
- **Job sent by the editor**, compared with the previous run's job: 749 vs 749 nodes, identical ids. **1 node differs**: `2651:616 RandomNoise noise_seed 886 → 2608003`. Evidence: `benchmarks/phase3-ccc-optionA/ui_run.log`.
- **Run:** instance 67171033, queued through the real ComfyUI editor (Playwright, `run_ccc_original_ui.py`). Status `success`, 24 images, 1,152 s.
  - The previous run took 2,266 s on the old instance. The likely reason is more RAM on the new box (100 GB vs 62 GB), so models need not be offloaded. Not investigated further.

## Which images changed

| Passes | Pixel comparison with the previous run |
|---|---|
| CLOSE-FRONT, BACKLIT, CLOSE-ANGRY, CLOSE-PROFILE, CLOSE-SAD, CLOSE-SMILE, PARK-SMOKE (7) | changed (mean abs diff 6.3–27.9) |
| the other 17 | **exactly pixel-identical** (`np.array_equal`) |

Files: `benchmarks/phase3-ccc-optionA/pixel_equal.json` and `pixel_diff_mean.json`.

The PNG files of the 17 identical passes still have new SHA-256 values. ComfyUI embeds the `prompt` and `workflow` JSON, which contains the changed seed, in every PNG.

**Two conclusions:**
1. Exactly the passes that use CLOSE-FRONT as a reference changed, which confirms the reference chain.
2. **The new instance (driver 620.70) reproduces the old instance's (595.99) images bit-exactly.** This closes restore discrepancy 1.

## Strict audit (same criteria as before; side-by-side panels in `character/ccc_optionA/audit_preview/`)

The 17 pixel-identical images keep their previous verdicts. The 7 changed images were re-audited against the master and against their previous versions:

| Pass | Previous (seed 886) | Option A | Reason |
|---|---|---|---|
| CLOSE-FRONT | REVIEW | **PASS** | Clearly smoother, less blotchy skin. Face shape is closer to the master; still lightly freckled. |
| CLOSE-PROFILE | PASS | PASS | Slightly smoother; nose and lip line still match. |
| PARK-SMOKE | PASS | PASS | Small change; quality unchanged. |
| CLOSE-ANGRY | REVIEW | REVIEW | Somewhat younger-looking and less blotchy, but still strongly textured. |
| BACKLIT | REVIEW | REVIEW | Hardly improved; heavy freckles under hard backlight. |
| CLOSE-SAD | REVIEW | REVIEW | Essentially unchanged; dense blotchy freckles and wet skin. |
| CLOSE-SMILE | REVIEW | REVIEW | Essentially unchanged; dense sun-weathered freckling. |

| Run | PASS | REVIEW | REJECT | Pass rate |
|---|---|---|---|---|
| Previous (seed 886) | 11 | 11 | 2 | 46% |
| **Option A (seed 2608003)** | **12** | **10** | **2** | **50%** |

**Duplicates:** the same 7 aHash near-pairs as before, all from the shared close-up framing. None is pixel-identical, and each pair differs visually in expression.

## Findings

1. **Option A fixes the reference itself.** The new CLOSE-FRONT is the best close-up so far. It reduces aging in CLOSE-ANGRY only a little.
2. **It does not fix the derived close-ups.** BACKLIT (hard backlight), CLOSE-SAD (rain) and CLOSE-SMILE (hard sun) keep dense freckling with a better reference. So the remaining cause is **not** the reference image. It points to the passes' own lighting prompts together with the STYLE text "natural human skin texture" (option C in the previous audit). This is an inference; it has not been tested.
3. **The two REJECTs (NIGHTCLUB, RUNNING) are untouched,** because those passes don't use CLOSE-FRONT.

No training was done. No further generation beyond these 24 images.
