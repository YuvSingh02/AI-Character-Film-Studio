# Pilot 2b — hairstyle isolation test (2026-12-21)

Pilot 2 repeated with identical seeds, prompts, outfits, light, poses and settings; only the hair sentence changed
back to her original curls (Q01-Q04, Q06). Q05, Q07, Q08 already had curls and were left unchanged as controls.
Config `configs/phase3_pilot2b.json`, compare script `scripts/validation/compare_pilots.py` @ c3416a7.
8/8 generated (≈ 8.6 min, ≈ $0.09), 9/9 face crops.

**Control check:** Q05, Q07, Q08 are pixel-identical to pilot 2 (max diff 0) — the pipeline is deterministic, so any
difference in Q01-Q04/Q06 comes from the hair sentence alone.

## Result (manual visual judgement, no face-similarity model)
| Shot | Pilot 2 hair → curls | Identity effect |
|---|---|---|
| Q03 rooftop | sleek straight → curls | **large improvement** — reads as her again |
| Q02 café | low bun → curls | clear improvement |
| Q06 gym | top knot → curls | **little change** — still sharper, older-looking face; drift here is from harsh light / effort expression / gym context |
| Q01 street, Q04 mountain | ponytail / braids → curls | faces too small to judge |

## Conclusion
Hairstyle is a major cause of identity drift (Q03, Q02), but not the only one: harsh, high-contrast light combined with
a strained expression (Q06) drifts with her curls too. Composition stayed almost the same between A and B, so the
comparison is fair.
