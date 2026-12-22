# Sources

Every important technical decision cites one of these. Hugging Face pages were read through the HF file-tree API (exact byte sizes) between 2026-09 and 2026-12. The retrieval date of each cached copy is in the Phase 0 log. Code sources were cloned at the commits shown on 2026-12-18.

## Creator (Mickmumpitz)

- **[S1]** Free post: "[NEW VIDEO + FREE WORKFLOWS] The Consistent Character Creator 4.0 is here!" (2026-07-17). https://mickmumpitz.ai/posts/new-video-free-4-164075060. Attachments = the six workflows. Required models. CLIP type flux2. Consistency LoRA 0.35. No training settings.
- **[S24]** X announcement: "I also show you how to train Loras for Krea2, Ideogram 4 and Wan 2.2 … AI Toolkit by @ostrisai". https://x.com/mickmumpitz/status/2078114594447339637 (seen via search result, page blocks automated fetch)
- **[S25]** Advanced post (Patreon-locked): https://mickmumpitz.ai/posts/advanced-example-164082665. Lists `260720_…CCC_4-01_ADV.json`, `260820_…CCC_4-1_ADV.json`
- **[S26]** Krea 2 Identity-Edit beta (Patreon-locked): https://mickmumpitz.ai/posts/beta-workflow-4-165149497
- Post index: https://mickmumpitz.ai/sitemap
- **[S32]** CCC 4.0 tutorial video, training section 11:30–20:00. **Transcript supplied by the project owner on 2026-12-18.** The video itself couldn't be reached from the build sandbox (YouTube blocks automated access). Findings recorded in dependency-audit §7.2.

## Model cards and file trees (official)

- **[S2]** Comfy-Org/Krea-2: https://huggingface.co/Comfy-Org/Krea-2 (diffusion_models, text_encoders, vae, loras). Licence tag krea-2-community-license
- **[S3]** Comfy-Org/Wan_2.2_ComfyUI_Repackaged: https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged. Comfy-Org/Wan_2.1_ComfyUI_repackaged: https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged
- **[S4]** Comfy-Org/flux2-dev (VAE): https://huggingface.co/Comfy-Org/flux2-dev
- **[S5]** black-forest-labs/FLUX.2-klein-9b-fp8: https://huggingface.co/black-forest-labs/FLUX.2-klein-9b-fp8. Comfy-Org/vae-text-encorder-for-flux-klein-9b: https://huggingface.co/Comfy-Org/vae-text-encorder-for-flux-klein-9b
- **[S8]** Comfy-Org/Ideogram-4: https://huggingface.co/Comfy-Org/Ideogram-4. Comfy-Org/Qwen3-VL: https://huggingface.co/Comfy-Org/Qwen3-VL
- **[S9]** dx8152/Flux2-Klein-9B-Consistency: https://huggingface.co/dx8152/Flux2-Klein-9B-Consistency
- **[S10]** Kijai/WanVideo_comfy: https://huggingface.co/Kijai/WanVideo_comfy. Instara/instareal-wan-2.2: https://huggingface.co/Instara/instareal-wan-2.2. kennydaglish/Wan22Loras: https://huggingface.co/kennydaglish/Wan22Loras
- **[S11]** Qwen/Qwen3-VL-4B-Instruct: https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct. krea/Krea-2-Raw: https://huggingface.co/krea/Krea-2-Raw. Qwen/Qwen-Image: https://huggingface.co/Qwen/Qwen-Image. ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16: https://huggingface.co/ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16. ostris/accuracy_recovery_adapters
- **[S18]** krea/Krea-2-Turbo model card (8 steps, guidance 0, gated, Krea 2 Community License): https://huggingface.co/krea/Krea-2-Turbo
- **[S30]** krea/Krea-2-Raw model card: "training LoRAs on Raw and applying them directly to Krea 2 Turbo". Raw examples 52 steps, CFG 3.5
- **[S20]** black-forest-labs/FLUX.2-klein-9B: "step-distilled to 4 inference steps", example steps 4 / guidance 1.0, ~29 GB VRAM, FLUX Non-Commercial License: https://huggingface.co/black-forest-labs/FLUX.2-klein-9B
- **[S23]** Wan-AI/Wan2.2-T2V-A14B (Apache 2.0, 480P/720P, 80 GB single-GPU for reference code): https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B
- **[S28]** ideogram-ai/ideogram-4-fp8 (Ideogram 4 Non-Commercial, gated): https://huggingface.co/ideogram-ai/ideogram-4-fp8
- **[S29]** Civitai, Lenovo UltraReal (Danrisi, v1.0 Wan, 292.63 MB, trigger l3n0v0): https://civitai.com/models/1662740?modelVersionId=2066914. Instareal (Instara Fair Use License): https://civitai.com/models/1877171/instareal-wan-22
- **[S27]** Krea 2 Community License: https://krea.ai/krea-2-licensing

