# Phase 8A — Image-to-Video preparation report (awaiting owner approval)

**Status:** the software is restored and the working copies are built and checked in the real editor. **No weights have been downloaded, no video has been generated and nothing has been trained.**
- **Instance:** 67571204, RTX 6000 Ada 48 GB, driver 595.91.07, CUDA 13.2, 96 cores, 1 TB RAM, 239 GB disk (≈ 233 GB free). HF and GitHub are reachable.
- **Not destroyed.** No other GPU was rented.

## 1. What was restored (software only)
`scripts/setup/restore_phase8.sh` installs the pinned stack and nothing else:
- ComfyUI v0.28.2 `306af3a`, Python 3.13, torch 2.13.0+cu130;
- Manager `f8e395a`, KJNodes `bc8e4ce`, rgthree `683836c`, RES4LYF `7750bf7`, VideoHelperSuite `08e8df1`;
- Playwright.

It downloads no image models, training models or WAN weights. Node check: 1409 types. Every node used by both working copies is present (WanImageToVideo, WanVideoNAG, KSamplerAdvanced, Power Lora Loader, Film Grain, VHS_VideoCombine, CreateVideo, SaveVideo, ComfySwitchNode, ComfyMathExpression).

## 2. Workflow audit
**Mick's `260713_MICKMUMPITZ_WAN-2-2-VID_1-0.json` is text-to-video, not image-to-video.** It uses:
- EmptyHunyuanLatentVideo 1280×720×81 and the T2V high/low-noise fp8_scaled experts;
- lightx2v **T2V** cfg-distill rank32 at 0.6;
- Instareal 0.7/0.6, Lenovo 0.7 (low; off on high), Stock Photography 0.45 (low), and his own character LoRA;
- 8 steps res_2s/beta57 split at 3, CFG 1;
- NAG (11/0.25/2.5) on the low-noise model only;
- Film Grain 0.04, then VHS h264 CRF 8 at 16 fps.

He has no I2V workflow, so an I2V copy of his graph has to change the latent source.

**Official I2V workflow:** `workflows/reference/video_wan2_2_14B_i2v.json`.
- It is the template shipped with our pinned ComfyUI (`comfyui_workflow_templates_json` 0.1.9), sha `6eea9b62…`, byte-identical to the PyPI wheel. It was not reconstructed.
- Defaults: WanImageToVideo; I2V high/low experts; ModelSamplingSD3 shift 5; 20 steps, CFG 3.5, split at 10, euler/simple. An optional 4-step lightx2v LoRA switch is off by default.

### Two working copies (both built by `scripts/video/make_wan_8a_workflows.py`; both originals are sha-checked and never edited)

| | **A — official quality** | **B — Mick-style I2V** |
|---|---|---|
| Base | official template | Mick's original |
| Sampling | 20 steps, CFG 3.5, euler/simple, shift 5, split 10 (official) | 8 steps res_2s/beta57, split 3, CFG 1 + NAG (Mick) |
| Speed LoRA | none | lightx2v **I2V** 480p rank32, 0.6 |
| Realism LoRA | none | Instareal high 0.7 / low 0.6 (+ trigger `Instareal`) |
| Post | none (SaveVideo auto) | Film Grain 0.04, VHS h264 CRF 8 |
| Model passes per clip | 40 (20 steps × CFG) | 16 (8 steps × 2-stage sampler) |

**Editor check (`scripts/video/p8_preflight.py`, nothing queued):**
- All 6 copies load in the real editor. graphToPrompt gives 30 nodes (A) and 17 (B).
- No missing node types, no warning toasts, and the start image is accepted.
- The only failures are the 4 model files not yet downloaded. **P8A_PREFLIGHT_OK.**

