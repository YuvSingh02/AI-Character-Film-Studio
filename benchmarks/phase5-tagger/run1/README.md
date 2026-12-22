# Tagger run1 — FAILED (no captions written)
- 10:30:23 editor sent the job (15 API nodes). 10:30:34 `execution_error` at node `70:14` AILab_QwenVL.
- `ValueError: Version 2 of 'kernels-community/activation' is not available in the local cache and Hugging Face Hub is in offline mode.`
- Path: `AutoModelForVision2Seq.from_pretrained` → `set_use_kernels` → `kernelize` (transformers 5.27.1 defaults `use_kernels=True` when the `kernels` 0.19.3 package is installed; `USE_HUB_KERNELS` defaults to YES).
- Fix F1 (owner-approved): start ComfyUI with `USE_HUB_KERNELS=0`. Full history.json kept on the instance and in private HF.
