#!/usr/bin/env python3
"""Step-250 compatibility check: can our pinned ComfyUI apply an AI Toolkit Krea 2 LoRA
checkpoint to the Krea 2 Turbo model that Mick's Krea 2 IMG workflow loads?

Runs ComfyUI's own LoRA code (comfy.lora.model_lora_keys_unet + load_lora) in --cpu mode,
so the GPU running the training is not touched. PASS = every LoRA tensor maps to a model weight
("lora key not loaded" count 0) and the number of patched weights is > 0.
Prints COMPAT_PASS / COMPAT_FAIL and writes a JSON report.
"""
import argparse, json, logging, os, sys
ap = argparse.ArgumentParser()
ap.add_argument("--lora", required=True)
ap.add_argument("--unet", default="/workspace/acfs-env/ComfyUI/models/diffusion_models/krea2_turbo_fp8_scaled.safetensors")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
ap.add_argument("--report", required=True)
a = ap.parse_args()

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.argv = ["main.py", "--cpu"]
sys.path.insert(0, a.comfy); os.chdir(a.comfy)

missed = []
class Catch(logging.Handler):
    def emit(self, r):
        m = r.getMessage()
        if "lora key not loaded" in m:
            missed.append(m)
logging.getLogger().addHandler(Catch()); logging.getLogger().setLevel(logging.INFO)

import comfy.options  # noqa: E402
comfy.options.enable_args_parsing()  # main.py does this; without it --cpu is ignored
import comfy.sd, comfy.lora, comfy.utils  # noqa: E402

model = comfy.sd.load_diffusion_model(a.unet)
lora_sd = comfy.utils.load_torch_file(a.lora, safe_load=True)
key_map = comfy.lora.model_lora_keys_unet(model.model, {})
patches = comfy.lora.load_lora(lora_sd, key_map)
model_keys = set(model.model.state_dict().keys())
targets = [k[0] if isinstance(k, tuple) else k for k in patches]
bad_targets = [t for t in targets if t not in model_keys]
rep = {"lora": a.lora, "unet": os.path.basename(a.unet), "model_class": type(model.model).__name__,
       "lora_tensors": len(lora_sd), "sample_lora_keys": sorted(lora_sd)[:4],
       "patched_weights": len(patches), "keys_not_loaded": len(missed), "first_not_loaded": missed[:5],
       "targets_missing_in_model": len(bad_targets)}
ok = rep["patched_weights"] > 0 and rep["keys_not_loaded"] == 0 and not bad_targets
rep["result"] = "PASS" if ok else "FAIL"
json.dump(rep, open(a.report, "w"), indent=1)
print(json.dumps({k: v for k, v in rep.items() if k != "sample_lora_keys"}))
print("COMPAT_PASS" if ok else "COMPAT_FAIL")
sys.exit(0 if ok else 1)
