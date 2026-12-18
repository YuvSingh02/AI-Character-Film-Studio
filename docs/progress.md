# Progress Log

## Phase 0 — CPU-only workflow audit (2026-12-18) · status: complete, awaiting approval

**Completed work**
- Archived the six original workflows unchanged with SHA-256 checksums (`workflows/original/SHA256SUMS`). Verified OK.
- Parsed all six JSONs, including the 24 CCC subgraphs (623 inner nodes) and the tagger's "LLM CAPTIONING" subgraph. Per-node dumps are in `docs/audit/`, made by `scripts/validation/audit_workflow.py`.
- Mapped every node type to its custom node pack and checked every pinned commit against upstream git (all found except Flux2Klein-Enhancer, which couldn't be cloned from the sandbox).
- Read the relevant custom node source code (Mickmumpitz CCC nodes, WAS text save, QwenVL, AI Toolkit Krea 2 / Wan 2.2 trainers).
- Collected exact byte sizes for every public model from the Hugging Face file-tree API, and compared settings with the official ComfyUI templates and model cards.
- Wrote `docs/dependency-audit.md` (dependency tables, 29 discrepancies with resolutions, GPU compatibility, training settings, licences).

**Actual results**
- Downloads needed: 18.64 GB (Phase 2), 18.77 GB (Phase 3), 8.89 GB (Phase 5), 35.42 GB (Phase 6). Phases 2–7 total 81.72 GB. Everything including Ideogram + Wan ≈ 206 GB.
- One verified hardware blocker: the Krea NVFP4 checkpoint needs Blackwell, so use FP8 on the RTX 6000 Ada (D1).
- Krea VAE question resolved: Qwen-Image VAE = Wan 2.1 VAE encoder (frozen) with a fine-tuned decoder, so the creator's `wan_2.1_vae` is valid (D2).
- Tagger has a dedicated "12 - Krea 2" preset. It writes `.json` by default and must be switched to `.txt` for Krea (D8, D10).
- WAS Node Suite HEAD changed the `Save Text File` API, so it must be pinned to `44de705` (D15, §2).
- Wan workflow silently needs RES4LYF (D27).

**Problems encountered**
- Mickmumpitz's tutorial video couldn't be read (YouTube blocks automated access), and the Advanced/Beta posts are Patreon-locked. The owner later supplied the transcript (see update below). Rank for a single character, LR, optimizer, batch, resolution and save frequency are still not stated by the creator and use official defaults. Checkpoint filenames prove he picked step 1400 (Krea), 1250 + 2000 (Ideogram) and 2500 (Wan).
- Could not clone ComfyUI-Flux2Klein-Enhancer anonymously. Commit `7b8176a` to be verified in Phase 1.
- Repository creation from the agent was blocked. The owner created the repo. It is currently public.

**Update 2026-12-18 (owner-supplied transcript, tutorial 11:30–20:00):** training section verified. AI Toolkit, Krea 2 Raw, 3000 steps, samples every 250, TXT captions, multi-character rank 64, single-character rank = default (value unverified), RTX PRO 6000 with low VRAM off, ≈ 80 min, evaluate checkpoints 1250–2000 (1500 demonstrated), simple sample prompts and detailed production prompts. Audit §7 was rewritten to separate creator-verified values from official AI Toolkit defaults.

**Changes made:** none to any workflow.

**Verified sources:** see `docs/sources.md` [S1]–[S31].

**GPU usage:** 0 h. **Download costs:** 0 GB of model weights (code repos cloned to a scratch sandbox for reading only).

**Next proposed action:** owner reviews `docs/dependency-audit.md` §9 decisions, then Phase 1 (environment setup on RTX 6000 Ada, code only, no weights).
