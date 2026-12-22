# Phase 7C-nf — same 4 images, DWPose face landmarks disabled

Owner-approved repeat of the 7C pose pilot.
- **Changed:** only `detect_face=disable`. Body and hands stay on, and the 5 body head points (nose, eyes, ears) are still in the skeleton.
- **Identical:** prompts, seeds 72001/72012, pose strengths 0.8/1.0, LoRA 1000 @ 0.96, and every other node. The structural diff vs 7C touches only node 102 (skeleton file) and node 20 (output folder).
- **No downloads**, no training, no retries.

## Run
- 4/4 success, 0 OOM, 0 "lora key not loaded", `P7C_POST_OK 4`. The sent-job validation confirmed the skeleton is the only image input.
- **Times:** 20.1, 18.1, 20.1 and 18.1 s (mean 19.1 s). Peak VRAM 15,603 MiB.

## Result — did disabling face landmarks improve identity? **No, not measurably.**

| Image | Identity 7B | 7C (face lm) | 7C-nf | Pose 7C | Pose 7C-nf |
|---|---|---|---|---|---|
| 01 @0.8 | PASS | REVIEW | REVIEW | REVIEW | REVIEW |
| 01 @1.0 | PASS | REVIEW | REVIEW | REVIEW | REVIEW |
| 06 @0.8 | PASS | REVIEW | REVIEW | PASS | PASS |
| 06 @1.0 | PASS | REVIEW | REVIEW | PASS | **FAIL** |

- **01:** the face is very slightly softer and broader without landmarks, but still not clearly F05. The pose is unchanged.
- **06 @0.8:** fewer freckles and a little closer to F05, but not PASS.
- **06 @1.0:** the head turned into profile and looks down. Without the face mesh the model lost the head orientation; this is a pose regression.
- **Conclusion:** the identity drift is not caused mainly by the face landmarks. It comes with the pose-conditioning path itself (Ostris reference patch + pose LoRA stacked on LoRA 1000). Face landmarks help keep the head orientation.

Sheets (private): `run/sheets/compare5_ref01.jpg` and `compare5_ref06.jpg` show reference | 7B | 7C face lm | 7C no face lm | F05 master, with face crops under each. Also `compare_ref*.jpg` and `faces_7c.jpg`.

## Backups (2026-12-23)
- **Private HF** `eval/phase7c_nf_pose_pilot/`: 4 PNGs, face crops, no-face raw pose maps and full evidence including the 5-column sheets. Also resynced `eval/phase7c_pose_pilot/evidence`. **`HF_OK 83 verified 0 bad`**; every file was re-downloaded and SHA-256 compared.
- **GitHub:** text only.
