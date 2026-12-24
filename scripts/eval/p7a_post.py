#!/usr/bin/env python3
"""Phase 7A post-processing (after run_ui_batch.py, before manual QC). No image is modified.
  validate : from the exact prompt the editor sent and each output PNG: success, 1 output, PNG 896x1152, not blank,
             seed / prompt / LoRA 0.96 ckpt 1000 / Mick settings (fp8 Turbo, qwen3vl_4b_fp8_scaled krea2, wan_2.1_vae,
             10 steps, cfg 1, er_sde, simple, denoise 1, batch 1, ImageAddNoise 0.02) -> validation.json
  faces    : face crop (AutoCropFaces, same job as every earlier audit) + face count up to 8 (advisory duplicate flag)
  sheets   : numbered contact sheets (10 per sheet), face comparison sheets (F05 | crop, 5 per sheet),
             one review page per image (image + F05 face + crop), metadata.json (prompt, seed, sha256, timing)
Usage: p7a_post.py --ev benchmarks/phase7a/run [--offline]
"""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
ap = argparse.ArgumentParser()
ap.add_argument("--ev", required=True); ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--port", type=int, default=8388)
ap.add_argument("--config", default="configs/phase7a_lifestyle_prompts.json"); ap.add_argument("--tag", default="phase7a")
ap.add_argument("--allow-no-face", action="store_true", help="a missing face crop is only noted (7D has small and turned faces)")
ap.add_argument("--offline", action="store_true", help="test mode: no ComfyUI (the image stands in for the face crop)")
a = ap.parse_args()
E, R, C = Path(a.ev), Path(a.repo), Path(a.comfy); base = f"http://127.0.0.1:{a.port}"
cfg = json.load(open(R / a.config)); FD = a.tag + "_faces"; byid = {i["id"]: i for i in cfg["images"]}
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()
MASTER = R / "character/approved/master_F05_s2603051.png"
WANT = {"1": ("UNETLoader", {"unet_name": cfg["unet"]}), "2": ("CLIPLoader", {"clip_name": "qwen3vl_4b_fp8_scaled.safetensors", "type": "krea2"}),
        "3": ("VAELoader", {"vae_name": "wan_2.1_vae.safetensors"}),
        "6": ("EmptyLatentImage", {"batch_size": cfg["batch_size"]}),  # width/height checked per image below
        "7": ("KSampler", {"steps": cfg["steps"], "cfg": cfg["cfg"], "sampler_name": cfg["sampler"], "scheduler": cfg["scheduler"], "denoise": 1}),
        "28": ("LoraLoaderModelOnly", {"lora_name": "krea/" + cfg["lora_file"], "strength_model": cfg["lora_strength"]}),
        "29": ("ImageAddNoise", {"strength": 0.02})}
rows = [json.loads(l) for l in (E / "results.jsonl").read_text().splitlines() if l.strip()]
last = {}
for r in rows:
    last[r["prompt_id"]] = r  # one record per image (the batch never retries)
rows = [last[i["id"]] for i in cfg["images"] if i["id"] in last]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
if not a.offline:
    import run_ccc_pilot as P
    info = P.get(base + "/object_info")
(C / "input/acfs").mkdir(parents=True, exist_ok=True)


def crop(src, key, n):
    if a.offline:
        return [str(src)] if n == 1 else None
    shutil.copy(src, C / "input/acfs" / f"{a.tag}_{key}.png")
    c = P.defaults(info, "AutoCropFaces"); c.update(image=["1", 0], number_of_faces=n)
    if n > 1:
        c.update(max_faces_per_image=n, start_index=0)
    job = {"1": {"class_type": "LoadImage", "inputs": {"image": f"acfs/{a.tag}_{key}.png"}}, "2": {"class_type": "AutoCropFaces", "inputs": c},
           "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": f"{FD}/{'count_' if n > 1 else ''}{key}"}}}
    h = P.run(base, job)
    return [str(C / "output" / im["subfolder"] / im["filename"]) for o in h.get("outputs", {}).values() for im in o.get("images", [])]


