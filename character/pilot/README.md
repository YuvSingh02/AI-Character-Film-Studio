# Phase 3 pilot — 12 CCC passes from master 09 (2026-12-21)

Config `configs/phase3_pilot.json`, script `scripts/generation/run_ccc_pilot.py` @ c14d2a4.
Each image is one CCC 4.01 "Image Edit" pass with CCC's own settings (FLUX.2 klein 9B FP8, consistency LoRA 0.35,
IdentityGuidance 0.3 / 0.2-0.8 / adaptive, ReferenceLatent of master 09, FluxGuidance 4, euler, 20 steps). CCC's own
pass prompts are reused verbatim where a pass exists (front A-pose #2827, profile #2773, angry #2770, sitting #2768,
walking #2849). Face crops from CCC's AutoCropFaces node (RetinaFace).

12/12 generated (59-64 s each, ≈ 12.6 min), 13/13 face crops detected. Full-resolution PNGs on the instance in
`/workspace/acfs-env/ComfyUI/output/pilot/`.

| # | Shot | Size | Seed |
|---|---|---|---|
| P01 | front, full body A-pose | 832x1248 | 2606001 |
| P02 | left profile | 1024x1024 | 2606002 |
| P03 | right profile | 1024x1024 | 2606003 |
| P04 | three-quarter | 832x1248 | 2606004 |
| P05 | high angle | 1024x1024 | 2606005 |
| P06 | low angle, full body | 832x1248 | 2606006 |
| P07 | happy | 1024x1024 | 2606007 |
| P08 | angry | 1024x1024 | 2606008 |
| P09 | sad | 1024x1024 | 2606009 |
| P10 | surprised | 1024x1024 | 2606010 |
| P11 | sitting (office) | 1248x832 | 2606011 |
| P12 | walking, side view | 1248x832 | 2606012 |

## Visual assessment (manual, not a face-similarity score)
- Identity, curly hairstyle and natural skin hold well in all close and medium shots (P02-P05, P07-P10).
- Expressions are clear and strong; angles read correctly (true 90° profiles, real high and low angles).
- Wide shots (P01, P06, P11, P12) render the face small, so their crops are low resolution and identity is
  harder to judge; P06's low-angle face looks the least like 09.
- Clothing follows the reference (white tee, black leggings); full-body shots add shoes the reference never showed.
