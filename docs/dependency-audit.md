# Phase 0 — Dependency and Workflow Audit

Status: **approved 2026-12-21** (Phase 1 prep updates in §2 marked *P1*) · Date: 2026-12-18 · GPU used: **none** · Model weights downloaded: **none**

This audit was done statically on CPU. Every number below comes from the workflow JSON files, the source code of the custom node packs (cloned at the commits listed), or the official model pages. Sources are numbered `[S#]` and listed in [sources.md](sources.md). Anything that could not be verified is marked **UNVERIFIED**.

Machine-readable per-node dumps of every workflow (all nodes, modes, widget values, embedded model metadata, notes) are in [`docs/audit/`](audit/). They were produced by [`scripts/validation/audit_workflow.py`](../scripts/validation/audit_workflow.py).

---

## 1. Original files (preserved unchanged)

| File | Bytes | SHA-256 | Top nodes | Subgraphs (nodes inside) | Saved with frontend |
|---|---|---|---|---|---|
| `260720_MICKMUMPITZ_CCC_4-01_SMPL.json` | 1,701,777 | `4b91031e…fce2668` | 451 | 24 × "Image Edit (Flux.2 Dev)" (623) | 1.45.21 |
| `260713_MICKMUMPITZ_DATASET-TAGGER_1-5.json` | 78,644 | `087f0ed7…22e9fe02` | 25 | 1 × "LLM CAPTIONING" (20) | 1.45.20 |
| `260713_MICKMUMPITZ_TAG-REVIEW-EDIT_1-0.json` | 9,325 | `14c1b1c5…dc47` | 8 | 0 | 1.45.15 |
| `260713_MICKMUMPITZ_KREA-2-IMG_1-0.json` | 17,963 | `e36c85f2…fbe8af` | 18 | 0 | 1.45.20 |
| `260713_MICKMUMPITZ_IDEOGRAM_1-0.json` | 82,687 | `399ee3b3…f926` | 64 | 0 | 1.45.20 |
| `260713_MICKMUMPITZ_WAN-2-2-VID_1-0.json` | 41,421 | `cbea693b…d4ccad` | 37 | 0 | 1.45.20 |

The full hashes are in [`workflows/original/SHA256SUMS`](../workflows/original/SHA256SUMS). Check them with `cd workflows/original && sha256sum -c SHA256SUMS`. These files match the attachments on Mickmumpitz's free post [S1]. The brief names two files with `(2)` and `(1)` browser-download suffixes, and those suffixes were dropped. No other changes were made.

### Active, muted and bypassed nodes

| Workflow | Active | Muted | Bypassed |
|---|---|---|---|
| CCC 4.01 Simple | all 451 top + 623 in subgraphs | 0 | 0 |
| Dataset Tagger 1.5 | 25 top + 12 in subgraph | 0 | 8, all inside "LLM CAPTIONING": 3 × `CCC_ShowImageTextPairs` debug previews + 5 `GetNode`s feeding them. These are display-only, so no effect on output. |
| Tag Review Edit | 8 | 0 | 0 |
| Krea 2 | 18 | 0 | 0 |
| Ideogram | 64 | 0 | 0 |
| Wan 2.2 | 37 | 0 | 0 |

In Wan 2.2, one LoRA row is switched off inside a node, so it isn't bypassed: `Lenovo.safetensors` has `on:false` in the **high-noise** Power Lora Loader (#136) and is on at 0.7 in the low-noise one (#135). The workflow's own note documents this ("High *off* · Low 0.7").

All 24 CCC scene groups are enabled. The group titles and the actual prompts don't always match, as covered in §4.

---

## 2. Custom node packs

Pinned commits are the `cnr_id`/`aux_id` + `ver` values the workflows were saved with. Each one was checked against the upstream git history.