master_face = (crop(MASTER, "MASTER", 1) or [None])[0]
meta, fails = [], []
for r in rows:
    it = byid[r["prompt_id"]]; probs = []
    sent = json.load(open(E / "sent" / (Path(r["file"]).stem + ".json")))
    for nid, (cls, want) in WANT.items():
        n = sent.get(nid, {})
        if nid == "28" and not it.get("character", True):  # 7D scenery/food: the LoRA must be absent and the model unpatched
            if n or sent.get("7", {}).get("inputs", {}).get("model") != ["1", 0]: probs.append("LoRA not bypassed")
            continue
        if n.get("class_type") != cls: probs.append(f"node {nid} {n.get('class_type')} != {cls}")
        for k, v in want.items():
            if nid == "7" and k == "steps" and it.get("steps") is not None: v = it["steps"]  # 9A arm A8: 8 steps on purpose
            if n.get("inputs", {}).get(k) != v: probs.append(f"{cls}.{k}={n.get('inputs', {}).get(k)!r} want {v!r}")
    if it.get("extra_lora"):  # 9A extended: style LoRA chained #28 -> X -> KSampler, at the configured strength
        ex = it["extra_lora"]; xs = [k for k, v in sent.items() if v.get("class_type") == "LoraLoaderModelOnly" and v["inputs"].get("lora_name") == ex["name"]]
        if len(xs) != 1: probs.append(f"style LoRA {ex['name']} sent {len(xs)}x")
        else:
            xv = sent[xs[0]]["inputs"]
            if xv.get("strength_model") != ex["strength"]: probs.append(f"style LoRA strength {xv.get('strength_model')} want {ex['strength']}")
            if xv.get("model") != ["28", 0] or sent.get("7", {}).get("inputs", {}).get("model") != [xs[0], 0]: probs.append("style LoRA not chained 28 -> X -> 7")
    elif it.get("character", True) and sent.get("7", {}).get("inputs", {}).get("model") != ["28", 0]: probs.append("KSampler model is not the character LoRA")
    W, H = it.get("width", cfg["width"]), it.get("height", cfg["height"])
    if (sent.get("6", {}).get("inputs", {}).get("width"), sent.get("6", {}).get("inputs", {}).get("height")) != (W, H): probs.append("latent size")
    if sent.get("7", {}).get("inputs", {}).get("seed") != it["seed"]: probs.append("seed")
    if sent.get("4", {}).get("inputs", {}).get("text") != it["prompt"]: probs.append("prompt text differs")
    if r["status"] != "success" or len(r["outputs"]) != 1: probs.append(f"status {r['status']} outputs {len(r['outputs'])}")
    img = C / "output" / r["outputs"][0]["subfolder"] / r["outputs"][0]["filename"] if r["outputs"] else None
    face, nfaces = None, None
    if img and img.exists():
        im = Image.open(img)
        if im.size != (W, H): probs.append(f"size {im.size}")
        if max(ImageStat.Stat(im.convert("L")).stddev) < 3: probs.append("blank")
        if it.get("character", True):
            face = (crop(img, it["id"], 1) or [None])[0]
            cnt = crop(img, it["id"], 8); nfaces = len(cnt) if cnt is not None else None
    else:
        probs.append("output missing")
    if not face and it.get("character", True) and not a.allow_no_face: probs.append("no face crop")
    m = {"n": it["n"], "id": it["id"], "title": it["title"], "seed": it["seed"], "prompt": it["prompt"], "image": str(img) if img else None,
         "sha256": sha(img) if img and img.exists() else None, "seconds": r.get("seconds"), "face": face, "faces_detected": nfaces,
         "advisory": "more than one face detected" if (nfaces or 0) > 1 else "", "problems": probs}
    meta.append(m)
    if probs: fails.append((it["id"], probs))
missing = [i["id"] for i in cfg["images"] if i["id"] not in last]
json.dump({"images": meta, "missing": missing, "master_face": master_face,
           "settings": {k: cfg[k] for k in ("checkpoint", "lora_file", "lora_strength", "unet", "width", "height", "steps", "cfg", "sampler", "scheduler", "batch_size")}},
          open(E / "metadata.json", "w"), indent=1)


def tile(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28))
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else:
        ImageDraw.Draw(t).text((8, h // 2), "no face found", fill=(255, 90, 90), font=F(18))
    return t


(E / "sheets").mkdir(exist_ok=True); (E / "review").mkdir(exist_ok=True)
for s in range(0, len(meta), 10):
    TW, TH, L = 448, 576, 40; sh = Image.new("RGB", (5 * TW, 2 * (TH + L)), (14, 14, 14)); d = ImageDraw.Draw(sh)
    for j, m in enumerate(meta[s:s + 10]):
        x, y = (j % 5) * TW, (j // 5) * (TH + L)
        d.text((x + 8, y + 8), f"{m['n']}  {m['title']}  s{m['seed']}", fill=(255, 210, 0), font=F(20)); sh.paste(tile(m["image"], TW, TH), (x, y + L))
    sh.save(E / "sheets" / f"contact_{s // 10 + 1:02d}.jpg", quality=92)
for s in range(0, len(meta), 5):
    FW, L = 360, 36; sh = Image.new("RGB", (2 * FW + 20, 5 * (FW + L)), (14, 14, 14)); d = ImageDraw.Draw(sh)
    for j, m in enumerate(meta[s:s + 5]):
        y = j * (FW + L); d.text((8, y + 6), f"F05 master  |  {m['n']} {m['title']}", fill=(255, 210, 0), font=F(20))
        sh.paste(tile(master_face, FW, FW), (0, y + L)); sh.paste(tile(m["face"], FW, FW), (FW + 20, y + L))
    sh.save(E / "sheets" / f"faces_{s // 5 + 1:02d}.jpg", quality=92)
for m in meta:  # 500-px review page: image + F05 face + crop
    pg = Image.new("RGB", (500, 860), (0, 0, 0)); d = ImageDraw.Draw(pg)
    d.text((4, 2), f"{m['n']} {m['title']} s{m['seed']} faces={m['faces_detected']}", fill=(255, 220, 0), font=F(13))
    pg.paste(tile(m["image"], 470, 605), (15, 18)); pg.paste(tile(master_face, 235, 235), (5, 625)); pg.paste(tile(m["face"], 235, 235), (260, 625))
    pg.save(E / "review" / f"{m['n']}.jpg", quality=93)
for f in fails: print("FAIL", f)
for m in meta:
    if m["advisory"]: print("ADVISORY", m["id"], m["advisory"], m["faces_detected"])
print((f"{a.tag.replace('phase', 'P').upper()}_POST_OK" if not fails and not missing else f"P7A_POST_FAIL {len(fails)} missing {missing}"), len(meta))
sys.exit(1 if fails or missing else 0)
