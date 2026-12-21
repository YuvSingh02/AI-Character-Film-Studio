#!/usr/bin/env python3
"""Phase 3 pilot: 12 CCC 'Image Edit' passes from the approved master, plus face crops for comparison.

Each shot = one CCC 4.01 Image Edit pass (settings copied from the CCC subgraph, see configs/phase3_pilot.json).
Face crops use CCC's own AutoCropFaces node (RetinaFace) in a separate job, so a profile with no detectable face
cannot fail the generation itself.

Usage: python run_ccc_pilot.py [--comfy /workspace/acfs-env/ComfyUI] [--out character/pilot]
"""
import argparse, json, os, shutil, socket, subprocess, time, urllib.request, uuid
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "character/approved/master_F05_s2603051.png"
CFG = REPO / "configs/phase3_pilot.json"


def free_port(start=8388):
    for p in range(start, start + 12):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise SystemExit("no free port")


def get(u):
    with urllib.request.urlopen(u, timeout=60) as r:
        return json.loads(r.read())


def post(u, d):
    rq = urllib.request.Request(u, json.dumps(d).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(rq, timeout=60) as r:
        return json.loads(r.read())


def defaults(info, cls):
    """Default values for every widget input of a node class (from /object_info)."""
    spec = info[cls]["input"]
    out = {}
    for name, desc in list(spec.get("required", {}).items()) + list(spec.get("optional", {}).items()):
        typ, opts = desc[0], (desc[1] if len(desc) > 1 and isinstance(desc[1], dict) else {})
        if isinstance(typ, list):
            out[name] = opts.get("default", typ[0])
        elif "default" in opts:
            out[name] = opts["default"]
    return out


def edit_prompt(text, w, h, seed, prefix):
    L = lambda n, s=0: [str(n), s]
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux-2-klein-9b-fp8.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": L(1), "lora_name": "Flux2-Klein-9B-consistency-V2.safetensors", "strength_model": 0.35}},
        "3": {"class_type": "LoadImage", "inputs": {"image": "acfs/master.png"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "5": {"class_type": "VAEEncode", "inputs": {"pixels": L(3), "vae": L(4)}},
        "6": {"class_type": "IdentityGuidance", "inputs": {"model": L(2), "identity_latent": L(5), "strength": 0.3, "start_percent": 0.2, "end_percent": 0.8, "mode": "adaptive"}},
        "7": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}},
        "8": {"class_type": "CLIPTextEncode", "inputs": {"text": text, "clip": L(7)}},
        "9": {"class_type": "ReferenceLatent", "inputs": {"conditioning": L(8), "latent": L(5)}},
        "10": {"class_type": "FluxGuidance", "inputs": {"conditioning": L(9), "guidance": 4}},
        "11": {"class_type": "BasicGuider", "inputs": {"model": L(6), "conditioning": L(10)}},
        "12": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "13": {"class_type": "Flux2Scheduler", "inputs": {"steps": 20, "width": w, "height": h}},
        "14": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "15": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "16": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": L(14), "guider": L(11), "sampler": L(12), "sigmas": L(13), "latent_image": L(15)}},
        "17": {"class_type": "VAEDecode", "inputs": {"samples": L(16), "vae": L(4)}},
        "18": {"class_type": "SaveImage", "inputs": {"images": L(17), "filename_prefix": prefix}},
    }


def crop_prompt(info, image_name, prefix):
    c = defaults(info, "AutoCropFaces")
    c.update(image=["1", 0], number_of_faces=1)
    return {"1": {"class_type": "LoadImage", "inputs": {"image": image_name}},
            "2": {"class_type": "AutoCropFaces", "inputs": c},
            "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": prefix}}}


def run(base, prompt):
    pid = post(base + "/prompt", {"prompt": prompt, "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        h = get(f"{base}/history/{pid}")
        if pid in h and h[pid].get("status", {}).get("completed") is not None:
            return h[pid]
        time.sleep(1)


def grid(items, out, name, tw, th, cols, font):
    lab = 40
    rows = (len(items) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * (th + lab)), (24, 24, 24))
    d = ImageDraw.Draw(sh)
    for k, (title, path) in enumerate(items):
        x, y = (k % cols) * tw, (k // cols) * (th + lab)
        d.text((x + 10, y + 6), title, fill=(255, 210, 0), font=font)
        if path:
            im = Image.open(path).convert("RGB"); im.thumbnail((tw, th))
            sh.paste(im, (x + (tw - im.width) // 2, y + lab + (th - im.height) // 2))
        else:
            d.text((x + 20, y + lab + th // 2), "no face detected", fill=(200, 80, 80), font=font)
    p = out / name; sh.save(p, quality=88); return str(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
    ap.add_argument("--out", default=str(REPO / "character/pilot"))
    ap.add_argument("--config", default=str(CFG))
    ap.add_argument("--tag", default="pilot")
    a = ap.parse_args()
    comfy, out = Path(a.comfy), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path(a.config).read_text())
    (comfy / "input/acfs").mkdir(parents=True, exist_ok=True)
    shutil.copy(MASTER, comfy / "input/acfs/master.png")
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
        info = get(base + "/object_info")
        res = []
        for s in cfg["shots"]:
            text = s["prompt"] + "\n\n" + cfg["identity_suffix"]
            t0 = time.time()
            h = run(base, edit_prompt(text, s["w"], s["h"], s["seed"], f"{a.tag}/{s['id']}_{s['name'].replace(' ', '-')}"))
            if h["status"].get("status_str") != "success":
                raise SystemExit(f"{s['id']} failed: {json.dumps(h['status'])[:1500]}")
            img = h["outputs"]["18"]["images"][0]
            f = comfy / "output" / img["subfolder"] / img["filename"]
            r = dict(s, prompt_full=text, file=str(f), seconds=round(time.time() - t0, 1))
            res.append(r)
            print(f"{s['id']} {s['name']}: {r['seconds']}s", flush=True)
        # face crops (master + 12)
        crops = {}
        for key, src in [("ORIGINAL", MASTER)] + [(r["id"], Path(r["file"])) for r in res]:
            shutil.copy(src, comfy / "input/acfs" / f"crop_src_{key}.png")
            h = run(base, crop_prompt(info, f"acfs/crop_src_{key}.png", f"{a.tag}/faces/{key}"))
            ok = h["status"].get("status_str") == "success" and h["outputs"].get("3", {}).get("images")
            crops[key] = str(comfy / "output" / h["outputs"]["3"]["images"][0]["subfolder"] / h["outputs"]["3"]["images"][0]["filename"]) if ok else None
            print("crop", key, "ok" if ok else "NO FACE", flush=True)
        try:
            font = ImageFont.load_default(size=26)
        except TypeError:
            font = ImageFont.load_default()
        orig = [("ORIGINAL 09", str(MASTER))]
        s1 = grid(orig + [(f"{r['id']} {r['name']}", r["file"]) for r in res], out, "pilot_sheet.jpg", 420, 560, 4, font)
        s2 = grid([("ORIGINAL 09", crops["ORIGINAL"])] + [(f"{r['id']} {r['name']}", crops[r["id"]]) for r in res], out, "pilot_face_crops.jpg", 320, 360, 5, font)
        (out / "manifest.json").write_text(json.dumps({"master": str(MASTER), "method": cfg["method"], "results": res, "face_crops": crops, "sheets": [s1, s2]}, indent=2))
        print("SHEETS", s1, s2)
        print("PILOT_OK", len(res))
    finally:
        srv.terminate()
        try:
            srv.wait(30)
        except Exception:
            srv.kill()


if __name__ == "__main__":
    main()
