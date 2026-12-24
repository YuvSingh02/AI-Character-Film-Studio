# Progress Log

## Phase 7C-nf — face landmarks off (2026-12-23) · status: **4/4, QC done, backed up; stopped for owner review**
- Same 4 images; only DWPose `detect_face` disabled. Identity REVIEW ×4 (no measurable gain vs 7C); 06 @1.0 lost the head orientation (pose FAIL). Conclusion: the drift comes from the pose-conditioning path, not the face landmarks. See `benchmarks/phase7c_nf/`.

## Phase 7C — pose ControlNet pilot (2026-12-23) · status: **4/4 generated, QC done; stopped for owner review**
- Installed the Ostris edit nodes and controlnet_aux (pinned; pip additions only) and the OpenPose ControlNet-LoRA (228.6 MB, SHA-256 matches HF). Skeletons for ref 01 and ref 06 were verified before generating.
- 01A s72001 and 06B s72012 at pose 0.8 and 1.0: mean 20.1 s/image, peak VRAM 15.76 GB, 0 OOM.
- **Pose much closer** (ref 01 lean and palm; ref 06 exact). **Identity REVIEW on all 4** (both were PASS in 7B). Suspect: face landmarks in the skeleton. See `benchmarks/phase7c/`.

## Phase 7B — Instagram reference scenes, ckpt 1000 (2026-12-23) · status: **12/12 generated, QC vs F05 done, private backup verified; reference comparison pending (photos not received)**
- Reused instance 67376661 and the 7A environment; nothing downloaded. Mick's Krea workflow has no reference-image input, so prompt-only.
- 12.5 s/image mean, peak VRAM 15.9 GB, 0 OOM. Identity 2/12 PASS, overall 2/12 PASS. Continuity from ref 01 to ref 02 failed, and both car selfies came out third-person. See `benchmarks/phase7b/`.

## Phase 7A — lifestyle generation, ckpt 1000 (2026-12-22) · status: **20/20 generated, QC done, private backup verified; stopped**
- Instance 67376661: RTX 5070 Ti 16 GB. Minimal restore `restore_phase7.sh --mode=7a`: 3 Krea models + LoRA 1000 + master, all hashes OK.
- Mick's Krea 2 IMG through the editor. Working copies change 8 fields only. Settings as owner spec.
- Speed: 12.1 s/image steady (32.2 s first). Peak VRAM 15.9 GB. Dynamic VRAM loading was enough (no `--lowvram`). 0 OOM, LoRA fully applied.
- **QC: identity 11/20 PASS (target 17), usability 7/20 PASS (target 14). Neither target met.** See `benchmarks/phase7a/`.
- Private HF `eval/phase7a_lifestyle_ckpt1000/` (136 files verified).

## Phase 5 — Dataset V1 captions (2026-12-22) · status: **32/32 captioned and reviewed; stopped before training**
- Dataset V1 was frozen at commit `9184747`: 32 images, manifest and checksums, private HF backup.
- VLM: Qwen3-VL-4B-Instruct `ebb281e`, 8.89 GB, 12/12 files hash-verified.
- Ran Mick's Tagger 1.5 through the real editor with preset Krea 2, `.txt` output and trigger `Z3lv4F05`.
  - run1 failed offline because transformers tried to fetch hub kernels.
  - **Fix F1:** `USE_HUB_KERNELS=0`.
  - run2: success, 110 s.
- Manual review: 14 captions corrected, 18 kept (`docs/audit/phase5_caption_review.md`). Raw and final captions are both kept with checksums.
- GPU: about 6 min on RTX PRO 5000 at $0.677/h ≈ $0.07.

## Phase 3 — Batch 2 + consolidation (2026-12-22) · status: **32 usable images, awaiting owner decision**

