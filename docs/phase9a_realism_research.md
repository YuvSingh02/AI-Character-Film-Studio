# Phase 9A — Photographic realism: research and benchmark proposal (2026-12-24)

Research and offline preparation only: no GPU rented, nothing downloaded, generated or trained.
F05 checkpoint 1000 (`Z3lv4F05_krea2_v1_000001000.safetensors`, sha `9ba5854f…`) stays unchanged.
Machine-readable plan: `configs/phase9a_benchmark_plan.json`. Source list: see "Sources" at the end.

## 0. The reference account
- **Not analysed:** the Instagram page could not be read, because instagram.com blocks automated fetching (robots). It is a real person's account, so I also did not try to profile it another way.
- **Working assumption:** the benchmark targets the generic look the brief names — candid, contemporary smartphone photography of a lifestyle creator.
- **Owner's next step:** describe the traits you want, or add 3–5 reference photos you have the right to use. These would be used for look only (light, colour, framing), never for a person's likeness.

## 1. Audit of what we run today

### Mick's original `260713_MICKMUMPITZ_KREA-2-IMG_1-0.json`
**Graph:** UNETLoader → LoraLoaderModelOnly (character LoRA 0.96) → KSampler → VAEDecode → **ImageAddNoise 0.02** → SaveImage ("krea_2pass").

**Settings:**
- KSampler: 10 steps, CFG 1, er_sde / simple, denoise 1.
- Latent: EmptyLatentImage **1920×1080 (2.07 MP)**.
- Text encoder: qwen3vl_4b_fp8_scaled (type krea2).
- VAE: wan_2.1_vae; his note says "correct as-is, do not change".
- Negative: ConditioningZeroOut.
- Diffusion model: the default is **krea2_turbo_nvfp4**. His note says fp8_scaled is "best for most GPUs", nvfp4 is for "RTX 50xx / Blackwell", and bf16 is for high VRAM.

**His example prompt** ends with *"Harsh close flash, blown-out highlights, red-eye, exhausted grins, candid. Amateur iphone flash photography"*. His photographic look therefore comes from camera-language prompting plus a light film-grain noise pass, not from a style LoRA.

**Not verified:** I found no public statement from Mick recommending a specific smartphone LoRA for Krea 2. His Patreon and video tutorial are not readable here. If you know which LoRA he named, tell me and I'll add it to arm D.

### Our working copy (Phases 7A–8B)
Same graph. The changes are:
- fp8_scaled instead of nvfp4 (the 7D card was a 5060 Ti and the 8B card an RTX 6000 Ada);
- LoRA = F05 checkpoint 1000;
- prompt;
- latent 896×1152 (1.03 MP, Phase 7D) or 864×1536 (1.33 MP, Phase 8B);
- fixed seed;
- save prefix.

ImageAddNoise 0.02 is kept.

**Deviations from the official ComfyUI Krea 2 Turbo template, which are also Mick's choices:**
- 10 steps instead of the 8 Turbo was distilled for;
- wan_2.1_vae instead of qwen_image_vae. Qwen-Image's VAE is a fine-tune of the Wan VAE; one maintainer calls them "99 % identical", while community users report small sharpness and black-level differences.

### Phase 7D results (68 images, 38 shots)
- Identity: 59/60 pass.
- Realism REVIEW items were almost all **readable text and logos** (signs, awnings, phone logos) and **weak flash** where flash was asked for.
- 1 FAIL for impossible reflections.
- **No measured skin-texture problem is recorded.** "Realism" in 7D was judged at about half size, so the 100 % crop judgement in this phase is new.

## 2. Findings by research question

### 2.1 Proven Krea 2 Turbo photoreal workflows
- **Official guidance:** Turbo is distilled for **8 steps with guidance off**; the reference code uses `--steps 8 --cfg 0.0 --mu 1.15`. In ComfyUI, CFG 1.0 is the equivalent.
- **Two-pass "HiRes-fix" recipes** are the most common published upgrade:
  - pass 1 sets composition at about 1 MP;
  - then a latent upscale of ×1.5–1.9;
  - pass 2 at **denoise ≈ 0.35–0.5** adds texture.

  Published examples:
  - 7 steps er_sde/simple at 640×960 → bislerp ×1.9 → 9 steps euler, starting at step 4, output 1216×1824, with a colour match back to pass-1 tones;
  - a 1.5× latent upscale with a second 8-step pass at denoise 0.5.

  The recurring rule in these guides: every later pass runs at a *lower* denoise, otherwise the composition is re-rolled.
