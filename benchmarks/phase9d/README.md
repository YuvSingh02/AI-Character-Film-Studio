# Phase 9D: 13-reference recreation with F05 (2026-12-24)

**Exactly 13 generations**, one per private reference; no retries. Stopped for the owner's review.
No retraining, downloads, upscaling or new nodes.

## Method
1. **Inspection:** each of the 13 references was inspected at full resolution. The images and post links stay private.
2. **Prompts:** rewritten from scratch (`scripts/eval/build_9d_config.py`, `configs/phase9d_prompts.json`), using the tested Phase 9A arm-B structure: F05 identity paragraph + scene + iPhone photography paragraph. Each scene describes the clothing, body position, camera, expression, environment and light of the reference.
3. **Deliberate deviations, applied consistently:**
   - no crotch- or buttock-focused framing, no underwear, no sheer fabric or partial exposure;
   - **04:** grey lounge shorts instead of underwear;
   - **03:** the skirt is described without the exposure;
   - **07, 11, 12, 13:** regular-cut bikini bottoms or leggings; in 11 no hand on the buttock;
   - **09:** opaque top;
   - **10:** cropped at the waist, plain navy bedding instead of the cartoon print;
   - no piercings (F05 has none).
4. **Settings (all 13):**
   - Krea 2 Turbo FP8; F05 ckpt 1000 @ 0.96 → Elusarca 0.6; 8 steps, CFG 1, er_sde/simple, batch 1, ImageAddNoise 0.02;
   - seeds = Phase 9B seeds (94001–94013);
   - sizes: 3:4 960×1280, 4:5 1024×1280, 1:1 1088×1088.
5. **Skeletons:** DWPose (face landmarks on, resolution 512) for all 13, checked visually one by one. A second extraction at resolution 1024 for the four incomplete ones did not recover the missing limbs; manual keypoint editing was not attempted (it would be guesswork).

| Ref | Skeleton | Used |
|---|---|---|
| 01 | Face and hand right; back and legs missing, shoulder lines wrong | text |
| 02 | Folded legs approximate, raised foot unconnected | text |
| 03 | Accurate (profile head, raised phone hand, shoulders, back to hips) | **pose 0.4** |
| 04 | Accurate (phone hand, hanging arm, lifted leg) | **pose 0.4** |
| 05 | Accurate (face, shoulders, arm out of frame) | **pose 0.4** |
| 06 | Accurate (head down, rail arm, hip hand, legs) | **pose 0.4** |
| 07 | Almost only the face | text |
| 08 | Accurate (face, both arms with phone hand, torso, hips) | **pose 0.4** |
| 09 | Accurate (face with sideways glance, shoulders, arms) | **pose 0.4** |
| 10 | Accurate, but includes hips and thighs, which would undo the waist crop | text |
| 11 | Accurate (head looking back, shoulder, arm, torso) | **pose 0.4** |
| 12 | Accurate (raised cap hand, shoulders, torso) | **pose 0.4** |
| 13 | Propping arm and legs missing | text |

6. **Workflows:**
   - **text:** Mick's Krea 2 working copy + chained Elusarca (Phase 9A builder);
   - **pose:** the Phase 7C/9C pose working copy (Ostris patch → F05 → Elusarca → pose LoRA 0.4; the skeleton is the only image input);
   - originals untouched, all queued through the real editor.

## Run (13:13:50–13:22:24 UTC)
- **Result:** 13/13 success. `P9D_POST_OK 5` (text) and `P9D_POSE_POST_OK 8` (pose): every sent job was checked for both LoRAs and strengths, the chain, 8 steps, and the skeleton as the only LoadImage. Face crops 13/13.
- **LoRAs:** 0 new "lora key not loaded" lines, 0 OOM.
- **Time:** text 30.3 (first), 24.6, 24.2, 24.3, 24.3 s; pose 36.6 (first), 32.4–32.8 s.
- **Memory:** peak VRAM 15,847 MiB, peak RAM 11.2 GB.

