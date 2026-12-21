# AI Character & Film Studio

A reproducible pipeline for realistic, identity-consistent AI characters and cinematic video. It is built on the six ComfyUI workflows Mickmumpitz published with Consistent Character Creator 4.0, plus LoRA training with Ostris AI Toolkit.

**Current phase:** Phase 0 approved 2026-12-21. Phase 1 is **prepared** ([runbook](docs/phase1-runbook.md)), and its CPU dry-run passed with 0 missing nodes in all six workflows. No GPU has been rented, no model weights downloaded, nothing generated or trained.

| Doc | What's in it |
|---|---|
| [docs/dependency-audit.md](docs/dependency-audit.md) | Phase 0 findings: nodes, models, exact sizes, 29 discrepancies and how each is resolved, GPU compatibility, training settings, licences |
| [docs/implementation-plan.md](docs/implementation-plan.md) | Phases 0–10, validation gates, storage policy (git vs Hugging Face) |
| [docs/sources.md](docs/sources.md) | Every source cited as `[S#]` |
| [docs/progress.md](docs/progress.md) | Phase-by-phase log |
| [docs/cost-tracking.md](docs/cost-tracking.md) | GPU hours, downloads, cost per accepted image |

## Pipeline

```
Krea 2 (FP8, no LoRA) ──► 12 candidates ──► owner picks one
        │
CCC 4.01 Simple (FLUX.2 klein 9B) ──► pilot ──► full multi-view dataset ──► ~60 approved
        │
Dataset Tagger 1.5 ("12 - Krea 2" preset) ──► .txt captions
        │
AI Toolkit: LoRA on Krea 2 Raw ──► applied to Krea 2 Turbo @ 0.96 ──► ≥ 30-prompt test
        │
(optional) Ideogram 4 LoRA      Wan 2.2 T2V LoRA  vs  image-to-video from Krea stills
```

## Rules

- `workflows/original/` is read-only and checked by `scripts/validation/verify_originals.sh` (SHA-256). All edits go to `workflows/working/`.
- No GPU use, downloads or training without approval. No result is reported without execution evidence.
- Small files live in git. Weights, full-res datasets and all full-res outputs live in private Hugging Face repos, indexed from git manifests. Nothing over 100 MiB goes in git, and LFS isn't used.
- No credentials in the repo (`.gitignore` blocks common secret files).

## Layout

```
docs/            plan, audit, sources, progress, costs; docs/audit/ = per-node JSON dumps
workflows/       original/ (untouched + SHA256SUMS), working/ (our edited copies)
scripts/         setup/ generation/ validation/ training/
configs/         training + environment configs
character/       candidates/, approved/ (previews + metadata; full-res on HF)
dataset/         previews/, manifests/, captions/
benchmarks/      evaluation tables
results/         images/, videos/ (previews; full-res on HF)
```
