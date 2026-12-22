# Restore on instance 67286960 (RTX PRO 5000 Blackwell) · 2026-12-22 08:26–08:44 UTC

Ran `restore_instance.sh --exact-lock`, then `verify_restore.py` and editor dry-loads. No images were generated, nothing was trained, and no model precision was changed.

| Check | Result |
|---|---|
| GPU | RTX PRO 5000 Blackwell, compute 12.0 (sm_120), 48,935 MiB (torch sees 47.3 GiB, 46.1 free), driver 595.91.07, driver CUDA 13.2 |
| PyTorch | 2.13.0+cu130, CUDA 13.0, `cuda.is_available()` True; the arch list includes sm_120 |
| bf16 matmul / FP8 `_scaled_mm` (e4m3fn) | OK / OK |
| Original workflows | 6/6 SHA-256 OK |
| Package lock | identical after `--exact-lock` |
| Models (all FP8, unchanged) | 7/7 SHA-256 OK |
| Backup | 611 downloaded, 0 bad; 607 restored and re-hashed |
| Option A images (from private HF `phase3/ccc_optionA/images`) | 24/24 match `benchmarks/phase3-ccc-optionA/SHA256SUMS` |
| Node types (6 originals + working copy) | 0 missing; all packs imported (only the known optional QwenVL GGUF module fails: `llama_cpp`) |
| Editor dry-load, both CCC working copies (Run not pressed) | 451 nodes each; no toast, no missing inputs |

## Adaptations and discrepancies

1. **Hardware check adapted (commit d1a7220).** `verify_restore.py` used to require sm_89 (Ada). It now accepts the validated architectures `sm_89,sm_120`, checks that torch's arch list contains the detected one, and records VRAM. Only the check changed; workflows and model precision are untouched.
2. **Package drift on PyPI.** The pinned installer alone resolved newer `hyperframe` 6.2.1, `imageio` 2.39.0 and `rembg` 2.0.95, and lacked `playwright`/`pyee`. `--exact-lock` restored the old versions, and the freeze is identical.
3. **Reproducibility across GPU generations is NOT verified.** Ada → Ada was bit-exact (Option A run). Blackwell kernels differ, so the same seeds may give slightly different pixels. Confirming this needs one generation run.
4. **Not used:** Blackwell can run Mick's NVFP4 Krea model, but it stays on the FP8 file. Changing it would be a model change and needs approval.
5. **Option A run JSON evidence** (`prompt_sent_by_editor.json`, `history.json`) was not copied locally. It stays in private HF `phase3/ccc_optionA/evidence/`.