- **Other published options:**
  - **Raw-draft → Turbo-finish:** Raw 30 steps at CFG 4, then Turbo at denoise 0.42.
  - **KreaPhoton:** custom photoreal sampling nodes.

  Both add new custom code, so they are lower priority under "avoid unnecessary reconstruction".

### 2.2 Amateur smartphone photography LoRAs for Krea 2
All are Krea 2 LoRAs trained on Krea 2 **Raw**, which is the officially supported path: train on Raw, run on Turbo. Our F05 LoRA was trained the same way.

| LoRA | File / size | Strength (author) | Licence | Notes |
|---|---|---|---|---|
| Elusarca Smartphone Photography **Slider** (HF `reverentelusarca/…`, Civitai 2796343) | `krea-smartphone-photo-slider.safetensors`, **27.3 MB** | 1.0–2.0, preferred 1.5 | krea-2-community-license | A concept slider (reinforces what Krea already knows). **Oversaturates**: the author adds a Color Correct node (saturation −15 to −20), and uses a 2-pass ClownShark sampler of their own |
| Krea-2-Realism-LoRA (gokaygokay; mirror bonticario) | `krea2_realism_lora.safetensors` (size to read before download) | ~1.0, or 0.7–0.8 subtle | krea-2-community-license | No trigger; plain sentences, no "photorealistic/8k" words; 8 steps, CFG 0; 1024–1536 short side |
| RunningHub Candid Snapshot Realism | `krea2-s3lfie-r3alism-9.safetensors`, **448 MiB** | 1.0–1.25 | Upstream author's (not named) — **risk** | Trigger `r3alism`; author recommends Raw for best grain |
| RawSnap [Krea2] (Civitai 2999833) | 111.98 MB | 2 | Civitai permissions (to check) | Flash, night, sensor grain, no trigger |
| Aesthetic Amateur Photo Krea V4 (Civitai 689192) | `Krea_Amateur_V4.safetensors`, 218 MB | n/a (page not readable) | Civitai permissions (to check) | "Sharper details, brighter colours, casual look" |
| Casual Snapshot Realism V2 / Realistic Snapshot (Civitai) | — | — | to check | Flagged NSFW on the hosting page → **excluded** |

**Shortlist for arm D:** Elusarca slider (smallest, same licence as the base model) and Krea-2-Realism-LoRA (same licence, no trigger). Keep RawSnap as a reserve if the owner accepts its Civitai terms.

**Risk:** every style LoRA also pulls faces toward its training data. Identity must be scored at each strength.

### 2.3 Native resolution and aspect ratio
- **Official buckets:** Krea's products use 8 aspect ratios at a "1K" anchor: 1:1, 4:3, 3:2, 16:9, 2.35:1, 4:5, 2:3, 9:16. The verticals are 4:5, 2:3 and 9:16; there is no 3:4.
- **Range:** community docs describe Turbo as **1K–2K output**, with an i2i workflow capping input at 2 MP as "Krea 2's 2K limit".
- **Controlled test (Krea 2 Turbo FP8, 60 images, 1.05–4.19 MP, no LoRA):**
  - more detail at 4 MP is visible only at **100 % crops**;
  - **no consistent quality or anatomy gain** with resolution, and the **seed mattered more than resolution**;
  - time about 2× for 4× pixels;
  - the author's own (unbenchmarked) advice: about 1 MP for exploration, about 2 MP as the practical setting for serious portraits.
- **Conclusion:** higher resolution is not assumed to help. Arm C tests it against B at a fixed seed.
- **Our history:** we ran *below* Mick's own 2.07 MP default (1.03 and 1.33 MP).
- **Instagram:** displays 4:5 (feed) and 9:16 (Reels and Stories), so arm C uses Krea's 4:5 and 9:16 buckets at about 2 MP.