## QC (by eye, each criterion separately; `qc_scores.json`)
| Ref | Mode | Identity | Clothing | Pose | Camera | Expression | Realism | Note |
|---|---|---|---|---|---|---|---|---|
| 01 | text | PASS | PASS | REVIEW | FAIL | PASS | PASS | Front-on at eye level, not the close rotated top-down selfie |
| 02 | text | PASS | PASS | REVIEW | REVIEW | PASS | PASS | Face down, knees bent, feet raised (**fixed**); no ankle hold, propped on forearms |
| 03 | pose | REVIEW (profile) | PASS | PASS | PASS | PASS | PASS | Very close match |
| 04 | pose | PASS | REVIEW (deviation) | PASS | PASS | PASS | PASS | Knee on stool, phone over eye |
| 05 | pose | PASS | PASS | PASS | PASS | **FAIL** | PASS | Eyes open, no air kiss |
| 06 | pose | REVIEW (face down) | PASS | PASS | PASS | PASS | PASS | **Fixed:** sandals on both feet, looking down, steep overhead |
| 07 | text | PASS | PASS | **FAIL** | REVIEW | REVIEW | PASS | Faces the camera instead of angling away |
| 08 | pose | PASS | PASS | PASS | REVIEW | REVIEW | PASS | Looks at the phone, less tilt |
| 09 | pose | PASS | PASS | PASS | REVIEW | REVIEW | REVIEW | No pout; red light, vignette and low-light grain missing |
| 10 | text | REVIEW | PASS | REVIEW | PASS | PASS | PASS | Both arms above the head |
| 11 | pose | PASS | PASS | PASS | REVIEW | PASS | PASS | Slightly wider and lower framing |
| 12 | pose | N/A (face hidden) | PASS | PASS | **FAIL** | PASS | PASS | Much closer; no expansive sky |
| 13 | text | PASS | PASS | REVIEW | REVIEW | REVIEW | PASS | Face down on a diagonal (better); faces the camera, back not to it |

**Totals:**
- identity: 9 PASS, 3 REVIEW, 1 N/A;
- clothing: 12 PASS, 1 REVIEW;
- pose: 8 PASS, 4 REVIEW, 1 FAIL;
- camera: 5 PASS, 6 REVIEW, 2 FAIL;
- expression: 8 PASS, 4 REVIEW, 1 FAIL;
- realism: 12 PASS, 1 REVIEW.

**Previous failures:**
- **06: fixed** (all four points).
- **02: partly fixed** (face down, knees bent, feet raised; no ankle hold).
- **13: partly fixed** (face down, diagonal; not back-to-camera).

## Observations
- **Pose guidance at 0.4 worked well on all 8 shots where the skeleton was accurate:** pose PASS 8/8, and identity held.
- **The text-only shots carry the remaining pose and camera misses.** Krea 2 turns the body toward the camera by default (07, 13) and prefers eye-level framing (01).
- **Lighting and expression extremes are hardest from text:** 09 (red light, grain, pout) and 05 (air kiss).
- **12:** the pose model enlarged the small figure, so the wide composition was lost.

## Files
- **Private HF** `eval/phase9d_13_reference_shots/`:
  - `images/` (13 PNGs; sha256 list here), `faces/`, `raw_pose/`;
  - `evidence/`:
    - `sheets_private/compare/NN.jpg` (Reference | F05 generated | F05 master, with face crops) and `contact.jpg`;
    - `pose_private/` (13 skeletons at 512, 4 at 1024, overlays);
    - runs, sent jobs, workflows, editor checks, VRAM/RAM, `qc_scores.json`.
- **Backup:** private HF `eval/phase9d_13_reference_shots/`: **HF_OK 153 verified, 0 bad**.
- **GitHub (text only):** this file, `images.sha256`, `qc_scores.json`, `configs/phase9d*_prompts.json` (prompts, seeds, sizes), `scripts/eval/build_9d_config.py`, `run_phase9d.sh`, `p9d_post_pose.py`, `p9d_sheets.py`, generalized `p9c_pose.py` and `make_krea_9c_workflows.py`.
