# Instance backup, Blackwell 67286960 (2026-12-22 11:20 UTC) — VERIFIED

Private repo `yuvraj1205/ai-character-film-studio-private`; the script refuses to upload to a non-private repo.

| Backup | Files | Bytes | Check |
|---|---|---|---|
| `backup/instance-2026-12-22-blackwell/` (`backup_instance.py`) | 1,484 | 1,818,108,114 | **BACKUP_VERIFIED**: full re-download into an empty dir; 0 missing, 0 hash mismatches; the remote manifest equals the local one |
| `datasets/dataset_v1_train/files/` (31 PNG + 31 TXT training copy, `hf_push_verify.py`) | 62 | — | **HF_OK 62/62** |
| `datasets/dataset_v1/{images,meta,captions,captions_raw,caption_meta}`, `benchmarks/phase5-tagger/`, `instance-evidence/pre_phase5_pull/` (earlier today) | 32 + 133 | — | verified 32/32 and 133/133 |

Contents of the main backup:
- `comfyui/output` (every generated image: candidates, pilots, chain, all CCC runs, Dataset V1 + final captions);
- `comfyui/input`, `comfyui/user`;
- every untracked/ignored repo file on the instance;
- `/workspace/*.log` and `/workspace/instance-evidence`;
- an `env/` snapshot.

Secret scan: no `hf_…` token pattern in any backed-up source location. `/workspace/.hf_home` is never backed up.

Environment, same as 12-21:
- `comfyui_venv_pip_freeze.txt` and `custom_nodes_commits.tsv` are unchanged.
- Python 3.13.18, torch 2.13.0+cu130, driver 595.91.07, RTX PRO 5000 Blackwell (48,935 MiB), ComfyUI `306af3a`, Playwright 1.49.1.

Not backed up, on purpose:
- Model weights, all public and pinned: the 7 restore models, plus Qwen3-VL-4B-Instruct (refetch with `scripts/setup/fetch_qwen3vl.py`, pinned `ebb281e`, hash-checked).
- Venvs, which are rebuilt from the pins.

`models_present.tsv` (sizes):
```
LLM/Qwen-VL/Qwen3-VL-4B-Instruct/model-00001-of-00002.safetensors	4967229296
LLM/Qwen-VL/Qwen3-VL-4B-Instruct/model-00002-of-00002.safetensors	3908490048
diffusion_models/flux-2-klein-9b-fp8.safetensors	9433061528
diffusion_models/krea2_turbo_fp8_scaled.safetensors	13141730784
loras/Flux2-Klein-9B-consistency-V2.safetensors	331379608
text_encoders/qwen3vl_4b_fp8_scaled.safetensors	5242467968
text_encoders/qwen_3_8b_fp8mixed.safetensors	8664848742
vae/flux2-vae.safetensors	336213556
vae/wan_2.1_vae.safetensors	253815318
```
The full manifest (248 KB) is stored in the backup itself, at `backup/instance-2026-12-22-blackwell/MANIFEST.sha256.json`.
