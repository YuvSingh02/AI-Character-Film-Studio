# Phase 3 — Batch 2: 21 targeted shots on Option A · strict QC · 2026-12-22

- **Workflow:** `workflows/working/…__batch2-21shots.json`. Only the 21 scene-prompt strings changed; text in `configs/phase3_batch2_shots.json`.
  - The 3 reference passes, STYLE, CLOTHES (empty), wiring, extra references, seeds and settings are unchanged.
- **Verified automatically, two ways:**
  - working-copy diff: exactly 21 paths;
  - editor job vs A-repro: 21 nodes differ, only their `string` input.
- **Run:** Blackwell instance 67286960, queued through the real editor. Success, 612 s.
- **Reference passes** T-POSE, CLOSE-FRONT and BACK-VIEW are pixel-identical to A-repro, so the chain is preserved.
- No retries, no extra experiments.

## Strict QC (same criteria as all earlier audits) — **11 PASS / 9 REVIEW / 1 REJECT = 52%**

| Shot (pass) | Verdict | Reason |
|---|---|---|
| eyes closed, calm (BACKLIT) | PASS | identity good; moderate freckles |
| beach, over-shoulder (BEACH) | PASS | identity good; two-piece swimsuit instead of the one-piece asked |
| bed, reading (BED) | PASS | clear face |
| shy smile, three-quarter (CLOSE-SMILE) | PASS | identity good |
| winter coffee, laughing (COFFEE) | PASS | coat + scarf |
| gardening (DECKCHAIR) | PASS | clear face |
| spinning skirt (FLYING-LAVA) | PASS | action, identity good |
| cycling, blazer (HIGH-ANGLE) | PASS | action, identity good |
| dancing, slip dress (NIGHTCLUB) | PASS | action, identity good |
| office desk (OFFICE) | PASS | confident smile |
| walking toward camera (SIDE-WALK) | PASS | leather jacket |
| yoga warrior (CANYON) | REVIEW | face small, rounder; identity uncertain |
| angry (CLOSE-ANGRY) | REVIEW | expression right, skin aged with deep forehead lines |
| thoughtful three-quarter (CLOSE-PROFILE) | REVIEW | heavy freckles, rough skin |
| sad, tears (CLOSE-SAD) | REVIEW | blotchy freckles, aged |
| jump (FLYING) | REVIEW | small mid-laugh face; not verifiable |
| hiking (FOREST) | REVIEW | face broader, older |
| low angle (LOW-ANGLE) | REVIEW | camera not actually low; face slightly broad |
| easy jog (RUNNING) | REVIEW | face broader, older |
| steps from below (SKY-LOOKUP) | REVIEW | not a low angle; face wider, older |
| café laughing (PARK-SMOKE) | REJECT | reads as an older, different woman |

## Patterns

- **Soft light helped** with calm and happy close-ups (BACKLIT and CLOSE-SMILE now PASS).
- **Negative emotions (angry, sad) still age the skin,** even in soft light.
- **"Low angle" wording did not produce a low camera** in either attempt.
- **Wide action works when the face is mid-size** (bike, dance, spin). Very small faces (jump, yoga) and jogging drift.