### 2.4 Skin, eyes, hair and fabric
- **Prompt side:** community LoRA authors recommend camera-roll language ("amateur digital snapshot, candid, smartphone capture, high ISO noise, direct on-camera flash") plus physical detail ("visible pores, visible vellus hair"). The realism LoRAs say the opposite about "photorealistic / 8k / DSLR" tokens: drop them.
- **Our 8B quality paragraph** contains "hyperrealistic", which goes against that advice. Arm B tests removing it.
- **Known Krea artefact:** "liquid skin" and small skin blobs on large skin areas, which one 4K workflow claims to reduce with SeedVR2 + Real-PLKSR. Judge at 100 % crops.
- **VAE:** sharper community VAEs exist (Qwen-Image "Sharp"; a "real" VAE merge). One report says the merge crushes blacks. These are untested third-party weights, so they are optional arm V only.

### 2.5 Identity-preserving 2K/4K upscaling
- **SeedVR2** (ByteDance Seed): a one-step diffusion restoration model, **Apache-2.0**, with official ComfyUI support. Comfy-Org repack sizes:
  - 3B: fp16 6.78 GB, fp8 3.39 GB, int8 3.46 GB;
  - 7B: fp16 16.5 GB, fp8 8.24 GB, int8 8.33 GB;
  - **7B "sharp"**: fp16 16.5 GB, fp8 8.24 GB.

  Official templates exist for "Image Upscale: SeedVR2 3B/7B Int8". Several published Krea 2 workflows end with SeedVR2 to 2K/4K.
- **Two-pass Krea refine** (section 2.1) is the other route. One practitioner reports character LoRA + 2K generation + SeedVR2 as their proven combination, and worries that a 2-pass upscale during generation can hurt likeness.
- **Avoid:** NVIDIA PiD on Krea portraits. A reproducible report shows it invents skin specks and ages faces.

### 2.6 Expressions, candid poses and lighting
- Krea 2 is trained to read mood, lighting and texture adjectives, and community guides describe its strong camera-setting understanding.
- **Best practice:** describe one concrete action ("mid-laugh while pushing hair back"), a real light source ("window light from the left", "on-camera flash"), a camera position ("phone held at arm's length, slightly below eye level") and an imperfection ("slightly tilted horizon, soft focus on the background").
- **Our 7D weak spot:** "weak flash". Name the flash as the *main* light, with its visible effects (hard shadow behind, bright skin highlights, dark background).

### 2.7 NVFP4 vs our FP8
**Quality — no advantage:**

| Format | Size | LPIPS vs BF16 (lower is better) | DINO vs BF16 (higher is better) |
|---|---|---|---|
| BF16 | 24.48 GiB | 0 | 1 |
| INT8 ConvRot | 12.57 GiB | 0.042 | 0.984 |
| MXFP8 | 12.60 GiB | 0.071 | 0.979 |
| FP8 scaled (ours) | 12.24 GiB | 0.094 | 0.971 |
| **NVFP4** | **7.15 GiB** | **0.205** | **0.935** |

- These are from a 150-image matched benchmark. NVFP4 softens fine texture and lets faces drift at 100 %. A separate same-seed test ranks bf16 ≈ FP8 > NVFP4-AWQ > NVFP4.
- **Speed:** NVFP4 needs Blackwell FP4 tensor cores; on Ada it falls back to dequantized execution. One Comfy-Org discussion reports only about 15 % faster than FP8 on a 5090, because some layers stay unquantized for quality.
- **Recommendation: stay on FP8**, or test **INT8 ConvRot** (closer to BF16 than FP8 in that benchmark, and faster on the 4060 Ti tested) or **BF16** (fits easily on 48 GB) in an optional precision arm. NVFP4 only matters if we go back to a 16 GB Blackwell card for speed.

## 3. Proposed controlled benchmark (not run)

**Fixed for every arm:**
- F05 checkpoint 1000 at 0.96;
- the same 8 shots × 3 seeds (24 images per arm);
- Mick's graph and the ImageAddNoise 0.02 pass;
- the same editor-queue path as 7D and 8B;
- no ControlNet, face swap or extra identity model.

