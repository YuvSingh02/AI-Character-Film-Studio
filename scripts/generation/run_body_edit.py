#!/usr/bin/env python3
"""Phase 3 pre-step: masked body edit of the approved master, face and hair preserved.

Uses CCC 4.01's own edit chain (same models and settings as its "Image Edit" subgraph):
  UNET flux-2-klein-9b-fp8 -> LoRA Flux2-Klein-9B-consistency-V2 @0.35 -> IdentityGuidance(0.3,0.2,0.8,adaptive,
  identity_latent = VAEEncode(reference)) ; prompt -> ReferenceLatent(reference) -> FluxGuidance 4 -> BasicGuider ;
  euler, Flux2Scheduler 20 steps, SamplerCustomAdvanced.
Additions for this task (documented in docs/progress.md):
  * SetLatentNoiseMask: only the body/background region is regenerated (edit mask).
  * ImageCompositeMasked: the original head/hair/neck pixels are pasted back through a feathered protect mask,
    so the face and hair are pixel-identical to the master. The unprotected decode is saved too (*_raw).

Usage:
  python run_body_edit.py --mask-only          # writes masks + overlay preview, no GPU
  python run_body_edit.py                       # 8 variations
"""
import argparse, json, os, shutil, socket, subprocess, time, urllib.request, uuid
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "character/approved/master_F05_s2603051.png"
PROMPT = ("Keep this exact woman: her face, facial features, expression, head, curly hair, skin tone and skin texture stay exactly "
          "as in the reference. Change only her body below the neck to a naturally curvy hourglass figure: a full natural bust, "
          "a slim, clearly defined waist, wider rounded hips and fuller proportionate thighs, healthy and toned, with realistic "
          "natural anatomy and no exaggeration. She wears the same fitted plain white crew-neck t-shirt and high-waisted black "
          "leggings, in the same relaxed front-facing standing pose with her arms at her sides. Same soft natural window light "
          "and plain neutral grey background, same camera and framing from head to mid-thigh. Photorealistic photograph, "
          "natural skin texture, true-to-life colour.")
SEEDS = [2605001, 2605002, 2605003, 2605004, 2605005, 2605006, 2605007, 2605008]


