#!/usr/bin/env python3
"""Phase 3: generate CCC 4.01's two anchor references (T-POSE, CLOSE-FRONT) from the approved master,
reproducing the original CCC reference chain with CCC's own nodes and saved widget values.

Source of every value: workflows/original/260720_MICKMUMPITZ_CCC_4-01_SMPL.json (node ids in comments).
Deviations from the original are listed in DEVIATIONS and written to the manifest.

Usage: python run_ccc_anchors.py [--comfy /workspace/acfs-env/ComfyUI] [--out character/anchors]
"""
import argparse, json, os, shutil, socket, subprocess, time, urllib.request, uuid
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "character/approved/master_F05_s2603051.png"

STYLE = ""      # CCC #547 "STYLE [OPTIONAL]" — saved value is the creator's example (see DEVIATIONS D1)
CLOTHES = ""    # CCC #549 "CLOTHES [OPTIONAL]" — saved value "" (unchanged)
PASSES = [
    {"name": "T-POSE", "pass_node": 2779, "prompt_node": 2827, "delimiter": "////", "seed": 1082606183814284,
     "prompt": "Show this exact character in a full body pose in front of a neutral white background. The character is standing full body in a frontal A-pose, looking into the camera with a neutral expression and closed mouth. A full body view from head to feet. Force the character into an A-pose.\n\nCamera full body portrait"},
    {"name": "CLOSE-FRONT", "pass_node": 2651, "prompt_node": 2772, "delimiter": " ", "seed": 886,
     "prompt": "Extreme close-up of the character's frontal face against a plain white background, neutral expression, frontal view. The head fills the entire frame, face visible in detail. Match the exact same style, skin tone, hairstyle and facial proportions as the reference. No hands visible. Relaxed pose. Symmetrical front view looking directly into the camera."},
]
DEVIATIONS = [
    "D5 (only when --seeds is used) the pass's saved seed is replaced by the listed seeds to produce alternatives; nothing else changes.",
    "D1 STYLE field (#547) set to '' instead of its saved value 'A bavarian woman, pixar 3d animation, rendered in octane, stylized cg'. It is an [OPTIONAL] per-character input holding the creator's example; keeping it would stylise a photoreal character. Effect: with KJ JoinStringMulti, string_1='' gives the T-POSE prompt a leading '////' (as the original would with an empty field).",
    "D2 Input image (#535 LoadImage) = our approved master 09 instead of the creator's reference image (expected substitution).",
    "D3 Only the two anchor passes are run, via the ComfyUI API, not the full 24-pass graph. Each pass is rebuilt node-for-node from its subgraph (2779, 2651) with the saved widget values; ImageCollect/preview/save-to-dataset nodes are omitted (output only, no effect on pixels).",
    "D4 Models are the same files the workflow names; FP8 klein weights verified by SHA-256 (benchmarks/phase3-downloads). No other change to models, LoRA strength, IdentityGuidance, guidance, sampler, steps, scheduler, sizes or seeds.",
]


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


def widgets(info, cls, values, links=None):
    """Map a saved widgets_values list onto input names using /object_info order (skips link-type inputs,
    honours control_after_generate), then add links."""
    spec = info[cls]["input"]
    order = list(spec.get("required", {}).items()) + list(spec.get("optional", {}).items())
    out, vi = {}, 0
    for name, desc in order:
        typ = desc[0]; opts = desc[1] if len(desc) > 1 and isinstance(desc[1], dict) else {}
        if not (isinstance(typ, list) or typ in ("INT", "FLOAT", "STRING", "BOOLEAN", "COMBO")):
            continue
        if links and name in links:
            continue
        if vi < len(values):
            out[name] = values[vi]; vi += 1
            if opts.get("control_after_generate"):
                vi += 1
    out.update(links or {})
    return out


