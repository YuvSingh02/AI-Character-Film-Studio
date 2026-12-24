# Where to resume — after Phase 8B (instance 67571204: final backup verified, AUDIT_OK, safe to destroy)

> **2026-12-24 — Instance 67700466 final audit: safe to destroy.** Content audit of every Phase 9 file on the box (outputs, faces, skeletons, evidence, owner inputs, logs) against private HF: 1,366 present by sha256; the other 6 are text READMEs/checksums tracked on GitHub. Logs: HF `backup/instance-67700466-final/logs/` (HF_OK 54). Not copied (re-downloadable, pinned): Krea 2 / Qwen3-VL / WAN VAE (official), Elusarca + Realism LoRA (`fetch_phase9a_loras.py`); restore: `restore_phase7.sh --mode=7a` + `restore_phase7c.sh`.
>
> **2026-12-24 — Phase 9D (13 images, one per reference):** `benchmarks/phase9d/README.md`. Rewritten prompts; pose 0.4 on the 8 shots with accurate skeletons (pose PASS 8/8), text on 5. Identity 9 PASS / 3 REVIEW / 1 N/A; 06 fixed, 02 and 13 partly. Private HF `eval/phase9d_13_reference_shots/`.
>
> **2026-12-24 — Phase 9C pose-guidance pilot (6 images):** `benchmarks/phase9c/README.md`. Pose LoRA 0.4/0.6 on refs 02/06/13: camera angle fixed (02, 06), pose only partly, 13 shoulder turn still missing; 0.6 gave an extra hand in 02 → 0.4 safer; identity more REVIEW than 9B. Private HF `eval/phase9c_pose_pilot/`. 7C add-on restored on 67700466 (`restore_phase7c.sh`).
>
> **2026-12-24 — Phase 9B pilot (3 of 13): STOPPED at gate.** `benchmarks/phase9b/README.md`. Identity held in all 3; pose/camera from text failed in all 3 (0/3 < 2). Remaining 10 not run. Private HF `eval/phase9b_reference_shots/`.
>
> **2026-12-24 — Phase 9A extended-2 (24 images):** `benchmarks/phase9a_ext2/README.md`. Elusarca 0.6 at 8 steps = best balance (identity/body closest to B8, no artificial texture); 0.8 = upper limit (pitted skin under flash); 1.0 too strong. Private HF `eval/phase9a_ext2_elusarca8/`.
>
> **2026-12-24 — Phase 9A extended (40 images):** `benchmarks/phase9a_ext/README.md`. 8 steps confirmed (−12 %); Elusarca slider 1.0 = most phone-authentic but some identity/body drift, 1.5 too strong; **Krea-2-Realism-LoRA did not load** (PEFT keys, 1,056 'lora key not loaded') → untested. Private HF `eval/phase9a_ext_loras/`.
>
> **2026-12-24 — Phase 9A benchmark run (A, A8, B, C; 64 images) on RTX 5070 Ti 67700466 ($0.204/h).** Results `benchmarks/phase9a/README.md`: 8 steps = 10 steps visually (−15 % time); photographic prompts (B) clearly more real but face slightly leaner; 2 MP (C) more skin detail, +75 % time, not adopted by default. Private HF `eval/phase9a_realism_bench/`.
>
> Earlier: **Phase 9A (realism research) done, offline only.** Report `docs/phase9a_realism_research.md`, plan `configs/phase9a_benchmark_plan.json`. Recommended first run: arms A, A8, B, C (96 images, no new downloads). Awaiting owner approval.

