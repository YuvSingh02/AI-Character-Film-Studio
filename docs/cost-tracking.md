# Cost Tracking

## Spend to date

| Phase | GPU type | GPU hours | GPU cost | Model downloads | Storage | Notes |
|---|---|---|---|---|---|---|
| 0 | none | 0 | $0 | 0 GB | 0 | CPU-only audit |
| 2 | RTX 6000 Ada (Vast.ai) | 0.24 h generation | ≈$0.15 | 18.64 GB | +18.6 GB weights | 24 candidate images (round 1) |
| 2 | RTX 6000 Ada (Vast.ai) | 0.24 h generation | ≈$0.16 | 0 GB | — | 24 candidate images (round 2) |
| 3 | RTX 6000 Ada (Vast.ai) | 0.18 h generation | ≈$0.12 | 18.77 GB | +18.8 GB weights | 8 masked body edits |
| 3 | RTX 6000 Ada (Vast.ai) | 0.21 h generation | ≈$0.14 | 0 GB | — | 12-image CCC pilot |
| 3 | RTX 6000 Ada (Vast.ai) | 0.14 h generation | ≈$0.09 | 0 GB | — | 8-image CCC pilot 2 |
| 3 | RTX 6000 Ada (Vast.ai) | 0.14 h generation | ≈$0.09 | 0 GB | — | 8-image pilot 2b (hair isolation) |
| 3 | RTX 6000 Ada (Vast.ai) | 0.39 h generation | ≈$0.25 | 0 GB | — | 20-image chain rerun (reconstructed reference chain) |
| 3 | RTX 6000 Ada (Vast.ai) | 0.63 h generation (+ ~3 min dry loads) | ≈$0.43 | 0 GB (+101 MB Playwright Chromium) | — | Mick's CCC 4.01 working copy, 24 images, editor-queued |
| 3 | RTX 6000 Ada (Vast.ai, instance 67171033) | ≈0.35 h restore + 0.32 h generation | ≈$0.44 | 37.4 GB re-download (same pinned models) | +37 GB | Restore + verification; Option A 24-image CCC run |
| 3 | RTX PRO 5000 Blackwell (Vast.ai, instance 67286960, $0.677/h) | ≈0.3 h restore + 0.4 h generation | ≈$0.47 | 37.4 GB re-download (same pinned models) | +37 GB | Blackwell restore; A-repro + Option C (48 images) |
| 3 | RTX PRO 5000 Blackwell (Vast.ai, $0.677/h) | 0.17 h generation | ≈$0.12 | 0 GB | — | Batch 2 (21 new shots) + consolidation (CPU) |
| 5–6 | RTX PRO 5000 Blackwell (Vast.ai, $0.677/h) | ≈0.1 h GPU (captioning 110 s) + idle instance time for prep/backup | ≈$0.07 GPU work (idle hours billed separately) | 8.89 GB (Qwen3-VL-4B) | +9 GB | Dataset V1 freeze, Tagger, caption review, Phase 6 plan, final backup |
| 6 | RTX PRO 5000 Blackwell (Vast.ai, $0.677/h) | ≈3.75 h (11:28–15:15 UTC: install, downloads, 2 h 57 min of training, backups) | ≈$2.55 | 26.5 GB (Krea-2-Raw + VAE) + AI Toolkit software | +40 GB | Private LoRA training run 1, 12 checkpoints |
| 6 eval | RTX PRO 5000 Blackwell (Vast.ai, $0.677/h) | ≈1.2 h (15:15–16:30 UTC incl. idle before approval) | ≈$0.80 | 0 GB | +0.5 GB | 104 eval images (2 passes), sheets, private backup |
| 7D | RTX 5060 Ti 16 GB (Vast.ai, instance 67498791, price not recorded) | ≈0.55 h generation + 0.15 h restore (container start 09:44 UTC) | price × box hours | 18.64 GB Krea models + 0.23 GB LoRA + 3 MB master | +20 GB | 68 Instagram images, QC, private backup |
| 7C-nf | RTX 5070 Ti 16 GB (instance 67376661) | ≈0.1 h (21:05–21:12 UTC run + backup) | price × box hours | 0 GB | +0.05 GB | 4 images, face landmarks off |
| 7C | RTX 5070 Ti 16 GB (Vast.ai, instance 67376661, price not recorded) | ≈0.45 h (≈20:28–20:55 UTC: installs, downloads, skeletons, 4 images, backups) | price × box hours | 0.58 GB (pose LoRA + 2 DWPose models) | +0.6 GB | Pose pilot, 4 images |
| 7B | RTX 5070 Ti 16 GB (Vast.ai, instance 67376661, price not recorded) | ≈0.08 h run (20:09–20:14 UTC) + idle time since 7A | price × box hours | 0 GB | +0.1 GB | 12 Instagram-scene images, QC, private backup |
| 7A | RTX 5070 Ti 16 GB (Vast.ai, instance 67376661, price not recorded) | ≈0.75 h box time (≈19:06–19:50 UTC: restore incl. 18.6 GB download ≈19 min, 5.5 min generation, post/backup) | price × 0.75 h | 18.64 GB Krea models + 0.23 GB LoRA + 3 MB master | +20 GB | 20 lifestyle images, QC, private backup |
| 1 | RTX 6000 Ada (Vast.ai) | ≈0.25 h of scripts (instance billed from ~06:20 UTC) | $0.654/h (≈$0.16 for the scripts; instance time billed separately) | 0 GB weights | ~15 GB code + packages | 2 runs, run 1 invalid (port clash) |

