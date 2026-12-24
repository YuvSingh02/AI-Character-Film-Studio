# Phase 9B: F05 shots guided by private reference photos (pilot, 2026-12-24)

**Status: STOPPED at the pilot gate.** 3 of the 13-generation budget used; the other 10 were not run, as the owner's brief requires.

## Setup (non-sensitive)
- **Instance:** RTX 5070 Ti 67700466. Working copies of the tested Phase 9A extended-2 graph, queued through the ComfyUI editor; the original graph is untouched.
- **Model and LoRAs:** Krea 2 Turbo FP8; Z3lv4F05 checkpoint 1000 at 0.96 (sha256 `9ba5854f…14b5`, OK) → Elusarca smartphone slider 0.6 (sha256 `6468a577…a2ce`, OK).
- **Sampler:** 8 steps, CFG 1, er_sde / simple, batch 1; ImageAddNoise 0.02 as before.
- **Both LoRAs applied:** every sent job has the chain 28 → Elusarca → KSampler (`P9B_POST_OK 3`), and the ComfyUI log gained **0 "lora key not loaded" lines** during the run (`LORA_KEYS_ALL_LOADED`).
- **Prompts and seeds:** verbatim from the owner's private `shots.json`. That file stays off GitHub because it links the reference posts; `configs/phase9b_*_prompts.json` hold the prompts and seeds only.
- **Sizes:** 3:4 → 960×1280 (1.23 MP); 4:5 → 1024×1280 (1.31 MP); 1:1 → 1088×1088 (1.18 MP).
- **References:** used only as private visual guides for checking. They were never fed to the model, nothing was trained on them, and they are not on GitHub.

## Pilot results (02, 06, 13), one image each
| Shot | Facial identity | Pose | Expression | Camera angle | Realism | Gate |
|---|---|---|---|---|---|---|
| 02 mat | **Pass**: clearly F05 (curls, face, proportions) | **Fail**: lies prone propped on forearms with legs flat; no ankle hold, feet not raised, cheek not resting on the mat | Small sideways smile: pass | Diagonal from above: partly; not as steep or overhead as asked | High: sunlight bar, tiles, basket; no anatomy errors | Fail |
| 06 pool stairs | **Pass** | **Partial**: climbs the steps toward the camera with her hand on the left rail, but is **barefoot**; "white slides" were drawn as water slides beside the stairs | **Fail**: eyes on the camera, chin not tucked to watch her footing | **Fail**: mildly elevated, not steeply down from the top landing | High: swimsuit and rail right; no anatomy errors | Fail |
| 13 beach | **Pass (moderate)**: F05 in three-quarter profile under hard sun; face slightly leaner | **Fail**: lies face-up with her chest to the camera, propped on one arm; head turns right but **no look back over the shoulder** | Relaxed sun squint: pass | Diagonal body (head upper left, hips lower right): pass; tilted overhead: partly | High: hard shadow, lifeguard tower, headphones; no anatomy errors | Fail |

**Gate rule** (owner): at least 2 of 3 must preserve F05 *and* the requested pose and camera angle without obvious anatomical errors. **Result: 0 of 3. Stopped.**

## Observations
- Identity holds well even in unusual framings; F05 0.96 + Elusarca 0.6 is not the problem.
- **What fails is pose and camera control from text alone.** Krea 2 falls back to common, simpler poses: prone on forearms, facing the camera, a standard elevated angle. Ambiguous words get the literal object ("slides" → water slides).
- Getting these poses reliably would need pose guidance (e.g. the pose ControlNet tested in Phase 7C) or prompt rewording (e.g. "white slide sandals on her feet"). Both are changes for the owner to approve; neither was tried here.

## Run
- **Timing:** 12:29:49 start; images at 12:30:50 (31.4 s, first load), 12:31:16 (22.9 s) and 12:31:42 (22.8 s).
- **Memory:** peak VRAM 15,645 MiB, peak RAM 8.7 GB.
- **Reference check:** the 13 reference sha256s were verified both locally and on the box (OK 13).

## Files
- **Private HF** `eval/phase9b_reference_shots/`:
  - `images/` (3 PNGs; sha256 list here) and `faces/`;
  - `evidence/`: run logs, VRAM/RAM, editor jobs, `sheets_private/compare/NN.jpg` (reference | F05 master | generated), `sheets_private/faces/NN.jpg`;
  - `private_owner_inputs/`: the owner's zip, references, `shots.json`, brief.
- **Backup:** private HF `eval/phase9b_reference_shots/`: **HF_OK 56 verified, 0 bad**.
- **GitHub:** this file, `images.sha256`, `configs/phase9b_{pilot,rest}_prompts.json`, `scripts/eval/build_9b_config.py`, `run_phase9b.sh`, `p9b_sheets.py`.
