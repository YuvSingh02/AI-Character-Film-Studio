# Phase 7C-nf QC — face landmarks off vs on

| Image | Identity 7B | Identity 7C (face lm) | Identity 7C-nf | Pose 7C (face lm) | Pose 7C-nf |
|---|---|---|---|---|---|
| ref01 @0.8 | PASS (7B) | REVIEW | REVIEW | REVIEW | REVIEW |
| ref01 @1.0 | PASS (7B) | REVIEW | REVIEW | REVIEW | REVIEW |
| ref06 @0.8 | PASS (7B) | REVIEW | REVIEW | PASS | PASS |
| ref06 @1.0 | PASS (7B) | REVIEW | REVIEW | PASS | FAIL |

## Reasons (7C-nf)
- **ref01_outdoor_black_A_p080_nf**: identity: REVIEW — slightly broader, softer face than 7C with landmarks; brows still arched and lips fuller than F05; not clearly F05; pose: REVIEW — same as 7C: lean and flat palm match; hand on chest instead of behind; lower body reads as perched; outfit: PASS; lighting: PASS; realism: PASS
- **ref01_outdoor_black_A_p100_nf**: identity: REVIEW — near-identical to the 0.8 face; pose: REVIEW — same as 7C @1.0; outfit: PASS; lighting: PASS; realism: REVIEW — legs behind the table ambiguous
- **ref06_premium_gym_B_p080_nf**: identity: REVIEW — fewer freckles than 7C with landmarks and a little closer to F05, but eye and face shape still differ; pose: PASS — frontal, hand in curls, relaxed arm, mid-thigh framing; outfit: PASS; lighting: PASS — no background person this time; realism: PASS
- **ref06_premium_gym_B_p100_nf**: identity: REVIEW — head in profile, eyes down: identity cannot be confirmed; pose: FAIL — head turned away and looking down; reference and prompt look into the lens; outfit: PASS; lighting: REVIEW — distant person at right edge; realism: PASS
