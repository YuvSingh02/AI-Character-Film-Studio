# CLOSE-FRONT alternatives (2026-12-21) · awaiting owner choice

T-POSE approved by the owner. Four CLOSE-FRONT alternatives generated with seeds 2608001-2608004; every other
setting is CCC 4.01's original (deviation D5 = seed only). `scripts/generation/run_ccc_anchors.py --only CLOSE-FRONT
--seeds ...` @ dc395a3. 67-72 s each (≈ $0.05). Full-resolution PNGs on the instance in
`/workspace/acfs-env/ComfyUI/output/anchors/`.

Compared against `INPUT_FACE` (CCC's own face crop of master 09), on the owner's priorities (manual judgement):

| Image | Facial structure | Apparent age | Skin texture | Hair colour | Overall |
|---|---|---|---|---|---|
| seed 886 (original) | narrower, longer than 09 | older | more freckles | lighter caramel | 4th |
| **2608001** | **closest: full rounded cheeks, oval** | slightly older | stronger pores | lighter ends | **2nd** |
| 2608002 | close | older (forehead lines) | heavy | lighter | 5th |
| **2608003** | slightly narrower chin | **closest (youngest)** | **closest (smooth)** | **closest (darkest roots)** | **1st** |
| 2608004 | full face | older | heavy freckles | lighter | 3rd-4th |

Systematic difference in all five: the curls carry lighter caramel highlights than 09.
