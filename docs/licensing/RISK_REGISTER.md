# Licensing risk register

## R1 — FLUX.2 [klein] 9B outputs used to train the Krea 2 character LoRA (OPEN, unresolved)
- **Decision (owner, 2026-12-22):** Option A. A **private experimental run** only, with no public release and no commercial deployment.
- **Basis:** FLUX Non-Commercial License v2.1.
  - 1(c): non-commercial purposes are allowed; training for commercial use is not.
  - 2(d): outputs may be used, but not to train a model "competitive with a FLUX Model". **Ambiguous** for a single-character LoRA on Krea 2.
  - 4(a): no commercial use of data produced by the model.
  - Analysis: `docs/audit/licence_flux2_klein_training.md`.
- **Unresolved:**
  - The "competitive model" question in 2(d) applies even to non-commercial use. BFL has given no ruling.
  - Commercial use needs a BFL licence (probably Synthetic Data). Price and retroactive coverage are unknown.
  - The enquiry is drafted but not sent: `docs/licensing/bfl_enquiry_draft.md`.
- **Controls while open:**
  - All LoRA checkpoints, samples and evaluation images stay **private**: the instance and the private HF repo `yuvraj1205/ai-character-film-studio-private`.
  - Nothing goes to GitHub except small text evidence (logs, configs, hashes) and **no** weights.
  - No posting, no monetised use, no distribution of the LoRA.
  - Label every artifact "experimental, non-commercial, licence R1 open".
- **Close when:** BFL confirms coverage in writing (Option B), **or** the dataset is regenerated on Apache-2.0 Klein 4B (Option C) and the LoRA is retrained.

## R2 — Krea 2 Community License (base model of the LoRA)
- Free commercial use only below USD 1 M trailing annual revenue.
- A distributed derivative must carry "Krea" in its name.
- Not triggered by a private run.

## R3 — ComfyUI-Flux2Klein-Enhancer (CCC node), PolyForm Noncommercial
- Used to make the dataset. Non-commercial use only.
- Covered by R1's controls.