## Restore tomorrow (fresh RTX 6000 Ada 48 GB, or any ≥ 48 GB card, driver ≥ 580, ≥ 110 GB disk)
```bash
export HF_TOKEN=...                       # read access to yuvraj1205/ai-character-film-studio-private (set it yourself)
git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs
bash /workspace/acfs/scripts/setup/restore_phase8b_full.sh --check   # optional: what is present / what would download
bash /workspace/acfs/scripts/setup/restore_phase8b_full.sh           # ends with RESTORE_PHASE8B_FULL_OK
```
What `restore_phase8b_full.sh` does, in order (all pinned and sha256-checked; it never generates or trains):
1. `restore_phase8.sh`: ComfyUI v0.28.2 `306af3a`, Python 3.13, torch 2.13.0+cu130, Manager / KJNodes / rgthree / RES4LYF / VideoHelperSuite, Playwright 1.49.1.
2. `restore_phase8b.sh`: AutoCropFaces + Mickmumpitz-Nodes, Krea 2 Turbo FP8 + Qwen3-VL-4B FP8 TE (18.4 GB), LoRA ckpt 1000 (`9ba5854f…`), master F05.
3. `fetch_phase8a_models.py --execute`: WAN 2.2 I2V high/low FP16, umt5 fp8 TE, wan_2.1_vae, lightx2v I2V 480p rank32, Instareal high/low (65.75 GB, official repos).
4. `fetch_phase8b_data.py`: the 20 photos, 7 clips and 2 Reels from private HF into `ComfyUI/output/phase8b/` and `benchmarks/phase8b/reel/`.
5. Rebuilds every working copy (Krea 20, video 7, 8A 6) and checks they are byte-identical to the committed ones.
6. Recreates the 7 video start images (sha-identical to the 8B run) and runs the real-editor preflight of the 7 video copies (no queue).

**Validated 2026-12-23 on 67571204:** `--check` → RESTORE_PHASE8B_FULL_OK (all pins, Krea + WAN models, LoRA present and sha-correct; all 33 data files on HF with matching LFS sha256; 33/33 working copies byte-identical; start images identical). A fresh clone + `fetch_phase8b_data.py` into an empty folder downloaded and sha-verified the data (see `benchmarks/backup-final-audit-67571204/`). **Content audit: AUDIT_OK — 597 files on HF by content, 170 on GitHub, 9 official models, 0 missing.**

## Where everything is (Phase 8)
| Asset | Location |
|---|---|
| Final instance backup (outputs, inputs, untracked repo files, logs, env snapshot) | private HF `backup/instance-67571204-final/` — 460 files, 1.16 GB, BACKUP_VERIFIED |
| Phase 8A pilot clips, sheets, compat checks | private HF `eval/phase8a_i2v_prep/` |
| Phase 8B photos (20), faces, sheets, 7 clips, Reel v1 (35.4 s) + v2 (34.1 s) | private HF `eval/phase8b_aspen_ckpt1000/` (`images/`, `faces/`, `evidence/videos/`, `evidence/reel/`) |
| Prompts, seeds, sha256 manifests, configs, workflow copies, timings, QC reports | GitHub: `configs/phase8b_aspen_prompts.json`, `configs/phase8b_video.json`, `benchmarks/phase8a/`, `benchmarks/phase8b/` |
| WAN / Krea weights | official repos, sha pinned (`configs/phase8a_models.json`, `restore_phase8b.sh`) — not copied to HF |

## Measured performance (for tomorrow's speed work)
| Step | Settings | Time | Peak VRAM |
|---|---|---|---|
| Krea 2 photo | 864×1536, 10 steps er_sde, Turbo FP8 + LoRA 0.96 | 14.1 s (22 s first) | 19.8 GB |
| WAN copy A (official) | FP16, 20 steps, CFG 3.5, euler/simple, 720×1280×81 | 1,985.9 s (incl. first load) | 47.2 GB |
| WAN copy B (Mick-style) | FP16, 8 steps res_2s/beta57 (16 model passes), CFG 1, NAG, lightx2v I2V 0.6, Instareal | 1,000–1,009 s (8 clips) | 45.9 GB |
Copy B = 16.7 min per 5 s clip → 7-clip Reel ≈ 2 h GPU.

## Tomorrow's objectives (owner, 2026-12-24) — starting points
1. **Speed without losing realism.** Candidates, each to be tested one at a time against the 8B clips with the same seed: FP8_scaled experts (14.3 GB each, the files Mick and the template ship); SageAttention / torch.compile (not installed yet); the native WAN 2.2 I2V lightx2v 4-step LoRAs (`Kijai/WanVideo_comfy` "Wan22 I2V lightx2v 4step 260412 rank64" high/low, 630.7 MB each, listed in `benchmarks/phase8a/model_metadata.json`) instead of the WAN 2.1 480p LoRA; res_2s → a 1-stage sampler halves model passes.
2. **Node-by-node comparison with Mick's original** `workflows/original/260713_MICKMUMPITZ_WAN-2-2-VID_1-0.json`: the full deviation list is in `docs/phase8a_i2v_preparation.md` §9 (T2V latent → WanImageToVideo + LoadImage; T2V → I2V experts at FP16; lightx2v T2V → I2V 480p; character LoRA, Lenovo, Stock Photography off; our prompts + negatives; fixed seeds; `/` paths). Builder: `scripts/video/make_wan_8a_workflows.py` (`build_B`).
3. **Known quality issues to investigate:** start-frame exposure pop (frames 0→2 brighten up to +22 levels; Reel v2 trims 3 frames per clip); S05 swimsuit wobble at the waterline; S02 turns to profile; hair never renders wet in Krea; slow blinks; 8A copy B "talking" mouth (gone in 8B with the extended negative).
4. **Identity / physics:** best identity in S04 and S07; motion strongest in S01/S03/S06.