## Projected downloads (from Phase 0 audit)

| Phase | New download | Cumulative |
|---|---|---|
| 1 Environment | code only (ComfyUI, nodes, PyTorch ≈ several GB, **estimate**) | — |
| 2 Krea candidates | 18.64 GB | 18.64 GB |
| 3 CCC dataset | 18.77 GB | 37.41 GB |
| 5 Tagger VLM | 8.89 GB | 46.30 GB |
| 6 Krea training | 35.42 GB (26.54 GB if VLM copy shared) | 81.72 GB |
| 8 Ideogram (optional) | 29.15 GB + training base (unverified) | — |
| 9 Wan inference + training | 37.48 GB + ≈ 57.5 GB | ≈ 206 GB |

Recommended instance disk: ≥ 150 GB for Phases 1–7, ≥ 300 GB if Wan training is added.

## Per-image / per-video metrics (filled from Phase 2 onward)

| Phase | Items generated | Accepted | Acceptance rate | GPU-seconds / item | Cost / accepted item |
|---|---|---|---|---|---|

## Phase 8A (I2V) — planned, not yet spent
| Item | Size / time | Status |
|---|---|---|
| WAN 2.2 I2V FP16 experts + umt5 fp8 TE + VAE | 64.15 GB | awaiting approval |
| Copy B extras (lightx2v I2V rank32, Instareal ×2) | 1.60 GB | awaiting approval |
| Pilot P1 A + B | ≈ 0.75–1.1 GPU-h (estimate) | awaiting approval |
| P2 + P3 | ≈ 0.5–3 GPU-h depending on variant(s) (estimate) | awaiting approval |
Preparation itself (software restore, metadata, editor checks): GPU idle, well under 1 h of instance time.
| **Actual 2026-12-23** | download 65.75 GB (18:27–18:42 UTC); A 1985.9 s + B 1001.6 s = 49.8 GPU-min; instance time this step ≈ 1.5 h (18:27–~19:55 UTC) | cost = Vast hourly rate × ≈ 1.5 h |
| **Phase 8B photos 2026-12-23** | Krea downloads 18.38 GB; 14 images ≈ 3.4 GPU-min (peak 19,759 MiB); instance ≈ 0.7 h | rate × 0.7 h; videos (7 × B) ≈ 2.0 GPU-h when approved |
| **Phase 8B round 2 + video 2026-12-24** | 6 images ≈ 1.5 GPU-min; 7 clips 7,021.7 s (117 GPU-min, peak 45,911 MiB); instance ≈ 2.4 h (Phase 8B total ≈ 3.1 h) | rate × ≈ 3.1 h |
| **Phase 9A benchmark 2026-12-24** | RTX 5070 Ti $0.204/h; 64 images in 39 min; instance ≈ 2.2 h | ≈ $0.45 |
| **Phase 9A extended 2026-12-24** | 40 images in 21 min, peak VRAM 15.9 GB, RAM 27.6 GB; instance ≈ 0.7 h | ≈ $0.15 |
| **Phase 9A extended-2 2026-12-24** | 24 images in 11 min, peak VRAM 15.9 GB, RAM 27.3 GB; instance ≈ 0.6 h | ≈ $0.12 |
| **Phase 9B pilot 2026-12-24** | 3 images, ~2 min generation; instance ≈ 0.4 h with review and backup | ≈ $0.08 |
| **Phase 9C pose pilot 2026-12-24** | 7C restore + 3 skeletons + 6 images (mean 37.8 s); instance ≈ 0.4 h | ≈ $0.08 |
| **Phase 9D 2026-12-24** | 13 skeletons + 13 images (8.5 min generation); instance ≈ 0.6 h with inspection, QC and backup | ≈ $0.12 |
| **Instance 67700466 total 2026-12-24** | 9A, 9A ext, ext-2, 9B, 9C, 9D; ≈ 5.3 h (estimate) | ≈ $1.10 |
