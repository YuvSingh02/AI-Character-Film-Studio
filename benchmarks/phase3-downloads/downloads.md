# Phase 3 downloads (2026-12-21, Vast.ai RTX 6000 Ada, `scripts/setup/download_models.py configs/models_phase3.tsv`)

| File | Repo (as resolved) | Bytes | Expected (audit) | SHA-256 (HF lfs) | Result |
|---|---|---|---|---|---|
| `flux-2-klein-9b-fp8.safetensors` | black-forest-labs/FLUX.2-klein-9b-fp8 (gated, licence accepted by owner) | 9433061528 | 9433061528 | `865ba09f5b4c3cbd3468a4bd3acb9fcb2f8740c54317482f0bcd4ed1d3655cee` | OK |
| `qwen_3_8b_fp8mixed.safetensors` | Comfy-Org/Flux-2-Klein-9B | 8664848742 | 8664848742 | `abad16806e0cbabc54e0325d6565847443fe396d5f0be38bb3cd3fe75a1201d6` | OK |
| `flux2-vae.safetensors` | Comfy-Org/Flux-2-Dev | 336213556 | 336213556 | `d64f3a68e1cc4f9f4e29b6e0da38a0204fe9a49f2d4053f0ec1fa1ca02f9c4b5` | OK |
| `Flux2-Klein-9B-consistency-V2.safetensors` | dx8152/Flux2-Klein-9B-Consistency | 331379608 | 331379608 | `61db2017ce420b97bd5ef11984e5a894c90003a6bbf0dc9473f8d7b9ebb3ff93` | OK |

Total 18,765,503,434 bytes (18.77 GB), matching the Phase 0 audit. The first attempt at the FLUX file returned HF 403
(licence not yet accepted); the other three were fetched first, then all four re-verified after acceptance.
HF now resolves the audit's Comfy-Org repo names to `Flux-2-Klein-9B` / `Flux-2-Dev` (same files, same hashes).
