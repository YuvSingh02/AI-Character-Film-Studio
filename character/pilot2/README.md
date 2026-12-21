# Phase 3 pilot 2 — 8 hard shots from master 09 (2026-12-21)

Config `configs/phase3_pilot2.json`, script `scripts/generation/run_ccc_pilot.py --config configs/phase3_pilot2.json --tag pilot2` @ b023103.
Same CCC Image Edit chain as pilot 1. 8/8 generated (60-65 s each, ≈ 8.5 min), 9/9 face crops detected.
Full-resolution PNGs on the instance in `/workspace/acfs-env/ComfyUI/output/pilot2/`.

| # | Shot | Challenge | Identity (manual) |
|---|---|---|---|
| Q01 | street, high ponytail, walking, full body, golden hour | new hairstyle + distance + backlight | face too small to judge |
| Q02 | café, low bun, seated with cup, three-quarter | updo + hands + indoor | plausible, lighter/softer than 09 |
| Q03 | rooftop night, sleek straight hair, look back over shoulder | straight hair + night | **drifted — reads as a different woman** |
| Q04 | mountain, two braids, climbing, wide low angle | dynamic pose + wide | face too small to judge |
| Q05 | snow, beanie, laughing close-up | hat + extreme expression | likely her, expression exaggerated |
| Q06 | gym, top knot, side angle, effort | top knot + harsh light | **drifted — sharper, older features; more muscular build** |
| Q07 | kitchen, loose curls, rear 3/4 looking back | rear view + face turn | **good** |
| Q08 | park, loose curls, top-down lying | overhead angle | good, body reads curvier |

## Assessment
Outfits, locations, poses and camera distances all render realistically and follow the prompts. Identity is weaker
than in pilot 1: it holds best when her curls are kept (Q07, Q08) and drifts most when the hair is changed strongly
(sleek straight, Q03) or with harsh dramatic light (Q06). Faces in wide shots (Q01, Q04) are too small to verify.
Body proportions vary with outfit and pose (athletic in Q06, curvier in Q08).
