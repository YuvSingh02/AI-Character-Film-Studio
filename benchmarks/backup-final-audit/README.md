# Final backup audit — instance 67376661 (2026-12-23)

No generation and no model downloads. Only Hugging Face metadata was read.

## Method
1. **GitHub:** the local repo, `origin/main` and the box working tree are all at the same commit. The box has **no modified tracked files**; every untracked file is classified below.
2. **Private HF, by content:** `scripts/backup/audit_instance.py` hashed **19.66 GB** on the box. It compared each file's SHA-256 (LFS files) and git blob id (small files) with the metadata of all 5,977 files in `yuvraj1205/ai-character-film-studio-private`. Audited paths:
   - all of `ComfyUI/output`, `models/loras`, `models/diffusion_models`, `text_encoders`, `vae`, `input/acfs`;
   - the controlnet_aux checkpoints;
   - the repo's `benchmarks/`, `character/` and `datasets/`.
3. Every file found is either on private HF (identical content), on GitHub (committed and unmodified), an official pinned model, or a script-made copy.

## Result: `AUDIT_OK`, 0 missing (`audit_summary.json`)

| Class | Files | Note |
|---|---|---|
| On private HF, identical content | 531 | all Phase 7A/7B/7C/7C-nf images, faces, sheets, skeletons, references, evidence; LoRA 1000; pose LoRA + DWPose; dataset/master copies |
| On GitHub, committed and unmodified | 156 | scripts, configs, workflows, docs, earlier evidence |
| Official pinned models | 3 | Krea 2 Turbo FP8, Qwen3-VL-4B FP8, Wan 2.1 VAE. Re-downloaded and SHA-checked by `restore_phase7.sh --mode=7a` |
| Script-made copies | 2 | `ComfyUI/input/acfs/*` (made by `p7c_pose.py` / `p7c_post.py` from backed-up files) |

- The first pass found 11 instance-only files: this box's Phase 7 restore logs and preflight in `benchmarks/restore-phase7/`, plus the audit's own report. They were uploaded to `eval/restore-phase7-instance67376661/` (`HF_OK 30 verified 0 bad`); the second pass found **0 missing**.
- The full `audit.json` is in private HF `backup/final-audit-instance67376661/` (`HF_OK 2 verified 0 bad`).

## Not on HF and not on the instance (owner-held)
- The **full-size reference originals** are in the owner's `F05-references.zip`. HF holds the ≤380 px display copies that were actually used for skeletons and sheets.

## Destroy verdict
**SAFE TO DESTROY** from a data point of view. Everything needed to resume Phase 7D is on GitHub or private HF, or pinned for re-download (`docs/RESUME.md`).

Not audited, because they are not project data: ad-hoc shell captures in `/workspace/*.out`, which duplicate the evidence logs already backed up, and the system and venv packages, which the restore scripts recreate.