Hourly GPU rate is not recorded anywhere; cost = rate × hours (Phase 8A ≈ 1.5 h, Phase 8B ≈ 3.1 h + final backup ≈ 0.5 h).


> **2026-12-24 — Phase 8B complete** on instance 67571204: round 2 fixed the swimsuit (03d/04c/06c), 7 Workflow-B clips (1,001–1,009 s each, peak 45.9 GB), Reel v2 34.1 s (start-frame pop trimmed). Report: `benchmarks/phase8b/README.md`; numbers `benchmarks/phase8b/video_results.json`. Private HF `eval/phase8b_aspen_ckpt1000/evidence/reel/`. Known gaps: hair never wet; S05 swimsuit wobble; S02 over-turns. **Instance NOT destroyed.**
> Reproduce video: `bash scripts/video/run_phase8b_video.sh 01a,02a,03d,04c,05a,06c,07a`.


> **2026-12-23 — Phase 8B (HOT SPRINGS IN ASPEN)** on instance 67571204. Restored only the Krea models (18.4 GB) + LoRA ckpt 1000 + 2 packs (`restore_phase8b.sh`); 14 photos at 864×1536, seeds 82011–82072, 14.1 s each, peak 19.8 GB. QC: `benchmarks/phase8b/README.md` — **scenes 03/04/06 have no acceptable candidate (one-piece swimsuit, dry hair)**; clean picks 01a, 02a, 05a (cond.), 07a. 7 Workflow-B video copies built and preflighted (provisional photos), **not generated**. Private HF: `eval/phase8b_aspen_ckpt1000/`. **Instance NOT destroyed.**
>
> **Resume:** owner decides on 03/04/06 (regenerate with the suggested wording?) → `p8b_video_prep.py --select …` → builder → `p8_preflight.py --phase phase8b --image-prefix acfs8b_` → restart ComfyUI (unload Krea) → run the 7 clips (≈ 2 h).


> **2026-12-23 — Phase 8A P1 pilot** on instance 67571204. 65.75 GB of FP16 WAN 2.2 I2V models downloaded and sha-verified; **two clips only** (P1 portrait, copy A official 33.1 min / copy B Mick-style 16.7 min, peak 47.2 / 45.9 GB). Results: `benchmarks/phase8a/P1_results.md`. Videos + sheets: private HF `eval/phase8a_i2v_prep/videos/` and `compare_P1/`. **Instance NOT destroyed.** Next: the owner picks a variant (or fixes) before P2/P3.


> **2026-12-23 — Phase 8A prep** on instance 67571204 (RTX 6000 Ada 48 GB). Software only (`scripts/setup/restore_phase8.sh`); the working copies and editor preflight are OK. **No WAN weights downloaded, nothing generated.** Report: `docs/phase8a_i2v_preparation.md`. Private HF: `eval/phase8a_i2v_prep/` (start images, crop previews, editor evidence). **Instance NOT destroyed.**
>
> **Resume after approval:** `bash scripts/setup/restore_phase8.sh` (new box only), `python3 scripts/video/p8_prepare_sources.py --src <phase7d images> --out benchmarks/phase8a/sources` (or fetch from HF), `/venv/main/bin/python scripts/setup/fetch_phase8a_models.py --execute`, then `bash scripts/video/run_phase8a.sh pilot A,B`.


