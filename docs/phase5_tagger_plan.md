# Phase 5 — Captioning Dataset V1 with Mick's Dataset Tagger 1.5 (Krea 2 preset, TXT) · prepared 2026-12-22

**Status: DONE 2026-12-22.** The owner approved the trigger and the download. Captioned 32/32 (run2) and manually reviewed: see `docs/audit/phase5_caption_review.md`.

**Fix F1:** run1 failed offline at the hub-kernel fetch. ComfyUI now starts with `USE_HUB_KERNELS=0`; see `scripts/setup/start_comfyui.sh` and `docs/RESUME.md`.

## Dataset V1 (frozen)

- 32 images: byte-exact copies of the 32 PASS images (`character/dataset_candidates/selection.json`). The sources are untouched.
- On the instance: `/workspace/acfs-env/ComfyUI/output/dataset_v1/ds1_01.png … ds1_32.png`.
- Names follow D13 / P1-W2: `.png`, stems without `.` or `png`. The expected caption name `ds1_NN.txt` was checked with the tagger naming replica.
- Manifest and checksums: `datasets/dataset_v1/MANIFEST.json`, `SHA256SUMS`. Private HF `datasets/dataset_v1/` (32/32 re-download verified). Frozen at commit `9184747` (the git tag `dataset-v1` exists locally only; the push proxy refuses tag pushes).

## Tagger working copy

`workflows/working/260713_MICKMUMPITZ_DATASET-TAGGER_1-5__dataset_v1_krea2.json`. Changes are listed in `workflows/working/README.md`:
- preset `12 - Krea 2` (Mick's own instruction text, unchanged);
- trigger `Z3lv4F05`;
- dataset path;
- `.txt` output;
- P1-W1 display-only preview fix.

The Krea 2 preset tells the VLM to:
- write 1–2 sentences;
- call the subject `Z3lv4F05`;
- describe only what varies: background, clothing, lighting, pose, framing, spatial terms;
- not re-describe face, hair or eyes, because the trigger carries identity.

**Editor check** (`scripts/validation/editor_prompt_check.py`, which calls the editor's own `graphToPrompt`, with no queue): all 15 job nodes are valid against the server (`benchmarks/phase5-tagger/editor_check/`). Without the P1-W1 fix, the server would have rejected the job.

## Trigger word (proposal)

**`Z3lv4F05`**:
- alphanumeric only, as Mick's note recommends;
- in his style (leetspeak name + id, like `Al1n4_02`);
- not a dictionary word or a real person;
- tied to master F05.
- A web search found no existing use.

Alternatives: `V3ly4F05`, `Q1r4F05`.

## Dependencies

| Item | Status |
|---|---|
| Node packs: AILab_QwenVL `fcd1ada`, Mickmumpitz-Nodes `fb8fcbf` (PromptStudio, BatchLoader, ShowImageTextPairs, BBoxConverter), WAS `44de705` (Save Text File), Comfyroll, Custom-Scripts, rgthree, KJNodes | installed, pinned, 0 missing node types (`benchmarks/restore-blackwell/verify_restore.json`) |
| Python: transformers 5.27.1, huggingface_hub 2.8.0, torch 2.13.0+cu130 (sm_120 OK) | installed |
| GPU / disk | RTX PRO 5000 Blackwell 47.3 GiB; 189 GB free |
| **VLM `Qwen/Qwen3-VL-4B-Instruct`** (node setting: FP16, D9) | **missing; the only new download** |

## The one additional download (needs approval)

- `Qwen/Qwen3-VL-4B-Instruct` at commit `ebb281e`: 12 files, **8,887,284,080 bytes (8.89 GB)**, of which 2 safetensors shards are 4.97 GB + 3.91 GB.
- Target: `ComfyUI/models/LLM/Qwen-VL/Qwen3-VL-4B-Instruct/`, which is where `AILab_QwenVL` looks.
- **The node's own auto-download would fail here,** because our ComfyUI runs with `HF_HUB_OFFLINE=1`. So it must be pre-downloaded with `snapshot_download` (same ignore patterns as the node), checking each LFS file's SHA-256 against Hugging Face.
- **Reuse:** the same repo is AI Toolkit's Krea 2 text encoder (Phase 6), so one copy can serve both and saves 8.89 GB later.

## Estimated cost

| Item | Estimate |
|---|---|
| Download 8.89 GB | about 2–5 min. Vast hosts may bill internet traffic per TB; check this instance's bandwidth price |
| Captioning 32 images (VLM load + about 3–6 s per image) | about 5 min ≈ **$0.06** at $0.677/h |
| Disk | +8.9 GB (189 GB free) |

## Run plan (after approval)

1. Pre-download and verify the VLM. Record its checksums.
2. Queue the Tagger working copy through the real editor (Playwright, as for CCC).
3. Verify exactly 32 `ds1_NN.txt` files, one per image, each containing `Z3lv4F05`, 1–2 sentences, and no face/hair/eye re-description (spot-check all 32).
4. Back up the captions to private HF and push them to GitHub.
5. Stop before training.
