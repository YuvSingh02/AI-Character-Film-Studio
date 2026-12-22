#!/usr/bin/env bash
# Restore the Phase 7C pose-ControlNet add-on on top of a Phase 7A environment (restore_phase7.sh --mode=7a).
# Pinned node commits, constrained pip (torch/numpy/opencv/pillow never change), models from the PRIVATE HF repo,
# every file sha256-checked against benchmarks/phase7c/downloads.json. HF_TOKEN must be set by the owner.
set -euo pipefail
COMFY=${COMFY:-/workspace/acfs-env/ComfyUI}; REPO=${REPO:-/workspace/acfs}; PY=$COMFY/venv/bin/python; CN=$COMFY/custom_nodes
clone() { [ -d "$CN/$2" ] || git clone -q "https://github.com/$1/$2.git" "$CN/$2"; git -C "$CN/$2" checkout -q "$3"; echo "NODE $2 $(git -C "$CN/$2" rev-parse --short HEAD)"; }
clone ostris comfyui-krea2-ostris-edit 7756566160c4a1b24bb1bd9f0ff3ced1a83d7547
clone Fannovel16 comfyui_controlnet_aux 31f5a0558a8453ba1305d5fc10b4f75ed8f82b7c
$PY -m pip freeze | grep -iE '^(torch|torchvision|torchaudio|numpy|opencv-python|pillow|scipy|safetensors|huggingface_hub|einops|filelock)==' > /tmp/p7c_constraints.txt
$PY -m pip install -q -c /tmp/p7c_constraints.txt scikit-image matplotlib omegaconf addict yacs python-dateutil pyyaml scikit-learn
HF_HUB_OFFLINE=0 $PY - "$REPO" "$COMFY" <<'PY'
import hashlib, json, os, shutil, sys
from huggingface_hub import hf_hub_download
R, C = sys.argv[1], sys.argv[2]; REPO = "yuvraj1205/ai-character-film-studio-private"
D = json.load(open(f"{R}/benchmarks/phase7c/downloads.json"))["files"]
dest = {"krea2_turbo_openpose_controlnet.safetensors": f"{C}/models/loras/krea/pose",
        "yolox_l.torchscript.pt": f"{C}/custom_nodes/comfyui_controlnet_aux/ckpts/hr16/yolox-onnx",
        "dw-ll_ucoco_384_bs5.torchscript.pt": f"{C}/custom_nodes/comfyui_controlnet_aux/ckpts/hr16/DWPose-TorchScript-BatchSize5",
        "krea2_controlnet_pose.json": f"{R}/benchmarks/phase7c/upstream"}
bad = 0
for f in D:
    p = hf_hub_download(REPO, f"models/pose_controlnet/{f['file']}"); os.makedirs(dest[f["file"]], exist_ok=True)
    t = os.path.join(dest[f["file"]], f["file"]); shutil.copy(p, t)
    h = hashlib.sha256(open(t, "rb").read()).hexdigest(); ok = h == f["sha256"]; bad += not ok; print(("OK " if ok else "BAD ") + f["file"])
print("P7C_RESTORE_OK" if not bad else f"P7C_RESTORE_BAD {bad}"); sys.exit(1 if bad else 0)
PY
echo "Restart ComfyUI (scripts/setup/start_comfyui.sh) to load the nodes."