> **2026-12-23 — Phase 7D done** on instance 67498791 (RTX 5060 Ti 16 GB): 10 Instagram carousels, 68 images, a selected image for all 38 shots, identity 59/60 PASS by eye. See `benchmarks/phase7d/README.md`. Private HF: `eval/phase7d_instagram_ckpt1000/`. **Instance NOT destroyed.** Nothing was published.
>
> **Next (owner):** (1) decide on another try for 02B, 03A, 04C and 06A (`benchmarks/phase7d/regeneration.md`); (2) settle licence risk R1 before anything is posted.
>
> **Reproduce:** `bash scripts/setup/restore_phase7.sh --mode=7a`, then `bash scripts/eval/run_phase7d.sh pilot`, `batch`, `post`, then `p7d_sheets.py candidates` and `final`, then `run_phase7d.sh backup`.

> **2026-12-23 — final backup audit of instance 67376661 (RTX 5070 Ti 16 GB):** see `benchmarks/backup-final-audit/README.md`. Every file on the instance is accounted for: it is on private HF (content-hash match), on GitHub, an official pinned model, or a script-made copy. **Destroy decision: see that README.** Nothing has been generated since Phase 7C-nf.

## Where everything is
| Asset | Location | Restore |
|---|---|---|
| Code, workflows (originals + builders), configs, docs, QC reports | GitHub `YuvSingh02/AI-Character-Film-Studio` (main) | `git clone` |
| Mick's original workflows (unchanged) | GitHub `workflows/original/` (sha-checked by every builder) | — |
| Primary LoRA ckpt 1000 + all 12 checkpoints | private HF `training/Z3lv4F05_krea2_v1/` (`configs/primary_lora.json`, sha `9ba5854f…`) | `scripts/setup/restore_lora.py [--all]` |
| Krea 2 Turbo FP8, Qwen3-VL-4B FP8 TE (with vision weights), Wan 2.1 VAE | official Comfy-Org repos, sha pinned | `restore_phase7.sh --mode=7a` (18.64 GB) |
| Pose ControlNet-LoRA, DWPose TorchScript ×2, upstream pose workflow | private HF `models/pose_controlnet/` (+ SHA256SUMS) | `scripts/setup/restore_phase7c.sh` |
| Ostris edit nodes @7756566, controlnet_aux @31f5a05 | GitHub upstream (pinned) + private HF `code/custom_nodes/` archives | `restore_phase7c.sh` |
| 7A (20), 7B (12), 7C (4), 7C-nf (4) images, faces, sheets, evidence | private HF `eval/phase7a_lifestyle_ckpt1000/`, `eval/phase7b_instagram_ckpt1000/`, `eval/phase7c_pose_pilot/`, `eval/phase7c_nf_pose_pilot/` | download as needed |
| Reference photos (display copies ≤380 px) + reference sheets | private HF `eval/phase7b_instagram_ckpt1000/references/` and `…/evidence/refs_private/`. **The full-size originals are in the owner's `F05-references.zip`, not on HF or the instance.** | — |
| Dataset V1, captions, training copy, master F05 | GitHub (manifests) + private HF `datasets/dataset_v1*/`, `character/approved/`; full instance backups in `backup/instance-2026-12-22-final/` | `restore_instance.sh`, `fetch_phase7_data.py` |

## Phase 7 results so far
| Phase | What | Identity vs F05 | Other |
|---|---|---|---|
| 7A | 20 lifestyle prompts | 11/20 PASS | usability 7/20 |
| 7B | 12 Instagram scenes, prompt only | 2/12 PASS | reference match 2/12 |
| 7C | pose ControlNet (DWPose incl. face), refs 01/06 @0.8/1.0 | 0/4 (REVIEW ×4; 7B baseline 2/2 PASS) | pose clearly closer |
| 7C-nf | same, face landmarks off | 0/4 (no measurable gain) | 06 @1.0 lost head orientation |

**Finding:** the pose route improves pose but weakens F05 identity. Face landmarks are not the cause and should stay on (they keep the head orientation).

## Pose-route ideas from before 7D (not used in 7D; none started)
| # | Idea | Needs | Downloads |
|---|---|---|---|
| a | Pose guidance on the early steps only (e.g. steps 0–4 with the pose model, 4–10 without), so LoRA 1000 shapes the face last. Two core `KSamplerAdvanced` nodes in a working copy | graph change approval | none |
| b | Identity refine: low-denoise (≈0.3–0.4) img2img pass of a 7C result with LoRA 1000 only (core nodes) | approval | none |
| c | Strength balance: pose 0.6–0.8 with F05 LoRA 1.0 (instead of 0.96) | approval (changes the owner-fixed 0.96) | none |
| d | Identity reference LoRA (`yijunwang2/krea2-reid`) with the F05 master as reference | approval, untested stacking | yes (size not stated) |

