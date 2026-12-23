# Phase 8B — HOT SPRINGS IN ASPEN: photographs, 7 clips and the first Reel (2026-12-23/24)

The owner's brief is in `docs/phase8b_brief.md`, and the prompts and seeds are in `configs/phase8b_aspen_prompts.json`.

**Scope:**
- **Instance:** 67571204, RTX 6000 Ada 48 GB, the same box as Phase 8A.
- **Generated:** exactly 14 images. **No video was generated**, nothing was retried and nothing was trained.

## Environment
- **Restore (`scripts/setup/restore_phase8b.sh`):** checked the disk first (161 GB free). It then added only what was missing:
  - the AutoCropFaces and Mickmumpitz-Nodes packs, at their locked commits;
  - Krea 2 Turbo FP8 (13.14 GB) and the Qwen3-VL-4B FP8 text encoder (5.24 GB);
  - LoRA checkpoint 1000 and the master F05 image.
- **Already present, not downloaded again:** `wan_2.1_vae` (shared by Krea and WAN). It was checked by sha256 only.
- **Checks:** all 3 Krea files passed sha256 (OK), `LORA_RESTORE_OK 1`, and every pin matched.
- **WAN:** the models and the video packs were not touched. Restarting ComfyUI released the WAN models from the GPU (867 MiB in use afterwards).
- **Disk after the restore:** 143 GB free.

## Image generation (Phase 7D pipeline, unchanged)
- **Workflow:** working copies of Mick's original Krea 2 workflow, sha-checked. Exactly 8 fields change per copy:
  - UNET = Krea 2 Turbo FP8;
  - LoRA = `krea/Z3lv4F05_krea2_v1_000001000.safetensors` at 0.96;
  - prompt;
  - latent **864×1536**;
  - seed, fixed;
  - save prefix.
- **Kept from Mick:** 10 steps, CFG 1, er_sde/simple, batch 1. No ControlNet, face swap or extra identity model.
- **Resolution check:** Mick's own default latent is 1920×1080 (2.07 MP), so 864×1536 (1.33 MP, both sides multiples of 16) is inside his range. The real editor's graphToPrompt check passed for all 14 (`EDITOR_PROMPT_OK` ×14).
- **Prompt:** owner identity paragraph + owner scene prompt + (scenes 1–6) owner environment + owner swimsuit paragraph + owner quality paragraph, all verbatim. Every prompt stands on its own.
- **Seeds:** 82000 + 10×scene + 1 (a) / 2 (b).
- **Timing:** 14/14 succeeded. 22.1 s for the first image (includes model load), then 14.0–14.6 s each.
- **GPU use:** **peak VRAM 19,759 MiB**. GPU time ≈ 3.4 min; the batch took 4.2 min end to end.
- **Validation (`p7a_post.py`):** 0 problems.

## Quality control (by eye against the F05 master and the approved 7D images 01Ab and 03Bb)
**Sheets** (private HF `eval/phase8b_aspen_ckpt1000/evidence/sheets/`):
- `contact_sheet.jpg` (numbered 1–14)
- `faces_vs_F05.jpg`
- `fullbody.jpg`
- `review/<id>.jpg`

| # | Image | Face vs F05 | Anatomy / hands / feet | Swimsuit continuity | Scene brief | Verdict |
|---|---|---|---|---|---|---|
| 1 | 01a | good | good; slippers and hands fine | robe over the swimsuit | walking, open smile, steam | **select** |
| 2 | 01b | good | good | robe | closed smile, less steam | alternate |
| 3 | 02a | fair (face a little slimmer than F05) | good; feet and hands fine | **two-piece** ✓ | weight on one leg ✓; neutral expression, no smile | **select** |
| 4 | 02b | fair (slimmer) | good | two-piece ✓ | stiff symmetric stance (not weight on one leg) | alternate |
| 5 | 03a | good | good | **one-piece ✗** | water at the knees (asked: above the ankles) | **reject — continuity** |
| 6 | 03b | good | good; a second handrail at the lower left | **one-piece ✗** | water at the knees | **reject — continuity** |
| 7 | 04a | very good; best skin texture | good | **one-piece ✗** (body visible below the waterline) | waist-up, not head-and-shoulders; **hair dry** | **reject — continuity** |
| 8 | 04b | very good | good | **one-piece ✗** | waist-up; hair dry; few droplets | **reject — continuity** |
| 9 | 05a | good | under-water arm slightly pale and stretched (refraction) | **two-piece** ✓ | **standing, not swimming**; hair dry | **select (conditional)** |
| 10 | 05b | good, three-quarter view ✓ | good | two-piece ✓ | standing, not swimming; hair dry; looking away | alternate |
| 11 | 06a | fair (slimmer); 2 faces detected (advisory) | feet under water (asked: head to feet visible) | **one-piece ✗** | hair dry, no droplets | **reject — continuity** |
| 12 | 06b | fair (slimmer) | good | **one-piece ✗** | hair dry, few droplets | **reject — continuity** |
| 13 | 07a | good | good; hand on sofa, mug | n/a (brown ribbed dress, gold hoops ✓) | fire, blue-hour window ✓; ankles out of frame | **select** |
| 14 | 07b | good | good | n/a | as 07a; ankles out of frame | alternate |

