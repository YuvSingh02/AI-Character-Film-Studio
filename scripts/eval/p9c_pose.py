#!/usr/bin/env python3
"""Phase 9C step 1: DWPose skeletons (body + hands + FACE landmarks, as tested in Phase 7C) for references 02, 06, 13,
via the ComfyUI API (comfyui_controlnet_aux DWPreprocessor, TorchScript, resolution 512), letterboxed (fit, black pad,
no crop) to each shot's Phase 9B output size. Writes an overlay per reference for visual verification.
Only the skeleton PNG enters generation; the reference copy in input/acfs is used for extraction only."""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import run_ccc_pilot as P
ap = argparse.ArgumentParser(); ap.add_argument("--refs", default="/workspace/p9b_private/references"); ap.add_argument("--config", default="configs/phase9b_pilot_prompts.json")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--port", type=int, default=8388); ap.add_argument("--out", required=True); ap.add_argument("--stem", default="p9c"); ap.add_argument("--res", type=int, default=512); ap.add_argument("--only", default="")
a = ap.parse_args(); C = Path(a.comfy); O = Path(a.out); O.mkdir(parents=True, exist_ok=True); base = f"http://127.0.0.1:{a.port}"
info = P.get(base + "/object_info"); assert "DWPreprocessor" in info, "DWPreprocessor not loaded"
(C / "input/acfs").mkdir(parents=True, exist_ok=True); items = json.load(open(a.config))["images"]
def box(im, W, H):
    k = min(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new("RGB", (W, H), (0, 0, 0)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return c
res = []
for it in items:
    r = f"{it['shot']:02d}"
    if a.only and r not in a.only.split(","): continue
    W, H = it["width"], it["height"]; src = next(Path(a.refs).glob(f"ref{r}.*")); dst = C / "input/acfs" / f"{a.stem}_ref{r}.png"
    Image.open(src).convert("RGB").save(dst)
    d = P.defaults(info, "DWPreprocessor"); d.update(image=["1", 0], detect_hand="enable", detect_body="enable", detect_face="enable",
        resolution=a.res, bbox_detector="yolox_l.torchscript.pt", pose_estimator="dw-ll_ucoco_384_bs5.torchscript.pt")
    job = {"1": {"class_type": "LoadImage", "inputs": {"image": f"acfs/{a.stem}_ref{r}.png"}}, "2": {"class_type": "DWPreprocessor", "inputs": d},
           "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"{a.stem.replace('p', 'phase', 1)}_pose/raw_r{a.res}_ref{r}"}}}
    h = P.run(base, job); ims = [im for o in h.get("outputs", {}).values() for im in o.get("images", [])]
    assert len(ims) == 1, h; raw = C / "output" / ims[0]["subfolder"] / ims[0]["filename"]
    sk = box(Image.open(raw).convert("RGB"), W, H); sp = O / f"pose_r{a.res}_ref{r}_{W}x{H}.png"; sk.save(sp)
    ref = box(Image.open(src).convert("RGB"), W, H)
    m = sk.convert("L").point(lambda v: 255 if v > 20 else 0); ov = ref.copy(); ov.paste(sk, (0, 0), m); ov.save(O / f"overlay_r{a.res}_ref{r}.jpg", quality=90)
    shutil.copy(sp, C / "input/acfs" / f"{a.stem}_pose_r{a.res}_ref{r}.png")
    lit = sum(1 for v in sk.convert("L").getdata() if v > 20)
    res.append(dict(ref=r, source=src.name, source_size=Image.open(src).size, size=[W, H], raw=str(raw), skeleton=sp.name,
                    sha256=hashlib.sha256(sp.read_bytes()).hexdigest(), lit_pixels=lit, settings=d))
    print("POSE", r, src.name, Image.open(src).size, "->", W, H, "lit", lit)
json.dump(res, open(O / f"poses_r{a.res}.json", "w"), indent=1, default=str); print("P9C_POSE_OK", len(res))