## ComfyUI official docs and templates

- **[S6]** Comfy blog, Krea 2 in ComfyUI ("uses the Qwen Image VAE", Turbo 8-step distilled, RAW for LoRA training, ComfyUI ≥ 0.26.0): https://blog.comfy.org/p/krea-2-open-source-models-are-now. Docs: https://docs.comfy.org/tutorials/image/krea/krea-2 (fp8 recommended, Turbo 8 steps CFG 1, RAW 52 steps CFG 3.5, Turbo 1024–2048 px)
- **[S7]** Docs, FLUX.2 klein: https://docs.comfy.org/zh/tutorials/flux/flux-2-klein
- **[S22]** Docs, Wan 2.2: https://docs.comfy.org/tutorials/video/wan/wan2_2 (14B T2V uses fp8_scaled high/low + umt5 fp8 + wan_2.1_vae)
- **[S16]** Comfy-Org/workflow_templates (`main`, 2026-12-18): `image_krea2_turbo_t2i.json`, `image_flux2_klein_image_edit_9b_distilled.json`, `image_ideogram4_t2i.json`, `video_wan2_2_14B_t2v.json`. https://github.com/Comfy-Org/workflow_templates/tree/main/templates

## Papers and hardware

- **[S17]** Qwen-Image Technical Report, arXiv 2508.02324: "we adopt the architecture of Wan-2.1-VAE, freeze its encoder, and exclusively fine-tune the image decoder". https://arxiv.org/abs/2508.02324
- **[S33]** NVIDIA RTX PRO 6000 product page (Blackwell, 96 GB GDDR7 ECC, 1792 GB/s, 5th-gen Tensor Cores with FP4): https://www.nvidia.com/en-us/products/workstations/professional-desktop-gpus/rtx-pro-6000/
- **[S15]** NVIDIA RTX 6000 Ada Generation product page (48 GB GDDR6 ECC, Ada Lovelace, 4th-gen Tensor Cores with FP8, 300 W): https://www.nvidia.com/en-gb/products/workstations/rtx-6000/

## Code (cloned 2026-12-18 for static reading only, never executed)

- **[S12]** Custom node packs (HEAD at clone time): ComfyUI-Mickmumpitz-Nodes `f96c4f8` (`nodes/consistent_character_creator/dataset_creation.py`: PromptStudio presets incl. "12 - Krea 2", ImageBatchLoader, BBoxConverter). ComfyUI-KJNodes `01cec8f`. ComfyUI-Easy-Use `f552f40`. ComfyUI-Impact-Pack `cefd6ec`. ComfyUI-AutoCropFaces `b2139db`. ComfyUI-QwenVL `1b67b44`. Comfyroll `d78b780`. Custom-Scripts `609f3af`. rgthree-comfy `274be26`. RES4LYF `0dd475a`. VideoHelperSuite `079c7ab`. ComfyUI `c6350a8`. ComfyUI-Manager `f8e395a` (custom-node-list.json, extension-node-map.json used to map node types to packs). ComfyUI-Flux2Klein-Enhancer: https://github.com/capitan01R/ComfyUI-Flux2Klein-Enhancer (clone refused in sandbox, to verify in Phase 1).
- **[S13]** WAS Node Suite: HEAD `7368857` (`nodes/io/text_save.py`, new sandboxed API) vs workflow pin `44de705` (2026-06-04, `WAS_Node_Suite.py` `WAS_Text_Save`, `isAllowedFilepath` whitelist). https://github.com/WASasquatch/was-node-suite-comfyui
- **[S14]** Ostris AI Toolkit `012d09f` (2026-12-15): `ui/src/app/jobs/new/jobConfig.ts` (default job), `extensions_built_in/diffusion_models/ui.tsx` (krea2, ideogram4, wan22 cards), `extensions_built_in/diffusion_models/krea2/krea2.py`, `extensions_built_in/diffusion_models/wan22/wan22_14b_model.py`, `config/examples/train_lora_wan22_14b_24gb.yaml`. https://github.com/ostris/ai-toolkit
- **[S19]** AILab ComfyUI-QwenVL `hf_models.json` @ `fcd1ada` (model registry, VRAM estimates). `py/AILab_QwenVL.py` (download path `models/LLM/…`)

