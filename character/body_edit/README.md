# Body edit of master 09 (2026-12-21) — 8 masked variations

Script `scripts/generation/run_body_edit.py` @ ed46775 on the Vast.ai RTX 6000 Ada. Chain: CCC 4.01 edit chain
(FLUX.2 klein 9B FP8, consistency LoRA 0.35, IdentityGuidance 0.3/0.2-0.8/adaptive, ReferenceLatent, FluxGuidance 4,
euler, 20 steps) + `SetLatentNoiseMask` (edit mask) + `ImageCompositeMasked` (original head/hair/collar pasted back).
Masks: head ellipse 300,0-790,470; neck 440,300-650,470; hair 315,240-780,505; feather 20 (`mask_overlay_preview.jpg`).
Seeds 2605001-2605008, 75-81 s each, 10.6 min total (≈ $0.12). Full-resolution PNGs on the instance in
`/workspace/acfs-env/ComfyUI/output/body_edit/`.

## Evidence
- `face_identity_check.txt`: in the protected region every final image differs from image 09 by at most 1-2 of 255
  (rounding) — face and hair are preserved. Raw decodes (before paste-back) differ by ~5 of 255 on average.
- `body_measure.txt`: crude silhouette measure on the black leggings (dark-pixel span per row). **Hip width is
  unchanged (±1.5%)** in all eight. V1, V2, V4, V7, V8 have a ~16% narrower waistband row (could partly be a
  measurement artefact at the t-shirt hem); V3, V5, V6 are essentially unchanged.

## Assessment
The edit is too conservative: the body was regenerated but anchored to the original slim silhouette (the reference
latent is the original full-body image). None reaches the requested fuller-hip hourglass.
