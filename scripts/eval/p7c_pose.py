#!/usr/bin/env python3
"""Phase 7C step 1: extract a DWPose skeleton from each private reference via the ComfyUI API
(comfyui_controlnet_aux DWPreprocessor, TorchScript models, body+hands+face), then letterbox it
(scale to fit, black padding, no crop) to the output size 896x1152. Also writes an overlay
(skeleton on the letterboxed reference) for visual verification.
--face disable --tag _nf: Phase 7C-nf variant (face landmarks off, body + hands on).
Only the skeleton PNG is used for generation; the photo never enters the generation graph."""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import run_ccc_pilot as P
ap = argparse.ArgumentParser(); ap.add_argument("--refs", required=True); ap.add_argument("--ids", default="01,06")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--port", type=int, default=8388)
ap.add_argument("--out", required=True); ap.add_argument("--face", default="enable", choices=["enable", "disable"]); ap.add_argument("--tag", default=""); ap.add_argument("--W", type=int, default=896); ap.add_argument("--H", type=int, default=1152)
a = ap.parse_args(); C = Path(a.comfy); O = Path(a.out); O.mkdir(parents=True, exist_ok=True); base = f"http://127.0.0.1:{a.port}"
info = P.get(base + "/object_info"); assert "DWPreprocessor" in info, "DWPreprocessor not loaded"
(C / "input/acfs").mkdir(parents=True, exist_ok=True)
def box(im, W, H):
    k = min(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new("RGB", (W, H), (0, 0, 0)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return c
res = []
for r in a.ids.split(","):
    src = next(Path(a.refs).glob(f"ref{r}.*")); dst = C / "input/acfs" / f"p7c_ref{r}.png"
    Image.open(src).convert("RGB").save(dst)
    d = P.defaults(info, "DWPreprocessor"); d.update(image=["1", 0], detect_hand="enable", detect_body="enable", detect_face=a.face,
        resolution=512, bbox_detector="yolox_l.torchscript.pt", pose_estimator="dw-ll_ucoco_384_bs5.torchscript.pt")
    job = {"1": {"class_type": "LoadImage", "inputs": {"image": f"acfs/p7c_ref{r}.png"}}, "2": {"class_type": "DWPreprocessor", "inputs": d},
           "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"phase7c_pose/raw{a.tag}_ref{r}"}}}
    h = P.run(base, job); ims = [im for o in h.get("outputs", {}).values() for im in o.get("images", [])]
    assert len(ims) == 1, h; raw = C / "output" / ims[0]["subfolder"] / ims[0]["filename"]
    sk = box(Image.open(raw).convert("RGB"), a.W, a.H); sk.save(O / f"pose{a.tag}_ref{r}_{a.W}x{a.H}.png")
    ref = box(Image.open(src).convert("RGB"), a.W, a.H)
    m = sk.convert("L").point(lambda v: 255 if v > 20 else 0); ov = ref.copy(); ov.paste(sk, (0, 0), m); ov.save(O / f"overlay{a.tag}_ref{r}.jpg", quality=90)
    shutil.copy(O / f"pose{a.tag}_ref{r}_{a.W}x{a.H}.png", C / "input/acfs" / f"p7c_pose{a.tag}_ref{r}.png")
    lit = sum(1 for v in sk.convert("L").get_flattened_data() if v > 20)
    res.append(dict(ref=r, source=src.name, source_size=Image.open(src).size, raw=str(raw), skeleton=f"pose{a.tag}_ref{r}_{a.W}x{a.H}.png",
                    sha256=hashlib.sha256((O / f"pose{a.tag}_ref{r}_{a.W}x{a.H}.png").read_bytes()).hexdigest(), lit_pixels=lit, settings=d))
    print("POSE", r, src.name, Image.open(src).size, "lit", lit)
json.dump(res, open(O / f"poses{a.tag}.json", "w"), indent=1, default=str); print("P7C_POSE_OK", len(res))
