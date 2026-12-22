# Phase 7C — pose ControlNet pilot (owner-approved, 4 images)

Text-only evidence. Private Hugging Face (`yuvraj1205/ai-character-film-studio-private`) holds:
- `eval/phase7c_pose_pilot/`: 4 PNGs, face crops, raw DWPose output, skeletons, overlays, comparison sheets, workflows, sent jobs and logs.
- `models/pose_controlnet/`: the pose LoRA and the 2 DWPose TorchScript models.
- `code/custom_nodes/`: archives of the 2 node packs at their pinned commits.

Restore with `scripts/setup/restore_phase7c.sh`.

## What was installed (instance 67376661, RTX 5070 Ti 16 GB)
- **Nodes:**
  - `ostris/comfyui-krea2-ostris-edit` @ `7756566` (MIT).
  - `Fannovel16/comfyui_controlnet_aux` @ `31f5a05` (Apache-2.0).
  - Both import cleanly; ComfyUI is unchanged (v0.28.2, `306af3a`).
- **Python:** packages were added only, with torch, numpy, opencv and Pillow pinned and unchanged (`pip_diff.txt`). onnxruntime and mediapipe are not installed; DWPose uses TorchScript.
- **Models** (`downloads.json`; every SHA-256 equals Hugging Face LFS):
  - `krea2_turbo_openpose_controlnet.safetensors`, 228,587,504 B (`0ddc3aaf…`).
  - `yolox_l.torchscript.pt`, 217,697,649 B.
  - `dw-ll_ucoco_384_bs5.torchscript.pt`, 135,059,124 B.
- **Text encoder:** the existing `qwen3vl_4b_fp8_scaled` already contains the Qwen3-VL vision weights (315 tensors); nothing new was needed.

## Method
1. **Skeletons** (`p7c_pose.py`):
   - DWPose (body + hands + face) on the private reference display copies (281×380 and 247×340).
   - Letterboxed to 896×1152 on black.
   - Overlays checked visually before generating (`pose/poses.json`: both PASS).
2. **Workflows** (`make_krea_7c_workflows.py`):
   - Built from Mick's original (SHA checked), plus 5 nodes copied from the upstream reference workflow `krea2_controlnet_pose.json`.
   - Model path: UNET → Ostris patch (`kv_cache` on) → LoRA 1000 @ 0.96 → pose LoRA @ 0.8 | 1.0 → KSampler.
   - Conditioning: Ostris text encoder (same 7B prompt, image1 = skeleton) → reference-latent node (`index_timestep_zero`) → positive.
   - Kept from Mick: 896×1152, 10 steps, CFG 1, er_sde, simple, batch 1. Seeds 72001 (01A) and 72012 (06B).
3. **Run** through the real ComfyUI editor; `p7c_post.py` validated every sent job. Each job's only LoadImage is the skeleton, so the reference photo never enters generation.

## Run
- 4/4 success; 0 OOM; 0 "lora key not loaded"; `P7C_POST_OK 4`.
- **Times:** 24.1, 18.1, 20.1 and 18.1 s (mean 20.1 s, about 1.6× the 12.1 s without pose). Wall time 20:49:40–20:51:30.
- **Peak VRAM** 15,759 MiB (nvidia-smi every 1 s). Dynamic VRAM loading; no `--lowvram`.

## QC (`qc_scores.json`, `qc_report.md`)
| | Identity | Pose | Outfit | Lighting | Realism |
|---|---|---|---|---|---|
| 01 @0.8 | REVIEW | REVIEW | PASS | PASS | PASS |
| 01 @1.0 | REVIEW | REVIEW | PASS | PASS | REVIEW |
| 06 @0.8 | REVIEW | PASS | PASS | REVIEW | PASS |
| 06 @1.0 | REVIEW | PASS | PASS | PASS | PASS |

**Pose improved clearly.**
- Ref 01 now has the deep forward lean onto a flat palm and the close camera that 7B lacked.
- Ref 06 matches the reference pose and framing.

**Identity got worse.** Both 7B images were PASS; all 4 pose images are REVIEW:
- 01: more arched brows, fuller lips, narrower chin.
- 06: heavier freckles, broader nose.

Hypothesis (untested): the DWPose skeleton includes **face landmarks** (`detect_face` enabled, as in the upstream workflow). These carry the reference person's face geometry. A pose map without face landmarks is the obvious next test, but it needs owner approval.

Other issues:
- 01: the hidden left forearm became a hand on the chest, and the lower body behind the table is ambiguous.
- 06 @0.8: a distant second person appears in the background.
- 0.8 vs 1.0: little difference; 1.0 leans slightly harder.

## Backups (2026-12-23)
- **Private HF:** `hf_push_verify.py` re-downloaded every file and compared SHA-256: **`HF_OK 207 verified 0 bad`**. Contents:
  - `eval/phase7c_pose_pilot/`: images, faces, raw pose, full evidence.
  - `models/pose_controlnet/`: 3 model files, upstream workflow, SHA256SUMS.
  - `code/custom_nodes/`: 2 pinned archives.
  - Resync of `eval/phase7a_lifestyle_ckpt1000/evidence` and `eval/phase7b_instagram_ckpt1000/evidence`, which now include the 7A/7B QC files, reference sheets and private references.
- The first attempt stopped on a hidden `.cache/` folder left by `hf_hub_download`. `hf_push_verify.py` now ignores `.cache/` on both upload and verify.
- **GitHub:** text only (no images or weights). Box-side full-path copies of the transcribed files are kept as `*_box.*` and are in the private HF evidence.