### Continuity problems
1. **Swimsuit, scenes 3, 4 and 6: one-piece on all 6 candidates.**
   - The two-piece only appears where the scene text itself says "two-piece" (scenes 2 and 5).
   - Where the scene text says only "the established / her opaque black swimsuit", Krea 2 followed that wording, not the swimsuit paragraph appended later in the prompt.
2. **Wet hair:** no candidate in scenes 4–6 has damp or wet hair, and droplets are faint. The "gradually wet" continuity is not achieved.
3. **Scene 5 is not swimming:** both candidates stand in the water.
4. **Scene 4** is waist-up, not head-and-shoulders.
5. **Face shape:** scenes 2 and 6 are slightly slimmer than F05. Scenes 4, 5 and 7 match best.

### Recommended selection
- **Clean:** 01a, 02a, 07a, and 05a (conditional: not swimming).
- **No acceptable candidate in scenes 03, 04 and 06** (swimsuit continuity). They need new images before video. That is a regeneration, which is not authorised in this phase.
- **Suggested fix for the owner to approve:**
  - state "black two-piece swimsuit (separate top and bottoms, bare midriff)" inside each scene sentence;
  - describe wet hair as "soaking-wet curls clinging to her neck and shoulders" inside the scene sentence.

## Video preparation (Workflow B, not generated)
- **Copies:** `benchmarks/phase8b/video_wf/`, built by `make_wan_8a_workflows.py --config configs/phase8b_video.json --variants B --tag phase8b`.
- **Settings:** identical to the tested 8A copy B:
  - WAN 2.2 I2V 14B FP16 high/low;
  - lightx2v I2V rank32 0.6;
  - Instareal 0.7/0.6;
  - 8 steps, res_2s/beta57, split at 3, CFG 1;
  - NAG 11/0.25/2.5;
  - Film Grain 0.04;
  - VHS h264 CRF 8;
  - 720×1280, 81 frames, 16 fps.
- **Negative:** Mick's original WAN negative, verbatim, plus the 8B terms: talking, lip movement, mouth opening, identity drift, facial distortion, body morphing, unnatural limbs, frozen movement, slow motion, flicker, changing swimwear, broken water physics, unstable background, etc.
- **Prompt:** one sentence describing the photo, then the owner's motion prompt verbatim, then "face, hair and outfit stay the same; real-time speed" and the Instareal trigger.
- **Start images:** 864×1536 → 720×1280 by exact 9:16 scaling (×0.8333), no crop.
- **Provisional photos:** the copies currently use 01a, 02a, **03a\***, **04b\***, 05a, **06b\***, 07a. The starred ones are rejected above. When replacements are approved, rebuilding is one command: `p8b_video_prep.py --select …`, then the builder.
- **Editor preflight:** `P8_PREFLIGHT_OK`, 7/7 copies, 0 missing nodes and 0 missing model files. Nothing was queued.
- **Expected video time:**
  - measured 8A copy B: 1001.6 s per clip at the same settings;
  - 7 clips ≈ 7 × 16.7 min ≈ **117 min**, plus ≈ 2–5 min to reload the FP16 experts after the Krea session;
  - **≈ 2.0 h of GPU**, for 35.4 s of footage.

## Time and cost (this phase)
- **Instance time:** ≈ 0.7 h, 20:04 to ~20:45 UTC (restore and downloads ≈ 17 min with the GPU idle, editor checks ≈ 4 min, images 4.2 min, QC and backup).
- **Cost:** Vast hourly rate × 0.7 h.
- **Videos, when approved:** rate × ≈ 2.0 h.

