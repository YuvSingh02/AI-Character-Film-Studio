# Phase 7D — Instagram collection, checkpoint 1000 (2026-12-23)

10 carousels, 38 shots, 68 images. Text-only evidence here. Photographs, face crops and sheets are **private**:
HF `yuvraj1205/ai-character-film-studio-private` → `eval/phase7d_instagram_ckpt1000/` (`images/`, `faces/`, `approved/PostN/`, `sheets/`, `candidates/`, `evidence/`).
Brief: `docs/phase7d_brief.md`. Prompts and seeds: `configs/phase7d_instagram_prompts.json` (built and checked by `scripts/eval/build_7d_config.py`).

## Setup
- Vast instance 67498791, RTX 5060 Ti 16 GB, driver 595.84. Restore: `restore_phase7.sh --mode=7a`, PREFLIGHT_OK.
- Mick's original Krea 2 IMG workflow, unchanged (sha checked). Working copies change the same 8 fields as 7A.
- Krea 2 Turbo FP8, LoRA 1000 at 0.96, 896×1152, 10 steps, CFG 1, er_sde/simple, batch 1, seeds 74001–74068.
- The 8 shots without F05 have no trigger or character text, and the LoRA node is bypassed (checked in the job the editor sent).
- No ControlNet, pose guidance, face swap, extra LoRA, retraining or video.

## Prompt changes from the brief (small)
- "F05" in the shot text became the trigger. Each prompt restates outfit, location and lighting.
- Flash wording in 05A, 05B and 09A; mirror wording in 07B and 09A. In the 8 shots without people the words about skin, hair and hands were removed.
- A short face description of the blonde friend was added in 05B, 08A and 08C.

## Run
- 68/68 success, 0 retries, no out-of-memory, `P7D_POST_OK 68`. First image 32.5 s, then about 24.5 s each.
- Pilot (4) 09:58–10:00 UTC, batch (64) 10:01–10:30 UTC. Peak VRAM 15,551 MiB.

## Quality control
By eye: each full photograph at about half size plus the face crop next to the F05 master. No face-recognition score was computed.
- Identity: 59/60 PASS, 1 REVIEW (09Cb looks older), 0 FAIL.
- 3 images rejected: 02Ba (clone-like friend), 06Cb (extra leg), 09Aa (impossible extra reflections).
- 38/38 shots have a selected image. 18 of the 38 have no remark, 20 are usable with a noted deviation.
- Worth another try: 02B, 03A, 04C, 06A (`regeneration.md`).
- Details: `qc_report.md`, `qc_scores.json`. Selected files: `approved.sha256`.

7A scored 11/20 on identity and 7B 2/12. Those runs used other prompts and many small, turned or emotional faces, so the numbers are not directly comparable.

## Backups
- Private HF: `HF_OK 510 verified 0 bad` (every file re-downloaded, SHA-256 compared).
- Owner's PC: 87/87 files match the zip (sha256 `022154215b9a07e715aef148708a77b638ea6c440343186731debf3579892639`).

## Time and cost
- Container start 09:44 UTC. Restore 8 min, generation about 32 min.
- Budget used: 68 of 68 images. Downloads: 18.64 GB models + 0.23 GB LoRA + 3 MB master.
- The hourly price was not visible on the box: cost = price × box hours.

**Private only: licence risk R1 is open** (`docs/licensing/RISK_REGISTER.md`). Nothing was published. The instance was not destroyed.
