#!/usr/bin/env python3
"""Phase 9D post for the pose-guided shots: validate each editor-sent job (F05 0.96 -> Elusarca 0.6 -> pose LoRA 0.4,
8 steps, skeleton = the only LoadImage), face crop (AutoCropFaces), metadata. Text-only shots are validated by p7a_post.py."""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageStat
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import run_ccc_pilot as P
ap = argparse.ArgumentParser(); ap.add_argument("--ev", required=True); ap.add_argument("--wf", required=True); ap.add_argument("--config", required=True)
ap.add_argument("--skel", default="acfs/p9d_pose_r512_ref{ref}.png"); ap.add_argument("--tag", default="phase9d")
ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--port", type=int, default=8388)
a = ap.parse_args(); E, R, C = Path(a.ev), Path(a.repo), Path(a.comfy); base = f"http://127.0.0.1:{a.port}"
cfg = json.load(open(R / a.config)); B = {i["id"]: i for i in cfg["images"]}; plan = json.load(open(Path(a.wf) / "plan.json")); info = P.get(base + "/object_info")
rows = {json.loads(l)["prompt_id"]: json.loads(l) for l in (E / "results.jsonl").read_text().splitlines() if l.strip()}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); EL = "krea/style/krea-smartphone-photo-slider.safetensors"
def crop(src, key):
    shutil.copy(src, C / "input/acfs" / f"{a.tag}_{key}.png"); c = P.defaults(info, "AutoCropFaces"); c.update(image=["1", 0], number_of_faces=1)
    h = P.run(base, {"1": {"class_type": "LoadImage", "inputs": {"image": f"acfs/{a.tag}_{key}.png"}}, "2": {"class_type": "AutoCropFaces", "inputs": c},
                     "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"{a.tag}_faces/{key}"}}})
    ims = [im for o in h.get("outputs", {}).values() for im in o.get("images", [])]
    return str(C / "output" / ims[0]["subfolder"] / ims[0]["filename"]) if ims else None
meta, fails = [], []
for p in plan:
    it = B[p["src_id"]]; r = rows.get(p["prompt_id"]); probs = []
    if not r: fails.append((p["prompt_id"], ["missing"])); continue
    s = json.load(open(E / "sent" / (Path(r["file"]).stem + ".json"))); g = lambda n, k: s.get(n, {}).get("inputs", {}).get(k)
    want = {("1", "unet_name"): cfg["unet"], ("28", "lora_name"): "krea/" + cfg["lora_file"], ("28", "strength_model"): 0.96, ("105", "lora_name"): EL, ("105", "strength_model"): 0.6,
            ("101", "lora_name"): "krea/pose/krea2_turbo_openpose_controlnet.safetensors", ("101", "strength_model"): 0.4, ("100", "kv_cache"): True,
            ("102", "image"): a.skel.format(ref=p["ref"]), ("103", "prompt"): it["prompt"], ("4", "text"): it["prompt"], ("6", "width"): it["width"], ("6", "height"): it["height"],
            ("7", "seed"): it["seed"], ("7", "steps"): 8, ("7", "cfg"): 1, ("7", "sampler_name"): "er_sde", ("7", "scheduler"): "simple", ("29", "strength"): 0.02,
            ("104", "reference_latents_method"): "index_timestep_zero"}
    probs += [f"{n}.{k}={g(n, k)!r} want {v!r}" for (n, k), v in want.items() if g(n, k) != v]
    if [n for n, x in s.items() if x.get("class_type") == "LoadImage"] != ["102"]: probs.append("LoadImage nodes")
    if not (g("7", "model") == ["101", 0] and g("101", "model") == ["105", 0] and g("105", "model") == ["28", 0] and g("28", "model") == ["100", 0] and g("7", "positive") == ["104", 0]): probs.append("wiring")
    if r["status"] != "success" or len(r["outputs"]) != 1: probs.append(f"status {r['status']}")
    img = C / "output" / r["outputs"][0]["subfolder"] / r["outputs"][0]["filename"] if r["outputs"] else None; face = None
    if img and img.exists():
        im = Image.open(img)
        if im.size != (it["width"], it["height"]): probs.append(f"size {im.size}")
        if max(ImageStat.Stat(im.convert("L")).stddev) < 3: probs.append("blank")
        face = crop(img, p["src_id"])
    meta.append(dict(id=p["src_id"], prompt_id=p["prompt_id"], ref=p["ref"], seed=it["seed"], mode="pose 0.4", image=str(img), sha256=sha(img) if img and img.exists() else None,
                     seconds=r.get("seconds"), face=face, problems=probs))
    if [x for x in probs if x != "no face crop"]: fails.append((p["prompt_id"], probs))
json.dump({"images": meta, "fails": fails}, open(E / "metadata.json", "w"), indent=1)
print("P9D_POSE_POST_OK" if not fails else f"P9D_POSE_POST_FAIL {fails}", len(meta), "| no face crop:", sum(1 for m in meta if not m["face"]))