## 3. Compatibility, from the original sources
| Item | I2V? | Source | Used |
|---|---|---|---|
| Instareal high/low | **Yes**: base listed as Wan2.2-I2V-A14B; trigger `Instareal`; card says 0.8–1.0 | Instara/instareal-wan-2.2 HF card + Instara Fair Use Licence (personal/commercial OK, no resale) | B, at Mick's 0.7/0.6 |
| lightx2v cfg-distill | Mick's file is **T2V**; the I2V counterpart is `lightx2v_I2V_14B_480p_cfg_step_distill_rank32_bf16` | Kijai/WanVideo_comfy | B (I2V version) |
| Lenovo UltraReal | **No**: base Wan 14B T2V; no licence stated | Civitai 1662740 | off |
| Stock Photography LOW | **Unknown**: no model card or licence | kennydaglish/Wan22Loras | off |
| Mick's character LoRA | not our character | — | off |
| Our Krea LoRA (Z3lv4F05 ckpt 1000) | n/a | owner rule | **never loaded in WAN**; only the source photos come from it |
| NAG, Film Grain, CRF 8 | model-agnostic | KJNodes / RES4LYF / VHS | B |

**Caution:** a community report says the lightx2v I2V distill LoRAs tend to cause **slow motion**. A avoids that risk. In B, "slow motion" and "frozen frame" are added to the negative prompt.

## 4. FP16 vs FP8 on 48 GB (estimates, not measured)
- **FP16 experts:** 28.58 GB each. ComfyUI keeps one expert on the GPU at a time and swaps through 1 TB RAM.
  - 720×1280×81 frames is 75.6k latent tokens; activations add about 6–10 GB.
  - **Estimated peak: 38–46 GB.** It fits, but is tight; if not, ComfyUI offloads part of the model (slower, not a failure).
- **FP8_scaled experts:** 14.29 GB each. **Estimated peak: 22–30 GB**, with lots of headroom.
- **Quality:** FP16 is the reference precision. FP8_scaled is what Mick and the official template ship. The loss is usually small, but it exists.
- **Recommendation:** download FP16 only (quality first) and measure the peak on the first clip. Get FP8 (+28.6 GB) only if FP16 runs out of memory.

## 5. Exact downloads (official repos; live size + sha check before and after)
Script: `scripts/setup/fetch_phase8a_models.py`. It defaults to a dry run; `--execute` needs your approval.

| File | Repo | Size |
|---|---|---|
| wan2.2_i2v_high_noise_14B_fp16 | Comfy-Org/Wan_2.2_ComfyUI_Repackaged | 28.58 GB |
| wan2.2_i2v_low_noise_14B_fp16 | same | 28.58 GB |
| umt5_xxl_fp8_e4m3fn_scaled (the TE used by Mick and the template) | Comfy-Org/Wan_2.1_ComfyUI_repackaged | 6.74 GB |
| wan_2.1_vae | Comfy-Org/Wan_2.2_ComfyUI_Repackaged | 0.25 GB |
| *B only:* lightx2v_I2V_14B_480p_cfg_step_distill_rank32_bf16 | Kijai/WanVideo_comfy | 0.37 GB |
| *B only:* Instareal_high / Instareal_low | Instara/instareal-wan-2.2 | 0.61 + 0.61 GB |

**Total: 65.75 GB** (A alone: 64.15 GB). The FP8 alternative is 2 × 14.29 GB.

## 6. Time and cost (estimates)
- **Basis:** the template's own note gives ≈ 536 s for 640×640×81 at 20 steps on a 24 GB 4090D. Our clip has 2.25× the tokens; attention grows faster than linearly, so about 3.5–5×. The RTX 6000 Ada is roughly 4090-class.
- **A:** ≈ 30–45 min per clip. **B:** ≈ 12–18 min per clip. Plus model loading.
- **Download:** ≈ 5–15 min.
- **Proposed run:** pilot P1 with A and B (≈ 0.75–1.1 h), review, then P2 and P3 with the approved variant(s) (≈ 0.5–3 h).
- **Cost:** hourly rate × hours. I don't know your Vast rate. At a typical $0.5–0.9/h, the pilot costs about $0.5–1, and all 6 clips about $1.5–3.5.

