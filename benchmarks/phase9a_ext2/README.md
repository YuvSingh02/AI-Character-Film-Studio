# Phase 9A extended-2: Elusarca 0.6 / 0.8 / 1.0 at 8 steps (2026-12-24)

**Scope:** 24 new images, exactly the cap. Elusarca smartphone slider at 0.6, 0.8 and 1.0 × 4 scenes (S1 close portrait, S2 candid café, S5 night flash, S8 poolside) × the same 2 seeds. All at 8 steps with the B prompts, sizes and seeds unchanged.
- **Baseline:** the existing B8 images from `benchmarks/phase9a_ext`. E1.0 at 10 steps from that run is shown as a reference column.
- **Settings:** F05 checkpoint 1000 at 0.96 in every image. The Elusarca LoRA is chained after it (28 → X → 7), with no Color Correct node.
- **No new downloads:** the Elusarca file on disk was sha256-checked (`6468a577…a2ce`, OK). No upscaling, no training. The Realism LoRA was not converted.

## Run
- **Result:** 24/24 success (11:14–11:25 UTC), `P9AY_POST_OK 24`. Each sent job was checked for 8 steps, the Elusarca name and strength, and the chain.
- **Time:** 24.2–24.4 s per image (B8 24.3 s), so Elusarca adds no time.
- **Memory:** peak VRAM 15,869 MiB; peak RAM used 27.3 GB of 30.1 GiB; swap 699 MiB.

## Measurement aids (means over 8 images; the verdict is by eye)
| Arm | face texture (Laplacian var.) | fine grain (std of image − median3) | saturation | brightness |
|---|---|---|---|---|
| B8 (baseline) | 168 | 4.24 | 99.9 | 116.3 |
| E0.6, 8 steps | 233 | 5.09 | 103.7 | 121.7 |
| E0.8, 8 steps | 297 | 5.69 | 104.5 | 124.8 |
| E1.0, 8 steps | 362 | 6.34 | 105.2 | 128.4 |
| E1.0, 10 steps (ref) | 380 | 6.31 | 103.7 | 128.6 |

Every measure rises steadily with strength. 8 vs 10 steps makes almost no difference at E1.0.

## Visual QC, in the owner's priority order
1. **Facial identity.**
   - E0.6: closest to B8 and F05 in all four scenes.
   - E0.8: still F05, but the face is rounder in S2 seed 1, with more freckles than the master.
   - E1.0: the face is narrower/younger in S5 and S2 seed 1, with clearly more freckles than F05.
   - In S1 seed 2 all E arms turn the gaze sideways while B8 looks at the camera, so the LoRA affects pose a little.
2. **Natural skin texture.**
   - E0.6: real pores and light freckles; the most natural.
   - E0.8: more texture, mostly fine.
   - E1.0: busy, freckles added everywhere.
3. **Body proportions (S8).**
   - Seed 1: all arms are close to B8.
   - Seed 2: the waist and belly soften and the hips widen in steps. E0.6 is slightly softer than B8; E0.8 and E1.0 are noticeably softer.
   - This is the same drift seen at E1.0 / 10 steps and it scales with strength.
4. **Smartphone realism.** Every strength looks more like a phone photo than B8: lifted shadows, brighter auto-exposure, more lived-in backgrounds, a harsher flash in S5. E0.6 already gets most of the effect; E0.8 and E1.0 add brightness and texture rather than more authenticity.
5. **Natural colours.** Saturation rises only +4–5 %, with warmer skin. No arm is oversaturated. Brightness goes up with strength (E1.0 +10 %, close to clipping on S1 highlights).
6. **Artificial grain.** Judged at 1:1 pixels (`sheets/native/`).
   - S1 (daylight): B8 already has fine noise from Mick's ImageAddNoise 0.02. E0.6 and E0.8 look similar to it; E1.0 adds speckle.
   - S5 (night flash): from **E0.8 a patterned, "pitted" pore texture** appears on the cheeks. It is clear at E1.0 and strong at E1.5. **E0.6 shows none.**

## Verdict
- **Elusarca 0.6 at 8 steps is the best balance.** It keeps identity and body closest to B8, gives natural skin and most of the phone look, and shows no artificial texture.
- **E0.8 is the upper limit:** good in daylight, but pitted skin under flash and a softer body in S8 seed 2.
- **E1.0 is too strong for F05.**
- Wet hair is still not achieved (S8).

## Files
- **Private HF** `eval/phase9a_ext2_elusarca8/`:
  - `images/` (24 PNGs; sha256 list in `images.sha256`) and `faces/`;
  - `evidence/`: `sheets/shots/S1,S2,S5,S8.jpg` (columns B8 | E0.6 | E0.8 | E1.0 | E1.0@10 ref; rows = seeds), `sheets/faces/S*.jpg` (F05 master first), `sheets/native/S1,S5_seed1_skin_1to1.png`, `stats.json`, run log, VRAM/RAM CSVs, editor jobs.
- **Backup:** private HF `eval/phase9a_ext2_elusarca8/`: **HF_OK 180 verified, 0 bad**.
- **GitHub:** `configs/phase9a_ext2_prompts.json`, `scripts/eval/build_9a_ext2_config.py`, `run_phase9a_ext2.sh`, `p9ay_sheets.py`, `p9ay_native_crops.py`, this report.

## Time and cost
- **This step:** about 0.6 h of instance time → ≈ $0.12.
- **Instance total today:** ≈ 3.5 h ≈ $0.72 (estimate). The instance is still running, by request.
