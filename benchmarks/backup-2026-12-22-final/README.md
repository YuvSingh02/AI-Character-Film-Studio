# Final instance backup, Blackwell 67286960 (2026-12-22 16:36 UTC) — VERIFIED, SAFE TO DESTROY

Private repo `yuvraj1205/ai-character-film-studio-private`; the script refuses to upload to a non-private repo.

| Backup (private HF) | Files | Bytes | Check (full re-download into an empty dir, sha256) |
|---|---|---|---|
| `backup/instance-2026-12-22-final/` (`backup_instance.py`) | 2,127 | 2,762,211,878 | **BACKUP_VERIFIED**: 0 missing, 0 mismatches; the remote manifest equals the local one |
| `training/Z3lv4F05_krea2_v1/run1/` (12 checkpoints, optimizer, 40 previews, logs, config, VRAM log, step-250 evidence) | 105 | ≈2.8 GB | **re-verified now, 105/105** |
| `eval/Z3lv4F05_krea2_v1/` (104 eval images, face crops, sheets, editor-sent jobs, scores) | 514 | 481 MB | 514/514 (16:2x UTC) |
| `datasets/dataset_v1_train/files/`, `datasets/dataset_v1/*` | 62 / 32+133 | — | 62/62, 32/32, 133/133 (earlier today) |

- **Main backup contents:**
  - all of `ComfyUI/output` (every candidate, pilot, CCC run, Dataset V1 + captions, the 104 eval images, face crops);
  - `input` and `user`;
  - every untracked repo file on the instance: phase6-train and phase6-eval evidence, the AI Toolkit install log and pip freeze;
  - `/workspace/*.log` and `instance-evidence`;
  - an `env/` snapshot.
- **Secret scan:** no `hf_…` token and no AI Toolkit UI token in any backed-up location. `/workspace/.hf_home` and `/workspace/.aitk_auth` are never backed up.
- **Environment:** ComfyUI venv pip freeze and custom-node commits are unchanged since 12-21. Python 3.13.18, torch 2.13.0+cu130, driver 595.91.07, ComfyUI `306af3a`.
- **LoRA restore tested:** `scripts/setup/restore_lora.py` downloaded the primary checkpoint 1000 from private HF into an empty test dir, and its sha256 matched (LORA_RESTORE_OK 1).

Deliberately not backed up: public, pinned model weights (refetch with `restore_instance.sh`, `fetch_qwen3vl.py`, `fetch_phase6_models.py`); the venvs (ComfyUI from pins; AI Toolkit with `install_ai_toolkit.sh` at `5686b55`); the AI Toolkit UI job database (job record only; the job config and log are in `run1/`).