## 7. Source photographs (Phase 7D approved, private HF `eval/phase7d_instagram_ckpt1000/images/`, sha matches `approved.sha256`)
| Pilot | Shot | Use | Crop of 896×1152 → 720×1280 | Seed |
|---|---|---|---|---|
| P1_portrait | Post10/10A_s74063 | blink, smile, head turn, breathing | x 0–648 | 81001 |
| P2_lifestyle | Post3/03B_s74018 | beach walk, tracking camera | x 124–772 | 81002 |
| P3_cinematic | Post4/04B_s74025 | meadow, wind in curls, slow arc | x 168–816 | 81003 |

- **Aspect ratio (disagreement with the brief):** the photos are 7:9, not 9:16. To fill a 9:16 frame **without stretching**, each is cropped to full height × 648 px around the subject and scaled uniformly ×1.111 with Lanczos. 72% of the width is kept, and only side background is lost.
- The alternative is padding or outpainting, which would add invented content.
- The crops were checked by eye. Start images and previews: private HF `eval/phase8a_i2v_prep/sources/`.

## 8. Prompts
The full positive prompts are in `configs/phase8a_i2v_pilots.json`. Each one describes:
- the motion (blinks, smile, breathing / steps, weight shift, fabric / wind, hem, expression);
- the camera (near-still handheld / backward tracking / slow forward arc);
- a line saying identity, hair and clothing "stay exactly the same throughout";
- real-time speed, realistic skin and authentic footage.

**Negative = Mick's full negative, verbatim** (the default WAN negative plus his additions), **plus:** face morphing, changing face, different person, identity drift, face distortion, warped eyes, teeth artefacts, melting features, flicker, temporal inconsistency, jitter, background warping or morphing, extra or fused fingers, clothing changing colour or shape, plastic/waxy/airbrushed skin, slow motion, frozen frame, sudden camera cut, text, watermark, subtitles.

## 9. Every deviation from Mick's workflow (copy B; copy A follows the official template instead)
1. EmptyHunyuanLatentVideo is replaced with **WanImageToVideo + LoadImage**. The node JSON is copied from the official template. The size is 720×1280 portrait instead of 1280×720, still with 81 frames.
2. Positive and negative conditioning now pass through WanImageToVideo; NAG still takes the negative from node 4.
3. The T2V experts become **I2V experts at FP16** (Mick: T2V fp8_scaled).
4. lightx2v **T2V** becomes its **I2V** counterpart (same family, rank and strength).
5. His character LoRA is off; Lenovo and Stock Photography are off (not verified for I2V, and no licence).
6. The prompt is ours and has the Instareal trigger. `l3n0v0` is dropped, because Lenovo is off.
7. The negative is Mick's plus the anti-morphing additions.
8. The seed is fixed per pilot.
9. Windows paths `wan\…` become `wan/…`. The filename prefix is ours.

**Kept from Mick:** sampler, scheduler, steps, split, CFG, NAG, Instareal strengths, umt5 fp8 TE, VAE, Film Grain, CRF 8, 16 fps.
**Copy A edits only the template's exposed fields:** image, prompt, size, seed, model names, negative, save prefix. The unused 4-step LoRA nodes are bypassed.

## 10. Recommendation
**Pilot P1 with both A and B (FP16), then pick.**
- **A** is the safest for identity and natural real-time motion. It uses the official recipe with no distill LoRA, so there is no slow-motion risk.
- **B** is the closest to Mick's look (Instareal, NAG, grain).

Neither one's quality is proven until we see it. If you want only one copy, I'd start with A.

## Scripts (on GitHub)
- `scripts/setup/restore_phase8.sh` (software)
- `scripts/video/p8_prepare_sources.py`
- `scripts/video/make_wan_8a_workflows.py`
- `scripts/video/p8_preflight.py`
- `scripts/setup/fetch_phase8a_models.py` (dry run by default)
- `scripts/video/run_phase8a.sh pilot|rest [A|B|A,B]` with `scripts/video/run_ui_video.py` (real editor Run button, records VRAM)

**After approval:** `fetch_phase8a_models.py --execute`, then `run_phase8a.sh pilot A,B`, then stop for review.