## Resume on a new instance (pose route)
1. Rent a GPU (16 GB worked for Krea 2 Turbo FP8 + pose; peak 15.9 GB). Set `HF_TOKEN` yourself.
2. Run:
   ```
   git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs && cd /workspace/acfs
   bash scripts/setup/restore_phase7.sh --mode=7a      # ComfyUI + 3 Krea models + LoRA 1000 + master, preflight
   bash scripts/setup/restore_phase7c.sh               # pose nodes + pose LoRA + DWPose (private HF, sha-checked)
   COMFY=/workspace/acfs-env/ComfyUI PORT=8388 bash scripts/setup/start_comfyui.sh
   ```
3. Put the private reference display copies back in `benchmarks/phase7b/refs_private/` (from HF `eval/phase7b_instagram_ckpt1000/references/refs/`). The skeletons are in HF `eval/phase7c_pose_pilot/evidence/pose/` and `eval/phase7c_nf_pose_pilot/evidence/pose/`. Copy them to `ComfyUI/input/acfs/p7c_pose{,_nf}_refNN.png`, or regenerate with `p7c_pose.py`.
4. Reproduce 7C: `bash scripts/eval/run_phase7c.sh`. Reproduce 7C-nf: `VARIANT=_nf bash scripts/eval/run_phase7c.sh`.
5. Always start ComfyUI with `HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0` (`start_comfyui.sh` does this).

## Still open
- Licence R1: the FLUX.2 Klein-generated dataset. The BFL enquiry is drafted, **not sent**. Keep everything private.
- The public repo contains 107 character preview images from Phases 1–3 (character previews only; no Phase 7 images, references or weights). The owner decides whether to remove them.
- Hourly price of instance 67376661 not recorded: cost = price × box hours (`docs/cost-tracking.md`).

---

# History

> **Phase 7C-nf done**: disabling face landmarks did not fix the identity drift (`benchmarks/phase7c_nf/README.md`). Run with `VARIANT=_nf bash scripts/eval/run_phase7c.sh` after `p7c_pose.py --face disable --tag _nf`.

> **Phase 7C pose pilot done** (4 images, pose better, identity REVIEW ×4): `benchmarks/phase7c/README.md`. Restore the add-on with `scripts/setup/restore_phase7c.sh` after `restore_phase7.sh --mode=7a`. **Instance NOT destroyed.**

> **Phase 7B done** on instance 67376661: 12 images, identity 2/12 (`benchmarks/phase7b/README.md`). Reference sheets wait on the 6 photos (`scripts/eval/make_ref_sheets_7b.py`). **Instance NOT destroyed.**

> **2026-12-22 19:50 UTC — Phase 7A done** on instance 67376661 (RTX 5070 Ti 16 GB): 20 images, QC identity 11/20, usability 7/20 (`benchmarks/phase7a/README.md`). Private backup verified. **Instance NOT destroyed**; the owner decides.

> **Instance 67286960 is DESTROYED** (owner, after the verified final backup).
> **2026-12-22 16:40 UTC: was SAFE TO DESTROY.** Final full backup verified (`benchmarks/backup-2026-12-22-final/README.md`). `restore_instance.sh` now defaults to `backup/instance-2026-12-22-final`.
> **Primary LoRA: checkpoint 1000** (`configs/primary_lora.json`). All 12 checkpoints are preserved in private HF.
> Older verified backups: `backup/instance-2026-12-22-blackwell` (11:20 UTC, before training) and `backup/instance-2026-12-21`. Use `PREFIX=` to restore one of them.