| Pack | Repo | Used by | Version(s) in JSON | Exists upstream? | Upstream HEAD (2026-12-18) | Recommendation for Phase 1 |
|---|---|---|---|---|---|---|
| ComfyUI core | comfyanonymous/ComfyUI | all | nodes saved by up to 0.27.0 | — | `c6350a8` (2026-12-17) | *P1:* pin **v0.28.2** (`306af3a`, frontend 1.45.21 = CCC save version). ≥ 0.27.0. Krea 2 needs ≥ 0.26.0 [S6]. All core nodes used (`Ideogram4Scheduler`, `DualModelGuider`, `CFGOverride`, `Flux2Scheduler`, `ResolutionSelector`, `JsonExtractString`, `ComfyMathExpression`, `CustomCombo`, `DrawBBoxes`, etc.) exist at HEAD, and `CLIPLoader` lists `krea2`, `ideogram4`, `flux2`, `wan`. |
| ComfyUI-KJNodes | kijai/ComfyUI-KJNodes | CCC, Tagger, Ideogram, Wan | `72a2e59` (06-08), `a34c588` (06-11), `7f43f2c` (06-18), `bc8e4ce` (06-27), `f7eb33a` (2025-06-18) | all 5 ✓ | `01cec8f` | Pin `bc8e4ce` (newest used, needed for `Ideogram4PromptBuilderKJ`). Provides `WanVideoNAG` too. |
| ComfyUI-Easy-Use | yolain/ComfyUI-Easy-Use | CCC (`easy ifElse` ×96) | 1.3.6 | registry ver | `f552f40` | Install 1.3.6 via Manager |
| ComfyUI-Flux2Klein-Enhancer | capitan01R/ComfyUI-Flux2Klein-Enhancer (**account deleted**) | CCC (`IdentityGuidance`) | `7b8176a` (2026-05-25, v3.4.1) | *P1:* ✓ in 3 forks, identical tree `9a0238ad…` [S34] | — | *P1:* install from fork `jonstreeter/ComfyUI-Flux2Klein-Enhancer` @ `7b8176a`, tree hash checked. Licence PolyForm Noncommercial |
| ComfyUI-Impact-Pack | ltdrdata/ComfyUI-Impact-Pack | CCC (`ImpactInversedSwitch`) | `429d015` (2026-04-20) | ✓ | `cefd6ec` | Pin `429d015` |
| ComfyUI-AutoCropFaces | liusida/ComfyUI-AutoCropFaces | CCC (`AutoCropFaces` ×2) | `b2139db` | ✓ (= HEAD, 2024-08-13) | same | RetinaFace weights are bundled in the repo (1.8 MB + 3.8 MB), so nothing extra to download. |
| WAS Node Suite | WASasquatch/was-node-suite-comfyui | CCC (`Image Save`), Tagger + Tag Review (`Save Text File`, `Text Concatenate`) | `44de705` (2026-06-04) | ✓ | `7368857` (2026-12-17) | **Must pin `44de705`.** HEAD has been rewritten: `Save Text File` replaced the free-text `path` input with a `root` combo and sandboxed save paths, so the saved widget values would no longer line up [S13]. |
| Mickmumpitz-Nodes | mickmumpitz/ComfyUI-Mickmumpitz-Nodes | CCC, Tagger, Tag Review | `0abbce6` (2026-03-09), `a065743` (2026-06-08) | both ✓ | `f96c4f8` (2026-12-15) | *P1:* pin **`fb8fcbf`** (v1.3.2, 2026-07-20). `a065743` lacks the `CCC_*` nodes (added 07-13), found by the CPU load test. Provides `ImageCollect`, `ImageCollectUnpack`, `ImageExists`, all `CCC_*` nodes. `MickmumpitzLabel` is a frontend-only label (web/js/label.js). |
| ComfyUI-QwenVL (AILab) | 1038lab/ComfyUI-QwenVL | Tagger (`AILab_QwenVL`) | `fcd1ada` (2026-02-09) | ✓ | `1b67b44` | Pin `fcd1ada` |
| ComfyUI_Comfyroll_CustomNodes | Suzie1/… | Tagger, Tag Review (`CR Text Replace`) | `d78b780` | ✓ (= HEAD, 2024-01-24) | same | as is |
| ComfyUI-Custom-Scripts | pythongosssss/… | Tagger, Tag Review, Ideogram (`ShowText`) | 1.2.5 | registry ver | `609f3af` | 1.2.5 |
| rgthree-comfy | rgthree/rgthree-comfy | Tagger, Ideogram, Wan | 1.0.2604070017, `0fb1e23` (2025-09-09) | ✓ | `274be26` | Registry 1.0.2604070017. `Label (rgthree)` is frontend-only. |
| RES4LYF | ClownsharkBatwing/RES4LYF | Wan (`Film Grain` + sampler `res_2s` + scheduler `beta57`) | `7750bf7` (2025-08-14) | ✓ | `0dd475a` | **Required but not listed in the Wan notes.** Without it the `res_2s`/`beta57` combo values fail validation. Pin `7750bf7`. |
| ComfyUI-VideoHelperSuite | Kosinkadink/… | Wan (`VHS_VideoCombine`) | `08e8df1` (2025-09-28) | ✓ | `079c7ab` | Pin `08e8df1` |
| ComfyUI-Manager | Comfy-Org/ComfyUI-Manager | install tool | — | — | `f8e395a` | latest |

Install only the packs for the current phase. Phase 2 (Krea) needs **zero** custom packs because every node is core. Phase 3 (CCC) needs KJNodes, Easy-Use, Flux2Klein-Enhancer, Impact, AutoCropFaces, WAS, Mickmumpitz. Phase 5 adds QwenVL, Comfyroll, Custom-Scripts, rgthree. Phase 9 adds RES4LYF and VHS.

---

## 3. Dependency table (models)

Sizes are exact bytes from the Hugging Face file-tree API [S2–S11] unless marked. GB = 10⁹ bytes. "Workflow name" is the filename the loader widget expects.

### Phase 2 + 7 — Krea 2 image generation