**Change one variable per arm, cumulatively.**

| Arm | Change vs previous | Images |
|---|---|---|
| **A** current | 7D/8B settings: 10 steps er_sde/simple, ~1.3 MP, FP8, our prompts | 24 |
| A8 (control) | Official 8 steps instead of 10, everything else = A | 24 |
| **B** prompts | Camera-roll language, concrete action, real light source; drop "hyperrealistic/8k/CGI" tokens; resolution = A | 24 |
| **C** resolution | B at ≈2 MP in Krea buckets (4:5 → 1264×1580, 9:16 → 1072×1904; multiples of 16) | 24 |
| **D** photo LoRA | Best of B/C + one style LoRA. Screening: Elusarca 1.0 / 1.5 (+ Color Correct, sat −15) and Realism 0.7 / 1.0 on 8 shots × 1 seed, then the top 2 on 3 seeds | 32 + 48 |
| **E** refine/upscale | Best of B–D, then E1 Krea 2-pass (latent ×1.5, denoise 0.40) vs E2 SeedVR2 7B (sharp) to 2160 px short side vs E3 E1+E2 | 72 |
| (V, Q optional) | qwen_image_vae vs wan_2.1_vae; BF16 / INT8 ConvRot vs FP8 | 24 each |

**The 8 shots:**
1. close portrait, window light;
2. half-body café, candid laugh;
3. full-body street, daylight;
4. mirror selfie;
5. night on-camera flash;
6. outdoor golden hour;
7. indoor lamp-lit evening;
8. poolside two-piece (continuity with 8B).

They reuse 7D/8B wording where it worked.

**Scoring (blind):** arms are shuffled and the file names hidden. The owner, plus my by-eye review, scores each image 1–5 on:
- identity vs the F05 master;
- skin at 100 % crop;
- eyes;
- hair;
- fabric;
- lighting realism;
- "looks like a phone photo";
- anatomy (hands and feet);
- artefacts (text, logos, liquid skin, duplicates).

**Aids, not verdicts:** high-frequency energy in face crops; colour statistics (to catch the oversaturation the slider is known for); time and peak VRAM per image.

**Rule:** an arm wins only if it beats the previous one on realism **without** an identity drop. Higher resolution, a LoRA or upscaling are adopted only on that evidence.

## 4. Models, sizes, GPU and cost (if approved)

| Item | Size | Needed for |
|---|---|---|
| Krea 2 Turbo FP8 + Qwen3-VL TE + wan_2.1_vae + F05 ckpt 1000 | 18.6 GB (already pinned) | all arms |
| Elusarca slider | 27.3 MB | D |
| Krea-2-Realism-LoRA | ~0.1–0.5 GB (to read) | D |
| SeedVR2 7B sharp fp16 (or fp8 8.24 GB) | 16.5 GB | E |
| *(optional)* qwen_image_vae | ~0.25 GB | V |
| *(optional)* Krea 2 Turbo INT8 ConvRot / BF16 | 13.5 / 26.3 GB | Q |

**Total download:** core ≈ 35 GB; with the options, up to ≈ 75 GB.

**GPU:**
- **RTX 6000 Ada 48 GB** (as in 8B) runs everything, including SeedVR2 7B fp16 and BF16 Krea.
- A **16 GB card** can run A–D with FP8, and E only with SeedVR2 3B or 7B fp8 and small batches.

**Estimated time on the 6000 Ada:** measured 14.1 s at 1.33 MP; ≈ 25 s at 2 MP; ≈ 40 s for a 2-pass refine; SeedVR2 7B to 2160 px ≈ 30–60 s (to be measured).
- About **250 images ≈ 1.6–2 GPU-h**, plus about 0.7 h of restore and downloads → **≈ 2.5–3 h of instance time**.
- Cost = your hourly rate × ≈ 3 h (rate not recorded).