---
## Round 2 + video (owner, 2026-12-24: "ok, make, use your best brain")
**Round 2:** 6 new photos for scenes 3, 4 and 6 (seeds 82033/34, 82043/44, 82063/64).
- **Prompt change:** the owner's scene sentences, with the two-piece description, wet hair and framing written *inside* the scene sentence. The exact diffs are under `revised_sentences` in the config.
- **Run:** 14.1–16.2 s each; peak 19,313 MiB; 0 validation problems.

| Image | Two-piece | Notes | Verdict |
|---|---|---|---|
| 03c | ✓ | water mid-shin; an extra rail in the background | alternate |
| **03d** | ✓ | water at the ankles ✓, hand on the rail ✓; a second rail at the right edge | **select** |
| **04c** | ✓ (midriff visible under the water) | strong F05 likeness; hair still not wet | **select** |
| 04d | ✗ (reads as one-piece below the waterline) | | reject |
| **06c** | ✓ | both feet visible on the top step ✓, rail ✓, wet stone; hair not wet | **select** |
| 06d | ✓ | feet partly in the water | alternate |

**Final photos:** 01a, 02a, 03d, 04c, 05a, 06c, 07a. All are two-piece, so swimsuit continuity holds.
**Still missing:** wet hair. Krea 2 with this LoRA keeps the curls dry even with explicit wording.

### Video (Workflow B, unchanged settings)
- **Generated:** 7/7 clips succeeded.
- **Time:** 1000.2–1008.9 s each, **7,021.7 s in total (1 h 57 min)**.
- **Peak VRAM:** **45,911 MiB**; 0 out-of-memory errors.
- **LoRA keys:** "lora key not loaded" appears only for the WAN 2.1 image-branch keys, as expected (0 others).
- **Format:** each clip is 720×1280, 81 frames, 16 fps, 5.06 s, h264 at about 48 Mbit/s.

| Clip | Motion vs brief (by eye, frames every 10 + metrics) | Issues |
|---|---|---|
| S01 arrival | walks toward the camera with backward tracking ✓; robe and stride natural | feet leave the bottom of the frame late in the clip; start pop +11/+11 levels |
| S02 poolside | weight shift, then **turns almost to profile** (more than "slightly") | face goes to profile by the end |
| S03 entering | steps down holding the rail ✓; ripples and water rise ✓ | looks down at the water (face partly down) |
| S04 portrait | **blinks, closed mouth throughout ✓**, head still ✓ | blink is slow (eyes closed over about 2 sampled frames) |
| S05 swimming | gentle drift and camera move; she is not really swimming | **swimsuit geometry wobbles at the waterline** (a dark band or tie appears) — weakest clip |
| S06 leaving | steps up and walks toward the camera ✓; rail and steps coherent ✓ | steps cross slightly, catwalk-style |
| S07 chalet | looks at the fire, returns her gaze, both hands to the mug, slow push-in ✓; flames move | — |

- **Start-frame pop (all outdoor clips):** frame 0 is the photo itself; frames 1–2 brighten by up to +22 levels in total (S01). This is the same WAN I2V start effect seen in 8A, only stronger here. In a straight concatenation it shows as a flash at every cut.

### The Reel
- **v1** `reel/F05_aspen_hot_springs_reel_v1.mp4`: the 7 clips in scene order, hard cuts, stream copy (no re-encode). 35.44 s, 567 frames, 11 brightness steps over 3 levels.
- **v2 (recommended)** `reel/F05_aspen_hot_springs_reel_v2_trim3.mp4`: the first 3 frames of every clip removed, re-encoded once with libx264 CRF 8. **34.13 s**, 546 frames, **0 within-clip brightness steps over 3** (max 2.47).
- Both are vertical 720×1280 at 16 fps with no audio.
- **Not done** (outside the brief or needs approval): music, captions, colour grade, frame interpolation to 30 fps, upscaling to 1080×1920.

### Time and cost (round 2 + video)
- **GPU time:** images ≈ 1.5 min; video 117 min.
- **Instance time:** ≈ 2.4 h, from about 20:45 to 23:20 UTC.
- **Phase 8B total:** ≈ 3.1 h.
- **Cost:** your Vast hourly rate × 3.1 h.

All clips, both Reels, the photos, sheets and evidence are on private HF `eval/phase8b_aspen_ckpt1000/` (`images/`, `faces/`, `evidence/videos/`, `evidence/reel/`, `evidence/video_run/`), with sha256 verified.
