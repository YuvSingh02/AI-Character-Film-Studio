#!/usr/bin/env python3
"""Phase 9C post: validate each editor-sent job (both LoRAs + pose LoRA, 8 steps, skeleton is the only LoadImage),
face crops (AutoCropFaces, as 7A-9B), metadata, and PRIVATE sheets (they contain the owner's references; never commit):
  sheets_private/compare/NN.jpg : Reference | F05 master | Phase 9B | pose 0.4 | pose 0.6   (+ face row under each)
  sheets_private/pose/NN.jpg    : Reference overlay | skeleton | pose 0.4 | pose 0.6"""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import run_ccc_pilot as P
ap = argparse.ArgumentParser(); ap.add_argument("--ev", required=True); ap.add_argument("--wf", required=True); ap.add_argument("--pose", required=True)
ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--port", type=int, default=8388)
ap.add_argument("--refs", default="/workspace/p9b_private/references"); ap.add_argument("--out", required=True)
a = ap.parse_args(); E, R, C, O = Path(a.ev), Path(a.repo), Path(a.comfy), Path(a.out); base = f"http://127.0.0.1:{a.port}"
cfg = json.load(open(R / "configs/phase9b_pilot_prompts.json")); B = {i["id"]: i for i in cfg["images"]}
plan = json.load(open(Path(a.wf) / "plan.json")); info = P.get(base + "/object_info")
rows = {}
for l in (E / "results.jsonl").read_text().splitlines():
    if l.strip(): r = json.loads(l); rows[r["prompt_id"]] = r
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def crop(src, key):
    shutil.copy(src, C / "input/acfs" / f"p9c_{key}.png"); c = P.defaults(info, "AutoCropFaces"); c.update(image=["1", 0], number_of_faces=1)
    h = P.run(base, {"1": {"class_type": "LoadImage", "inputs": {"image": f"acfs/p9c_{key}.png"}}, "2": {"class_type": "AutoCropFaces", "inputs": c},
                     "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"phase9c_faces/{key}"}}})
    ims = [im for o in h.get("outputs", {}).values() for im in o.get("images", [])]
    return str(C / "output" / ims[0]["subfolder"] / ims[0]["filename"]) if ims else None
EL = "krea/style/krea-smartphone-photo-slider.safetensors"; meta, fails = [], []
for p in plan:
    it = B[p["src_id"]]; r = rows.get(p["prompt_id"]); probs = []
    if not r: fails.append((p["prompt_id"], ["missing"])); continue
    s = json.load(open(E / "sent" / (Path(r["file"]).stem + ".json"))); g = lambda n, k: s.get(n, {}).get("inputs", {}).get(k)
    want = {("1", "unet_name"): cfg["unet"], ("28", "lora_name"): "krea/" + cfg["lora_file"], ("28", "strength_model"): 0.96,
            ("105", "lora_name"): EL, ("105", "strength_model"): 0.6,
            ("101", "lora_name"): "krea/pose/krea2_turbo_openpose_controlnet.safetensors", ("101", "strength_model"): p["pose_strength"],
            ("100", "kv_cache"): True, ("102", "image"): f"acfs/p9c_pose_ref{p['ref']}.png", ("103", "prompt"): it["prompt"], ("4", "text"): it["prompt"],
            ("6", "width"): it["width"], ("6", "height"): it["height"], ("7", "seed"): it["seed"], ("7", "steps"): 8, ("7", "cfg"): 1,
            ("7", "sampler_name"): "er_sde", ("7", "scheduler"): "simple", ("29", "strength"): 0.02, ("104", "reference_latents_method"): "index_timestep_zero"}
    for (n, k), v in want.items():
        if g(n, k) != v: probs.append(f"{n}.{k}={g(n, k)!r} want {v!r}")
    if [n for n, x in s.items() if x.get("class_type") == "LoadImage"] != ["102"]: probs.append("LoadImage nodes")
    if not (g("7", "model") == ["101", 0] and g("101", "model") == ["105", 0] and g("105", "model") == ["28", 0] and g("28", "model") == ["100", 0] and g("7", "positive") == ["104", 0]):
        probs.append("model/conditioning wiring")
    if r["status"] != "success" or len(r["outputs"]) != 1: probs.append(f"status {r['status']}")
    img = C / "output" / r["outputs"][0]["subfolder"] / r["outputs"][0]["filename"] if r["outputs"] else None; face = None
    if img and img.exists():
        im = Image.open(img)
        if im.size != (it["width"], it["height"]): probs.append(f"size {im.size}")
        if max(ImageStat.Stat(im.convert("L")).stddev) < 3: probs.append("blank")
        face = crop(img, p["prompt_id"])
    if not face: probs.append("no face crop")
    meta.append(dict(prompt_id=p["prompt_id"], ref=p["ref"], seed=it["seed"], pose_strength=p["pose_strength"], image=str(img),
                     sha256=sha(img) if img and img.exists() else None, seconds=r.get("seconds"), face=face, problems=probs))
    if probs: fails.append((p["prompt_id"], probs))
F9 = C / "output/phase9b_faces"; master_face = str(F9 / "MASTER_00001_.png"); master = str(R / "character/approved/master_F05_s2603051.png")
json.dump({"images": meta, "master_face": master_face, "fails": fails}, open(E / "metadata.json", "w"), indent=1)
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (24, 24, 24))
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else: ImageDraw.Draw(t).text((10, h // 2), "not available", fill=(255, 90, 90), font=F(18))
    return t
(O / "compare").mkdir(parents=True, exist_ok=True); (O / "pose").mkdir(parents=True, exist_ok=True)
for ref in sorted({m["ref"] for m in meta}):
    ms = sorted([m for m in meta if m["ref"] == ref], key=lambda m: m["pose_strength"]); seed = ms[0]["seed"]
    refp = next(Path(a.refs).glob(f"ref{ref}.*")); p9b = next((C / "output/phase9b").glob(f"P9B_{ref}_*.png")); f9b = F9 / f"P9B_{ref}_00001_.png"
    cols = [("Reference (private)", refp, None), ("F05 master", master, master_face), (f"Phase 9B (no pose) s{seed}", p9b, f9b)] + \
           [(f"Pose {m['pose_strength']}  s{seed}", m["image"], m["face"]) for m in ms]
    W, H, FW, L = 480, 620, 300, 36; sh = Image.new("RGB", (5 * (W + 8), L + H + FW + 8), (12, 12, 12)); d = ImageDraw.Draw(sh)
    for i, (lab, im, fc) in enumerate(cols):
        x = i * (W + 8); d.text((x + 6, 8), lab, fill=(255, 210, 0), font=F(20)); sh.paste(tile(im, W, H), (x, L))
        if fc: sh.paste(tile(fc, FW, FW), (x + (W - FW) // 2, L + H + 8))
    sh.save(O / "compare" / f"{ref}.jpg", quality=92)
    pc = [("Reference + skeleton", Path(a.pose) / f"overlay_ref{ref}.jpg"), ("Skeleton (only image input)", next(Path(a.pose).glob(f"pose_ref{ref}_*.png")))] + \
         [(f"Pose {m['pose_strength']}", m["image"]) for m in ms]
    ps = Image.new("RGB", (4 * (W + 8), L + H), (12, 12, 12)); d = ImageDraw.Draw(ps)
    for i, (lab, im) in enumerate(pc): x = i * (W + 8); d.text((x + 6, 8), lab, fill=(255, 210, 0), font=F(20)); ps.paste(tile(im, W, H), (x, L))
    ps.save(O / "pose" / f"{ref}.jpg", quality=92)
print("P9C_POST_OK" if not fails else f"P9C_POST_FAIL {fails}", len(meta))
