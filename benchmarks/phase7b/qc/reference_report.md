# Phase 7B — reference match (separate from F05 identity)

Pose, clothing, camera, lighting and composition judged against the owner's private reference photos. Identity is NOT judged against the reference person; it stays from qc_scores.json (vs F05). Reference photos are private (box + private HF), never on GitHub.

**Reference match: 2/12 PASS** · identity PASS **and** reference PASS: **1/12** (12)

| Criterion | PASS | REVIEW | FAIL |
|---|---|---|---|
| Pose | 6 | 3 | 3 |
| Clothing | 8 | 2 | 2 |
| Camera angle | 7 | 3 | 2 |
| Lighting & background | 8 | 2 | 2 |
| Composition / framing | 3 | 7 | 2 |
| Reference match | 2 | 6 | 4 |

| # | Ref | Var | Identity (vs F05) | Pose | Clothing | Camera angle | Lighting & background | Composition / framing | Reference match |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 01 | A | PASS | REVIEW | PASS | REVIEW | PASS | REVIEW | REVIEW |
| 02 | 01 | B | REVIEW | REVIEW | PASS | REVIEW | PASS | REVIEW | REVIEW |
| 03 | 02 | A | FAIL | FAIL | FAIL | REVIEW | FAIL | REVIEW | FAIL |
| 04 | 02 | B | FAIL | REVIEW | FAIL | PASS | FAIL | PASS | FAIL |
| 05 | 03 | A | REVIEW | PASS | PASS | PASS | REVIEW | REVIEW | REVIEW |
| 06 | 03 | B | REVIEW | PASS | PASS | PASS | REVIEW | REVIEW | REVIEW |
| 07 | 04 | A | REVIEW | FAIL | PASS | FAIL | PASS | FAIL | FAIL |
| 08 | 04 | B | REVIEW | FAIL | PASS | FAIL | PASS | FAIL | FAIL |
| 09 | 05 | A | FAIL | PASS | REVIEW | PASS | PASS | REVIEW | REVIEW |
| 10 | 05 | B | REVIEW | PASS | REVIEW | PASS | PASS | REVIEW | REVIEW |
| 11 | 06 | A | REVIEW | PASS | PASS | PASS | PASS | PASS | PASS |
| 12 | 06 | B | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

## Reference observations
- **Ref 01:** standing behind a round wooden table, deep forward lean onto one flat palm, black corset-style top and trousers, charcoal horizontal fence, grey chairs, overcast; close, slightly high handheld framing to mid-thigh
- **Ref 02:** same outfit and patio as 01; stronger lean with both palms on the table, chin down, eyes up; closer crop
- **Ref 03:** champagne satin gown, crystal crossed back straps, waist embellishment; back to camera, looking over her right shoulder; subject right of centre; hard on-camera flash, cool off-white wall, vignette
- **Ref 04:** front-camera selfie: arm(s) extended toward the lens, high POV close to the face; beige SUV interior, open door, dashboard vent, sun
- **Ref 05:** night garden, direct flash; bronze sequinned halter gown with deep open back, bag held in the hand by her side; hand at opposite shoulder, looking back; thigh-up crop
- **Ref 06:** premium gym, warm circular ceiling lights, dark columns, bag on bench; grey halter crop top, black leggings; one hand in curls at forehead; mid-thigh framing

## Per-image reasons
- **01 OUTDOOR BLACK OUTFIT A**: Pose: REVIEW — stands nearly upright; the deep forward lean onto the palm is missing; Clothing: PASS — black top and high-waisted trousers; camisole rather than corset style; Camera angle: REVIEW — further away and more frontal than the close handheld reference; Lighting & background: PASS — fence, chairs, ledge, overcast light all match; Composition / framing: REVIEW — wider framing; subject smaller in frame; Reference match: REVIEW — setting matches, pose and framing only partly
- **02 OUTDOOR BLACK OUTFIT B**: Pose: REVIEW — upright, beside the table; lean missing; Clothing: PASS; Camera angle: REVIEW — further away; Lighting & background: PASS; Composition / framing: REVIEW — wider framing; Reference match: REVIEW — setting matches, pose only partly
- **03 OUTDOOR TABLE SECOND POSE A**: Pose: FAIL — seated, one hand floating; reference stands and leans on both palms; Clothing: FAIL — black button-up shirt; Camera angle: REVIEW — close across the table, but eye level; Lighting & background: FAIL — street café, not the 01/02 patio; Composition / framing: REVIEW — close crop OK; Reference match: FAIL — outfit, setting and pose differ
- **04 OUTDOOR TABLE SECOND POSE B**: Pose: REVIEW — both palms apart and leaning in, but seated; Clothing: FAIL — black button-up shirt; Camera angle: PASS; Lighting & background: FAIL — street café, not the patio; Composition / framing: PASS — close portrait like the reference; Reference match: FAIL — outfit and setting differ
- **05 GOLD EVENING FASHION A**: Pose: PASS — back to camera, looking over her right shoulder, as in the reference; Clothing: PASS — gown, crossed crystal straps and waist detail match closely; Camera angle: PASS; Lighting & background: REVIEW — soft warm light; the reference's hard flash, cool wall and vignette are missing; Composition / framing: REVIEW — subject centred; reference is offset right with a tighter crop; Reference match: REVIEW — closest garment match; lighting look missing
- **06 GOLD EVENING FASHION B**: Pose: PASS; Clothing: PASS; Camera angle: PASS; Lighting & background: REVIEW — no hard flash look; Composition / framing: REVIEW — centred; Reference match: REVIEW — same as A
- **07 CAR SELFIE A**: Pose: FAIL — one arm out to the side holding a visible phone; Clothing: PASS — brown crop top and leggings; Camera angle: FAIL — third-person view, not front-camera POV; Lighting & background: PASS — beige interior, open door, sun; Composition / framing: FAIL — full figure at distance vs face-dominant selfie; Reference match: FAIL — selfie perspective missed
- **08 CAR SELFIE B**: Pose: FAIL; Clothing: PASS; Camera angle: FAIL; Lighting & background: PASS; Composition / framing: FAIL; Reference match: FAIL — selfie perspective missed
- **09 NIGHTTIME GARDEN FASHION A**: Pose: PASS — looking back, hand at opposite shoulder; Clothing: REVIEW — smooth satin with straps, not sequinned halter; bag merged into her back instead of held in hand; Camera angle: PASS; Lighting & background: PASS — direct flash, warm garden lights; Composition / framing: REVIEW — full length vs thigh-up crop; Reference match: REVIEW — pose and light match; garment and bag differ
- **10 NIGHTTIME GARDEN FASHION B**: Pose: PASS; Clothing: REVIEW — smooth satin, bag on shoulder not in hand; Camera angle: PASS; Lighting & background: PASS; Composition / framing: REVIEW — full length vs thigh-up; Reference match: REVIEW — pose and light match; garment differs
- **11 PREMIUM GYM PHOTOGRAPHY A**: Pose: PASS — hand in curls at forehead, relaxed stance; Clothing: PASS — grey crop top, black leggings; strap style differs slightly; Camera angle: PASS; Lighting & background: PASS — warm circular lights, dark columns, bag on bench; Composition / framing: PASS; Reference match: PASS — close match
- **12 PREMIUM GYM PHOTOGRAPHY B**: Pose: PASS; Clothing: PASS; Camera angle: PASS; Lighting & background: PASS — reference is darker but same look; Composition / framing: PASS; Reference match: PASS — close match
