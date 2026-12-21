#!/usr/bin/env python3
"""Phase 3 chain rerun: the 20 pilot scenes with CCC 4.01's reference chain.

Per scene (configs/phase3_chain_pilot.json): conditioning = CLIPTextEncode(prompt) -> FluxGuidance 4 ->
ReferenceLatent(primary) -> ReferenceLatent(INPUT_FACE) [-> ReferenceLatent(extra)], exactly the order of CCC's
Image Edit subgraph (FluxGuidance before the reference latents; empty slots skipped). Primary is INPUT_IMAGE (master 09),
the approved T-POSE or the approved CLOSE-FRONT. INPUT_FACE is built in-graph with CCC's own AutoCropFaces +
ImageResizeKJv2 and saved widget values. Model chain identical to CCC (LoRA 0.35, IdentityGuidance on master latent).
Prompt, seed, image size and scheduler size are kept from the pilots, so only the reference chain changes.

Face crops for the audit use the same AutoCropFaces job as the pilots (run_ccc_pilot.crop_prompt).
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_ccc_pilot as P            # helpers: free_port, get, run, crop_prompt, grid
from run_ccc_anchors import widgets  # widget-list -> input-name mapping via /object_info

REPO = Path(__file__).resolve().parents[2]
CFG = REPO / "configs/phase3_chain_pilot.json"
ANCHORS = {"T-POSE": "T-POSE_00001_.png", "CLOSE-FRONT": "CLOSE-FRONT_s2608003_00001_.png"}


def build(info, s, prefix):
    L = lambda n, k=0: [str(n), k]
    g = {
        "img": {"class_type": "LoadImage", "inputs": {"image": "acfs/master.png"}},
        "tpose": {"class_type": "LoadImage", "inputs": {"image": "acfs/T-POSE.png"}},
        "cfront": {"class_type": "LoadImage", "inputs": {"image": "acfs/CLOSE-FRONT.png"}},
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux-2-klein-9b-fp8.safetensors", "weight_dtype": "default"}},
        "clipl": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "lora": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": L("unet"), "lora_name": "Flux2-Klein-9B-consistency-V2.safetensors", "strength_model": 0.35}},
        "enc_idl": {"class_type": "VAEEncode", "inputs": {"pixels": L("img"), "vae": L("vae")}},
        "idg": {"class_type": "IdentityGuidance", "inputs": widgets(info, "IdentityGuidance", [0.3, 0.2, 0.8, "adaptive"], {"model": L("lora"), "identity_latent": L("enc_idl")})},
        "crop": {"class_type": "AutoCropFaces", "inputs": widgets(info, "AutoCropFaces", [1, 3, 0.45, 0, 50, "1:1"], {"image": L("img")})},
        "face": {"class_type": "ImageResizeKJv2", "inputs": widgets(info, "ImageResizeKJv2", [512, 512, "lanczos", "pad", "0, 0, 0", "center", 2, "cpu"], {"image": L("crop")})},
        "clip": {"class_type": "CLIPTextEncode", "inputs": {"text": s["full_prompt"], "clip": L("clipl")}},
        "guid": {"class_type": "FluxGuidance", "inputs": {"conditioning": L("clip"), "guidance": 4}},
        "sampler": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "sched": {"class_type": "Flux2Scheduler", "inputs": {"steps": 20, "width": s["w"], "height": s["h"]}},
        "noise": {"class_type": "RandomNoise", "inputs": {"noise_seed": s["seed"]}},
        "latent": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": s["w"], "height": s["h"], "batch_size": 1}},
    }
    src = {"INPUT_IMAGE": "img", "T-POSE": "tpose", "CLOSE-FRONT": "cfront", "INPUT_FACE": "face"}
    prev = "guid"
    for k, ref in enumerate([s["primary"]] + s["extra_refs"]):
        g[f"enc{k}"] = {"class_type": "VAEEncode", "inputs": {"pixels": L(src[ref]), "vae": L("vae")}}
        g[f"ref{k}"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": L(prev), "latent": L(f"enc{k}")}}
        prev = f"ref{k}"
    g.update({
        "guider": {"class_type": "BasicGuider", "inputs": {"model": L("idg"), "conditioning": L(prev)}},
        "sca": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": L("noise"), "guider": L("guider"), "sampler": L("sampler"), "sigmas": L("sched"), "latent_image": L("latent")}},
        "dec": {"class_type": "VAEDecode", "inputs": {"samples": L("sca"), "vae": L("vae")}},
        "save": {"class_type": "SaveImage", "inputs": {"images": L("dec"), "filename_prefix": prefix}},
    })
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
    ap.add_argument("--out", default=str(REPO / "character/chain"))
    a = ap.parse_args()
    comfy, out = Path(a.comfy), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(CFG.read_text())
    inp = comfy / "input/acfs"; inp.mkdir(parents=True, exist_ok=True)
    shutil.copy(P.MASTER, inp / "master.png")
    for k, f in ANCHORS.items():
        shutil.copy(comfy / "output/anchors" / f, inp / f"{k}.png")
    port = P.free_port()
    env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    srv = subprocess.Popen([str(comfy / "venv/bin/python"), "main.py", "--listen", "127.0.0.1", "--port", str(port), "--disable-auto-launch"],
                           cwd=comfy, stdout=open(out / "comfy_server.log", "w"), stderr=subprocess.STDOUT, env=env)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                if str(port) in P.get(base + "/system_stats")["system"]["argv"]:
                    break
            except Exception:
                pass
            if srv.poll() is not None:
                raise SystemExit("ComfyUI exited")
            time.sleep(2)
        info = P.get(base + "/object_info")
        res = []
        for s in cfg["shots"]:
            g = build(info, s, f"chain/{s['id']}_{s['name'].replace(' ', '-')}")
            t0 = time.time(); h = P.run(base, g)
            if h["status"].get("status_str") != "success":
                raise SystemExit(f"{s['id']} failed: {json.dumps(h['status'])[:1500]}")
            img = h["outputs"]["save"]["images"][0]
            r = dict(s, file=str(comfy / "output" / img["subfolder"] / img["filename"]), seconds=round(time.time() - t0, 1))
            res.append(r); print(f"{s['id']} [{s['primary']}+{'+'.join(s['extra_refs'])}] {r['seconds']}s", flush=True)
        crops = {}
        for key, srcf in [("ORIGINAL", P.MASTER)] + [(r["id"], Path(r["file"])) for r in res]:
            shutil.copy(srcf, inp / f"crop_src_chain_{key}.png")
            h = P.run(base, P.crop_prompt(info, f"acfs/crop_src_chain_{key}.png", f"chain/faces/{key}"))
            ok = h["status"].get("status_str") == "success" and h["outputs"].get("3", {}).get("images")
            crops[key] = str(comfy / "output" / h["outputs"]["3"]["images"][0]["subfolder"] / h["outputs"]["3"]["images"][0]["filename"]) if ok else None
        (out / "manifest.json").write_text(json.dumps({"master": str(P.MASTER), "results": res, "face_crops": crops}, indent=2))
        print("CHAIN_OK", len(res))
    finally:
        srv.terminate()
        try:
            srv.wait(30)
        except Exception:
            srv.kill()


if __name__ == "__main__":
    main()
