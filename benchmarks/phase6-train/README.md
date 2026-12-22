# Phase 6 run 1 — Z3lv4F05_krea2_v1 (PRIVATE experimental run, licence risk R1 open)

**Status at 12:03 UTC, 2026-12-22: training, step 375/3000.** No weights in git; checkpoints stay on the instance and in the private HF repo only.

## Setup (all verified)
- AI Toolkit `5686b55` in its own venv: Python 3.12.16, torch 2.13.0+cu130 (sm_120), transformers 5.5.3, diffusers 0.39.0.dev0, `kernels` not installed. UI built and started on :8675 with `AI_TOOLKIT_AUTH`; unauthenticated API returns 401.
- Models, pinned and sha256-verified (`fetch_phase6_models.py`, P6_MODELS_OK 3/3):
  - krea/Krea-2-Raw `raw.safetensors` @ 6b0ece7, 26,283,332,608 B;
  - Qwen/Qwen-Image `vae/` @ 75e0b4b.
  - The text encoder is the local Qwen3-VL-4B (Phase 5, verified).
- Training set: 31 pairs, ds1_23 excluded. All 62 files re-hashed against the manifest just before the start: 0 bad.
- The job was created and started through the UI API (`submit_aitk_job.py`). The config the UI worker wrote differs from `configs/phase6_krea2_lora.yaml` only in `sqlite_db_path`, which the UI sets.

## Owner change at step 250: previews 7 → 3, no training progress lost
- AI Toolkit saves the LoRA and `optimizer.pt` **before** it samples.
- `reduce_samples_at_250.py`:
  1. waited for `…_000000250.safetensors` (metadata step = 250) and the optimizer write;
  2. stopped the job through the UI (11:57:20);
  3. replaced only `sample.samples`, keeping the neutral front, angry close-up and running full-body prompts with their text unchanged;
  4. restarted the same job, which resumed at step 251 (11:57:50).
- The step-250 previews were interrupted; previews resume at 500. The dataloader order after the restart is reshuffled (normal for an AI Toolkit resume). LoRA weights, optimizer state and step count were all restored.

## Step-250 compatibility check: **PASS**
- `comfy_lora_compat.py` runs our pinned ComfyUI's own LoRA loader (CPU, so the training GPU isn't touched) against `krea2_turbo_fp8_scaled.safetensors`, the model in Mick's Krea 2 IMG workflow.
- Result: 512 LoRA tensors (ComfyUI `diffusion_model.` prefix) → **256 weights patched, 0 keys not loaded, 0 missing targets** (`run1/compat_250.json`).
- Checkpoint size: 228,587,784 B.

## Measured
- **Speed:** 2.64 s/step steady (0→250 in ~11 min; 251→375 in 5 min 30 s). Mick: about 1.6 s/step including samples, on an RTX PRO 6000.
- **Preview sample:** 68 s each (1024², 30 steps, guidance 4).
- **VRAM:** steady ~24.8 GB while training, 20.7 GB while sampling. Peak seen 27.95 GB of 48.9 GB (during the restart). Low VRAM off fits with ~20 GB free.
- **ETA:**
  - 2,625 steps × 2.64 s ≈ 1 h 56 min;
  - plus 11 preview rounds × 3 × 68 s ≈ 37 min;
  - **finish ≈ 14:35 UTC**.

## Check-in 13:07 UTC
- At **step 1500**, making the step-1500 previews. 0 errors in the log.
- Checkpoints 250, 500, 750, 1000, 1250 and 1500 are present (229 MB each).
- Speed since the resume: 1,249 steps in about 67 min including 4 preview rounds, so **≈ 2.55 s/step** for training alone.
- Peak VRAM is still 27.95 GB.
- New ETA: 1,500 steps × 2.55 s ≈ 64 min, plus 6 preview rounds × 3.4 min ≈ 20 min, so the run should finish **≈ 14:32 UTC**.
- **Private backup:** all 6 checkpoints are in HF `training/Z3lv4F05_krea2_v1/ckpts/`. Re-download check: **6/6 OK**.

## Check-in 14:08 UTC
- At **step 2546/3000**, 2.51 s/step, 0 errors.
- 10 checkpoints present (250 to 2500).
- Peak VRAM is still 27.95 GB.
- ETA ≈ 14:34 UTC: about 19 min of steps plus 2 preview rounds.
- **Private backup:** HF `training/Z3lv4F05_krea2_v1/ckpts/` now holds all 10. Re-download check: **10/10 OK**.

## FINISHED 14:30 UTC (final save), samples done ≈ 14:34
- AI Toolkit job status: `completed`, step 3000, "Training completed", **0 errors** in the log.
- **12 checkpoints:**
  - 11 step files, `_000000250` to `_000002750`;
  - the final step-3000 file `Z3lv4F05_krea2_v1.safetensors` (AI Toolkit names the last save without a step suffix; metadata step = 3000).
  - Each is 228,587,784 B. Hashes: `run1/CHECKPOINTS.sha256`.
- **40 preview images:** 7 at step 0, then 3 at each of 500 … 3000.
- **Measured:**
  - 2.51–2.64 s/step;
  - 68.6 s per preview;
  - **peak VRAM 27.95 GB** of 48.9 GB, with Low VRAM off;
  - wall time from job start to the end of the last previews ≈ 2 h 57 min (11:37 → 14:34). That includes 8 min of baseline previews and the restart at step 250.
- **Private backup (HF, private):**
  - `training/Z3lv4F05_krea2_v1/run1/`: the full output folder (12 checkpoints, `optimizer.pt`, 40 previews, `log.txt` + logs, `config.yaml`) plus `vram.csv`, the submit, change and compat evidence. **105/105 re-download verified.**
  - Also, from the check-ins: `training/Z3lv4F05_krea2_v1/ckpts/` (10/10).
- **Nothing public.** No weights in git. Licence risk R1 is still open (`docs/licensing/RISK_REGISTER.md`).
- **Next step needs owner approval:** the checkpoint evaluation on Krea 2 Turbo (`configs/phase6_eval_prompts.json`, focus 1250–2000).
