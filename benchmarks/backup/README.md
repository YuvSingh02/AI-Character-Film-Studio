# Instance backup verification (2026-12-21)

Private repo: `yuvraj1205/ai-character-film-studio-private`. Checked as private; anonymous API access returns HTTP 401.

## Main backup: `backup/instance-2026-12-21/`

611 files, 714,390,709 bytes. Script: `scripts/backup/backup_instance.py`; verifier: `scripts/backup/verify_backup.py`.

| Check | Result |
|---|---|
| Manifest stored on HF equals the manifest built from local files before upload | yes |
| Every manifest path is listed on HF | 611 / 611 |
| HF's own LFS SHA-256 equals the manifest (large files) | 450 / 450, 0 mismatches |
| Full re-download into an empty dir, re-hashed | 610 / 611 match, 0 missing |
| The one mismatch | `workspace_logs/backup_run.log`: the backup's **own log**. It was hashed at 0 bytes and kept growing during the upload. It contains no project data. Its final version is in the supplement below. |

`MANIFEST.sha256.json` (99 KB, sha256 `9eb2876461f45b7b2d7d9652e45c04ee3575e1e4dd3fe0c5b3db798933a62611`) is stored in the backup itself and in the supplement. It is not copied here, to keep the repo small.

## Supplement: `backup/instance-2026-12-21-supplement/`

10 files; full re-download re-hashed: **10 / 10 match**. Manifest: `supplement_report.json`. Contents:
- the Phase 1 evidence tarball (`acfs-env/acfs-phase1-evidence.tar.gz`, previously not in the backup);
- the final `backup_run.log` and `verify_run.log`;
- the first-pass report;
- copies of this folder's environment files.

## What is deliberately not backed up

- **Model weights** (7 files, 37.4 GB): public, and SHA-256-pinned in `scripts/setup/restore_instance.sh`. Present sizes are in `models_present.tsv`.
- **Virtual environments:** rebuilt from `configs/comfyui.lock.tsv` (node commits: 14/14 equal to `custom_nodes_commits.tsv`) and `comfyui_venv_pip_freeze.txt`.
  - ComfyUI and every node pack had **0 modified tracked files**; the only untracked files are `__pycache__`.
- **`/workspace/.hf_home`:** it may contain the HF token.
- **The Vast template's own ComfyUI and files** (`/workspace/ComfyUI`, `AGENTS.md`, `CLAUDE.md`): not ours, never modified.

## Repo state on the instance

0 local commits ahead of `origin/main`; 0 modified tracked files.

The environment files in this folder were transcribed from the instance. `comfyui_venv_pip_freeze.txt`, `custom_nodes_commits.tsv`, `models_present.tsv` and `versions.txt` match the instance's SHA-256 byte for byte. `backup_report.json` is the same content, re-serialized.
