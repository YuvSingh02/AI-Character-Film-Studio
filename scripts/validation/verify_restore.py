#!/usr/bin/env python3
"""Post-restore checks on a new instance. No generation, no model loading, no training.

1. Every node type used in the six original workflows (top level and inside subgraphs) and in the CCC working copy
   exists in the running ComfyUI's /object_info. Frontend-only types (notes, reroutes, primitives, subgraph instances,
   KJNodes Get/Set) are listed separately, not counted as missing.
2. The CCC working copy still differs from the original in exactly the two approved values.
3. Master PNG sha256 == character/approved/master.json, present at ComfyUI input/ top level (needed by the editor).
4. Approved anchors and the 24 CCC images exist and match benchmarks/phase3-ccc-original/SHA256SUMS.
5. GPU / FP8 sanity with tiny tensors (same test as Phase 1 gate G3).
Writes benchmarks/restore/verify_restore.json.

Usage: <comfy venv python> verify_restore.py --port 8388
"""
import argparse, hashlib, json, subprocess, sys, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COMFY = Path("/workspace/acfs-env/ComfyUI")
# Editor-only node types (never sent to the server). The last two were checked in source on 2026-12-22:
#   MickmumpitzLabel: defined only in ComfyUI-Mickmumpitz-Nodes/web/js/label.js, `this.isVirtualNode = true`
#   Label (rgthree):  rgthree-comfy/web/comfyui/label.js, `class Label extends RgthreeBaseVirtualNode` (isVirtualNode = true)
FRONTEND_ONLY = {"Note", "MarkdownNote", "Reroute", "PrimitiveNode", "GetNode", "SetNode", "PrimitiveStringMultiline",
                 "MickmumpitzLabel", "Label (rgthree)"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def node_types(w):
    sgs = {sg["id"] for sg in w.get("definitions", {}).get("subgraphs", [])}
    nodes = list(w.get("nodes", [])) + [n for sg in w.get("definitions", {}).get("subgraphs", []) for n in sg["nodes"]]
    return {n["type"] for n in nodes if n["type"] not in sgs}, len(sgs)


def diff(a, b, p=""):
    if type(a) != type(b):
        yield p; return
    if isinstance(a, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b: yield f"{p}/{k}"
            else: yield from diff(a[k], b[k], f"{p}/{k}")
    elif isinstance(a, list):
        if len(a) != len(b): yield p + "(len)"; return
        for i, (x, y) in enumerate(zip(a, b)): yield from diff(x, y, f"{p}[{i}]")
    elif a != b:
        yield p


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8388)
    # GPU architectures this project has been validated on: sm_89 = RTX 6000 Ada (2026-12-21), sm_120 = RTX PRO 5000 Blackwell (2026-12-22).
    # Only the hardware check adapts; model precision (FP8 files) and workflow settings are never changed by this script.
    ap.add_argument("--allowed-sm", default="sm_89,sm_120"); a = ap.parse_args()
    info = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{a.port}/object_info", timeout=120).read())
    rep = {"object_info_types": len(info), "workflows": {}}
    files = sorted((REPO / "workflows/original").glob("*.json")) + [REPO / "workflows/working/260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal.json"]
    ok = True
    for f in files:
        w = json.loads(f.read_text())
        types, nsg = node_types(w)
        missing = sorted(t for t in types if t not in info and t not in FRONTEND_ONLY)
        rep["workflows"][f.name] = {"node_types": len(types), "subgraphs": nsg, "missing": missing,
                                     "frontend_only": sorted(t for t in types if t in FRONTEND_ONLY)}
        ok &= not missing
    o = json.loads((REPO / "workflows/original/260720_MICKMUMPITZ_CCC_4-01_SMPL.json").read_text())
    wc = json.loads(files[-1].read_text())
    d = list(diff(o, wc)); rep["working_copy_diff"] = d
    ok &= sorted(d) == ["/nodes[336]/widgets_values[0]", "/nodes[443]/widgets_values[0]"]
    m = json.loads((REPO / "character/approved/master.json").read_text())
    want = json.dumps(m)  # find the sha recorded for the master
    master = REPO / "character/approved/master_F05_s2603051.png"
    ms = sha(master) if master.exists() else None
    top = COMFY / "input/master_F05_s2603051.png"
    rep["master"] = {"sha256": ms, "recorded_in_master_json": bool(ms and ms in want),
                     "input_top_level": top.exists() and sha(top) == ms}
    ok &= rep["master"]["recorded_in_master_json"] and rep["master"]["input_top_level"]
    anchors = {p.name: p.exists() for p in [COMFY / "input/acfs/T-POSE.png", COMFY / "input/acfs/CLOSE-FRONT.png"]}
    rep["anchors_present"] = anchors; ok &= all(anchors.values())
    sums = [l.split() for l in (REPO / "benchmarks/phase3-ccc-original/SHA256SUMS").read_text().splitlines() if "character/ccc_original/" in l]
    bad = [p for h, p in sums if not (REPO / p).exists() or sha(REPO / p) != h]
    rep["ccc_original_images"] = {"expected": len(sums), "bad": bad}; ok &= not bad
    g = subprocess.run([sys.executable, "-c", (
        "import torch;p=torch.cuda.get_device_properties(0);print(torch.__version__,torch.version.cuda,p.name,f'sm_{p.major}{p.minor}');"
        "a=torch.randn(4096,4096,device='cuda',dtype=torch.bfloat16);(a@a).sum().item();print('bf16 ok');"
        "x=torch.randn(64,64,device='cuda').to(torch.float8_e4m3fn);y=torch.randn(64,64,device='cuda').to(torch.float8_e4m3fn).t();"
        "s=torch.tensor(1.0,device='cuda');torch._scaled_mm(x,y,scale_a=s,scale_b=s,out_dtype=torch.bfloat16);print('fp8 ok');"
        "print('arch_list', torch.cuda.get_arch_list());f,t=torch.cuda.mem_get_info();print('vram_total_GiB',round(t/2**30,1),'free_GiB',round(f/2**30,1))")],
        capture_output=True, text=True)
    rep["gpu"] = (g.stdout + g.stderr).strip().splitlines()[-5:]
    sm = next((w for w in g.stdout.split() if w.startswith("sm_")), None)
    rep["gpu_sm"] = sm; rep["gpu_sm_allowed"] = a.allowed_sm.split(",")
    rep["gpu_sm_in_torch_arch_list"] = bool(sm and sm in g.stdout.split("arch_list", 1)[-1])
    ok &= "fp8 ok" in g.stdout and sm in rep["gpu_sm_allowed"] and rep["gpu_sm_in_torch_arch_list"]
    rep["ALL_OK"] = bool(ok)
    out = REPO / "benchmarks/restore"; out.mkdir(parents=True, exist_ok=True)
    (out / "verify_restore.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=1))
    print("VERIFY_RESTORE_OK" if ok else "VERIFY_RESTORE_FAILED")


if __name__ == "__main__":
    main()
