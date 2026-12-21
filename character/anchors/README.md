# CCC anchor references — T-POSE and CLOSE-FRONT (2026-12-21) · T-POSE **APPROVED**, CLOSE-FRONT: alternatives requested

Script `scripts/generation/run_ccc_anchors.py` @ 6b580e8. Each anchor is CCC 4.01's own pass, rebuilt node-for-node
from the original graph with the saved widget values; API prompts saved on the instance (`api_T-POSE.json`,
`api_CLOSE-FRONT.json`). 67 s + 69 s GPU (≈ $0.03). Full-resolution PNGs on the instance in
`/workspace/acfs-env/ComfyUI/output/anchors/`.

## Reference chain reproduced (source node ids in the original JSON)
| Element | Original CCC | Used |
|---|---|---|
| Input image | #535 LoadImage (creator's image) | master 09 |
| Face reference `INPUT_FACE` | #537 AutoCropFaces (1, 3, 0.45, 0, 50, 1:1) → #562 ImageResizeKJv2 512×512 lanczos pad | same nodes, same values |
| Model | #527 klein 9B FP8 → #664 consistency LoRA 0.35 → #824 IdentityGuidance 0.3/0.2/0.8/adaptive on VAEEncode(input) | same |
| Prompt | #2778/#2708 JoinStringMulti(STYLE, pass prompt, CLOTHES), delimiter `////` (T-POSE) / space (CLOSE-FRONT) | same node and delimiters |
| Conditioning | CLIPTextEncode → FluxGuidance 4 → ReferenceLatent(input) → ReferenceLatent(face); image_1/image_2 empty, skipped by easy ifElse | same order |
| Size | #2903 ResolutionSelector 1:1, 1 MP, ÷8 → EmptyFlux2LatentImage | same node (1024×1024) |
| Sampler | euler, Flux2Scheduler 20 steps with its saved 1248×832, SamplerCustomAdvanced | same |
| Seeds | T-POSE 1082606183814284, CLOSE-FRONT 886 (fixed) | same |

## Deviations (complete list)
- **D1** STYLE `[OPTIONAL]` field #547 left empty instead of its saved value *"A bavarian woman, pixar 3d animation, rendered in octane, stylized cg"* (the creator's example; it would stylise a photoreal character). CLOTHES #549 was already empty. The joined prompts are therefore `////<T-POSE prompt>` and ` <CLOSE-FRONT prompt>`, exactly what CCC produces with empty fields (verified from the node output).
- **D2** Input image = our master 09.
- **D3** Only these two passes run, via the ComfyUI API rather than the full 24-pass graph; `ImageCollect` (#2762/#2653, a pass-through tag for the dataset collector — source checked) and preview/save nodes omitted.
- **D4** None to models, LoRA, IdentityGuidance, guidance, sampler, steps, scheduler, sizes or seeds.

## Assessment (manual)
- **T-POSE:** head to feet, barefoot (no invented shoes), white tee and black leggings as in 09. Arms hang slightly away from the body rather than a full A-pose. Body proportions close to 09 (no hip/thigh inflation as in pilot P01/P06). Face small (~100 px) but resembles 09. Hands OK.
- **CLOSE-FRONT:** sharp, symmetrical, detailed. Clearly the same person; reads slightly more mature, with stronger freckles/pore texture and lighter caramel highlights in the curls than 09.
