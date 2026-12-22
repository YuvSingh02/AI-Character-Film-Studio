# Phase 7A QC — checkpoint 1000, 20 lifestyle images

**Facial identity: 11/20 PASS** (target 17: NOT MET) · **Overall usability: 7/20 PASS** (target 14: NOT MET)

| Criterion | PASS | REVIEW | FAIL |
|---|---|---|---|
| Facial identity | 11 | 9 | 0 |
| Body consistency | 20 | 0 | 0 |
| Skin texture & realism | 19 | 1 | 0 |
| Expression accuracy | 16 | 3 | 1 |
| Clothing accuracy | 19 | 1 | 0 |
| Pose & camera angle | 12 | 7 | 1 |
| Hands, fingers & anatomy | 19 | 1 | 0 |
| Background realism | 17 | 3 | 0 |
| Overall usability | 7 | 11 | 2 |

| # | Scene | Seed | Facial identity | Body consistency | Skin texture & realism | Expression accuracy | Clothing accuracy | Pose & camera angle | Hands, fingers & anatomy | Background realism | Overall usability |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | SWISS ALPS | 71001 | PASS | PASS | PASS | PASS | PASS | REVIEW | PASS | PASS | PASS |
| 02 | BEACH SUNSET | 71002 | REVIEW | PASS | PASS | PASS | PASS | PASS | REVIEW | REVIEW | REVIEW |
| 03 | PARIS CAFE | 71003 | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS | PASS | REVIEW |
| 04 | GYM | 71004 | REVIEW | PASS | PASS | REVIEW | PASS | REVIEW | PASS | PASS | REVIEW |
| 05 | BEDROOM MIRROR SELFIE | 71005 | PASS | PASS | PASS | PASS | PASS | REVIEW | PASS | PASS | PASS |
| 06 | KITCHEN | 71006 | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS | PASS | REVIEW |
| 07 | SWIMMING | 71007 | PASS | PASS | REVIEW | PASS | PASS | REVIEW | PASS | PASS | PASS |
| 08 | OUTDOOR SHOWER | 71008 | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS | REVIEW | REVIEW |
| 09 | SPA BATHTUB | 71009 | PASS | PASS | PASS | PASS | REVIEW | PASS | PASS | PASS | PASS |
| 10 | RUNNING | 71010 | REVIEW | PASS | PASS | PASS | PASS | REVIEW | PASS | PASS | REVIEW |
| 11 | PARK BENCH | 71011 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| 12 | GARDEN | 71012 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| 13 | SAD EXPRESSION | 71013 | PASS | PASS | PASS | REVIEW | PASS | REVIEW | PASS | PASS | REVIEW |
| 14 | ANGRY EXPRESSION | 71014 | PASS | PASS | PASS | FAIL | PASS | PASS | PASS | PASS | FAIL |
| 15 | FEAR | 71015 | PASS | PASS | PASS | REVIEW | PASS | REVIEW | PASS | PASS | REVIEW |
| 16 | EVENING GOWN | 71016 | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS | PASS | REVIEW |
| 17 | BUSINESSWOMAN | 71017 | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS | PASS | REVIEW |
| 18 | WINTER FASHION | 71018 | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS | PASS | REVIEW |
| 19 | EXTREME LOW ANGLE | 71019 | PASS | PASS | PASS | PASS | PASS | FAIL | PASS | REVIEW | FAIL |
| 20 | OVERHEAD BEDROOM | 71020 | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

## Reasons (non-PASS)
- **01 SWISS ALPS**: Pose & camera angle: REVIEW — side three-quarter view, not the requested three-quarter rear view
- **02 BEACH SUNSET**: Facial identity: REVIEW — side profile only, identity cannot be confirmed; Hands, fingers & anatomy: REVIEW — three sandals spread across both hands; prompt says one hand; Background realism: REVIEW — waves do not reach her ankles; Overall usability: REVIEW — identity uncertain plus sandal count
- **03 PARIS CAFE**: Facial identity: REVIEW — face narrower and slightly older than F05; Overall usability: REVIEW — identity drift
- **04 GYM**: Facial identity: REVIEW — looking down at the dumbbell; face only partly visible; Expression accuracy: REVIEW — focus readable but face mostly hidden; Pose & camera angle: REVIEW — seated curl with two dumbbells; prompt implies one controlled standing curl; Overall usability: REVIEW — identity not confirmable
- **05 BEDROOM MIRROR SELFIE**: Pose & camera angle: REVIEW — phone overlaps edge of right cheek; prompt asked for entire face visible
- **06 KITCHEN**: Facial identity: REVIEW — wide laugh changes face shape; nose and cheeks drift from F05; Overall usability: REVIEW — identity uncertain
- **07 SWIMMING**: Skin texture & realism: REVIEW — curls dry and full despite swimming; prompt asked for wet curls swept back; Pose & camera angle: REVIEW — standing chest-deep, not swimming; camera above water level, not at it
- **08 OUTDOOR SHOWER**: Facial identity: REVIEW — side angle with eyes closed; identity cannot be confirmed; Background realism: REVIEW — water stream falls beside her rather than on her hair; odd tap spout; Overall usability: REVIEW — identity uncertain, shower physics
- **09 SPA BATHTUB**: Clothing accuracy: REVIEW — small printed mark on swimsuit front
- **10 RUNNING**: Facial identity: REVIEW — small face, broader features; not certain; Pose & camera angle: REVIEW — both feet near the ground; no clear suspended foot; Overall usability: REVIEW — identity uncertain
- **13 SAD EXPRESSION**: Expression accuracy: REVIEW — downcast and sad, but no tear, no trembling lip, eyes not visibly moist; Pose & camera angle: REVIEW — waist-up medium shot instead of intimate close-up; Overall usability: REVIEW — key expression details missing
- **14 ANGRY EXPRESSION**: Expression accuracy: FAIL — neutral expression; no drawn brows, narrowed eyes or pressed lips; Overall usability: FAIL — fails its purpose as an anger shot
- **15 FEAR**: Expression accuracy: REVIEW — eyes slightly wide, mouth barely open; not a startled gasp; Pose & camera angle: REVIEW — looks into the camera, not at something outside the frame; Overall usability: REVIEW — weak fear
- **16 EVENING GOWN**: Facial identity: REVIEW — face small at full-body scale; not certain; Overall usability: REVIEW — identity uncertain (previous triple-subject issue fixed)
- **17 BUSINESSWOMAN**: Facial identity: REVIEW — appears older than F05 (ageing drift); Overall usability: REVIEW — identity uncertain
- **18 WINTER FASHION**: Facial identity: REVIEW — small face under beanie, rounder cheeks; not certain; Overall usability: REVIEW — identity uncertain
- **19 EXTREME LOW ANGLE**: Pose & camera angle: FAIL — rendered as a high angle looking down at her; requested camera 30 cm above ground tilted up; Background realism: REVIEW — rooftop and street perspective inconsistent; Overall usability: FAIL — wrong camera angle; core requirement missed