## State on 2026-12-22 (before Phase 7)
| Item | Status |
|---|---|
| Phase 3 dataset | **Dataset V1 frozen**: 32 images (commit `9184747`, `datasets/dataset_v1/`) |
| Phase 5 captions | Mick's Tagger, Krea 2 preset, trigger `Z3lv4F05`. 32 captioned, 14 corrected by hand (`docs/audit/phase5_caption_review.md`) |
| Phase 6 training copy | 31 pairs, ds1_23 excluded (`datasets/dataset_v1_train/MANIFEST.json`). Private HF `datasets/dataset_v1_train/files/`. Rebuild with `scripts/dataset/make_train_copy.py` |
| Phase 6 eval | **Done.** 104 images via Mick's Krea 2 IMG in the editor. Best overall: ckpt **1000** (62% PASS over 2 seeds); best inside Mick's window: **1500** (54%). **Owner selected 1000 as primary** (`configs/primary_lora.json`, `docs/audit/phase6_checkpoint_eval.md`) |
| Phase 6 training | **Done.** Private run, Option A, licence R1 open. AI Toolkit `5686b55`, 31 images, 3000 steps, 12 checkpoints, previews cut to 3 at step 250 (owner). Compat PASS at 250. Peak VRAM 27.95 GB, 2.5–2.6 s/step |
| Licence | Klein 9B outputs: OK for non-commercial use. Commercial use needs a BFL licence (`docs/audit/licence_flux2_klein_training.md`). The BFL enquiry is drafted but **not sent** (`docs/licensing/bfl_enquiry_draft.md`) |

## Open decisions (owner)
1. The licence route: A non-commercial / B BFL licence (enquiry) / C regenerate with Klein 4B.
2. **Phase 7 image benchmark is READY** (`docs/phase7_benchmark_plan.md`): rent a GPU, then run `restore_phase7.sh` (minimal, 18.9 GB) and `run_phase7_bench.sh`. It needs approval to rent and run.

## Resume on a new instance
1. Rent a GPU with driver ≥ 580, ≥ 48 GB VRAM and ≥ 200 GB disk (Phase 6 adds about 45 GB). Set `HF_TOKEN` yourself.
2. Restore the backup:
   ```
   git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs
   bash /workspace/acfs/scripts/setup/restore_instance.sh --exact-lock
   ```
3. Fetch the Qwen3-VL caption model (needed for captioning; it also serves as the Phase 6 text encoder):
   ```
   /workspace/acfs-env/ComfyUI/venv/bin/python scripts/setup/fetch_qwen3vl.py --report benchmarks/phase5-tagger/vlm/vlm_verify.json
   ```
4. Put our LoRA back into ComfyUI. The primary goes to `models/loras/krea/`, sha-checked; add `--all` for all 12:
   ```
   /workspace/acfs-env/ComfyUI/venv/bin/python scripts/setup/restore_lora.py
   ```
   In Mick's Krea 2 IMG workflow use `krea/Z3lv4F05_krea2_v1_000001000.safetensors` at 0.96, with the UNET `krea2_turbo_fp8_scaled`. **Private only (risk R1).**
5. Only if retraining:
   - `bash scripts/setup/install_ai_toolkit.sh` (AI Toolkit `5686b55` + UI);
   - `fetch_phase6_models.py` (Krea-2-Raw + VAE, 26.5 GB, sha-checked);
   - `python3 scripts/dataset/make_train_copy.py`;
   - config `configs/phase6_krea2_lora.yaml`; start the UI with `AI_TOOLKIT_AUTH` and submit with `scripts/training/submit_aitk_job.py`.
6. Always start ComfyUI with `HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0` (`scripts/setup/start_comfyui.sh`).

---

# Earlier resume notes (2026-12-21)

> **2026-12-21 19:00 UTC: restored on instance 67171033 and verified.** See `benchmarks/restore/README.md`. ComfyUI is running on 127.0.0.1:8388. Nothing has been generated since the restore.

## State at shutdown

| Item | Status |
|---|---|
| Phase 0 audit, Phase 1 environment | approved |
| Phase 2 master | approved: F05 image 09, seed 2603051 (`character/approved/master.json`) |
| Body edit (8 variations) | done; round 2 skipped by owner |
| Pilots 1 / 2 / 2b and strict audit | done: 36% PASS (`docs/audit/phase3_pilot_audit.md`) |
| CCC anchors | T-POSE approved; CLOSE-FRONT alternative seed 2608003 approved |
| Chain rerun (our 20 scenes through the reconstructed chain) | generated, **audit paused by owner** at 12/20 panels |
| **Mick's original CCC 4.01 working copy (editor-queued)** | 24 images, audited: 11 PASS / 11 REVIEW / 2 REJECT = 46% (`docs/audit/phase3_ccc_original_audit.md`) |
| Dataset selection, captioning, LoRA training | **not started** |

## Open decision (owner)

