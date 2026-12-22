# Working copies

Edited copies of the originals, created only in the phase that needs them. Each file is named `<original-stem>__<phase>-<change>.json` and has its diff recorded in `docs/progress.md`. None exist yet (Phase 0 made no changes).

## `260713_MICKMUMPITZ_KREA-2-IMG_1-0__phase2-candidates.json` (Phase 2)
Copy of the original Krea 2 workflow with only these changes:

| Node | Field | Original | Working copy | Why |
|---|---|---|---|---|
| #1 UNETLoader | unet_name | `krea2_turbo_nvfp4.safetensors` | `krea2_turbo_fp8_scaled.safetensors` | D1: NVFP4 needs Blackwell; RTX 6000 Ada supports FP8 |
| #28 LoraLoaderModelOnly | mode | 0 (active) | 4 (bypassed) | D6: creator's private character LoRA, bypassed for candidate creation |
| #4 CLIPTextEncode | text | creator's 3-character prompt | candidate F01 prompt (the others are set per run from `configs/phase2_candidates.json`) | D5 |
| #6 EmptyLatentImage | width × height | 1920 × 1080 | 1088 × 1440 | owner decision: portrait, head-to-mid-thigh |
| #7 KSampler | seed / control | random / `randomize` | 2603011 / `fixed` (per-image seeds in config) | reproducibility |
| #20 SaveImage | filename_prefix | `krea_2pass` | `phase2/<nn>_<id>_s<seed>` | output naming |

Everything else (10 steps, cfg 1, er_sde, simple, qwen3vl_4b_fp8_scaled, wan_2.1_vae, ImageAddNoise 0.02) is unchanged.

## 260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal.json (Phase 3, CCC original run)

Copy of `workflows/original/260720_MICKMUMPITZ_CCC_4-01_SMPL.json` (sha256 4b91031e…2668) with exactly two values changed,
approved by the user on 2026-12-21:

| Node | Field | Original | Working copy |
|---|---|---|---|
| #535 LoadImage | image | `ChatGPT Image Jul 6, 2026, 06_08_48 PM.png` (creator's sample) | `master_F05_s2603051.png` (approved master, placed at the top level of ComfyUI `input/`) |
| #547 StringConstantMultiline (STYLE) | text | `A bavarian woman, pixar 3d animation, rendered in octane, stylized cg` | `Photorealistic photograph, natural human skin texture, realistic anatomy.` |

A structural diff over the whole JSON reports only `/nodes[336]/widgets_values[0]` (#535) and `/nodes[443]/widgets_values[0]` (#547).
The file is re-serialized with 2-space indentation; whitespace aside, every other node, link, subgraph, seed, resolution and model is the original.
It is loaded and queued in the ComfyUI editor, not converted by any script of ours.

Note (2026-12-21): the first version of this copy used `acfs/master_F05_s2603051.png`. In ComfyUI 0.28.2 the Load Image list holds only
top-level files of `input/`, so the editor flagged #535 as a missing input. The same file (sha256 7b497080…) was copied to the top level
and the value changed to match. This is still change 1 (input image); no other value changed.

## 260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal__closefront-s2608003.json (Phase 3, Option A)

Copy of the F05-photoreal working copy above, with **one** value changed (owner-approved Option A, 2026-12-22):

| Location | Node | Field | Previous run | This copy |
|---|---|---|---|---|
| `definitions.subgraphs[0].nodes[2]` (used only by pass instance #2651, CLOSE-FRONT) | #616 RandomNoise | noise_seed | `886` (Mick's) | `2608003` (approved CLOSE-FRONT alternative) |

The structural diff against the previous working copy reports only `/definitions/subgraphs[0]/nodes[2]/widgets_values[0]`. Against Mick's original it reports that seed plus the two earlier changes (#535 input image, #547 STYLE). The seed's mode stays `fixed`.

Note: the approved 2608003 alternative was generated with STYLE empty (anchor deviation D1). This copy keeps the photoreal STYLE of the previous run, so its CLOSE-FRONT will not be pixel-identical to the approved alternative.

## 260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal-short__closefront-s2608003.json (Phase 3, Option C)

Copy of the Option A working copy with **one** value changed (owner-approved, 2026-12-22): #547 STYLE `Photorealistic photograph, natural human skin texture, realistic anatomy.` → `Photorealistic photograph.`
The structural diff against Option A reports only `/nodes[443]/widgets_values[0]`. The CLOSE-FRONT seed stays 2608003.

## 260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal__closefront-s2608003__batch2-21shots.json (Phase 3, batch 2)

Copy of the Option A working copy. Only the **21 scene-prompt strings** were changed (owner-approved shot list, 2026-12-22). Full text is in `configs/phase3_batch2_shots.json`.
- The 3 reference passes are unchanged: T-POSE #2827, CLOSE-FRONT #2772 (seed 2608003) and BACK-VIEW #2826.
- STYLE #547 is unchanged. CLOTHES #549 stays empty; each outfit is written into its own prompt.
- Wiring, extra references, seeds, sampler and sizes are unchanged.
- The automatic diff reports exactly the 21 `/nodes[i]/widgets_values[0]` paths of those prompt nodes.
- None of the new prompts asks to keep the original clothing.

## 260713_MICKMUMPITZ_DATASET-TAGGER_1-5__dataset_v1_krea2.json (Phase 5, captions for Dataset V1)

Copy of `workflows/original/260713_MICKMUMPITZ_DATASET-TAGGER_1-5.json`. Changes (D8, D10, D11, D15 and P1-W1 from the Phase 0/1 audits):

| Node | Field | Original | Working copy | Why |
|---|---|---|---|---|
| #77 CCC_PromptStudio | model_selection | `10 - Ideogram 4` | `12 - Krea 2` | Krea 2 preset (D8); Mick's own preset text is unchanged |
| #19 "Set Lora Trigger Word" | value | `""` | `Z3lv4F05` (proposed, pending owner approval; alphanumeric only, as Mick's note recommends) | `{trigger}` would otherwise be empty (D11) |
| #17 "Insert Dataset Image Location" | value | `D:\comfy\…\Multiple_Realistic_02` | `/workspace/acfs-env/ComfyUI/output/dataset_v1/` | Linux path, ends with `/`, inside WAS's whitelist (D15, P1-W2) |
| subgraph "LLM CAPTIONING" #103 Save Text File | file_extension | `.json` | `.txt` | Krea 2 / AI Toolkit captions (D10) |
| #104 CCC_ShowImageTextPairs (preview only) | widgets | `[64, normalized_1000_xyxy, 64, 64, ""]` | `[64, true, normalized_1000_xyxy, "off", 64]` (with 5 saved values the editor drops the first one on load, so this lands as `true, normalized_1000_xyxy, off, 64`; verified with `editor_prompt_check.py`) | P1-W1. The editor would send `training_resolution=64` and `bbox_format=64`, which the server rejects, so the whole job would fail (proved with `editor_prompt_check.py`). Display-only; captions are unaffected |

Everything else is unchanged, including the VLM (`Qwen3-VL-4B-Instruct`, `None (FP16)`, seed 6 fixed, max_tokens 1024, keep_model_loaded) and batch loader settings (batch_size 0 = all images, start 1, sequential).