## 5. Risks
- **Identity drift** from style LoRAs and refinement passes, scored per arm. Keep the LoRA strength grid small; stop an arm whose identity falls.
- **Oversaturation** (Elusarca) needs a Color Correct node, which is a new node after VAEDecode and a deviation from Mick.
- **SeedVR2 hallucination:** it can invent pores, specks or text. Compare at 100 % crops against the source.
- **Higher resolution:** possible duplication or odd anatomy, which the test above did not find but did not rule out for tall 9:16 full-body frames.
- **Licences:** R1 is still open (FLUX.2 Klein dataset). Krea 2 Community Licence for Krea and its LoRAs; Apache-2.0 for SeedVR2; Civitai LoRAs have per-model permissions that must be read before download. Everything stays private.
- **Third-party custom nodes** (SeedVR2 node pack, ClownShark/RES4LYF already pinned, optional colour match): pin by commit as with every other pack.

## 6. What I recommend running first (if approved)
**A, A8, B and C** (96 images, ≈ 30 GPU-min, no new downloads). Then D and E only if B or C shows a gain. This keeps cost low and tests the cheapest changes — prompts and the official step count — before adding any model.

## Sources (read 2026-12-24)
- Mick's original workflow (repo): `workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json`
- Krea 2 Turbo model card: https://huggingface.co/krea/Krea-2-Turbo
- ComfyUI Krea 2 docs: https://docs.comfy.org/tutorials/image/krea/krea-2
- Comfy-Org Krea 2 files: https://huggingface.co/Comfy-Org/Krea-2/tree/main/diffusion_models
- Comfy workflow page (8 steps, qwen_image_vae): https://comfy.org/workflows/11657ed32877-11657ed32877/
- Krea aspect ratios: https://docs.krea.ai/user-guide/features/krea-2
- Resolution test 1–4 MP: https://civitai.com/articles/32602/krea-2-turbo-resolution-test-1mp-vs-4mp-on-12gb-vram
- Format benchmark summary: https://www.instasd.com/post/krea-2-turbo-checkpoint-formats-vram-guide (original: https://civitai.com/articles/32519, data https://huggingface.co/datasets/Merserk/Krea-2-Turbo-Checkpoint-Format-Benchmark)
- FP8 vs NVFP4 same-seed: https://huggingface.co/sakamakismile/Krea-2-Turbo-FP8 · NVFP4 speed note: https://huggingface.co/Comfy-Org/Krea-2/discussions/6
- Elusarca slider: https://huggingface.co/reverentelusarca/elusarcas-krea2-smartphone-photography-lora · https://civitai.com/models/2796343
- Krea-2-Realism-LoRA: https://huggingface.co/bonticario/Krea-2-Realism-LoRA (mirror of gokaygokay)
- Candid Snapshot Realism: https://huggingface.co/RunningHubAI/rh-candid-snapshot-realism-lora
- RawSnap: https://civitai.com/models/2999833/rawsnap-krea2 · Amateur Photo V4: https://civitai.com/models/689192/aesthetic-amateur-photo · Realistic Snapshot: https://civitai.com/models/2268008
- Two-pass refine examples: https://civarchive.com/models/2982673/krea-2-two-pass-refine-workflow-no-upscaler · https://civitai.com/models/2997230 · https://civitai.com/models/2750419 · https://civitai.com/models/2753689
- SeedVR2: https://docs.comfy.org/tutorials/utility/seedvr2 · files https://huggingface.co/Comfy-Org/SeedVR2/tree/main/diffusion_models
- Krea 2 workflows with SeedVR2: https://civitai.com/models/2950713 · https://prompthero.com/ai-models/moody-krea2-4k-hd-workflow-2797073-download/moody-krea2-4k-hd-workflow-v10 · https://agihunt.info/en/p/1a1d3bb9798d991e14091aa3f27
- VAE notes: https://huggingface.co/nvidia/PiD/discussions/2 · https://civarchive.com/models/2729562 · PiD artefacts: https://huggingface.co/nvidia/PiD/discussions/12
- Prompting: https://civitai.com/ecosystems/krea2 · https://www.krea.ai/blog/explorative-prompting-krea-2
- Reference account (not readable, robots): https://www.instagram.com/camiihhddzzz/
