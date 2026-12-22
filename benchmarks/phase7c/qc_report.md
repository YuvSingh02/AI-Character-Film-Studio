# Phase 7C QC — pose ControlNet pilot (4 images)

Identity judged against F05 only. Previous 7B identity: 01A PASS, 06B PASS.

| Image | Pose strength | Identity | Pose | Outfit | Lighting | Realism |
|---|---|---|---|---|---|---|
| ref01_outdoor_black_A | 0.8 | REVIEW | REVIEW | PASS | PASS | PASS |
| ref01_outdoor_black_A | 1.0 | REVIEW | REVIEW | PASS | PASS | REVIEW |
| ref06_premium_gym_B | 0.8 | REVIEW | PASS | PASS | REVIEW | PASS |
| ref06_premium_gym_B | 1.0 | REVIEW | PASS | PASS | PASS | PASS |

## Reasons
- **ref01_outdoor_black_A_p080**: identity: REVIEW — brows more arched, lips fuller, chin narrower than F05; 7B 01A was PASS; pose: REVIEW — deep forward lean onto a flat palm and close camera now match; other hand rests on her chest instead of behind her; lower body reads as perched on the table, not standing behind it; outfit: PASS — black lace-trim camisole, high-waisted black trousers; lighting: PASS — overcast daylight, charcoal horizontal fence, grey chairs, concrete ledge; realism: PASS — natural skin, believable hand on the table
- **ref01_outdoor_black_A_p100**: identity: REVIEW — same drift as 0.8, slightly more glam; pose: REVIEW — stronger lean, palm flat; same chest-hand substitution; legs bend behind the table ambiguously; outfit: PASS — same outfit; lighting: PASS — same setting and light; realism: REVIEW — hip and leg geometry behind the table hard to read
- **ref06_premium_gym_B_p080**: identity: REVIEW — heavier freckles, broader nose and rounder cheeks than F05; 7B 06B was PASS; pose: PASS — head tilt, hand in curls at the forehead, other arm relaxed, mid-thigh framing all match the reference; outfit: PASS — light grey sports top, black high-waisted leggings; lighting: REVIEW — warm circular lights OK; a distant second person in the background; no visible flash; realism: PASS — natural
- **ref06_premium_gym_B_p100**: identity: REVIEW — same drift as 0.8; pose: PASS — matches the reference closely; outfit: PASS — same outfit; lighting: PASS — warm ring lights, dark columns, bag on bench; realism: PASS — natural
