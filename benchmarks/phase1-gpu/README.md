# Phase 1 GPU evidence (run 2 = the valid run)

Vast.ai RTX 6000 Ada, 2026-12-21, script `scripts/setup/phase1_gpu.sh` at commit `81fd371`.
All gates G0-G8 PASS. See `gates.md`.

Copied from the instance by reading the files through its Jupyter server. The six G6
screenshots (~2 MB) and the full `comfy_start.log` / `pip-freeze.txt` stay in
`/workspace/acfs-env/acfs-phase1-evidence.tar.gz` on the instance.

## Run 1 (06:54 UTC, commit fda4bff) is INVALID - kept on the instance as benchmarks/phase1-gpu-run1-invalid
Port 8288 was already held by the template's Caddy proxy, so our ComfyUI exited with
"Port 8288 is already in use". The script's readiness check accepted Caddy's HTTP 401,
G4 grepped an empty log ("0 modules timed"), G5 crashed with HTTP 401 but summed zero
`missing_nodes=` lines into a PASS, and G6 timed out (FAIL). Only G0-G3, G7, G8 of run 1
were genuine. Fixed in 81fd371 (free port from 8388, server-identity check, fail-closed gates).

## Known non-blocking findings
- G5 Tagger `bad_combos=7`: P1-W1, display-only `CCC_ShowImageTextPairs` widgets saved shifted. Reset in the Phase 5 working copy.
- `AILab_QwenVL_GGUF_PromptEnhancer` skipped (no `llama_cpp`); not used by any workflow.
- `opencv-python-headless 5.1.0.95` has no `ffmpeg` extra (pip warning only).