- **Consolidated** all runs (144 images, 124 unique pixels): 21 genuine PASS, one per scene. The chain rerun was audited (6/20 PASS).
- **Batch 2:** 21 new scene prompts on Option A (only those prompt strings changed; diff and job verified). **11/21 PASS**.
- **Selection:** now **32**. Gaps: angry, sad, low angle, running/jumping.
- **Evidence:** `docs/audit/phase3_dataset_consolidation.md`, `docs/audit/phase3_ccc_batch2_audit.md`; private HF `phase3/ccc_batch2/`, `phase3/dataset_candidates/` (87 files verified).
- No training.

## Phase 3 — Blackwell A-repro + Option C (2026-12-22) · status: **done, audited — awaiting owner decision**

- **A-repro** (Option A unchanged, Blackwell): the editor job is identical to Ada's, but the pixels are **not** (0/24 bit-exact; CLOSE-FRONT mean diff 1.15). Images are visually the same scenes.
- **Option C** (STYLE → "Photorealistic photograph." only): **11 PASS / 11 REVIEW / 2 REJECT = 46%** (Option A: 50%). Close-up freckling is unchanged, so the cause is the per-pass lighting prompts, not STYLE. FOREST went PASS → REVIEW.
- **Evidence:**
  - `docs/audit/phase3_ccc_optionC_audit.md`;
  - `benchmarks/phase3-ccc-optionA-bw/`, `benchmarks/phase3-ccc-optionC/`;
  - private HF `phase3/ccc_optionA_bw/` and `phase3/ccc_optionC/` (213 files verified).
- Blackwell restore: `benchmarks/restore-blackwell/`.
- No training.

## Phase 3 — Option A run (2026-12-21) · status: **24 images, audited — awaiting owner decision**

- **Change:** CLOSE-FRONT seed 886 → 2608003 only. Proven in both the working-copy diff and the editor-sent job diff (1 of 749 nodes differs).
- **Pixels:** 7 passes changed (CLOSE-FRONT and the 6 that reference it); the other 17 are pixel-identical to the previous run. So the new instance reproduces the old one bit-exactly.
- **Audit:** 12 PASS / 10 REVIEW / 2 REJECT = **50%** (previous run: 46%). CLOSE-FRONT moved REVIEW → PASS. BACKLIT, CLOSE-SAD and CLOSE-SMILE keep heavy freckling, which points to option C (STYLE wording and lighting); not tested.
- **Evidence:**
  - `docs/audit/phase3_ccc_optionA_audit.md`;
  - `benchmarks/phase3-ccc-optionA/`;
  - private HF `phase3/ccc_optionA/` (102 files, re-download verified).
- No training.

## Restore on new instance 67171033 (2026-12-21) · status: **restored and verified, awaiting owner decision**

- `restore_instance.sh --exact-lock` results:
  - 6/6 original workflows OK;
  - 14/14 node commits identical;
  - package lock identical;
  - 7/7 model SHA-256 OK;
  - 607 backed-up files restored and re-hashed.
- Post-restore checks:
  - 0 missing node types;
  - working copy unchanged;
  - master, anchors and the 24 CCC images match;
  - GPU/FP8 OK;
  - the editor dry-load is clean.
- Discrepancies: driver 620.70 (old 595.99); the lock step needed to match exactly; one restore-script bug, fixed. Details: `benchmarks/restore/README.md`.
- No generation, no training.

## Phase 3 — Mick's original CCC 4.01 run (2026-12-21) · status: **24 images done, audited — awaiting owner decision**

- **Workflow:** a working copy of CCC 4.01 with only two values changed (input image → F05 master; STYLE → photoreal sentence). Proof: `workflows/working/README.md`.
- **How it ran:** queued through the real ComfyUI editor via headless Chromium inside the GPU box (`scripts/generation/run_ccc_original_ui.py`). No tunnel was opened and Vast's install was untouched. The editor sent a 749-node job with Mick's seeds unchanged.
- **Result:** success, 24/24 images in 2,266 s. Evidence: `benchmarks/phase3-ccc-original/`. Full job, history and PNGs: private HF `phase3/ccc_original/`.
- **Strict audit:** 11 PASS / 11 REVIEW / 2 REJECT = **46%** PASS, 8% REJECT. The pilot baseline was 36% PASS and 28% REJECT, but the scene sets differ. Details: `docs/audit/phase3_ccc_original_audit.md`.
- **Main finding:** close-ups inherit heavy freckling and aged skin from Mick's CLOSE-FRONT (seed 886), not the approved 2608003.
- **Incidents:**
  - the Load Image path needed a top-level file (same image);
  - the first Run click hit a hidden button, so nothing was queued;
  - the rgthree link warning also appears on the untouched original.