def make_masks(out, head_box, neck_box, feather, hair_box=None):
    W, H = Image.open(MASTER).size
    prot = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(prot)
    d.ellipse(head_box, fill=255)          # head + curly hair
    d.rectangle(neck_box, fill=255)        # neck down to the collar
    if hair_box:
        d.rounded_rectangle(hair_box, radius=60, fill=255)  # lower curls resting on the shoulders
    protect = prot.filter(ImageFilter.GaussianBlur(feather))
    # edit region = everything outside the protected shape, grown a little under the seam
    edit = Image.eval(prot.filter(ImageFilter.MinFilter(2 * (feather // 2) + 1)), lambda v: 255 - v).filter(ImageFilter.GaussianBlur(feather // 2))
    protect.save(out / "mask_protect.png")
    edit.save(out / "mask_edit.png")
    base = Image.open(MASTER).convert("RGB")
    red = Image.new("RGB", (W, H), (255, 0, 0))
    ov = Image.composite(red, base, Image.eval(edit, lambda v: v * 45 // 100))
    ov.save(out / "mask_overlay.jpg", quality=85)
    return W, H


def free_port(start=8388):
    for p in range(start, start + 12):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise SystemExit("no free port")


def get(u):
    with urllib.request.urlopen(u, timeout=30) as r:
        return json.loads(r.read())


def post(u, d):
    rq = urllib.request.Request(u, json.dumps(d).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(rq, timeout=30) as r:
        return json.loads(r.read())


def api_prompt(W, H, seed, prefix):
    L = lambda n, s=0: [str(n), s]
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux-2-klein-9b-fp8.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": L(1), "lora_name": "Flux2-Klein-9B-consistency-V2.safetensors", "strength_model": 0.35}},
        "3": {"class_type": "LoadImage", "inputs": {"image": "acfs/master.png"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "5": {"class_type": "VAEEncode", "inputs": {"pixels": L(3), "vae": L(4)}},
        "6": {"class_type": "IdentityGuidance", "inputs": {"model": L(2), "identity_latent": L(5), "strength": 0.3, "start_percent": 0.2, "end_percent": 0.8, "mode": "adaptive"}},
        "7": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}},
        "8": {"class_type": "CLIPTextEncode", "inputs": {"text": PROMPT, "clip": L(7)}},
        "9": {"class_type": "ReferenceLatent", "inputs": {"conditioning": L(8), "latent": L(5)}},
        "10": {"class_type": "FluxGuidance", "inputs": {"conditioning": L(9), "guidance": 4}},
        "11": {"class_type": "BasicGuider", "inputs": {"model": L(6), "conditioning": L(10)}},
        "12": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "13": {"class_type": "Flux2Scheduler", "inputs": {"steps": 20, "width": W, "height": H}},
        "14": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "15": {"class_type": "LoadImageMask", "inputs": {"image": "acfs/mask_edit.png", "channel": "red"}},
        "16": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": L(5), "mask": L(15)}},
        "17": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": L(14), "guider": L(11), "sampler": L(12), "sigmas": L(13), "latent_image": L(16)}},
        "18": {"class_type": "VAEDecode", "inputs": {"samples": L(17), "vae": L(4)}},
        "19": {"class_type": "LoadImageMask", "inputs": {"image": "acfs/mask_protect.png", "channel": "red"}},
        "20": {"class_type": "ImageCompositeMasked", "inputs": {"destination": L(18), "source": L(3), "x": 0, "y": 0, "resize_source": False, "mask": L(19)}},
        "21": {"class_type": "SaveImage", "inputs": {"images": L(20), "filename_prefix": prefix}},
        "22": {"class_type": "SaveImage", "inputs": {"images": L(18), "filename_prefix": prefix + "_raw"}},
    }


def sheets(out, results, face_box, font):
    orig = Image.open(MASTER).convert("RGB")
    tiles = [("ORIGINAL 09", orig)] + [(f"V{i+1}  seed {r['seed']}", Image.open(r["final"]).convert("RGB")) for i, r in enumerate(results)]
    raws = [("ORIGINAL 09", orig)] + [(f"V{i+1} raw (no face protect)", Image.open(r["raw"]).convert("RGB")) for i, r in enumerate(results)]

    def grid(items, crop, tw, th, name):
        lab, cols = 40, 3
        rows = (len(items) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw, rows * (th + lab)), (24, 24, 24))
        dr = ImageDraw.Draw(sh)
        for k, (t, im) in enumerate(items):
            im = im.crop(crop) if crop else im
            im = im.resize((tw, th))
            x, y = (k % cols) * tw, (k // cols) * (th + lab)
            sh.paste(im, (x, y + lab))
            dr.text((x + 10, y + 6), t, fill=(255, 210, 0), font=font)
        p = out / name
        sh.save(p, quality=88)
        return str(p)

    fw, fh = face_box[2] - face_box[0], face_box[3] - face_box[1]
    return [grid(tiles, None, 480, 635, "sheet_full_body.jpg"),
            grid(tiles, face_box, 420, int(420 * fh / fw), "sheet_face_crops_final.jpg"),
            grid(raws, face_box, 420, int(420 * fh / fw), "sheet_face_crops_raw.jpg")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
    ap.add_argument("--out", default=str(REPO / "character/body_edit"))
    ap.add_argument("--head-box", default="300,0,790,470")   # ellipse x0,y0,x1,y1 (1088x1440 master)
    ap.add_argument("--neck-box", default="440,300,650,470")
    ap.add_argument("--hair-box", default="315,240,780,505")
    ap.add_argument("--face-box", default="330,40,760,520")  # crop for the face sheets
    ap.add_argument("--feather", type=int, default=20)
    ap.add_argument("--mask-only", action="store_true")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    hb, nb, fb, hrb = (tuple(int(v) for v in s.split(",")) for s in (a.head_box, a.neck_box, a.face_box, a.hair_box))
    W, H = make_masks(out, hb, nb, a.feather, hrb)
    print("masks + overlay written:", out / "mask_overlay.jpg")
    if a.mask_only:
        return
    comfy = Path(a.comfy)
    inp = comfy / "input/acfs"; inp.mkdir(parents=True, exist_ok=True)
    shutil.copy(MASTER, inp / "master.png")
    shutil.copy(out / "mask_edit.png", inp / "mask_edit.png")
    shutil.copy(out / "mask_protect.png", inp / "mask_protect.png")
    port = free_port()
    env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    srv = subprocess.Popen([str(comfy / "venv/bin/python"), "main.py", "--listen", "127.0.0.1", "--port", str(port), "--disable-auto-launch"],
                           cwd=comfy, stdout=open(out / "comfy_server.log", "w"), stderr=subprocess.STDOUT, env=env)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                if str(port) in get(base + "/system_stats")["system"]["argv"]:
                    break
            except Exception:
                pass
            if srv.poll() is not None:
                raise SystemExit("ComfyUI exited, see comfy_server.log")
            time.sleep(2)
        results = []
        for i, seed in enumerate(SEEDS, 1):
            prefix = f"body_edit/V{i}_s{seed}"
            t0 = time.time()
            pid = post(base + "/prompt", {"prompt": api_prompt(W, H, seed, prefix), "client_id": str(uuid.uuid4())})["prompt_id"]
            while True:
                h = get(f"{base}/history/{pid}")
                if pid in h and h[pid].get("status", {}).get("completed") is not None:
                    break
                time.sleep(1)
            st = h[pid]["status"]
            if st.get("status_str") != "success":
                raise SystemExit(f"V{i} failed: {json.dumps(st)[:1500]}")
            o = h[pid]["outputs"]
            f = lambda nid: str(comfy / "output" / o[nid]["images"][0]["subfolder"] / o[nid]["images"][0]["filename"])
            r = {"v": i, "seed": seed, "final": f("21"), "raw": f("22"), "seconds": round(time.time() - t0, 1)}
            results.append(r)
            print(f"V{i} seed {seed}: {r['seconds']}s", flush=True)
        try:
            font = ImageFont.load_default(size=26)
        except TypeError:
            font = ImageFont.load_default()
        sh = sheets(out, results, fb, font)
        (out / "manifest.json").write_text(json.dumps({"prompt": PROMPT, "master": str(MASTER), "masks": {"head_box": hb, "neck_box": nb, "hair_box": hrb, "feather": a.feather},
                                                       "chain": "CCC 4.01 edit chain + SetLatentNoiseMask + ImageCompositeMasked", "results": results, "sheets": sh}, indent=2))
        print("SHEETS", *sh)
        print("BODY_EDIT_OK", len(results))
    finally:
        srv.terminate()
        try:
            srv.wait(30)
        except Exception:
            srv.kill()


if __name__ == "__main__":
    main()
