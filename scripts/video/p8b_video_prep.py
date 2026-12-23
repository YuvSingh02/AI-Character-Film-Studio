#!/usr/bin/env python3
"""Phase 8B video PREPARATION (no generation). For the 7 selected photographs:
  - writes configs/phase8b_video.json in the format make_wan_8a_workflows.py reads (negative_mick, negative_add, pilots)
      prompt  = one anchor sentence (who / where / outfit, from the image prompt) + the owner's video motion prompt, verbatim
      negative = Mick's original WAN negative (verbatim, from configs/phase8a_i2v_pilots.json) + the 8B additions
      seed    = 83000 + scene
  - (--images) scales each 864x1536 photo to 720x1280 (exact 9:16 -> 9:16, x0.8333 Lanczos, no crop, no stretch)
Usage: p8b_video_prep.py --select 01a,02b,03a,04a,05b,06a,07a [--images <dir of the 14 PNGs> --out <dir>]"""
import argparse, hashlib, json
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--select", required=True)
ap.add_argument("--images"); ap.add_argument("--out"); a = ap.parse_args(); R = Path(a.repo)
img = json.load(open(R / "configs/phase8b_aspen_prompts.json")); a8 = json.load(open(R / "configs/phase8a_i2v_pilots.json"))
by = {i["id"]: i for i in img["images"]}; sel = a.select.split(","); assert len(sel) == 7 and sorted(x[:2] for x in sel) == [f"{s:02d}" for s in range(1, 8)], sel
ANCHOR = {
 "01": "A photorealistic vertical handheld video of the same young woman with shoulder-length dark curly hair at an Aspen alpine spa, wearing a white bathrobe over a black swimsuit and white spa slippers, on a heated stone terrace beside a steaming outdoor pool with snowy pines and mountains.",
 "02": "A photorealistic vertical video of the same young woman with shoulder-length dark curly hair standing barefoot beside a steaming outdoor thermal pool in Aspen, wearing an opaque black two-piece swimsuit, with snow-covered mountains behind her.",
 "03": "A photorealistic vertical video of the same young woman with shoulder-length dark curly hair entering a heated outdoor mountain pool on submerged stone steps, wearing an opaque black swimsuit and holding a stainless-steel handrail, steam over turquoise water.",
 "04": "A photorealistic vertical close-up video of the same young woman with damp dark curly hair relaxing in warm outdoor thermal water, black swimsuit straps visible, water droplets on her skin, mountains and steam behind her.",
 "05": "A photorealistic vertical video of the same young woman with damp dark curly hair swimming gently in a heated outdoor infinity pool overlooking snow-covered mountains, wearing a black two-piece swimsuit, head and shoulders above the water.",
 "06": "A photorealistic vertical video of the same young woman with wet dark curly hair stepping out of a heated outdoor pool on wide stone steps, wearing an opaque black swimsuit, one hand on the metal handrail, droplets on her skin.",
 "07": "A photorealistic vertical video of the same young woman with dry dark curly hair in a fitted chocolate-brown ribbed midi dress and gold earrings, sitting on a cream sofa beside a glowing stone fireplace in a luxury alpine chalet at blue hour, holding a ceramic mug.",
}
pilots = []
for sid in sel:
    it = by[sid]; s = it["scene"]
    pilots.append(dict(id=f"S{s}_{sid}", scene=s, source_image=sid, source_seed=it["seed"], seed=83000 + int(s),
                       prompt=ANCHOR[s] + " " + it["motion_prompt"] + " Her face, hair and outfit stay exactly the same throughout. Real-time speed."))
cfg = dict(phase="8B video preparation (Workflow B, not generated)", target=a8["target"], negative_mick=a8["negative_mick"],
           negative_add=img["negative_add_video"], selection=sel, pilots=pilots)
json.dump(cfg, open(R / "configs/phase8b_video.json", "w"), indent=1, ensure_ascii=False); print("VIDEO_CONFIG_OK", [p["id"] for p in pilots])
if a.images:
    from PIL import Image
    O = Path(a.out); O.mkdir(parents=True, exist_ok=True); rec = []
    for p in pilots:
        src = next(Path(a.images).glob(f"{p['source_image']}_s{p['source_seed']}_*.png")); im = Image.open(src).convert("RGB"); assert im.size == (864, 1536), im.size
        out = O / f"{p['id']}_start_720x1280.png"; im.resize((720, 1280), Image.LANCZOS).save(out)
        rec.append(dict(id=p["id"], source=src.name, source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(), start=out.name, start_sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
    json.dump(rec, open(O / "sources.json", "w"), indent=1); print("VIDEO_SOURCES_OK", len(rec))