def build(info, p):
    L = lambda n, s=0: [str(n), s]
    g = {
        # shared CCC top-level chain
        "535": {"class_type": "LoadImage", "inputs": {"image": "acfs/master.png"}},                                     # INPUT_IMAGE
        "527": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux-2-klein-9b-fp8.safetensors", "weight_dtype": "default"}},
        "528": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}},
        "529": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "664": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": L(527), "lora_name": "Flux2-Klein-9B-consistency-V2.safetensors", "strength_model": 0.35}},
        "827": {"class_type": "VAEEncode", "inputs": {"pixels": L(535), "vae": L(529)}},
        "824": {"class_type": "IdentityGuidance", "inputs": widgets(info, "IdentityGuidance", [0.3, 0.2, 0.8, "adaptive"], {"model": L(664), "identity_latent": L(827)})},
        "537": {"class_type": "AutoCropFaces", "inputs": widgets(info, "AutoCropFaces", [1, 3, 0.45, 0, 50, "1:1"], {"image": L(535)})},
        "562": {"class_type": "ImageResizeKJv2", "inputs": widgets(info, "ImageResizeKJv2", [512, 512, "lanczos", "pad", "0, 0, 0", "center", 2, "cpu"], {"image": L(537)})},  # INPUT_FACE
        "2903": {"class_type": "ResolutionSelector", "inputs": widgets(info, "ResolutionSelector", ["1:1 (Square)", 1, 8])},  # width/height
        "join": {"class_type": "JoinStringMulti", "inputs": {"inputcount": 3, "delimiter": p["delimiter"], "return_list": False,
                                                              "string_1": STYLE, "string_2": p["prompt"], "string_3": CLOTHES}},
        # the pass subgraph (ids from subgraph 2779 / 2651)
        "enc_pixels": {"class_type": "VAEEncode", "inputs": {"pixels": L(535), "vae": L(529)}},
        "enc_face": {"class_type": "VAEEncode", "inputs": {"pixels": L(562), "vae": L(529)}},
        "clip": {"class_type": "CLIPTextEncode", "inputs": {"text": L("join"), "clip": L(528)}},
        "guid": {"class_type": "FluxGuidance", "inputs": {"conditioning": L("clip"), "guidance": 4}},
        "ref1": {"class_type": "ReferenceLatent", "inputs": {"conditioning": L("guid"), "latent": L("enc_pixels")}},   # pixels
        "ref2": {"class_type": "ReferenceLatent", "inputs": {"conditioning": L("ref1"), "latent": L("enc_face")}},     # image (face); image_1/image_2 empty -> skipped by ifElse
        "guider": {"class_type": "BasicGuider", "inputs": {"model": L(824), "conditioning": L("ref2")}},
        "sampler": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "sched": {"class_type": "Flux2Scheduler", "inputs": {"steps": 20, "width": 1248, "height": 832}},              # saved widget values, not linked to the image size
        "noise": {"class_type": "RandomNoise", "inputs": {"noise_seed": p["seed"]}},
        "latent": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": L(2903, 0), "height": L(2903, 1), "batch_size": 1}},
        "sca": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": L("noise"), "guider": L("guider"), "sampler": L("sampler"), "sigmas": L("sched"), "latent_image": L("latent")}},
        "dec": {"class_type": "VAEDecode", "inputs": {"samples": L("sca"), "vae": L(529)}},
        "save": {"class_type": "SaveImage", "inputs": {"images": L("dec"), "filename_prefix": f"anchors/{p.get('tag', p['name'])}"}},
        "save_face": {"class_type": "SaveImage", "inputs": {"images": L(562), "filename_prefix": "anchors/INPUT_FACE"}},
        "prompt_out": {"class_type": "PreviewAny", "inputs": {"source": L("join")}} if "PreviewAny" in info else None,
    }
    return {k: v for k, v in g.items() if v}