- **Not done:** training; further generation; audit of the 20-image chain rerun (paused by owner).

## Phase 3 — CCC anchor references (2026-12-21) · status: **T-POSE approved; 4 CLOSE-FRONT alternatives awaiting choice**

**Update:** owner approved T-POSE and asked for 4 CLOSE-FRONT alternatives (seeds 2608001–4, settings otherwise original). Recommendation: 2608003 (closest age, skin, hair colour), runner-up 2608001 (closest face shape). `character/anchors/close_front_alts/`. ≈ $0.05.

Owner approved recommendation 1 limited to the two anchors, following CCC's reference chain exactly. Both rebuilt node-for-node from the original graph (face-crop reference via CCC's AutoCropFaces + ImageResizeKJv2, IdentityGuidance, JoinStringMulti, ResolutionSelector, saved seeds/sizes). Deviations D1–D4 in `character/anchors/README.md` (main one: the creator's Pixar STYLE example left empty). ≈ $0.03 GPU. No other scenes generated, no models downloaded, no training.

## Phase 3 — pilot audit (2026-12-21) · status: **audit complete, awaiting owner decision**

Audited all 25 unique pilot images (P01–P12, Q01–Q08, 2b Q01–Q04/Q06; 3 exact duplicates excluded) against master 09: **PASS 9, REVIEW 9, REJECT 7 → 36 %** (45 % taking the best image per scene). Report `docs/audit/phase3_pilot_audit.md`, data `character/audit/audit.json`, panels `character/audit/panels_preview/`.

Main failures: small faces in wide shots, hairstyle changes, harsh light + strain, extreme expressions, an invented nose ring (P09), body drift in full-body shots, skin over-texturing.

**Key finding:** CCC 4.01 feeds 23/24 passes a face crop as a second reference and 14 passes a generated T-POSE or CLOSE-FRONT anchor as the main reference; the pilots used only the master. **Next proposed action:** rerun the same 20 scenes/seeds with CCC's real reference chain (anchors approved first) and re-audit. No generation done for this audit; no models downloaded; GPU idle.

## Phase 3 — CCC pilot (2026-12-21) · status: **12 pilot images done, awaiting owner review**

**Owner decision:** skip body-edit round 2; use original master 09; 12-image CCC pilot (front, left/right profile, three-quarter, high, low; happy, angry, sad, surprised; sitting, walking). No full dataset, no training.

**Done:** 12/12 CCC Image Edit passes with CCC's own settings, CCC prompts reused where they exist; 13/13 face crops via CCC's AutoCropFaces. ≈ 12.6 min GPU (≈ $0.14). Evidence and assessment: `character/pilot/`.

**Result:** identity, curls and realism hold in all close/medium shots; angles and emotions correct. Wide shots have small faces (lower-confidence identity, P06 weakest); full-body shots add shoes.

**Pilot 2 (8 hard shots, `character/pilot2/`):** 8/8 OK, ≈ 8.5 min GPU (≈ $0.09). Outfits, locations, poses and distances render well; identity holds when the curls are kept (Q07, Q08) but drifts with a strong hairstyle change (Q03 sleek straight) and harsh light (Q06); wide-shot faces too small to verify (Q01, Q04).

**Pilot 2b (hairstyle isolation, `character/pilot2b/`):** pilot 2 rerun with identical seeds/prompts, only the hair sentence back to curls. Controls Q05/Q07/Q08 pixel-identical (deterministic). Curls restored identity strongly in Q03 (straight) and clearly in Q02 (bun); Q06 (gym, harsh light, effort) still drifted with curls → hair is a major cause but harsh light/strained expression is a second one. ≈ $0.09.

**Next proposed action:** owner review. Proposed for the dataset: keep her curls in most images (updos/hat sparingly, no straightened hair), add a face-similarity check to reject drift, generate extra close-ups to anchor identity. Not started.

## Phase 3 pre-step — body edit of master 09 (2026-12-21) · status: **8 variations done; face preserved, body change too weak — awaiting owner decision**

**Owner decisions:** keep F05 / image 09 as the facial identity; change the body to a natural hourglass (full natural bust, slim waist, fuller hips, realistic proportions); masked editing below the neck preferred; 8 variations shown next to the original with face crops; no dataset or training until a new master is approved. Phase 3 downloads approved.

**Done**
- Downloaded and verified (size + HF SHA-256): `qwen_3_8b_fp8mixed` (8.66 GB, now `Comfy-Org/Flux-2-Klein-9B`), `flux2-vae` (336 MB, now `Comfy-Org/Flux-2-Dev`), `Flux2-Klein-9B-consistency-V2` (331 MB). Script `scripts/setup/download_models.py`, list `configs/models_phase3.tsv`.
- `scripts/generation/run_body_edit.py`: CCC 4.01's own edit chain (klein 9B FP8 → consistency LoRA 0.35 → IdentityGuidance 0.3/0.2–0.8/adaptive on the reference latent → ReferenceLatent → FluxGuidance 4 → euler, Flux2Scheduler 20 steps) plus `SetLatentNoiseMask` (only body/background regenerated) and `ImageCompositeMasked` (original head, hair and collar pasted back through a feathered mask, so they stay pixel-identical). Unprotected decodes are saved too, to show raw face drift.
- Mask checked visually: `character/body_edit/mask_overlay_preview.jpg` (red = regenerated).

**Blocker resolved:** owner accepted the FLUX Non-Commercial licence; `flux-2-klein-9b-fp8` downloaded and all four Phase 3 files re-verified (`benchmarks/phase3-downloads/downloads.md`, 18.77 GB).

**Results (`character/body_edit/`):** 8/8 OK, 10.6 min GPU (≈ $0.12).
- Face/hair preserved: final images differ from image 09 by ≤ 2/255 in the protected region (`face_identity_check.txt`).
- Body: hips unchanged (±1.5%), waistband ~16% narrower in V1/V2/V4/V7/V8, unchanged in V3/V5/V6 (`body_measure.txt`, crude). Visually only a mild change; the requested hourglass is not reached. Cause (likely): the reference latent is the original full-body image, which anchors the silhouette.

**Next proposed action:** round 2 of the body edit with the reference latent restricted to the head (face crop) so the original body no longer anchors the result; same masks and paste-back. Awaiting approval.

## Phase 2 — Character candidates (2026-12-21) · status: **master approved: image 09 (F05, seed 2603051)**

**Owner decisions:** Phase 1 approved. GPU price $0.654/h. Repo stays public. Download only the 18.6 GB Krea set. Bypass the creator's character LoRA. Show descriptions before generating. No dataset generation or training yet.

**Completed work**
- Downloaded and verified (size + HF SHA-256) the three Krea files, 18.64 GB total: `benchmarks/phase2-downloads/downloads.md`.
- Working copy `workflows/working/260713_MICKMUMPITZ_KREA-2-IMG_1-0__phase2-candidates.json`: FP8 UNET, LoRA #28 bypassed, prompt replaced, fixed seed, own output prefix. Diff in `workflows/working/README.md`. Originals re-verified by SHA-256.
- 12 draft candidate descriptions with fixed seeds: `configs/phase2_candidates.json`.

**Problem fixed:** HF renamed `Comfy-Org/Wan_2.2_ComfyUI_Repackaged` → `Comfy-Org/Wan-2.2`; the script refused to download without a checksum, then followed the redirect after the fix (`df3d794`).

**GPU usage so far:** instance up since ~06:20 UTC at $0.654/h. **Downloads:** 18.64 GB.

**Update — generation (owner brief v2):** 12 fictional women aged 23–28 × 2 seeds, 1088×1440, identical body/clothing/light prompt. Script `scripts/generation/run_phase2_candidates.py` (UI→API conversion via `/object_info`, asserts the LoRA is bypassed and the KSampler takes the UNET directly). 24/24 succeeded, 852 s GPU time (≈ $0.15). Listing and previews: `character/candidates/`.
- Identities are distinct and stable across the two seeds; framing, clothing and light follow the prompt.
- **Body-shape adherence is weak:** all candidates render a similar slim build, not the requested curvy hourglass.

**Round 2:** owner rejected 01–24. 12 new women (25–48, `configs/phase2_candidates_round2.json`) with body shape first, soft smile, warmer light. 24/24 OK, ≈ 14.5 min GPU (≈ $0.16). Expressions/light improved; bodies slightly curvier, still slim-leaning. `character/candidates/round2/`.

**Owner decision:** image **09** (F05, seed 2603051) chosen from 48 candidates. Frozen in `character/approved/master.json` (prompt, seed, models with SHA-256, sampler, workflow, software) with a preview; full-resolution PNG (sha256 `7b497080…4538`, 2,957,152 bytes) backed up to the **private** HF repo `yuvraj1205/ai-character-film-studio-private` (commit `8116103`); HF-side SHA-256 matches, anonymous access returns 401.

**Next proposed action (Phase 3, needs approval):** download the CCC 4.01 set (18.77 GB per the audit: FLUX.2 klein 9B FP8, Qwen3 8B, FLUX.2 VAE, consistency LoRA V2) and run a small pilot with this master as the reference.

## Owner decisions (2026-12-21)

- Phase 0 approved.
- CCC: replace the STYLE prompt with a photorealism prompt (D16). Add a genuine three-quarter view and a genuine low-angle shot (D19). Applied in the Phase 3 working copy.
- Krea LoRA training (Phase 6): **3000 steps**, **save every 100 steps, keep all 30 checkpoints**, **samples every 250 steps**.
- Verify Flux2Klein-Enhancer availability before GPU rental (done, see Phase 1 prep).
- Proceed with Phase 1 **preparation only**: no GPU rental, no weights, no training.

## Phase 1 — GPU run (2026-12-21) · status: **all gates G0–G8 PASS on RTX 6000 Ada**, awaiting owner approval

**Completed work**
- Ran `scripts/setup/phase1_gpu.sh` on a Vast.ai RTX 6000 Ada instance (driver 595.99.02, CUDA 13.2 driver API, Ubuntu 24.04.5, 20 vCPU, 62 GiB RAM, 260 GB disk). Code only, `HF_HUB_OFFLINE=1`, no prompt queued.
- Isolated install in `/workspace/acfs-env` (Python 3.13.18 via uv, ComfyUI v0.28.2 + 15 pinned packs, torch 2.13.0+cu130). The template's own ComfyUI (`426f5ee`) is unchanged before and after.

**Actual results (evidence in `benchmarks/phase1-gpu/`, run 2)**
- G0 driver ≥ 580 ✓ · G1 originals 6/6 SHA-256 ✓ · G2 15 pins exact + Flux2Klein tree ✓ · G3 CUDA available, sm_89, 47.4 GiB, bf16 and **FP8 `_scaled_mm` work** ✓
- G4 our ComfyUI started on 127.0.0.1:8388 (confirmed via `/system_stats` argv), 18 custom-node modules imported, 0 import failures ✓
- G5 **`missing_nodes=0` in all six workflows** against our server ✓. Only expected `MISSING_FILE` (no weights) plus P1-W1 (Tagger, 7 display-only bad combos).
- G6 all six load in the real frontend (headless Chromium) with no missing-node dialog, including CCC (1074 nodes, 24 subgraphs) ✓
- G7 Tagger naming conventions ✓ · G8 0 weight files, 56 KB under `models/` ✓

**Problem found and fixed: run 1 gave false passes**
- Run 1 (commit `fda4bff`) used port 8288, which the Vast template's Caddy proxy already holds (it fronts the template ComfyUI). Our ComfyUI exited with "port already in use". The readiness loop accepted Caddy's HTTP 401, G4 grepped an empty log, and G5 crashed with HTTP 401 yet reported PASS because it summed zero result lines. G6 failed.
- Fix `81fd371`: free port from 8388 (or `ACFS_PORT`), ready only if our PID is alive, its log names the port, `/object_info` returns 200 and `/system_stats` argv carries our `--port`. G4/G5/G6 now fail closed. Run 2 used this version. Run 1's files are kept on the instance as `benchmarks/phase1-gpu-run1-invalid`.

**GPU usage:** instance up since ~06:20 UTC; both script runs together ≈ 15 min. Hourly price not yet recorded (owner to supply). **Model weights downloaded:** 0 GB.

**Next proposed action:** owner approves Phase 1, then Phase 2 (download only the Krea 2 Turbo **FP8** model, Qwen3-VL-4B text encoder and VAE, ≈ 18.6 GB per the audit, and generate ~12 candidates with the character LoRA bypassed).

## Phase 1 — Environment preparation (2026-12-21) · status: prepared, CPU dry-run passed

**Completed work**
- `configs/comfyui.lock.tsv`: ComfyUI **v0.28.2** (`306af3a`, 2026-07-18, bundles frontend 1.45.21, the version CCC 4.01 was saved with) + 14 packs at exact commits.
- PyTorch pinned to **torch 2.13.0 / torchvision 0.28.0 / torchaudio 2.11.1**. torch 2.13.0 was the release current when v0.28.2 shipped. Its Linux PyPI wheels are CUDA 13.0 builds, matching the v0.28.2 README (`--extra-index-url …/whl/cu130`). Needs driver ≥ 580.
- `scripts/setup/install_comfyui.sh` (pinned, code-only install, stops on any commit mismatch) and `scripts/setup/record_versions.sh`.
- `scripts/validation/check_workflow_nodes.py`: checks every node and combo value of a workflow against a running ComfyUI's `/object_info` without executing anything.
- `scripts/validation/tagger_filename_dryrun.py`: Linux simulation of the tagger's caption-file naming.
- `docs/phase1-runbook.md`: GPU-box procedure and gates G1–G8.

**Actual results (CPU sandbox, evidence in `benchmarks/phase1-cpu-dryrun/`)**
- All 15 pins checked out exactly. All 15 packs import (one unused optional GGUF module skipped).
- **All six workflows: `missing_nodes=0`.**
- Tagger naming: works only with a trailing `/` on the dataset path, `.png` images, and no `.`/`png` in file stems (P1-W2).

**Problems found and fixed**
- **Flux2Klein-Enhancer:** the original GitHub account `capitan01R` no longer exists (GitHub search: "the listed users and repositories cannot be searched because the resources do not exist"). The exact pinned commit `7b8176a` (2026-05-25, v3.4.1) is preserved in 3 independent forks (jonstreeter, tom-m-2020, AabhasTech), each with the full 199-commit capitan01R history and the same tree hash `9a0238ad57594aaee69e4b28924906f3c16a6bb8`. Git hashes are content-addressed, so the code is byte-identical to the original. The lock uses the jonstreeter fork, and the installer re-checks the tree hash. A source archive is backed up in project files (`backups/ComfyUI-Flux2Klein-Enhancer-7b8176a.tar.gz`, sha256 `6bd75a9e…29ba`) and should also go to the private HF repo. `IdentityGuidance` inputs at this commit (strength, start_percent, end_percent, mode) match the CCC widget values `[0.3, 0.2, 0.8, "adaptive"]`. Licence: **PolyForm Noncommercial 1.0.0**.
- **Mickmumpitz-Nodes pin:** the commit stamped in the CCC JSON (`a065743`) predates the `CCC_*` dataset nodes (added `46a8468`, 2026-07-13), which left 10 nodes missing in the Tagger and Tag Review. Re-pinned to `fb8fcbf` (v1.3.2, 2026-07-20). `dataset_creation.py` is unchanged between 07-13 and 07-20. A fallback is `c1da969` (07-21, ImageExists/VAE-encode fix), only if Phase 3 shows that bug.

**Open warning:** P1-W1, shifted widget values in the tagger's display-only preview node (runbook §4).

**GPU usage:** 0 h. **Model weights downloaded:** 0 GB (code and Python packages only, in the sandbox).

**Next proposed action:** approve GPU rental for the Phase 1 run on RTX 6000 Ada (driver ≥ 580, ≥ 150 GB disk) and run `docs/phase1-runbook.md` gates G1–G8.


## Phase 0 — CPU-only workflow audit (2026-12-18) · status: **APPROVED 2026-12-21**

**Completed work**
- Archived the six original workflows unchanged with SHA-256 checksums (`workflows/original/SHA256SUMS`). Verified OK.
- Parsed all six JSONs, including the 24 CCC subgraphs (623 inner nodes) and the tagger's "LLM CAPTIONING" subgraph. Per-node dumps are in `docs/audit/`, made by `scripts/validation/audit_workflow.py`.
- Mapped every node type to its custom node pack and checked every pinned commit against upstream git (all found except Flux2Klein-Enhancer, which couldn't be cloned from the sandbox).
- Read the relevant custom node source code (Mickmumpitz CCC nodes, WAS text save, QwenVL, AI Toolkit Krea 2 / Wan 2.2 trainers).
- Collected exact byte sizes for every public model from the Hugging Face file-tree API, and compared settings with the official ComfyUI templates and model cards.
- Wrote `docs/dependency-audit.md` (dependency tables, 29 discrepancies with resolutions, GPU compatibility, training settings, licences).

**Actual results**
- Downloads needed: 18.64 GB (Phase 2), 18.77 GB (Phase 3), 8.89 GB (Phase 5), 35.42 GB (Phase 6). Phases 2–7 total 81.72 GB. Everything including Ideogram + Wan ≈ 206 GB.
- One verified hardware blocker: the Krea NVFP4 checkpoint needs Blackwell, so use FP8 on the RTX 6000 Ada (D1).
- Krea VAE question resolved: Qwen-Image VAE = Wan 2.1 VAE encoder (frozen) with a fine-tuned decoder, so the creator's `wan_2.1_vae` is valid (D2).
- Tagger has a dedicated "12 - Krea 2" preset. It writes `.json` by default and must be switched to `.txt` for Krea (D8, D10).
- WAS Node Suite HEAD changed the `Save Text File` API, so it must be pinned to `44de705` (D15, §2).
- Wan workflow silently needs RES4LYF (D27).

**Problems encountered**
- Mickmumpitz's tutorial video couldn't be read (YouTube blocks automated access), and the Advanced/Beta posts are Patreon-locked. The owner later supplied the transcript (see update below). Rank for a single character, LR, optimizer, batch, resolution and save frequency are still not stated by the creator and use official defaults. Checkpoint filenames prove he picked step 1400 (Krea), 1250 + 2000 (Ideogram) and 2500 (Wan).
- Could not clone ComfyUI-Flux2Klein-Enhancer anonymously. Commit `7b8176a` to be verified in Phase 1.
- Repository creation from the agent was blocked. The owner created the repo. It is currently public.

**Update 2026-12-18 (owner-supplied transcript, tutorial 11:30–20:00):** training section verified. AI Toolkit, Krea 2 Raw, 3000 steps, samples every 250, TXT captions, multi-character rank 64, single-character rank = default (value unverified), RTX PRO 6000 with low VRAM off, ≈ 80 min, evaluate checkpoints 1250–2000 (1500 demonstrated), simple sample prompts and detailed production prompts. Audit §7 was rewritten to separate creator-verified values from official AI Toolkit defaults.

**Changes made:** none to any workflow.

**Verified sources:** see `docs/sources.md` [S1]–[S31].

**GPU usage:** 0 h. **Download costs:** 0 GB of model weights (code repos cloned to a scratch sandbox for reading only).

**Next proposed action:** owner reviews `docs/dependency-audit.md` §9 decisions, then Phase 1 (environment setup on RTX 6000 Ada, code only, no weights).

## Phase 8A — I2V preparation (2026-12-23, instance 67571204, RTX 6000 Ada 48 GB)
- Done: the software restore (`restore_phase8.sh`); the I2V audit (Mick's WAN workflow is T2V; the official version-matched I2V template was copied unchanged).
- Done: two working copies (A official, B Mick-style) × 3 Phase 7D sources, cropped to 9:16 without stretching; editor preflight OK, with only the 4 not-yet-downloaded model files missing.
- Report: `docs/phase8a_i2v_preparation.md`. **No weights downloaded, nothing generated. Waiting for owner approval.**
- 2026-12-23 P1 pilot: FP16 models downloaded and verified (65.75 GB, 15 min). The speed LoRA was checked first: 1053/1053 applicable tensors match, and only the WAN 2.1 image branch is n/a. A took 1985.9 s, B 1001.6 s; peak 47,223 / 45,927 MiB. Comparison in `benchmarks/phase8a/P1_results.md`. Stopped after two clips.

## Phase 8B — Aspen Reel photos (2026-12-23)
- Restore added only Krea Turbo FP8, the Qwen3-VL TE, LoRA ckpt 1000 and 2 packs (the WAN VAE was reused). 14 images generated at 864×1536 with the 7D pipeline, all validated.
- QC: swimsuit continuity fails in scenes 3/4/6 (one-piece on all candidates) and wet-hair continuity is missing. 7 Workflow-B copies are prepared, not generated. See `benchmarks/phase8b/README.md`.
- 2026-12-24: round 2 (6 images) fixed the swimsuit continuity; 7 clips generated (117 GPU-min, peak 45,911 MiB); Reel v1 35.4 s and v2 34.1 s (3 start frames trimmed per clip). Hair still dry; S05 waterline wobble.

## Final backup of instance 67571204 (2026-12-23/24)
- `backup_instance.py`: 460 files (1.16 GB) → private HF `backup/instance-67571204-final/`, BACKUP_VERIFIED. Late files (editor screenshots, restore logs) → `…/late/`.
- `restore_phase8b_full.sh --check` → RESTORE_PHASE8B_FULL_OK. A fresh GitHub clone + `fetch_phase8b_data.py` downloaded 29 files into an empty folder; all 33 are sha-verified.
- Content audit (`audit_instance.py`, WAN files classed official): see `benchmarks/backup-final-audit-67571204/`.
- 2026-12-24 Phase 9A: realism research + benchmark proposal (offline). `docs/phase9a_realism_research.md`.
- 2026-12-24 Phase 9A benchmark: 64/64 on RTX 5070 Ti, peak VRAM 15.9/16.3 GB, RAM 12 GB; A8 = A at −15 % time; B more photographic; C more detail at +75 % time. `benchmarks/phase9a/README.md`.
- 2026-12-24 Phase 9A extended: 40 images. B8 ok; Elusarca 1.0 best phone look; Realism LoRA keys not loaded (PEFT format). `benchmarks/phase9a_ext/README.md`.
- 2026-12-24 Phase 9A extended-2: 24 images, Elusarca 0.6/0.8/1.0 at 8 steps. 0.6 best balance; 0.8 upper limit; 1.0 too strong. `benchmarks/phase9a_ext2/README.md`.
- 2026-12-24 Phase 9B pilot: 3 images (02, 06, 13). F05 identity held; requested poses/camera angles not reached (0/3), stopped at the gate. `benchmarks/phase9b/README.md`.
- 2026-12-24 Phase 9C pose pilot: 6 images. Camera angle improved, pose partly; 0.4 safer than 0.6 (extra hand at 0.6 in 02). `benchmarks/phase9c/README.md`.
- 2026-12-24 Phase 9D: 13 images from rewritten prompts; pose 0.4 on 8 accurate skeletons, text on 5; 06 fixed, 02/13 partly. `benchmarks/phase9d/README.md`.
