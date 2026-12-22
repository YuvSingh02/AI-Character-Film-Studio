# Phase 5 — Dataset V1 captions: run and manual review (2026-12-22)

## Run
- Workflow: Mick's Dataset Tagger 1.5 working copy `workflows/working/260713_MICKMUMPITZ_DATASET-TAGGER_1-5__dataset_v1_krea2.json`, unchanged since the editor check (`git diff` clean before run2).
- Queued through the real ComfyUI editor (Playwright, visible Run button). The editor sent 15 API nodes.
- **run1:** failed in 11 s, no captions written. See `benchmarks/phase5-tagger/run1/README.md`.
- **Fix F1:** restarted ComfyUI with `HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0`, both confirmed in the process environment.
- **run2:** success, 110 s, 32/32 `.txt` files (`benchmarks/phase5-tagger/run2/ui_run.log`).
- VLM: `Qwen/Qwen3-VL-4B-Instruct` @ `ebb281e`, FP16. 12/12 files hash-verified against the Hub (`benchmarks/phase5-tagger/vlm/vlm_verify.json`).

## Review method
- Every caption was read against its image.
- 14 images were viewed at full resolution or cropped to settle details: 01, 02, 03, 04, 07, 08, 13, 14, 15, 16, 17, 18, 22, 23, 25.
- Checks against the Krea 2 preset:
  - starts with the trigger `Z3lv4F05`;
  - 1–2 sentences;
  - describes clothing, expression, pose, camera angle/framing, lighting and background;
  - **no** description of hair, eyes or other permanent facial features (expression is allowed).

## Result: 18 kept as written, 14 corrected

Codes: H = described hair or face (against the preset), A = wrong camera angle or view, W = wrong detail, U = detail not visible, removed.

| # | Code | Problem in raw VLM caption → fix |
|---|---|---|
| 01 | W | "cropped tee" (the tee is not cropped); added full body and arms at sides |
| 03 | A,W | the back view was not stated; added seen from behind, black jeans, sneakers, river |
| 04 | H,A | "curly dark hair frames her face"; said "stands" for a face close-up |
| 07 | W,U | she leans on the front of the car, not the driver's door; it's a parking lot; "wet pavement" and "blurred traffic lights" are not visible |
| 08 | H,W | hair; the frog is between her feet, not in the lower-right corner; one hand on bark, one on knee |
| 12 | H | "highlights her curly hair" |
| 13 | H,W | "curly shoulder-length hair"; the gaze is level, not upward |
| 14 | A,W | called profile; it is a three-quarter back turn looking over the shoulder, framed from the hips up, not mid-thigh |
| 15 | A | the high angle (looking up at the camera) was missing |
| 17 | H,W | hair sentence; the t-shirt is white, not light gray |
| 22 | H,W | hair; lips are closed, not parted; it's a face close-up |
| 23 | H,A | hair; added seen from behind, over-shoulder smile, knees-up framing |
| 25 | H,A | hair ("curls cascading"); three-quarter close-up, not profile |
| 29 | U | removed the watch, wet pavement and autumn leaves (not confirmed in the image); added three-quarter front view |

- Kept as written: 02, 05, 06, 09, 10, 11, 16, 18, 19, 20, 21, 24, 26, 27, 28, 30, 31, 32. All were checked; the clothing, expression, pose, angle, light and background match.
- Automatic check on the final set: every file starts with `Z3lv4F05`, and none uses the words hair, curl or curly.

## Files
- Raw VLM output, unchanged: `datasets/dataset_v1/captions_raw/` (+ `SHA256SUMS.captions_raw`; matches the files on the instance).
- **Final (training) captions:** `datasets/dataset_v1/captions/` (+ `SHA256SUMS.captions`), copied next to the images on the instance as `ds1_NN.txt`.
- Per-file status: `datasets/dataset_v1/caption_review.json`.

## Notes and open points
- Edits were made as plain `.txt` edits, the format Mick's tagger writes. Mick's separate **Tag Review Edit** workflow was not used for this step. If you want edits done through it, they can be redone there.
- Image-side observations, not caption issues: ds1_23 has visible skin-texture artifacts on the back and legs. Coverage gaps remain (no angry or sad face, no low angle, no running).

## Backup
- Private HF `yuvraj1205/ai-character-film-studio-private` holds:
  - `datasets/dataset_v1/captions/`, `captions_raw/` and `caption_meta/`;
  - `benchmarks/phase5-tagger/` (full instance copy: history.json, editor screenshots, review crops);
  - `instance-evidence/pre_phase5_pull/`.
- `scripts/backup/hf_push_verify.py` re-downloaded all 133 files and checked their hashes: **133 verified, 0 bad**.
- The instance's `output/dataset_v1/` now holds 32 PNG + 32 final TXT. Both match `SHA256SUMS` and `SHA256SUMS.captions`.
