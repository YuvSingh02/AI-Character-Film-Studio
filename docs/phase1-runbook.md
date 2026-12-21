# Phase 1 Runbook — Environment on RTX 6000 Ada

Status: **prepared, not run.** Run this only after the GPU rental is approved. It installs **code only**. No model weights are downloaded in Phase 1.

## 0. Instance requirements

| Item | Requirement | Why |
|---|---|---|
| GPU | NVIDIA RTX 6000 Ada, 48 GB | Project target |
| NVIDIA driver | **≥ 580** | torch 2.13.0 PyPI wheels are CUDA 13.0 builds, and CUDA 13.0 needs driver ≥ 580 |
| OS | Ubuntu 22.04/24.04 x86_64 | |
| Python | **3.13** | ComfyUI v0.28.2 README: "Python 3.13 is very well supported". The CPU dry-run used 3.13.18 |
| Disk | **≥ 150 GB** (Phases 1–7). ≥ 300 GB if Wan training is added | Phase 0 §3 totals |
| Network | github.com, pypi.org, download.pytorch.org. Later huggingface.co (gated: Krea 2 Raw, FLUX.2 klein 9B) | |

## 1. Install (pinned)

```bash
git clone https://github.com/YuvSingh02/AI-Character-Film-Studio.git acfs && cd acfs
scripts/validation/verify_originals.sh                     # originals unchanged
PYTHON=python3.13 scripts/setup/install_comfyui.sh --dir /workspace/ComfyUI --all 2>&1 | tee /workspace/install.log
```

The pins live in [`configs/comfyui.lock.tsv`](../configs/comfyui.lock.tsv). The script checks out every pack at its exact commit and stops on any mismatch. It verifies the Flux2Klein-Enhancer fork against the original tree hash (`9a0238ad…`), then prints a version record.

`--all` installs every pack so all six workflows can be load-tested. Later phases only use what they need.

## 2. Start ComfyUI with downloads blocked

```bash
cd /workspace/ComfyUI
HF_HUB_OFFLINE=1 venv/bin/python main.py --listen 127.0.0.1 --port 8188 2>&1 | tee /workspace/comfy-start.log
```

`HF_HUB_OFFLINE=1` guarantees no node auto-downloads weights during Phase 1. During the CPU dry-run some component tried to reach huggingface.co at startup.

## 3. Validation gates (all must pass, evidence saved to `benchmarks/phase1/`)

| # | Check | Command / evidence | Pass criterion |
|---|---|---|---|
| G1 | Originals unchanged | `scripts/validation/verify_originals.sh` | 6 × OK |
| G2 | Pins exact | install log + `scripts/setup/record_versions.sh /workspace/ComfyUI` | every pack at lock commit |
| G3 | GPU visible | version record | `CUDA available: True`, `sm_89`, ~48 GiB |
| G4 | No import failures | `grep -n "IMPORT FAILED" comfy-start.log` | empty |
| G5 | No missing nodes in all six workflows | `scripts/validation/check_workflow_nodes.py --url http://127.0.0.1:8188 workflows/original/*.json` | `missing_nodes=0` for all six. `MISSING_FILE` is expected (no weights yet) |
| G6 | Frontend load | open each workflow in the browser | no "missing node types" dialog. Screenshot each |
| G7 | Tagger file naming | `scripts/validation/tagger_filename_dryrun.py` | convention cases PASS |
| G8 | pip freeze | `venv/bin/pip freeze > benchmarks/phase1/pip-freeze.txt` | recorded |

## 4. Result of the CPU dry-run in the sandbox (2026-12-21)

The install script was run with `--all --cpu` in the CPU sandbox. Same pins, no GPU, no weights.

- G1 ✓, G2 ✓ (all 15 pins exact, Flux2Klein tree verified), G4 ✓ (all 15 packs imported. Only a non-used optional `AILab_QwenVL_GGUF_PromptEnhancer` module skipped for lack of `llama_cpp`).
- G5 ✓ **`missing_nodes=0` for all six workflows.** That needed one pin correction: the `CCC_*` dataset nodes first appear in Mickmumpitz-Nodes `46a8468` (2026-07-13), so the commit stamped in the CCC JSON (`a065743`, 2026-06-08) would have left 7 nodes missing in the Tagger and 3 in Tag Review. Pinned to `fb8fcbf` (v1.3.2, 2026-07-20, the day CCC 4.01 was saved).
- G5 widget check: one real warning remains (P1-W1 below). Every `MISSING_FILE` is a model or the creator's reference image, as expected.
- G7 ✓ convention cases pass. Known-bad inputs reproduce the D13 risks (see below).
- G3/G6 can only be done on the GPU box with a browser.

### Warnings carried into the phases that use them

- **P1-W1 (Tagger, Phase 5):** the active preview node `CCC_ShowImageTextPairs` #104 and three bypassed copies were saved with shifted widget values (`training_resolution = 64`, not a valid option). The pack's own JS repairs only `bucket_divisibility` ("workflows saved under an older version of this node"). If prompt validation rejects it, the fix is to reset that display-only node's widgets in the Phase 5 working copy (`draw_boxes = true, bbox_format = normalized_1000_xyxy, training_resolution = off, bucket_divisibility = 64`). The fix is display-only and doesn't change captions.
- **P1-W2 (Tagger, Phase 5), confirming D13:**
  - "Insert Dataset Image Location" **must end with `/`**. Without it the caption path becomes `/<name>.txt` at the filesystem root, outside WAS's write whitelist.
  - Images must be `.png`, and file stems must contain no `.` and no `png`. For example `hero.v2_001.png` → `herov2_001.txt`, and `pngirl_001.png` → `irl_001.txt`.
  - CCC's own export names files `<NAME>_DATASET###.png`, so NAME must also avoid `.` and `png`.
