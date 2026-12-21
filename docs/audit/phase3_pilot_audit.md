# Phase 3 pilot audit — all pilot images vs master 09 (2026-12-21)

**Scope:** pilot 1 (P01–P12), pilot 2 (Q01–Q08), pilot 2b (Q01–Q08). 28 images, of which 3 are exact pixel
duplicates (2b Q05/Q07/Q08 = pilot 2 controls) → **25 unique images audited**. No images generated, no models
downloaded, no training.

**Method.** For every image a panel shows: master 09 full frame | the image full frame | master face crop above the
image's face crop at the same size (crops from CCC's own `AutoCropFaces`/RetinaFace at native resolution), plus
targeted zooms on hands and suspicious details. Script `scripts/validation/audit_panels.py`; panels in
`character/audit/panels_preview/`; per-image verdicts and reasons in `character/audit/audit.json`.
Duplicates: exact pixel comparison + 8×8 average-hash (`duplicates.json` on the instance).

**Limitation, stated plainly:** identity is human judgement. No face-recognition model was used (none is installed;
downloading one needs approval). Zooms come from panel screenshots, which are slightly below native resolution for
the full frame; face crops are native.

## Criteria
- **PASS** — clearly the master's person at equal scale; no permanent-feature change; body consistent; realistic; no anatomy error; shot matches the brief.
- **REVIEW** — plausible but unconfirmable (face too small, obscured or extreme expression), or a minor defect.
- **REJECT** — identity drift, an added permanent feature, a clear body-proportion change, or a failed brief.

## Results

| Image | Shot | Verdict | Main reason |
|---|---|---|---|
| P01 | front full body | REVIEW | face small and softer; **hips/thighs fuller than 09**; shoes invented |
| P02 | left profile | PASS | consistent profile and curls |
| P03 | right profile | PASS | consistent |
| P04 | three-quarter | PASS | good; face slightly longer/older |
| P05 | high angle | PASS | good |
| P06 | low angle full body | **REJECT** | face heavier/wider (different person); bulkier legs; feet cropped |
| P07 | happy | PASS | good; skin rougher/more freckled than 09 |
| P08 | angry | REVIEW | scream hides features; low-confidence identity |
| P09 | sad | **REJECT** | **added nose ring** (not in 09); reads older |
| P10 | surprised | PASS | recognisable; forehead lines add age |
| P11 | sitting | REVIEW | small downcast face; bulkier arms; interlocked hands ambiguous |
| P12 | walking | REVIEW | small profile face, unverifiable; legs cut at shin |
| Q01 (2) | street, ponytail | **REJECT** | ~70 px face reads as a different person |
| Q01 (2b) | street, curls | REVIEW | ~70 px face, unverifiable |
| Q02 (2) | café, low bun | **REJECT** | younger, softer jaw: drift |
| Q02 (2b) | café, curls | PASS | good at three-quarter |
| Q03 (2) | rooftop, straight | **REJECT** | different person; slimmer body |
| Q03 (2b) | rooftop, curls | REVIEW | moderate resemblance; narrower/older face; slimmer body |
| Q04 (2) | mountain, braids | REVIEW | small upturned face, unverifiable |
| Q04 (2b) | mountain, curls | REVIEW | small face, unverifiable |
| Q05 | snow, beanie, laugh | REVIEW | eyes closed, hair hidden; strong red cheek blotches |
| Q06 (2) | gym, top knot | **REJECT** | sharper/older features; muscular build |
| Q06 (2b) | gym, curls | **REJECT** | same drift with curls; muscular; heavy sweat |
| Q07 | kitchen, looking back | PASS | good; build slightly broader |
| Q08 | grass, top-down | PASS | good; slightly curvier, heavier freckles |

**Totals (25 unique):** PASS 9 · REVIEW 9 · REJECT 7 → **pass rate 36 %** (PASS + REVIEW 72 %).
Best image per scene (20 scenes, one per 2/2b pair): PASS 9 → **45 %**.
By run: pilot 1 6/12 PASS · pilot 2 2/8 · pilot 2b 1/5 new.
No hand or finger errors were found; the only anatomy doubt is P11's interlocked hands.

## Recurring failure patterns (with evidence)
1. **Small faces in wide shots** — 7 images (P01, P11, P12, Q01×2, Q04×2) have faces too small to verify, and two of the wide shots failed outright (P06, Q01-2). At ~70–130 px the model has little face area to keep identity in.
2. **Hairstyle changes** — Q01/Q02/Q03 drift with ponytail/bun/straight hair; restoring curls fixed Q02 and improved Q03 (pilot 2b, deterministic controls).
3. **Harsh light + strained expression** — Q06 drifts (older, sharper) with or without curls; P06's low angle adds similar heaviness.
4. **Extreme expressions age the face** — P08–P10 and Q05 add forehead lines, heavier texture, or hide features.
5. **Invented permanent features** — nose ring in P09; shoes in full-body shots.
6. **Body drift** — fuller hips/thighs in full-body shots (P01, P06), muscular in Q06, slimmer in Q03, bulkier arms in P11. The master ends at mid-thigh, so everything below is guessed.
7. **Skin over-texturing** — rougher skin, stronger freckles or red blotches (P07, Q05, Q08) compared with 09's smoother skin.

## Key finding: the pilots did not use CCC's reference chain
Inspection of the original CCC 4.01 graph (24 active edit passes) shows it does **not** feed every scene from the input
image alone:

| Primary reference (`pixels`) | Extra reference (`image`) | Passes |
|---|---|---|
| input image | **face crop** (`AutoCropFaces` → 512×512 `INPUT_FACE`) | 8 |
| generated **T-POSE** (full body) | face crop | 8 |
| generated **CLOSE-FRONT** (face) | face crop | 5 |
| T-POSE | face crop + input image | 1 |
| input image | face crop + CLOSE-FRONT | 1 |
| input image | BACK-VIEW | 1 |

23 of 24 passes add the face crop as a second reference, and 14 use a generated anchor (full-body T-pose or close
front face) as the main reference. **All 20 pilot scenes used only the mid-thigh master, with no face crop.** This
deviation plausibly explains patterns 1 and 6 (small faces, guessed lower body). It is a hypothesis to test, not a
proven cause.

## Recommendations (evidence-based, none applied yet)
1. **Run CCC's real reference chain** (highest priority): generate the T-POSE and CLOSE-FRONT anchors first, have the owner approve them, then generate every scene with its CCC primary reference + the face crop. Test it on the same 20 pilot scenes/seeds and re-audit, so the effect is measured against this baseline.
2. **Keep her curls** in nearly all images (evidence: Q02/Q03 in 2b). Updos and hats sparingly; no straightened hair.
3. **Limit wide shots** to scenes where the face is ≥ ~15 % of the frame height, or accept that wide shots can only be REVIEW until a face-quality step exists. CCC has no face-detail/upscale pass (checked: no FaceDetailer/upscale nodes), so adding one would be a change to the method and needs approval.
4. **Soft light, moderate expressions** as the default; keep strong emotions and harsh light to a few images.
5. **Name no-change features in prompts** (e.g. "no piercings, no tattoos") and give full-body shots a footwear choice, so the model does not invent them.
6. **Add an objective identity score** (a face-recognition model, e.g. an ArcFace-type embedding) to rank images and catch drift. Needs your approval for the download and its licence. Use it alongside manual review, and not as the only test for profiles or rear views.
7. **Dataset gate:** only PASS images go into training; REVIEW images only after a second look with the identity score.
