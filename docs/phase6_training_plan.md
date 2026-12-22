# Phase 6 — Krea 2 Raw character LoRA with Ostris AI Toolkit · plan, 2026-12-22

**Status: PLAN ONLY.** Nothing has been downloaded, installed or trained. Needs owner approval.

**Pre-checks done on 2026-12-22 (no downloads):**
- Krea-2-Raw: your HF token has access (`auth_check` OK). Revision `6b0ece7`; `raw.safetensors` is 26,283,332,608 B.
- Qwen-Image `vae/` at `75e0b4b`: 253,807,696 B.
- Box: 251 GB RAM, 180 GB free disk, Node v26.15.1, so no Node install is needed.
- **Training copy built:** 31 pairs, ds1_23 excluded, all hashes verified. The manifest on the box and in the repo are identical.

Tags used throughout:
- **[MICK]** confirmed in Mick's CCC 4.0 tutorial transcript [S32] (dependency-audit §7.2).
- **[UI]** official AI Toolkit default: the UI default job or the "Krea 2 (raw)" card at `5686b55` [S38].
- **[OURS]** our choice or estimate, not measured.

## 1. Training data
- Source: Dataset V1, 32 PNG + 32 reviewed TXT. The original stays untouched.
- Training copy: **31 pairs** in `/workspace/acfs-env/aitk-data/dataset_v1_train/`. **ds1_23 (beach) is excluded** because of skin-texture artifacts.
- Built by `scripts/dataset/make_train_copy.py`, which:
  - checks every source against `SHA256SUMS` / `SHA256SUMS.captions`;
  - copies byte-exact, then checks the copy;
  - writes `datasets/dataset_v1_train/MANIFEST.json` in the repo;
  - refuses to write into a non-empty folder.
- Every caption contains `Z3lv4F05` exactly once (checked), so AI Toolkit prepends nothing [S34 `prompt_utils.py` `inject_trigger_into_prompt`].

## 2. Parameters (`configs/phase6_krea2_lora.yaml`)

| Setting | Value | Source |
|---|---|---|
| Trainer | Ostris AI Toolkit, pinned `5686b55` (2026-12-21) | [MICK] tool; pin [OURS] |
| Base | `krea/Krea-2-Raw` (13 B params, gated, Krea 2 Community License) [S39]. The LoRA is later used on Turbo | [MICK] |
| Network | LoRA, rank 32 / alpha 32. Conv is disabled for krea2 | [UI]. Mick "kept the default" for one character, but the value isn't stated |
| Steps | 3000 | [MICK] = [UI] |
| LR / optimizer | 1e-4, adamw8bit, weight decay 1e-4 | [UI] |
| Batch / grad. accumulation | 1 / 1 | [UI] |
| Resolutions | 512, 768, 1024 buckets | [UI] |
| Scheduler / timesteps | flowmatch / **linear** (krea2 card; the general default is sigmoid) | [UI] |
| Precision / quantization | bf16; transformer + text encoder qfloat8 | [UI] |
| Gradient checkpointing | on | [UI] |
| Low VRAM | **off** first; turn it on only if we run out of memory | Mick ran off on 96 GB [MICK]; the krea2 card default is on [UI]; trying off first is [OURS] |
| Captions | `.txt`, dropout 0.05 | TXT [MICK]; dropout [UI] |
| Text encoder | the local Qwen3-VL-4B copy (same repo, hash-verified in Phase 5) via `model_kwargs.text_encoder_path` (krea2.py L234) | [OURS]. Saves 8.89 GB |
| Samples | every 250 steps, 1024², 30 steps, guidance 4, seed 42 walk | 250 [MICK]; rest [UI] |
| Sample prompts | 7 simple prompts, including 1 without the trigger to check whether the LoRA leaks into other people | "simple" [MICK]; text [OURS] |
| LoRA format | keys use the ComfyUI prefix (krea2.py L732), so it should load directly in Mick's Krea 2 workflow | [UI] code; **tested on the first checkpoint** |

Note: AI Toolkit's YAML defaults (`run.py`) differ from the UI defaults. For example `save_every` is 1000 in YAML and 250 in the UI. The YAML therefore writes out every UI value explicitly.

## 3. Checkpoint strategy (owner decision 2026-12-22)
- **Save every 250 steps and keep all 12 checkpoints** (250, 500, …, 3000): `save_every: 250` [UI], `max_step_saves_to_keep: 12` [OURS].
  - The UI default keeps only the last 4, which would delete the 1250–2000 window Mick says to evaluate [MICK].
  - Mick's window is covered at 1250, 1500, 1750 and 2000. A 1400-step file like his shipped LoRA is not produced. That is accepted.
- Disk: about 12 × 0.22 GB ≈ 2.7 GB (estimate; one public Krea 2 LoRA is 223 MB [S41]).
- Training is run as Mick does, by **creating the job in the AI Toolkit UI**.
  - The UI runs on localhost on the box, driven by Playwright like the ComfyUI editor, with `AI_TOOLKIT_AUTH` set. No public port is opened.
  - The UI's exported job config is saved and diffed against our YAML before starting.
- Smoke test: at step 250, load the first checkpoint in a working copy of Mick's Krea 2 IMG workflow to confirm ComfyUI reads it. If it doesn't, stop and report.
- After training:
  - **Pass 1:** the 12 eval prompts + leak check at checkpoints 1000, 1250, 1500, 1750, 2000 and 2500, seed 101, on Krea 2 Turbo in Mick's Krea 2 IMG workflow. Only the LoRA loader and the prompt change; Turbo models are already installed.
  - **Pass 2:** the top 2 checkpoints with seed 202.
  - Strict identity and realism audit as in Phase 3. You choose the checkpoint.
- Backup: every checkpoint, the samples, the logs and the job config go to the private HF repo with a re-download hash check.