## Platform

- **[S31]** GitHub Docs, "About large files on GitHub": warning above 50 MiB, block above 100 MiB, browser upload 25 MiB, repo ideally < 1 GB, < 5 GB strongly recommended. https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github

## Phase 1 preparation

- **[S34]** Flux2Klein-Enhancer status (2026-12-21): `gh api search/repositories q=user:capitan01R` returns 422 "the listed users and repositories cannot be searched either because the resources do not exist…". Forks with commit `7b8176a` and tree `9a0238ad57594aaee69e4b28924906f3c16a6bb8`: https://github.com/jonstreeter/ComfyUI-Flux2Klein-Enhancer, https://github.com/tom-m-2020/ComfyUI-Flux2Klein-Enhancer, https://github.com/AabhasTech/ComfyUI-Flux2Klein-Enhancer. Registry listing: https://comfy.icu/extension/capitan01R__ComfyUI-Flux2Klein-Enhancer
- **[S35]** ComfyUI v0.28.2 `README.md` and `requirements.txt` (frontend 1.45.21, Python 3.13, cu130 wheels). PyPI release dates for torch/torchvision/torchaudio: https://pypi.org/project/torch/#history

## Third-party (context only, not used for decisions)

- **[S21]** RunComfy CCC 4.0 page (20-step Euler, no training settings): https://www.runcomfy.com/comfyui-workflows/consistent-character-creator-4-0-comfyui-flux-2-dataset

> **Note 2026-12-21:** Hugging Face now redirects `Comfy-Org/Wan_2.2_ComfyUI_Repackaged` to `Comfy-Org/Wan-2.2` (HTTP 307 on both the API and `resolve/` URLs). Same owner and file paths, so every link above that uses the old name still resolves; scripts use the new name.
- **[S38]** Ostris AI Toolkit `5686b55` (2026-12-21): README (torch 2.13.0 cu130, Node > 20 for the UI), `ui/src/app/jobs/new/jobConfig.ts`, `ui/src/helpers/defaultSamples.ts`, `extensions_built_in/diffusion_models/ui.tsx` (krea2 card L2813), `extensions_built_in/diffusion_models/krea2/krea2.py` (L99–100 default TE/VAE repos, L234 `text_encoder_path`, L263 `vae_path`, L732 `lora_keys_use_comfy_prefix`). https://github.com/ostris/ai-toolkit
- **[S39]** krea/Krea-2-Raw model card (gated, Krea 2 Community License, 13 B, "train LoRAs on midtrain and directly use them on Krea 2 Turbo"): https://huggingface.co/krea/Krea-2-Raw
- **[S40]** NVIDIA RTX PRO 5000 Blackwell (48 GB GDDR7 ECC, 1,344 GB/s): https://www.nvidia.com/en-us/products/workstations/professional-desktop-gpus/rtx-pro-5000 ; CUDA cores 14,080: https://www.pugetsystems.com/parts/Video-Card/NVIDIA-RTX-PRO-5000-Blackwell-48GB-PCI-E-16223/
- **[S41]** Community, secondary: https://www.runcomfy.com/trainer/ai-toolkit/krea-2-lora-training ; https://huggingface.co/artokun/nic0le-krea2 ; https://huggingface.co/krea/Krea-2-Turbo/discussions/10
