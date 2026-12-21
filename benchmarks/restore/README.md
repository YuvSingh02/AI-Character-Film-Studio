# Restore on instance 67171033 (RTX 6000 Ada) · 2026-12-21 18:40–19:00 UTC

Command: `bash scripts/setup/restore_instance.sh --exact-lock`, then `scripts/validation/verify_restore.py`, then an editor dry-load. No images were generated and nothing was trained.

| Check | Result |
|---|---|
| Original workflows (6) vs `workflows/original/SHA256SUMS` | 6/6 OK |
| Python / ComfyUI / torch | 3.13.18 / v0.28.2 (306af3a) / 2.13.0+cu130, CUDA available |
| Custom node packs vs `configs/comfyui.lock.tsv` and the backup's commit list | 14/14 identical commits (installer `ok` lines + `NODE` check) |
| Package lock (`--exact-lock`) vs old instance `uv pip freeze` | **identical** after the lock step |
| Models (7) vs SHA-256 recorded at first download | 7/7 OK (`sha256sum -c`) |
| Private backup re-download | 611 files, 0 bad; **607 restored to place and re-hashed OK**. The other 4 are env snapshot files, fetched separately. |
| ComfyUI start | `/system_stats` OK on 127.0.0.1:8388; all 14 packs imported |
| Node types used by the 6 originals + CCC working copy | 0 missing (2,334 server types) |
| CCC working copy vs original | still exactly the 2 approved values |
| Master PNG | sha256 7b497080…4538 = `master.json`; present at `input/` top level |
| Anchors T-POSE / CLOSE-FRONT | present in `input/acfs/` |
| 24 CCC original images | 24/24 match `benchmarks/phase3-ccc-original/SHA256SUMS` |
| GPU sanity (Phase 1 G3 test) | sm_89, bf16 OK, FP8 `_scaled_mm` OK |
| Editor dry-load of the CCC working copy (Playwright, Run not pressed) | 451 nodes, no error toast, no missing inputs |
| Repo on the instance | 0 modified tracked files |

## Discrepancies

1. **NVIDIA driver 620.70.06** (old instance: 595.99.02). This meets the ≥ 580 needed for CUDA 13.0 wheels, and the GPU/FP8 test passed. Image-level reproducibility on the new driver has not been tested; that would need a generation run.
2. **The pinned installer alone does not give the exact old environment.** The lock step changed:
   - `imageio` 2.39.0 → 2.38.2;
   - added `playwright` 1.58.0, `greenlet` 3.5.6 and `pyee` 13.0.1 (installed on the old box by a node dependency).
   After the lock, the freeze is identical. So use `--exact-lock`.
3. **Restore-script bug, fixed in 466231f.** In the first run, step 5 stopped on `benchmarks/phase2-downloads/models_du.txt`. Step 4's download script had rewritten that folder's evidence (the tracked `downloads.md` and the untracked `models_du.txt`).
   - The script now keeps this instance's download evidence under `benchmarks/restore/phase2-downloads/` and puts the committed originals back. No data was lost.
   - The second run (`--exact-lock --skip-models`, which still SHA-checks the models) passed every step.
4. **Two node types not on the server: `MickmumpitzLabel` and `Label (rgthree)`.** Both are editor-only labels, checked in source:
   - `MickmumpitzLabel`: `web/js/label.js`, `isVirtualNode = true`;
   - rgthree `Label`: `extends RgthreeBaseVirtualNode`.
   They are never sent to the server, so they are not missing dependencies.
5. **Known, unchanged:** the optional QwenVL GGUF module fails to load (`llama_cpp` not installed). It is not used by any of our workflows.