## 4. Evaluation prompts (`configs/phase6_eval_prompts.json`)
- **Missing emotions:** angry (E01), sad with tears (E02), fear (E03), disgust (E04).
- **Low angles:** low full body (L01), worm's-eye (L02).
- **Action:** running (R01), jumping (R02).
- **Outfits:** suit (O01), winter (O02), evening gown (O03), one-piece swimsuit (O04).
- **Leak check:** a blonde woman with no trigger. She must not turn into Z3lv4F05.

Pass criteria for each image:
- identity matches F05;
- the prompted emotion, angle, action and outfit are followed, not the training-set white tee;
- realistic skin, hands and anatomy;
- no leak.

## 5. Downloads (none done, all need approval)

| Item | Size | Status |
|---|---|---|
| `krea/Krea-2-Raw` `raw.safetensors` | 26,283,332,608 B (`6b0ece7`, API-checked today) | gated; **your token already has access** [S39] |
| Qwen/Qwen-Image `vae/` | 253,807,696 B (`75e0b4b`) | public |
| Qwen3-VL-4B text encoder | 0 (reuse) | already on the box |
| AI Toolkit code + Python packages (torch 2.13.0 cu130 per README [S38], diffusers @ pinned commit, transformers 5.5.3, …) | **≈ 6–10 GB, estimate** | separate venv; ComfyUI is left untouched |
| UI npm build (Node v26 is already installed; the UI needs > 20 [S38]) | **≈ 0.3–1 GB, estimate** | |
| **Total** | **≈ 26.5 GB models + ≈ 7–11 GB software** | disk ≈ 180 GB free → fine |

## 6. VRAM [OURS estimate, to be measured]
- Card: RTX PRO 5000 Blackwell, 48 GB GDDR7 (47.3 GiB seen), 1,344 GB/s, 14,080 CUDA cores [S40].
- Estimated peak with low VRAM off ≈ **25–35 GB**. This is arithmetic, not measured:
  - 13 B transformer in qfloat8 ≈ 13 GB;
  - text encoder in qfloat8 ≈ 4–5 GB;
  - rank-32 LoRA + 8-bit optimizer < 1 GB;
  - activations at 1024 px with gradient checkpointing: several GB.
- It should fit in 48 GB. If it runs out of memory: turn on Low VRAM (the official default), then Layer Offloading. Resolution, rank and steps are not changed without asking you.
- System RAM: 251 GB, plenty for loading and quantizing the 26 GB bf16 checkpoint.
- Peak VRAM will be logged with `nvidia-smi` every 10 s.

## 7. Time and cost [OURS estimate]
- Mick: about 80 min on an RTX PRO 6000 (24,064 cores, 1,792 GB/s, low VRAM off) [MICK][S33]. Ours has 0.59× the cores and 0.75× the bandwidth.
- Estimated training time (3000 steps + samples every 250): **≈ 1 h 50 – 2 h 30**.
  - If Low VRAM must be on: slower, by an unmeasured amount.
  - Timing will be measured over the first 100 steps and reported.

| Item | Estimate |
|---|---|
| Install + downloads + first model load/quantize | 0.5–0.75 h |
| Training 3000 steps | 1.8–2.5 h |
| Smoke test + checkpoint eval (78 + 26 Turbo images) + audit | 0.5–0.75 h |
| **GPU-instance time** | **≈ 2.8–4 h → ≈ $1.90–2.70** at $0.677/h |
| Low VRAM fallback (if needed) | up to ≈ +1 h → total ≈ $3.40 |

Vast bandwidth and storage charges are not included (unverified on this host).

## 8. Licence check (dataset made with FLUX.2 [klein] 9B)
See `docs/audit/licence_flux2_klein_training.md`. In short: allowed for non-commercial work, not for commercial use without a BFL commercial licence. There is one open ambiguity. **Not legal advice.**

## 9. Order after approval (stops at each ⛔)
1. ✅ Pre-checks done (above).
2. Install AI Toolkit `5686b55` in its own venv, plus Node/UI. Record versions.
3. ✅ Training copy built and verified.
4. Download Raw + VAE with hash checks.
5. Create the job in the UI and diff it against the YAML. ⛔ Stop if anything differs.
6. Train. Log VRAM and timing. Smoke test at step 250.
7. Back up, evaluate, audit. ⛔ You choose the checkpoint. No Phase 7 until you approve.

## Sources
- [S32] Mick CCC 4.0 transcript (owner-supplied).
- [S33] NVIDIA RTX PRO 6000 page.
- [S38] github.com/ostris/ai-toolkit @ `5686b55`: `README.md`, `ui/src/app/jobs/new/jobConfig.ts`, `ui/src/helpers/defaultSamples.ts`, `extensions_built_in/diffusion_models/ui.tsx` L2813, `extensions_built_in/diffusion_models/krea2/krea2.py` L99–100, L234, L263, L732, `toolkit/prompt_utils.py`.
- [S39] huggingface.co/krea/Krea-2-Raw: gated, Krea 2 Community License, 13 B, "train LoRAs … and directly use them on Krea 2 Turbo".
- [S40] NVIDIA RTX PRO 5000 Blackwell page (48 GB GDDR7, 1,344 GB/s) and Puget Systems spec sheet (14,080 CUDA cores).
- [S41] Community, secondary, used only as a sanity check:
  - RunComfy AI Toolkit Krea 2 guide (Raw base, qfloat8 + Low VRAM, linear, 32/32, 1e-4, 2000–3000 steps);
  - huggingface.co/artokun/nic0le-krea2 (Krea 2 Raw character LoRA, same 32/32, 3000 steps, adamw8bit);
  - huggingface.co/krea/Krea-2-Turbo discussion 10 (223 MB LoRA).
