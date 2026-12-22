#!/usr/bin/env python3
"""Phase 7C post: validate each editor-sent job, face crops (AutoCropFaces, same job as 7A/7B), metadata, and sheets:
  sheets/compare_refNN.jpg : Reference | Previous (7B) | pose 0.8 | pose 1.0
  sheets/faces_7c.jpg      : F05 master | Previous | 0.8 | 1.0 (per reference)
No image is modified."""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import run_ccc_pilot as P
ap = argparse.ArgumentParser(); ap.add_argument("--ev", required=True); ap.add_argument("--wf", required=True); ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--port", type=int, default=8388); a = ap.parse_args()
E, R, C = Path(a.ev), Path(a.repo), Path(a.comfy); base = f"http://127.0.0.1:{a.port}"
cfg = json.load(open(R / "configs/phase7b_instagram_prompts.json")); B = {i["id"]: i for i in cfg["images"]}
plan = json.load(open(Path(a.wf) / "plan.json")); info = P.get(base + "/object_info")
rows = {}
for l in (E / "results.jsonl").read_text().splitlines():
    if l.strip(): r = json.loads(l); rows[r["prompt_id"]] = r
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
(C / "input/acfs").mkdir(parents=True, exist_ok=True)
def crop(src, key):
    shutil.copy(src, C / "input/acfs" / f"p7c_{key}.png"); c = P.defaults(info, "AutoCropFaces"); c.update(image=["1", 0], number_of_faces=1)
    h = P.run(base, {"1": {"class_type": "LoadImage", "inputs": {"image": f"acfs/p7c_{key}.png"}}, "2": {"class_type": "AutoCropFaces", "inputs": c},
                     "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"phase7c_faces/{key}"}}})
    ims = [im for o in h.get("outputs", {}).values() for im in o.get("images", [])]
    return str(C / "output" / ims[0]["subfolder"] / ims[0]["filename"]) if ims else None
meta, fails = [], []
for p in plan:
    it = B[p["src_id"]]; r = rows.get(p["prompt_id"]); probs = []
    if not r: fails.append((p["prompt_id"], ["missing"])); continue
    s = json.load(open(E / "sent" / (Path(r["file"]).stem + ".json"))); g = lambda n, k: s.get(n, {}).get("inputs", {}).get(k)
    want = {("1", "unet_name"): cfg["unet"], ("28", "lora_name"): "krea/" + cfg["lora_file"], ("28", "strength_model"): 0.96,
            ("101", "lora_name"): "krea/pose/krea2_turbo_openpose_controlnet.safetensors", ("101", "strength_model"): p["pose_strength"],
            ("100", "kv_cache"): True, ("102", "image"): f"acfs/p7c_pose_ref{p['ref']}.png", ("103", "prompt"): it["prompt"], ("4", "text"): it["prompt"],
            ("6", "width"): it["width"], ("6", "height"): it["height"], ("7", "seed"): it["seed"], ("7", "steps"): 10, ("7", "cfg"): 1,
            ("7", "sampler_name"): "er_sde", ("7", "scheduler"): "simple", ("29", "strength"): 0.02, ("104", "reference_latents_method"): "index_timestep_zero"}
    for (n, k), v in want.items():
        if g(n, k) != v: probs.append(f"{n}.{k}={g(n, k)!r} want {v!r}")
    li = [n for n, x in s.items() if x.get("class_type") == "LoadImage"]
    if li != ["102"]: probs.append(f"LoadImage nodes {li}")
    if s["7"]["inputs"]["positive"] != ["104", 0] or s["7"]["inputs"]["model"] != ["101", 0]: probs.append("KSampler wiring")
    if r["status"] != "success" or len(r["outputs"]) != 1: probs.append(f"status {r['status']}")
    img = C / "output" / r["outputs"][0]["subfolder"] / r["outputs"][0]["filename"] if r["outputs"] else None
    face = None
    if img and img.exists():
        im = Image.open(img)
        if im.size != (it["width"], it["height"]): probs.append(f"size {im.size}")
        if max(ImageStat.Stat(im.convert("L")).stddev) < 3: probs.append("blank")
        face = crop(img, p["prompt_id"])
    if not face: probs.append("no face crop")
    meta.append(dict(prompt_id=p["prompt_id"], ref=p["ref"], src_id=p["src_id"], seed=it["seed"], pose_strength=p["pose_strength"], prompt=it["prompt"],
                     image=str(img), sha256=sha(img) if img and img.exists() else None, seconds=r.get("seconds"), face=face, problems=probs))
    if probs: fails.append((p["prompt_id"], probs))
prevF = {i: next((C / "output/phase7b_faces").glob(f"{i}_0*.png"), None) for i in B}; prevI = {i: next((C / "output/phase7b").glob(f"{i}_s{B[i]['seed']}_*.png"), None) for i in B}
master = next((C / "output/phase7b_faces").glob("MASTER_*.png"))
json.dump({"images": meta, "previous": {k: str(prevI[k]) for k in {m['src_id'] for m in meta}}, "master_face": str(master)}, open(E / "metadata.json", "w"), indent=1)
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28))
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); k = min(w / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return t
(E / "sheets").mkdir(exist_ok=True); W, H, L = 520, 670, 40
refs = sorted({m["ref"] for m in meta}); fs = Image.new("RGB", (4 * 300 + 30, len(refs) * 340), (14, 14, 14)); fd = ImageDraw.Draw(fs)
for j, r in enumerate(refs):
    ms = sorted([m for m in meta if m["ref"] == r], key=lambda m: m["pose_strength"]); sid = ms[0]["src_id"]
    refp = next((R / "benchmarks/phase7b/refs_private").glob(f"ref{r}.*"))
    cols = [(f"{r} Reference", refp), (f"Previous 7B {B[sid]['variant']} s{B[sid]['seed']}", prevI[sid])] + [(f"Pose {m['pose_strength']}  s{m['seed']}", m["image"]) for m in ms]
    sh = Image.new("RGB", (4 * W + 30, H + L), (14, 14, 14)); d = ImageDraw.Draw(sh)
    for i, (lab, p) in enumerate(cols):
        x = i * (W + 10); d.text((x + 8, 8), lab, fill=(255, 210, 0), font=F(22)); sh.paste(tile(p, W, H), (x, L))
    sh.save(E / "sheets" / f"compare_ref{r}.jpg", quality=92)
    fcols = [("F05 master", master), ("Previous", prevF[sid])] + [(f"Pose {m['pose_strength']}", m["face"]) for m in ms]
    for i, (lab, p) in enumerate(fcols):
        x = i * 310; fd.text((x + 6, j * 340 + 6), f"{r} {lab}", fill=(255, 210, 0), font=F(18)); fs.paste(tile(p, 300, 300), (x, j * 340 + 34))
fs.save(E / "sheets" / "faces_7c.jpg", quality=92)
for f in fails: print("FAIL", f)
print(("P7C_POST_OK" if not fails else f"P7C_POST_FAIL {len(fails)}"), len(meta)); sys.exit(1 if fails else 0)