Choose any of options A–D in `docs/audit/phase3_ccc_original_audit.md`:
- **A.** Approved CLOSE-FRONT seed 2608003 instead of 886.
- **B.** Fill CLOTHES (#549).
- **C.** Shorter STYLE.
- **D.** Drop the REJECTs and add a face-similarity check. The model download for this needs approval.

Also open: whether to finish the paused chain-rerun audit.

## Where things are

- **GitHub** (`YuvSingh02/AI-Character-Film-Studio`, branch `main`): scripts, workflows (originals and working copies), configs, audits, previews, evidence logs, checksums.
- **Private Hugging Face** (`yuvraj1205/ai-character-film-studio-private`):
  - `backup/instance-2026-12-21/`: every file that existed only on the instance:
    - all full-resolution generated images (ComfyUI `output/`);
    - `input/` (master, anchors, masks);
    - editor settings (`user/`);
    - repo-ignored PNGs and panels;
    - logs;
    - `env/` (exact `uv pip freeze`, versions, node commits).
    - `MANIFEST.sha256.json` lists the SHA-256 of every file.
    - **Verified 2026-12-21:** 611 files, 714 MB; HF LFS hashes 450/450; full re-download 610/611. The one mismatch is the backup's own growing log; its final copy is in the supplement.
  - `backup/instance-2026-12-21-supplement/`: the Phase 1 evidence tarball and the final logs. 10/10 verified.
  - Details: `benchmarks/backup/README.md`.
  - Earlier uploads: the master PNG (sha256 7b497080…4538) and `phase3/ccc_original/` (the CCC run evidence and 24 PNGs).
- **Not backed up on purpose:** model weights (public, SHA-256 pinned, re-downloaded by the restore script) and virtual environments (rebuilt from pins).

## How to resume on a new instance

1. Rent a GPU with driver ≥ 580 and ≥ 60 GB free disk. The last instance was an RTX 6000 Ada, 48 GB.
2. Set `HF_TOKEN` in the shell yourself. It must be able to read the private repo, and the account must have accepted the FLUX.2-klein licence.
3. Run:
   ```
   git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git /workspace/acfs
   bash /workspace/acfs/scripts/setup/restore_instance.sh --exact-lock
   # restore_instance.sh skips the one known-stale entry (workspace_logs/backup_run.log); see benchmarks/backup/README.md
   ```
   The script:
   - rebuilds ComfyUI v0.28.2 and the 15 pinned node packs with torch 2.13.0+cu130;
   - checks node commits against the backup;
   - re-downloads and SHA-checks the 7 models;
   - restores and re-hashes all backed-up files;
   - installs Playwright;
   - starts ComfyUI on a free port ≥ 8388. It never generates or trains.
4. Continue from the open decision above. Editor-driven CCC runs use:
   `/workspace/pw-venv/bin/python scripts/generation/run_ccc_original_ui.py --workflow workflows/working/260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal.json --evidence <dir>`
   followed by `scripts/validation/collect_ccc_original.py` and `audit_panels.py`.
5. **Tagger / Phase 5+ (Qwen3-VL needed):** the VLM is not one of the 7 restore models. Fetch and verify it with
   `venv/bin/python scripts/setup/fetch_qwen3vl.py --report benchmarks/phase5-tagger/vlm/vlm_verify.json`.
   That is 8.89 GB, pinned to `ebb281e`, and every file is hash-checked against the Hub. It is also the Phase 6 Krea 2 text encoder.
6. **Always start ComfyUI with `HF_HUB_OFFLINE=1 USE_HUB_KERNELS=0`** (Fix F1). Use `scripts/setup/start_comfyui.sh`, or `restore_instance.sh`, which now sets both.
   Without `USE_HUB_KERNELS=0`, transformers 5.27 tries to fetch `kernels-community/activation` while loading Qwen3-VL and the Tagger fails offline (Phase 5 run1).

## Notes for the next instance

- On Vast templates, Caddy holds ports 8188/8288 and fronts the template's own ComfyUI on 18188. Ours runs separately on 8388+.
- ComfyUI 0.28.2's Load Image list shows only top-level `input/` files. Keep `master_F05_s2603051.png` at the top level.
- The rgthree "corrupt linking data" warning comes from Mick's original file. Do not run the link fixer.
- An optional QwenVL GGUF module fails to load (no `llama_cpp`). No node in CCC uses it.
