# Implementation Plan

Each phase ends with a validation gate and a GitHub update ([progress.md](progress.md)). The next phase starts only after the owner approves. GPU work, model downloads and training each need explicit approval.

## Storage policy (owner rule, 2026-12-18)

Everything is kept, split by size and type:

| Goes to **GitHub** (this repo) | Goes to **Hugging Face** (private repos) |
|---|---|
| Workflows (originals + working copies), scripts, configs, docs | Model weights we create (LoRA checkpoints, every saved step) |
| Dataset manifests (CSV/JSON), captions (`.txt`/`.json`) | Full-resolution dataset images (training set) |
| Downscaled previews and contact sheets (JPEG, ≤ ~1 MB each) | All generated full-res images and videos (candidates, pilots, benchmarks, results) |
| Benchmark tables, logs, cost records | AI Toolkit training configs + logs copied next to each LoRA |

Limits that drive this split:
- GitHub blocks any file **over 100 MiB**, warns over 50 MiB, and recommends repos stay under 1 GB (under 5 GB strongly recommended) [S31]. Git LFS has a small free quota, so **we do not use LFS**.
- `.gitignore` blocks `*.safetensors`, `*.ckpt`, `*.pt`, `*.pth`, `*.gguf`, `*.bin`, `*.mp4`/`*.mov`/`*.webm`, full-res image folders (`**/fullres/`), `models/`, `output/`, and secrets (`.env`, `*token*`).
- Planned HF repos (private, created in Phase 1 after you approve): `<hf-user>/acfs-dataset` (dataset type), `<hf-user>/acfs-loras` (model type), `<hf-user>/acfs-results` (dataset type). Names are proposals.
- Every file on HF is referenced from git by path + SHA-256 in the relevant manifest, so git stays the index of everything.

Note: the GitHub repo is currently **public**. Under this policy, previews of the character, captions and Mickmumpitz's original workflow JSONs would be public. A private repo is recommended.

## Phases

| Phase | Goal | Main inputs | Gate (evidence required) | New downloads |
|---|---|---|---|---|
| 0 | CPU audit | 6 JSONs, docs | [dependency-audit.md](dependency-audit.md) approved | none |
| 1 | Environment ([runbook](phase1-runbook.md), CPU dry-run passed) | RTX 6000 Ada 48 GB, driver ≥ 580 | Versions + commit hashes recorded. All six workflows load with **zero missing nodes** (screenshot + log). Originals' SHA-256 unchanged. CPU dry-run of the tagger filename logic (D13) | code only (ComfyUI, nodes, PyTorch) |
| 2 | 12 character candidates | Krea 2 working copy: fp8 UNET (D1), character LoRA bypassed (D6), new prompts | 12 images + prompt/seed/settings JSON each. **Owner picks one.** | 18.64 GB |
| 3 | CCC pilot → full dataset | Approved master image. CCC working copy with STYLE/NAME/image set (D16, D17) | Pilot covering the brief's list. Owner review before full run | 18.77 GB |
| 4 | Select ~60 images | CCC output | Manifest (prompt, seed, angle, expression, outfit, framing, status). Face-similarity scores + manual review. **Owner approval** | small (face-embedding model, TBD + approval) |
| 5 | Captions | Tagger preset "12 - Krea 2", trigger set (D8, D11), `.txt` output (D10) | Exactly one `.txt` per image, backed up, spot-checked | 8.89 GB |
| 6 | Train Krea LoRA | AI Toolkit, Krea 2 Raw. **Approved:** 3000 steps, save every 100, keep all 30, samples every 250 | Full config approved first. Evaluate 1250–2000 (creator) | 35.42 GB (26.54 GB if the VLM copy is shared) |
| 7 | Consistency test | Original Krea workflow + our LoRA @ 0.96 | ≥ 30 unseen prompts scored. Acceptance rate (target ≥ 70%), time, cost/image | none |
| 8 | Ideogram (optional) | Only if Krea fails composition | Separate LoRA, multi-character tests | 29.15 GB + training base (TBD) |
| 9 | Video A/B | Wan T2V + LoRA vs I2V from Krea stills | Same scenes, scored side by side | 37.48 GB + 57.5 GB training base. Movie Builder workflow to obtain |
| 10 | Production | Approved methods | Reproducible install doc, QC gates kept | — |

## Working-copy changes already identified (not yet made)

Planned for `workflows/working/` in the phase where they're needed, each with a diff in the progress log:

- **Krea (Phase 2):** UNET → `krea2_turbo_fp8_scaled` (D1). Bypass node #28 (D6). Replace the prompt (D5). Keep VAE, steps, sampler as set by the creator (D2, D3).
- **CCC (Phase 3):** load our master image, set NAME, replace or clear STYLE (D16, D17). Add three-quarter and low-angle groups (D19, **approved 2026-12-21**). STYLE → photorealism (**approved**).
- **Tagger (Phase 5):** preset "12 - Krea 2", trigger word in node #19, `file_extension` `.txt`, Linux paths (D8, D10, D11, D15).
- **Wan (Phase 9):** our high/low LoRA files (D26), forward-slash paths (D28).