def run(base, prompt):
    pid = post(base + "/prompt", {"prompt": prompt, "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        h = get(f"{base}/history/{pid}")
        if pid in h and h[pid].get("status", {}).get("completed") is not None:
            return h[pid]
        time.sleep(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
    ap.add_argument("--out", default=str(REPO / "character/anchors"))
    ap.add_argument("--only", help="run only this pass, e.g. CLOSE-FRONT")
    ap.add_argument("--seeds", help="comma-separated seeds replacing the pass's saved seed (one image per seed)")
    ap.add_argument("--compare", nargs="*", default=[], help="extra 'label=path' tiles for the sheet (e.g. the original anchor)")
    a = ap.parse_args()
    comfy, out = Path(a.comfy), Path(a.out); out.mkdir(parents=True, exist_ok=True)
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
        res, face = [], None
        todo = [p for p in PASSES if not a.only or p["name"] == a.only]
        if a.seeds:
            todo = [dict(todo[0], seed=int(x), tag=f"{todo[0]['name']}_s{x}") for x in a.seeds.split(",")]
        for p in todo:
            g = build(info, p)
            (out / f"api_{p.get('tag', p['name'])}.json").write_text(json.dumps(g, indent=2))
            t0 = time.time(); h = run(base, g)
            if h["status"].get("status_str") != "success":
                raise SystemExit(f"{p['name']} failed: {json.dumps(h['status'])[:1500]}")
            img = h["outputs"]["save"]["images"][0]
            fimg = h["outputs"]["save_face"]["images"][0]
            face = str(comfy / "output" / fimg["subfolder"] / fimg["filename"])
            joined = None
            if "prompt_out" in h["outputs"]:
                joined = h["outputs"]["prompt_out"].get("text")
            r = dict(p, file=str(comfy / "output" / img["subfolder"] / img["filename"]), seconds=round(time.time() - t0, 1), joined_prompt=joined)
            res.append(r); print(p.get("tag", p["name"]), r["seconds"], "s", flush=True)
        # comparison sheet: master | T-POSE | CLOSE-FRONT | INPUT_FACE
        try:
            f = ImageFont.load_default(size=28)
        except TypeError:
            f = ImageFont.load_default()
        if a.seeds:
            tiles = [("INPUT_FACE (CCC face crop of 09)", face)] + [tuple(c.split("=", 1)) for c in a.compare] + [(r.get("tag", r["name"]), r["file"]) for r in res]
        else:
            tiles = [("F05 master 09", str(MASTER))] + [(r["name"], r["file"]) for r in res] + [("INPUT_FACE (CCC face ref)", face)]
        if a.seeds:   # 3-column grid of equal squares, easier to compare faces
            cols, S, lab = 3, 640, 46
            rows = (len(tiles) + cols - 1) // cols
            sh = Image.new("RGB", (cols * (S + 20), rows * (S + lab)), (24, 24, 24)); d = ImageDraw.Draw(sh)
            for k, (t, pth) in enumerate(tiles):
                im = Image.open(pth).convert("RGB").resize((S, S))
                x, y = (k % cols) * (S + 20), (k // cols) * (S + lab)
                sh.paste(im, (x, y + lab)); d.text((x + 8, y + 8), t, fill=(255, 210, 0), font=f)
            sh.save(out / "alts_sheet.jpg", quality=90)
            tiles = []
        if tiles:
            th, lab = 900, 46
            ims = [Image.open(p).convert("RGB") for _, p in tiles]
            ims = [im.resize((int(im.width * th / im.height), th)) for im in ims]
            W = sum(im.width for im in ims) + 20 * (len(ims) - 1)
            sh = Image.new("RGB", (W, th + lab), (24, 24, 24)); d = ImageDraw.Draw(sh); x = 0
            for (t, _), im in zip(tiles, ims):
                sh.paste(im, (x, lab)); d.text((x + 8, 8), t, fill=(255, 210, 0), font=f); x += im.width + 20
            sh.save(out / "anchors_sheet.jpg", quality=90)
        (out / "manifest.json").write_text(json.dumps({"master": str(MASTER), "style": STYLE, "clothes": CLOTHES, "deviations": DEVIATIONS,
                                                       "input_face": face, "results": res}, indent=2))
        print("ANCHORS_OK")
    finally:
        srv.terminate()
        try:
            srv.wait(30)
        except Exception:
            srv.kill()


if __name__ == "__main__":
    main()
