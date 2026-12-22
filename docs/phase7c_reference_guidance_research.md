# Phase 7C research — reference-guided generation with the F05 LoRA (2026-12-23)

Research only. **Nothing has been downloaded, generated or installed.** The working pipeline (Mick's Krea 2 IMG + LoRA 1000) is unchanged.

## Why Phase 7B fell short (evidence: `benchmarks/phase7b/qc/*`)
- Identity vs F05: 2/12 PASS. Reference match: 2/12 PASS. Both: 1/12 (gym B).
- Text alone cannot carry a lean angle, a selfie point of view, or continuity between shots (ref 01 → 02).

## Facts checked
- Krea 2 is a 12.9B single-stream DiT, with Qwen3-VL-4B text encoder and Qwen-Image VAE. Turbo is an 8-step distilled model. **There is no official ControlNet**; all control adapters are community releases.
- The official ComfyUI page has a T2I workflow and a *style* reference workflow only. The style workflow uses an INT8 model plus `krea2_style_reference` LoRA, and influences style, mood and direction, not pose. There is no official img2img or edit workflow.
- Our box's `qwen3vl_4b_fp8_scaled.safetensors` (5.24 GB) **contains 315 vision tensors**, so image-conditioned nodes do not need a new text encoder (verified on the box, read-only).
- Box: RTX 5070 Ti 16,303 MiB, 31 GB RAM. 7A/7B peak was 15.9 GB with ComfyUI dynamic loading, at 12.1 s/image.

## Options

| # | Approach | New files (size) | New code | Identity risk | Matches ref | Status |
|---|---|---|---|---|---|---|
| A | **Native img2img** (LoadImage → VAEEncode → KSampler denoise < 1) | none | none (core nodes; adds nodes to a working copy) | **High**: carries the reference person's face and body unless denoise is high, which then loses the pose | composition, colours | always available |
| B | **OpenPose ControlNet-LoRA** `thedeoxen/Krea-2-pose-controlnet` + LoRA 1000 | 228,587,504 B LoRA (HF API) + DWPose preprocessor models (size not verified) | `ostris/comfyui-krea2-ostris-edit` (MIT), `comfyui_controlnet_aux` | **Low**: a skeleton has no face or body shape | pose, framing | Turbo, Apache-2.0; strength 0.8–1.0, ~10 steps, CFG 1 |
| C | **Depth Control-LoRA** `Patil/Krea-2-depth-controlnet` + LoRA 1000 | 862 MB LoRA + Depth-Anything-V2 (size not verified) | `facok/comfyui-krea2-controlnet` | Medium: depth carries the reference body silhouette | camera, composition, perspective | trained on Raw, works on Turbo; Krea 2 licence |
| D | **Identity reference** (`yijunwang2/krea2-reid`, or `cocktailpeanut/krea2-identity-edit`) using the **F05 master** as the reference | reid size not stated; identity-edit r64 0.46 GB / r128 0.91 GB | Ostris edit nodes / `comfyui-krea2edit` | reduces drift; untested with our LoRA | none by itself | community, unofficial |

## Recommendation (needs owner approval)
1. **B first.** It keeps the face out of the guidance completely.
2. **C** only for refs where the camera matters (04 selfie) or where B fails, at scale ~0.6 to limit body-shape transfer.
3. **D** only if identity still drifts.
4. **A** is not recommended for these photos, because it reproduces the reference person.

Every option adds nodes to a working copy of Mick's graph. The original stays untouched, but this is a graph change and needs approval. Stacking a control LoRA with LoRA 1000 is **untested** by any source found.

## Estimated cost (price of instance 67376661 not recorded → in box time)

| | Download | Setup | Generation | Box time |
|---|---|---|---|---|
| B pilot (6 refs × 2 seeds × strengths 0.8/1.0 = 24 img) | ~0.6 GB (est.) ≈ 1 min | ~20 min install + editor checks | ~24 × 15–25 s (est., +control tokens) ≈ 6–10 min | **≈ 0.5 h** |
| C add-on (12 img) | ~2.2 GB (est.) ≈ 3 min | ~10 min | ≈ 4 min | ≈ 0.3 h |

VRAM: our run already sits at 15.9/16.3 GB, so extra control or reference tokens will push into offload. Expect slower runs, not OOM, because dynamic loading handled 7A/7B. This is not verified.

## Risks
- Licence R1 (FLUX.2 Klein-generated dataset) remains open. Krea 2 community-licence terms apply to community adapters.
- The references are a real person's social-media photos, kept private. Close recreation for monetized posts can raise copyright and likeness questions (not legal advice). Pose skeletons transfer the least.

## Sources
- ComfyUI Krea 2 tutorial: https://docs.comfy.org/tutorials/image/krea/krea-2
- Krea 2 OSS in ComfyUI: https://blog.comfy.org/p/krea-2-open-source-models-are-now
- Pose ControlNet-LoRA: https://huggingface.co/thedeoxen/Krea-2-pose-controlnet
- Depth Control-LoRA: https://huggingface.co/Patil/Krea-2-depth-controlnet · ComfyUI node: https://github.com/facok/comfyui-krea2-controlnet
- Ostris edit nodes: https://github.com/ostris/comfyui-krea2-ostris-edit · https://huggingface.co/ostris/Krea2OstrisEdit
- Identity: https://huggingface.co/yijunwang2/krea2-reid · https://huggingface.co/cocktailpeanut/krea2-identity-edit
- Experimental pose branch (not for production): https://huggingface.co/SceneWorks/krea2-pose-controlnet-beta
