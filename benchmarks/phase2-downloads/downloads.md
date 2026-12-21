# Phase 2 downloads (2026-12-21, Vast.ai RTX 6000 Ada, `scripts/setup/download_phase2.sh` @ df3d794)

| File | Bytes | Expected | SHA-256 (HF lfs.oid) | Result |
|---|---|---|---|---|
| `krea2_turbo_fp8_scaled.safetensors` | 13141730784 | 13141730784 | `eb4dd8c612cfd10f64f25b057e6e6bbcb5737c94a7372177e456dbf7579502f1` | OK |
| `qwen3vl_4b_fp8_scaled.safetensors` | 5242467968 | 5242467968 | `54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094` | OK |
| `wan_2.1_vae.safetensors` | 253815318 | 253815318 | `2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b` | OK |

Total 18,638,014,070 bytes (18.64 GB), exactly the Phase 0 audit figure. Nothing else downloaded.
First attempt stopped safely before the VAE: HF renamed `Comfy-Org/Wan_2.2_ComfyUI_Repackaged` to `Comfy-Org/Wan-2.2` and the checksum lookup did not follow the redirect. Fixed in df3d794. Krea diffusion model ≈ 291 s at ~44 MB/s, text encoder ≈ 90 s.