| Model (workflow name) | Source (official) | Bytes | Destination | Purpose | Phase |
|---|---|---|---|---|---|
| `krea2_turbo_fp8_scaled.safetensors` | [Comfy-Org/Krea-2](https://huggingface.co/Comfy-Org/Krea-2/blob/main/diffusion_models/krea2_turbo_fp8_scaled.safetensors) | 13,141,730,784 | `models/diffusion_models/` | Krea 2 Turbo, FP8. Replaces the workflow default `krea2_turbo_nvfp4` (see D1) | 2, 7 |
| `qwen3vl_4b_fp8_scaled.safetensors` | [Comfy-Org/Krea-2](https://huggingface.co/Comfy-Org/Krea-2/blob/main/text_encoders/qwen3vl_4b_fp8_scaled.safetensors) | 5,242,467,968 | `models/text_encoders/` | Text encoder (CLIPLoader type `krea2`) | 2, 7 |
| `wan_2.1_vae.safetensors` | [Comfy-Org/Wan_2.2_ComfyUI_Repackaged](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/blob/main/split_files/vae/wan_2.1_vae.safetensors) | 253,815,318 | `models/vae/` | VAE as set by Mickmumpitz (see D2). Also reused by Wan in Phase 9 | 2, 7, 9 |
| *(optional)* `qwen_image_vae.safetensors` | [Comfy-Org/Krea-2](https://huggingface.co/Comfy-Org/Krea-2/blob/main/vae/qwen_image_vae.safetensors) | 253,806,246 | `models/vae/` | Official Krea 2 VAE, only for an A/B test if D2 shows a problem | 2 (opt.) |
| `krea\Multiple_realistic_02_000001400.safetensors` | Mickmumpitz private LoRA, **not public** | — | `models/loras/krea/` | Bypassed in Phase 2, replaced by our LoRA in Phase 7 | — |
| **Phase 2 subtotal** | | **18,638,014,070 (18.64 GB)** | | | |

### Phase 3 — CCC 4.01 Simple dataset generation

| Model | Source | Bytes | Destination | Purpose | Phase |
|---|---|---|---|---|---|
| `flux-2-klein-9b-fp8.safetensors` | [black-forest-labs/FLUX.2-klein-9b-fp8](https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8) (**gated**, accept licence + HF token) | 9,433,061,528 | `models/diffusion_models/` | Main edit/generation model | 3 |
| `qwen_3_8b_fp8mixed.safetensors` | [Comfy-Org/vae-text-encorder-for-flux-klein-9b](https://huggingface.co/Comfy-Org/vae-text-encorder-for-flux-klein-9b/blob/main/split_files/text_encoders/qwen_3_8b_fp8mixed.safetensors) (workflow note). ComfyUI docs and template use `Comfy-Org/flux2-klein-9B` for the same filename [S7] | 8,664,848,742 | `models/text_encoders/` | Text encoder (type `flux2`) | 3 |
| `flux2-vae.safetensors` | [Comfy-Org/flux2-dev](https://huggingface.co/Comfy-Org/flux2-dev/blob/main/split_files/vae/flux2-vae.safetensors) | 336,213,556 | `models/vae/` | VAE. Shared with Ideogram | 3, 8 |
| `Flux2-Klein-9B-consistency-V2.safetensors` | [dx8152/Flux2-Klein-9B-Consistency](https://huggingface.co/dx8152/Flux2-Klein-9B-Consistency) | 331,379,608 | `models/loras/` | Consistency LoRA @ 0.35 | 3 |
| RetinaFace mobilenet0.25 | bundled in AutoCropFaces repo | 5.6 MB | (in node folder) | Face crop | 3 |
| **Phase 3 subtotal** | | **18,765,503,434 (18.77 GB)** | | | |

### Phase 5 — Dataset Tagger 1.5

| Model | Source | Bytes | Destination | Purpose | Phase |
|---|---|---|---|---|---|
| `Qwen3-VL-4B-Instruct` (full HF repo, FP16/BF16) | [Qwen/Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct) | 8,887,292,732 | `models/LLM/Qwen/Qwen3-VL-4B-Instruct/` (**auto-downloaded on first run** by `AILab_QwenVL`; source: `py/AILab_QwenVL.py` L465) | Captioning VLM. Workflow widget = `Qwen3-VL-4B-Instruct`, quantization `None (FP16)` | 5 |
| **Phase 5 subtotal** | | **8,887,292,732 (8.89 GB)** | | | |

The tagger note says "Qwen3-VL-4B-Instruct-FP8", but the node is actually set to the non-FP8 repo with FP16 (D9). The auto-download must be pre-approved, because running the workflow triggers it.

### Phase 6 — Krea 2 LoRA training (AI Toolkit)

| Model | Source | Bytes | Destination | Purpose |
|---|---|---|---|---|
| `raw.safetensors` | [krea/Krea-2-Raw](https://huggingface.co/krea/Krea-2-Raw) (**gated**) | 26,283,332,608 | HF cache (AI Toolkit derives filename `raw.safetensors` from the repo name, `krea2.py` L126–134) | Base model to train on |
| Qwen3-VL-4B-Instruct | Qwen/Qwen3-VL-4B-Instruct (`QWEN3_VL_PATH`, `krea2.py` L99) | 8,887,292,732 | HF cache | Text encoder (frozen, quantized qfloat8). The same repo as the tagger VLM, so one copy can be shared by pointing both at one folder |
| Qwen-Image VAE | Qwen/Qwen-Image `vae/` (`QWEN_IMAGE_VAE_PATH`, `krea2.py` L100) | 253,806,966 | HF cache | VAE for latent caching |
| **Phase 6 subtotal** | | **35,424,432,306 (35.42 GB)**, or 26.54 GB if the Qwen3-VL copy is shared | | |

### Phase 8 — Ideogram (optional, only if Krea can't do the composition)

| Model | Source | Bytes | Destination | Purpose |
|---|---|---|---|---|
| `ideogram4_fp8_scaled.safetensors` | [Comfy-Org/Ideogram-4](https://huggingface.co/Comfy-Org/Ideogram-4) | 9,280,741,285 | `models/diffusion_models/` | Conditional model |
| `ideogram4_unconditional_fp8_scaled.safetensors` | Comfy-Org/Ideogram-4 | 9,280,741,293 | `models/diffusion_models/` | Unconditional model (DualModelGuider) |
| `qwen3vl_8b_fp8_scaled.safetensors` | Comfy-Org/Ideogram-4 (note) = Comfy-Org/Qwen3-VL (metadata). Same filename and size in both [S8] | 10,588,637,512 | `models/text_encoders/` | Text encoder (type `ideogram4`) |
| `flux2-vae.safetensors` | shared with Phase 3 | 0 extra | | |
| Training: `ideogram-ai/ideogram-4-fp8` + `ostris/ideogram_4_unconditional_lora` | AI Toolkit defaults (`ui.tsx`) | **UNVERIFIED size** | HF cache | Ideogram LoRA training |
| **Phase 8 inference subtotal** | | **29,150,120,090 (29.15 GB)** | | |

### Phase 9 — Wan 2.2 text-to-video

| Model | Source | Bytes | Destination | Purpose |
|---|---|---|---|---|
| `wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors` | [Comfy-Org/Wan_2.2_ComfyUI_Repackaged](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged) | 14,293,923,632 | `models/diffusion_models/wan/` (the workflow expects a `wan` subfolder) | High-noise expert |
| `wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors` | same | 14,293,923,632 | `models/diffusion_models/wan/` | Low-noise expert |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | [Comfy-Org/Wan_2.1_ComfyUI_repackaged](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged) | 6,735,906,897 | `models/text_encoders/` | Text encoder |
| `wan_2.1_vae.safetensors` | shared with Phase 2 | 0 extra | | |
| `Wan21_T2V_14B_lightx2v_cfg_step_distill_lora_rank32.safetensors` | [Kijai/WanVideo_comfy](https://huggingface.co/Kijai/WanVideo_comfy) | 316,822,496 | `models/loras/wan/` | Step distillation, 0.6 high/low |
| `Instareal_high.safetensors` / `Instareal_low.safetensors` | [Instara/instareal-wan-2.2](https://huggingface.co/Instara/instareal-wan-2.2) | 613,556,360 / 613,556,320 | `models/loras/wan/` | Realism, 0.7 / 0.6 |
| `Lenovo.safetensors` (Lenovo UltraReal v1.0 Wan, trigger `l3n0v0`) | [Civitai 1662740 v2066914](https://civitai.com/models/1662740?modelVersionId=2066914) | ≈ 306.8 MB (Civitai shows 292.63 MB; **exact bytes UNVERIFIED**) | `models/loras/wan/` | Realism, low-noise only at 0.7 |
| `stock_photography_wan22_LOW_v1.safetensors` | [kennydaglish/Wan22Loras](https://huggingface.co/kennydaglish/Wan22Loras) | 306,846,018 | `models/loras/wan/` | Low-noise only, 0.45 |
| `wan\CCC4-0\Multiple_Characters_Wan_000002500.safetensors` | Mickmumpitz private LoRA, **not public** | — | `models/loras/wan/CCC4-0/` | To be replaced by ours |
| **Phase 9 inference subtotal** | | **≈ 37.48 GB** | | |
| Training: `ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16` | AI Toolkit example config [S14] | 57.2 GB (repo total as shown on HF; transformer/ alone = 28,577,193,537) | HF cache | Wan LoRA training base |
| Training: `wan22_14b_t2i_torchao_uint4.safetensors` | ostris/accuracy_recovery_adapters | 311,804,032 | HF cache | uint4 accuracy-recovery adapter used by the 24 GB example |
| Training text encoder | loaded by AI Toolkit | **UNVERIFIED** | HF cache | |

### Not provided (Phase 9 Method B)

Mickmumpitz's **Movie Builder** workflow isn't among the six files, so there is nothing to audit yet. It has to be obtained and audited before Phase 9B.

### Download and storage totals

| Scope | Download |
|---|---|
| Phases 2–7 (Krea path, the main production path) | **81.72 GB** (72.83 GB with a shared Qwen3-VL copy) |
| + Phase 8 Ideogram inference | +29.15 GB |
| + Phase 9 Wan inference | +37.48 GB |
| + Phase 9 Wan training base | +57.5 GB (+ unverified TE) |
| Everything | ≈ 206 GB |

Recommended disk on the GPU instance: **≥ 150 GB for Phases 1–7**. That covers the 82 GB of models, about 15 GB for ComfyUI + venv + PyTorch (**estimate**), the dataset, and LoRA checkpoints. A rank-32 Krea LoRA is about 235 MB per checkpoint (**estimate**, half the 469 MB rank-64 Turbo LoRA [S2]), so 12 checkpoints come to about 3 GB. Use **≥ 300 GB** if Wan training is added later.

---

## 4. Discrepancies and how each was resolved

Each item gives the evidence, the official position, and the decision. Under the brief's rule "don't replace models without evidence of an actual problem", the creator's tested setting is kept unless an official source shows it is wrong or a hardware blocker exists. Deviations are logged and then tested.

| # | Workflow | Finding | Evidence | Resolution |
|---|---|---|---|---|
| D1 | Krea | UNET defaults to `krea2_turbo_nvfp4` | The workflow's own note says nvfp4 is for "RTX 50xx / Blackwell" and fp8 is "best for most GPUs". The RTX 6000 Ada is Ada Lovelace with 4th-gen FP8 Tensor Cores and no FP4 [S15]. The official ComfyUI template uses `krea2_turbo_fp8_scaled` [S6][S16] | **Verified blocker → use `krea2_turbo_fp8_scaled`** (13.14 GB). This is the only model swap, done in a working copy. |
| D2 | Krea | VAE loader = `wan_2.1_vae`, while embedded metadata and official docs say `qwen_image_vae` | The official template uses `qwen_image_vae` [S16]. Mickmumpitz's note: "Correct as-is — do not change." The Qwen-Image report says its VAE uses the Wan-2.1-VAE architecture, "freeze its encoder, and exclusively fine-tune the image decoder" [S17]. So the latent space is identical and only the decoder differs. | **Not an error.** Both decode Krea latents. Keep `wan_2.1_vae` (creator's tested choice, and it's needed for Wan anyway). Run a 4-image A/B against `qwen_image_vae` only if fine text/detail looks off. |
| D3 | Krea | Sampler title says "8 steps", widget = **10 steps**, sampler `er_sde`/`simple`, CFG 1, 1920×1080 | Official Turbo: 8 steps, CFG 1, euler/simple, 1024–2048 px [S6][S16]. Model card: 8 steps [S18] | The creator deliberately went past the official settings, and 1920×1080 is within Turbo's supported range. **Keep 10 / er_sde for the first run.** Log it as a deviation and compare with 8 / euler on a fixed seed if quality is poor. |
| D4 | Krea | Text encoder widget = `qwen3vl_4b_fp8_scaled`, but metadata and the note say bf16 is the "current default" | Official template uses fp8_scaled [S16] | **Keep fp8_scaled** (widget value, matches official). The note is stale. |
| D5 | Krea | Prompt contains Mickmumpitz's 3 trigger names and a stray pasted fragment (`…flash photography"Amateur iphone early sunrise in berlin, dark blue sky`) | JSON node #4 | Replace the prompt in the working copy for Phase 2. The original stays untouched. |
| D6 | Krea | LoRA loader references the private `krea\Multiple_realistic_02_000001400` @ 0.96 with a Windows `\` path | JSON node #28 | Bypass for Phase 2 as the brief says. In Phase 7 load ours as `krea/<name>.safetensors`. |
| D7 | Krea | Save prefix `krea_2pass` but only one sampling pass. "Final (enhanced)" = `ImageAddNoise` strength 0.02, seed fixed 0 | Graph trace | Cosmetic. Keep it, and note it adds fixed-seed grain to every output. |
| D8 | Tagger | Default preset = `10 - Ideogram 4` (JSON output). A Krea preset exists: `12 - Krea 2` | `CCC_PromptStudio` source lists 12 presets incl. "12 - Krea 2" [S12] | For Krea training select **"12 - Krea 2"**. Its built-in instruction already matches the brief: 1–2 sentences, variable attributes only, trigger carries identity. |
| D9 | Tagger | Note says VLM `Qwen3-VL-4B-Instruct-FP8`. Node is set to **`Qwen3-VL-4B-Instruct` + `None (FP16)`** | Node #14 widgets. AILab registry has both repos [S19] | Keep the node setting (FP16 fits easily in 48 GB, about 6 GB per the AILab registry). The note is stale. |
| D10 | Tagger | Saves with extension **`.json`**. The note says `.txt`. AI Toolkit's default `caption_ext` is `txt` | Node #103 `file_extension = ".json"`, promoted to the subgraph widget. AI Toolkit `jobConfig.ts` L11 | For Krea: set the subgraph's `file_extension` to `.txt` in the working copy, or set `caption_ext: json` in AI Toolkit. **Recommend `.txt`.** Then verify on disk that every image has exactly one matching `.txt`. |
| D11 | Tagger | Trigger word comes from the PrimitiveString "Set Lora Trigger Word (not relevant for ideogram tagging)", which is **empty**. The PromptStudio widget `ohwx_subject` is overridden by that link | Graph trace: #19 → Set_Lora_Trigger → #77 input | Must set our trigger in node #19, or `{trigger}` resolves to an empty string. |
| D12 | Tagger | The Ideogram preset text hard-codes 3 example characters (`M4le_M0del_01`, `Berl1n_Model_v01`, `Em1l1_05`) with descriptions, and its JSON example names `Ma3hwaKang`, `MagnusSt3rn` | Node #77 widget 12 | Krea preset has no names, so no change for Phase 5. For Phase 8, replace the names with our trigger. |
| D13 | Tagger, Tag Review | Output filename is built by `CR Text Replace`: remove the dataset path, then `"png"`, then `\`, then all `.` characters. That logic is Windows-specific | Subgraph nodes #2, #8 | **Risk on Linux.** The leading `/` won't be stripped, `.jpg` files become `namejpg`, and any `png`/`.` inside names is deleted. Mitigation: dataset images must be `.png` with no dots or "png" in the stem. Check this with a CPU dry-run in Phase 1 before any VLM run. |
| D14 | Tag Review | Saves `.json` and overwrites in place on **every** run, even with no edits | Node note #18 + node #9 | Back up the folder first, as the brief says. Only needed for Ideogram (Phase 8). |
| D15 | Tagger, Tag Review | Paths hardcoded to `D:\comfy\…\output\CCC\Multiple_Realistic_02` and `C:\path\to\your\images`. `CCC_TextBatchLoader` has the placeholder `Pfad_zu_deinen_Texten` | Nodes #17, #4, #7, #6, #5 | Set Linux paths in working copies. WAS only writes inside whitelisted dirs (`isAllowedFilepath`) [S13], so keep the dataset under `ComfyUI/output/`. |
| D16 | CCC | `STYLE` prompt default = **"A bavarian woman, pixar 3d animation, rendered in octane, stylized cg"** | Node #547 | This conflicts with photorealism and with the guide's "never state a gender" rule. **Must be replaced** (or cleared) in the working copy. This is an input change, not a method change. |
| D17 | CCC | `NAME (CHARACTER)` = `Al1n4_02` (guide says `MyCharacter`). `LoadImage` points to a missing file `ChatGPT Image Jul 6, 2026, 06_08_48 PM.png` | Nodes #2905, #535 | Set our name and load our approved master image. |
| D18 | CCC | All 24 scene subgraphs run **20 steps, euler, `BasicGuider` + `FluxGuidance 4`** on `flux-2-klein-9b-fp8`, which is the **4-step distilled** model | BFL model card: "step-distilled to 4 inference steps", example `steps=4, guidance=1.0` [S20]. Official ComfyUI 9B-distilled edit template: `Flux2Scheduler` 4 steps, `CFGGuider 1` [S16] | Creator's tested setting, and RunComfy documents the same 20-step run [S21]. **Keep for the pilot** (brief: "run the original workflow"). The cost is about 5× the official step count. If pilot results show over-cooking or plastic skin, a 4-step A/B is the first lever. Flagged, not changed. |
| D19 | CCC | Group titles don't match their prompts: `LOW-ANGLE` = lying on a couch, `FLYING-LAVA` = leaning on a car at night, `PARK-SMOKE` = bench with a sandwich, `COFFEE` = hands-only close-up. `FLYING` is fantasy. `BACK-VIEW` has a leftover "(character specific: no chain visible)". `BEACH` = swimwear | Prompt dump per group (§5) | **Pilot gap: there is no real low-angle scene and no three-quarter view.** Adding those means editing or duplicating groups. The guide explicitly allows this ("edit… duplicate a group"), but it is still a change, so it goes to you for approval before Phase 3. |
| D20 | CCC | The subgraph is named "Image Edit (Flux.2 Dev)" but runs Klein 9B. The preview is titled "For Face Upscale", but the Simple version has no face upscaler | JSON | Cosmetic leftovers, no action. |
| D21 | Ideogram | Note says "load the **same LoRA in both** rows". The JSON loads two **different checkpoints** (step 2000 @ 0.5 on the conditional model, step 1250 @ 0.2 on the unconditional model) | Nodes #248/#249 + graph trace | The note's own follow-up line confirms the two-checkpoint setup. Use the same pattern with our checkpoints in Phase 8. |
| D22 | Ideogram | Sampler preset = **Quality (48 steps, μ 0, σ 1.5)** | Official template: Default 20 steps, μ 0.5, σ 1.75 [S16] | Creator's choice. Keep. |
| D23 | Ideogram | Text encoder / VAE links differ between notes (Comfy-Org/Ideogram-4) and metadata (Comfy-Org/Qwen3-VL, flux2-dev) | Same filename. Qwen3-VL TE bytes identical in both repos. `flux2-vae` differs by 2,264 bytes (336,211,292 vs 336,213,556) [S8][S4] | Equivalent. Use one copy and verify SHA-256 after download. |
| D24 | Wan | Loaders use `fp8_scaled`, notes link **fp16** (28.58 GB each) | Official ComfyUI Wan 2.2 docs and template use fp8_scaled [S22][S16] | **Use fp8_scaled** (14.29 GB each). It matches both the loaders and the official docs. |
| D25 | Wan | KSampler split differs from the official template. High: add_noise on, steps 0→3 of 8, **return_with_leftover_noise = disable**. Low: **add_noise = enable**, 3→end. `res_2s`/`beta57`, CFG 1, no `ModelSamplingSD3` | Official template: high return_leftover **enable**, low add_noise **disable**, euler/simple, shift 5 [S16] | Creator's tested setup. Keep for the first test. Log it as a deviation and A/B against the official split if videos look noisy or washed-out. |
| D26 | Wan | The same character LoRA file `Multiple_Characters_Wan_000002500` is loaded in **both** high and low loaders | AI Toolkit's Wan 2.2 trainer saves **separate** `_high_noise` / `_low_noise` files by default (`split_multistage_loras = True`, `wan22_14b_model.py` L408–420) | **UNVERIFIED** how he produced one combined file. For ours, load `*_high_noise` in #136 and `*_low_noise` in #135. Confirm in Phase 9. |
| D27 | Wan | Requires RES4LYF (sampler/scheduler + Film Grain), which isn't in the notes | Node #140 `cnr_id`; RES4LYF source defines `res_2s`, `beta57` | Add to the Phase 9 install. |
| D28 | Wan | Windows subfolder paths (`wan\…`, `wan\CCC4-0\…`) and a stale `D:\…AnimateDiff_00139.mp4` preview | JSON | Use forward-slash subfolders on Linux. The preview path is harmless. |
| D29 | All | The example prompts describe 3 specific people with Mickmumpitz's trigger names. His LoRAs are **multi-character** (`Multiple_Realistic_02`, `Multiple_Characters_Wan`) | Prompts + filenames | Our LoRAs are single-character, so prompts will be ours. No identity from his examples is reused. |

---

## 5. CCC 4.01 scene coverage vs the Phase 3 pilot

| Pilot requirement | Existing group(s) | Covered? |
|---|---|---|
| Front | CLOSE-FRONT, T-POSE (A-pose) | ✓ |
| Three-quarter | — | ✗ **missing** |
| Side | SIDE-WALK, CLOSE-PROFILE | ✓ |
| Rear | BACK-VIEW, CANYON (back view) | ✓ |
| High angle | HIGH-ANGLE (also surprised), BED (high-angle close-up) | ✓ |
| Low angle | "LOW-ANGLE" is actually a couch scene | ✗ **missing** |
| Happy / angry | CLOSE-SMILE / CLOSE-ANGRY | ✓ |
| Sitting / standing | OFFICE, PARK-SMOKE, BEACH, DECKCHAIR / T-POSE, SKY-LOOKUP | ✓ |
| Different clothing | one shared CLOTHES prompt (empty by default). BED and BEACH override it | partial |
| Indoor / outdoor | OFFICE, BED, NIGHTCLUB / FOREST, CANYON, BEACH, PARK | ✓ |

Sampling inside every scene: Flux2Scheduler 20 steps, euler, FluxGuidance 4, fixed seeds. Resolution comes from the ResolutionSelector (1:1, ×1). Up to 4 reference latents per scene. IdentityGuidance (0.3, 0.2, 0.8, adaptive). Consistency LoRA 0.35.

---

## 6. RTX 6000 Ada compatibility

| Item | Assessment | Basis |
|---|---|---|
| GPU | Ada Lovelace, 48 GB GDDR6 ECC, 4th-gen Tensor Cores with FP8, 300 W | NVIDIA product page [S15] |
| NVFP4 checkpoints (Krea default, Ideogram/Qwen nvfp4 variants) | **Not suitable.** FP4 Tensor Core support is a Blackwell feature (workflow note: "nvfp4 — RTX 50xx / Blackwell"). NVIDIA lists no FP4 for this card | [S15], Krea workflow note |
| FP8 (`*_fp8_scaled`, `fp8mixed`, klein fp8) | Supported natively | [S15] |
| Krea 2 Turbo fp8 (13.1 GB) + TE fp8 (5.2 GB) | Fits with large headroom (**estimate**, not measured) | file sizes |
| Klein 9B fp8 + Qwen3 8B fp8 + 4 ref latents | BFL: 9B "fits in ~29GB VRAM… RTX 4090 and above" (bf16 pipeline). fp8 needs less | [S20] |
| Wan 2.2 14B ×2 fp8 (14.3 GB each) | ComfyUI loads one expert at a time. Wan-AI's "80 GB" figure is for the bf16 reference code, not ComfyUI fp8 | [S23] |
| Krea 2 Raw LoRA training | AI Toolkit defaults: quantize + quantize_te (qfloat8), low_vram on. The creator trained on a 96 GB RTX PRO 6000 with low_vram **off** in ≈ 80 min [S32]. On 48 GB, peak memory and time must be **measured**, not assumed (§7.5) | `ui.tsx` krea2 card, [S32] |
| Wan 2.2 LoRA training | The example is built for 24 GB (uint4 + ARA). 48 GB allows qfloat8 (**estimate**) | [S14] |

---

## 7. LoRA training settings: creator-verified vs official defaults

### 7.1 Source status

- **Verified (owner-supplied transcript, CCC 4.0 tutorial 11:30–20:00, received 2026-12-18).** The owner obtained the transcript, and these facts come from it. The video itself still can't be reached from the build sandbox, so they are recorded as owner-verified [S32].
- The free post [S1] has no training settings. The Advanced [S25] and Beta [S26] posts are Patreon-locked.

### 7.2 Creator's verified settings (from transcript [S32])

| Item | Creator (verified) |
|---|---|
| Trainer | Ostris AI Toolkit |
| Architecture / base | Krea 2 **Raw** (LoRA later used on Turbo) |
| Training steps | **3000** |
| Samples during training | every **250** steps |
| Caption format | **TXT** |
| Rank, single character | Kept the **default** after considering 16. **Exact value UNVERIFIED**. The current AI Toolkit default is 32 (§7.3) |
| Rank, multiple characters | **64** |
| GPU | **RTX PRO 6000** (Blackwell, 96 GB GDDR7 [S33]) |
| Low VRAM mode | **Disabled** on his GPU |
| Training time | ≈ **80 min** on RTX PRO 6000. **Don't assume the same on RTX 6000 Ada.** Measure in Phase 6 |
| Checkpoint selection | Evaluate checkpoints **between 1250 and 2000**. Don't take the final one automatically |
| Demonstrated result | Successful generations from the **1500-step** checkpoint |
| Prompts | **Simple** prompts for training samples, **detailed** prompts in production |
| Multi-character datasets | Include both **individual** and **interacting** photos of the characters |

Consistency with the workflow files: the shipped Krea workflow loads `Multiple_realistic_02_000001400` (step 1400, inside his 1250–2000 window). That LoRA is multi-character, which implies rank 64 per the transcript. Ideogram uses 1250 + 2000 and Wan uses 2500, from separate trainings.

### 7.3 Official AI Toolkit defaults (source code @ `012d09f`, 2026-12-15 [S14])

These fill every value the transcript doesn't cover. They are **official defaults, not the creator's settings**.

| Parameter | Official default | Source in AI Toolkit | Creator? |
|---|---|---|---|
| Model / arch | `krea/Krea-2-Raw`, `krea2` | `ui.tsx` krea2 card | ✓ same |
| Network | `lora` | `jobConfig.ts` | ✓ (LoRA) |
| Rank / alpha | **32 / 32** | `jobConfig.ts` `linear`, `linear_alpha` | single: "default", value unverified. multi: 64 (alpha unverified) |
| Learning rate | **1e-4** | `jobConfig.ts` `lr` | not stated |
| Optimizer | **adamw8bit**, weight_decay 1e-4 | `jobConfig.ts` | not stated |
| Batch size | **1** (grad. accumulation 1) | `jobConfig.ts` | not stated |
| Resolutions | **[512, 768, 1024]** | `defaultDatasetConfig` | not stated |
| Steps | **3000** | `jobConfig.ts` | ✓ 3000 |
| Save every | **250** | `jobConfig.ts` `save.save_every` | not stated (see note) |
| Checkpoints kept | **4** (`max_step_saves_to_keep`). Older ones are deleted | `jobConfig.ts` | must be raised to keep 1250–2000 |
| Sample every | **250**, 1024², 30 steps, guidance 4 | `defaultSamples.ts` | ✓ 250 |
| Caption ext / dropout | `txt` / 0.05 | `defaultDatasetConfig` | ✓ TXT |
| Quantization | transformer + text encoder `qfloat8` | `jobConfig.ts` + krea2 card | not stated |
| Low VRAM | **true** for krea2 | krea2 card | ✗ creator **disabled** it |
| Timestep type | `linear` for krea2 | krea2 card | not stated |
| Noise scheduler / dtype | `flowmatch` / bf16 | `jobConfig.ts` | not stated |
| Gradient checkpointing | true | `jobConfig.ts` | not stated |

**Note on save frequency.** With the default `save_every: 250` there is no step-1400 checkpoint, yet the creator's workflow loads one. So his save interval was something other than 250, a divisor of 1400 (inference, unverified). The transcript also mentions a 1500-step checkpoint. That fits 250 but not every divisor of 1400 (e.g. 100 or 50 fit both). **Proposal for Phase 6 (needs approval):** `save_every: 100`, `max_step_saves_to_keep: 30`, so every checkpoint from 100 to 3000 is kept and 1250–2000 can be compared at 100-step resolution.

### 7.4 Proposed Phase 6 baseline (for approval in Phase 6, not now)

Creator-verified values wherever they exist, official defaults everywhere else: Krea 2 Raw, LoRA rank 32 / alpha 32 (official default, matches "kept default" but **unverified**), LR 1e-4, adamw8bit, batch 1, [512, 768, 1024], **3000 steps**, samples every 250 with simple prompts, `.txt` captions, dropout 0.05, qfloat8 quantization, `low_vram` decided by measured peak memory on 48 GB, checkpoints saved densely and all kept, and evaluation focused on 1250–2000.

### 7.5 RTX PRO 6000 vs RTX 6000 Ada

| | RTX PRO 6000 (creator) | RTX 6000 Ada (ours) |
|---|---|---|
| Architecture | Blackwell, 5th-gen Tensor Cores, FP4 [S33] | Ada Lovelace, 4th-gen Tensor Cores, FP8 [S15] |
| Memory | 96 GB GDDR7, 1792 GB/s [S33] | 48 GB GDDR6 ECC [S15] |

With identical settings (same model, data, steps, precision), training quality should be equivalent. Results are not bit-identical across GPUs, but should be statistically the same. The differences are **speed** (his ≈ 80 min is not a valid estimate for us) and **memory headroom** (his `low_vram: false` may not fit in 48 GB). `low_vram` changes speed, not results. Quality would change only if 48 GB forced different numerics, such as heavier quantization, lower resolution or a different batch. Not expected for Krea 2 Raw because qfloat8 is already the default. **To be confirmed by measured peak VRAM in Phase 6.**

---

## 8. Licences (affects "social-media-ready" and film output)

| Model | Licence | Commercial use |
|---|---|---|
| FLUX.2 [klein] 9B (CCC) | FLUX Non-Commercial License [S20] | **Not permitted** under this licence. Inference "must" use NSFW/protected-content filters |
| Krea 2 Raw/Turbo | Krea 2 Community License [S27] | Free only below USD 1 M trailing annual revenue. Derivatives (our LoRA) must carry "Krea" in the model name if distributed |
| Ideogram 4 | Ideogram 4 Non-Commercial [S28] | **Not permitted** |
| Wan 2.2 | Apache 2.0 [S23] | Permitted |
| Instareal | Instara Fair Use License | Outputs OK commercially. Don't resell or host the LoRA |
| Lenovo UltraReal | not stated on Civitai | **UNVERIFIED** |
| ComfyUI-Flux2Klein-Enhancer (CCC node) | PolyForm Noncommercial 1.0.0 | **Not permitted** commercially |

The training dataset is generated with FLUX.2 klein 9B, which is non-commercial. Before any commercial release, the effect of that licence on the dataset and the LoRAs trained from it needs legal review. **This is not legal advice.**

---

## 9. Items that need your decision before Phase 1

1. **Repo visibility.** The repo is public. Under the storage rule, previews of the character, captions and Mickmumpitz's original workflows would be published. His workflows are free downloads, but I found no redistribution licence. Recommend private.
2. **CCC pilot gaps (D19).** Approve adding or retargeting groups for a true **three-quarter** view and a true **low-angle** shot, and replacing the STYLE prompt (D16).
3. **Steps baseline:** resolved. The creator used 3000 (transcript), which matches the AI Toolkit default. Checkpoint saving and retention go to you in Phase 6 (§7.3).
4. **Licences (§8).** Acknowledge the non-commercial terms for Klein 9B and Ideogram 4.
5. **Phase 1 downloads.** Phase 1 itself downloads only code (ComfyUI, nodes). The first weights (18.64 GB for Phase 2) come after Phase 1 is validated.
