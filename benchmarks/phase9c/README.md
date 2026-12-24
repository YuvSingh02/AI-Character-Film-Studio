# Phase 9C: pose-guidance pilot (6 images, 2026-12-24)

Owner-approved. **Exactly 6 images:** references 02, 06, 13 × pose ControlNet LoRA 0.4 / 0.6. Stopped for review. No training, no other experiments.

## Setup
- **Restore:** the Phase 7C add-on via `restore_phase7c.sh` (`P7C_RESTORE_OK`; all 4 files sha256-OK from our private HF backup).
  - Nodes: `comfyui-krea2-ostris-edit` @ 7756566 and `comfyui_controlnet_aux` @ 31f5a05.
  - Python: constrained pip (torch/numpy/opencv/Pillow unchanged).
  - ComfyUI restarted. Required nodes present: DWPreprocessor, Krea2OstrisEditModelPatch, TextEncodeKrea2OstrisEdit, FluxKontextMultiReferenceLatentMethod, AutoCropFaces.
- **Graph:** the Phase 7C pose working copy of Mick's original (sha-checked, untouched), with the Phase 9B settings:
  - model chain: UNET FP8 → Ostris patch (kv_cache) → **F05 ckpt 1000 @ 0.96** → **Elusarca 0.6** → **pose LoRA 0.4 | 0.6** → KSampler;
  - **8 steps**, CFG 1, er_sde/simple, batch 1, ImageAddNoise 0.02;
  - prompts, seeds (94002 / 94006 / 94013) and sizes (1024×1280 / 960×1280 / 960×1280) identical to Phase 9B.
  - The only image input is the skeleton (LoadImage #102), checked in every sent job.
- **Skeletons:** DWPose (yolox_l + dw-ll_ucoco_384 TorchScript, resolution 512), body + hands + **face landmarks on**, letterboxed to each output size. Visual check before generation (`pose_private/visual_check.json`, private):

| Ref | Verdict | Note |
|---|---|---|
| 02 | PASS with caveat | Head + face, shoulders and the hand holding the ankle detected; folded legs approximate; raised foot is an unconnected point |
| 06 | PASS | Head tilted down, left arm on rail, right hand at hip, both legs to ankles (no foot keypoints in this format) |
| 13 | PARTIAL | Profile head looking back right, shoulder line, arm along side, spine diagonal; propping arm and legs not detected |

## Run
- **Result:** 6/6 success, `P9C_POST_OK 6`.
  - Every sent job was checked: both LoRAs and the pose LoRA with their strengths, the chain 100 → 28 → 105 → 101 → 7, 8 steps, the skeleton as the only LoadImage.
  - 0 new "lora key not loaded" lines, 0 OOM.
- **Time:** 47.2 (first load), 36.2, 38.2, 34.3, 36.7, 34.3 s; mean **37.8 s**, about 1.6× Phase 9B (≈23 s).
- **Memory:** peak VRAM 15,303 MiB, peak RAM 11.0 GB.
- **First attempt stopped at the editor check, before any image.** LoadImage's dropdown lists top-level input files only, so the skeleton in `input/acfs/` showed "not in combo". The editor still sends that exact path (`prompt_editor_would_send.json`). `run_phase9c.sh` now accepts only that specific note, with the right path and chain, and stops on anything else.

## Results (by eye; each criterion separately)
| | Identity | Pose | Camera angle | Expression | Anatomy | Realism |
|---|---|---|---|---|---|---|
| 02 · 9B (no pose) | PASS | FAIL (prone on forearms) | PARTIAL | PASS | PASS | PASS |
| 02 · pose 0.4 | REVIEW: face upside down, F05-like | FAIL: on her back, knees up; head lower left as in the reference, but no ankle hold, feet not raised | **PASS**: overhead, diagonal | PARTIAL: smile, eyes squinted | PASS | PASS |
| 02 · pose 0.6 | REVIEW | FAIL: same supine pose | **PASS** | PARTIAL | **FAIL: a third hand on the stomach** | PASS |
| 06 · 9B | PASS | PARTIAL (barefoot) | FAIL (mild) | FAIL (at camera) | PASS | PASS |
| 06 · pose 0.4 | PASS (closest of the six) | PARTIAL: climbing, left rail, hand at hip; barefoot | **PASS**: clearly steeper from the landing | FAIL: eyes on camera | PASS (body) | REVIEW: oversized white slipper objects stand on the steps |
| 06 · pose 0.6 | REVIEW: face down, slightly narrower | PARTIAL: as 0.4, stepping knee; barefoot | **PASS** | **PASS**: chin tucked, watching her footing | PASS (body) | REVIEW: same slipper objects on the steps |
| 13 · 9B | PASS (moderate) | FAIL (chest to camera) | PARTIAL | PASS | PASS | PASS |
| 13 · pose 0.4 | REVIEW: profile, slightly leaner | FAIL: still chest to camera, propped on one arm; no look over the shoulder | PARTIAL: diagonal | PASS: relaxed, eyes down | PASS | PASS |
| 13 · pose 0.6 | REVIEW | FAIL: same; other arm reaches right | PARTIAL | PASS | PASS | PASS |

## Conclusions
1. **Camera angle improves clearly** with pose guidance: the 02 overhead view and the 06 steep downward view now match. 0.4 is enough for this.
2. **Pose improves only partly.** The skeleton fixes orientation (02: head lower left, legs upper right; 06: rail and hip hand) but not the hard parts: the 02 ankle hold and raised feet, and the 13 back-to-camera shoulder turn. Those parts are approximate or missing in the skeletons themselves (folded or hidden limbs).
3. **0.6 vs 0.4:** 0.6 got the downward gaze in 06 but produced an extra hand in 02. **0.4 is the safer strength.**
4. **Identity:** recognisably F05 in all six, but more REVIEW than Phase 9B (unusual head angles, slight face narrowing), the same tendency seen in Phase 7C.
5. **Prompt wording still matters:** "white slides" now appears as stand-alone slipper objects. A wording change ("wearing white slide sandals") is a prompt fix, not a pose fix; not tried (no extra experiments).

## Files
- **Private HF** `eval/phase9c_pose_pilot/`:
  - `images/` (6 PNGs; sha256 list here), `faces/`, `raw_pose/`;
  - `evidence/`:
    - `sheets_private/compare/NN.jpg` (Reference | F05 master | Phase 9B | pose 0.4 | pose 0.6, with face crops);
    - `sheets_private/pose/NN.jpg` (overlay | skeleton | 0.4 | 0.6);
    - `pose_private/` (skeletons, overlays, `poses.json`, visual check);
    - `run/` (logs, sent jobs, VRAM/RAM), `wf/`, `preflight/`.
- **Backup:** private HF `eval/phase9c_pose_pilot/`: **HF_OK 53 verified, 0 bad**.
- **GitHub (text only):** this file, `images.sha256`, `scripts/eval/p9c_pose.py`, `make_krea_9c_workflows.py`, `p9c_post.py`, `run_phase9c.sh`.
- **Skeleton sha256:** 02 `978fbc37…c6bf5c`, 06 `94119e3d…aab764`, 13 `429a5a70…07bb7cc` (the images stay private).
