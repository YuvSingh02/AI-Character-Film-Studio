#!/usr/bin/env python3
"""Collect the 24 images from the CCC 4.01 working-copy run (queued by the editor) for the audit.

Reads only evidence written by run_ccc_original_ui.py (history.json + prompt_sent_by_editor.json) and the original
workflow (to name each pass by its group title). It never builds or edits a generation graph.
For each SaveImage output: pass name, seed (RandomNoise inside that pass), file, size. Then face crops with the same
AutoCropFaces job as earlier audits (run_ccc_pilot.crop_prompt) on the already-running server, a contact sheet,
and a manifest.json in the format scripts/validation/audit_panels.py reads.

Usage: collect_ccc_original.py --evidence benchmarks/phase3-ccc-original/run --out character/ccc_original [--port 8388]
"""
import argparse, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts/generation"))
import run_ccc_pilot as P  # get, run, crop_prompt, grid, MASTER

ORIG = REPO / "workflows/original/260720_MICKMUMPITZ_CCC_4-01_SMPL.json"
COMFY = Path("/workspace/acfs-env/ComfyUI")


def pass_names():
    w = json.loads(ORIG.read_text())
    sgs = {sg["id"] for sg in w["definitions"]["subgraphs"]}
    inside = lambda p, b: b[0] <= p[0] <= b[0] + b[2] and b[1] <= p[1] <= b[1] + b[3]
    out = {}
    for n in w["nodes"]:
        if n["type"] in sgs:
            gs = sorted([g for g in w["groups"] if inside(n["pos"], g["bounding"])], key=lambda g: g["bounding"][2] * g["bounding"][3])
            out[str(n["id"])] = gs[0]["title"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", required=True); ap.add_argument("--out", required=True); ap.add_argument("--port", type=int, default=8388)
    a = ap.parse_args()
    ev, out = Path(a.evidence), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    base = f"http://127.0.0.1:{a.port}"
    prompt = json.loads((ev / "prompt_sent_by_editor.json").read_text())["prompt"]
    hist = json.loads((ev / "history.json").read_text())
    names = pass_names()
    seeds = {}
    for k, v in prompt.items():
        if v["class_type"] == "RandomNoise" and ":" in k:
            seeds.setdefault(k.split(":")[0], v["inputs"]["noise_seed"])
    res = []
    for pid, h in hist.items():
        for nid, o in h.get("outputs", {}).items():
            if prompt.get(nid, {}).get("class_type") != "SaveImage":
                continue
            inst = prompt[nid]["inputs"]["images"][0].split(":")[0]
            for im in o.get("images", []):
                src = COMFY / "output" / im["subfolder"] / im["filename"]
                name = names[inst]
                dst = out / f"{name}.png"
                shutil.copy(src, dst)
                w_, h_ = Image.open(dst).size
                res.append({"id": name, "name": name, "pass_node": int(inst), "save_node": nid, "seed": seeds.get(inst),
                            "file": str(dst.resolve()), "source_output": str(src), "w": w_, "h": h_})
    res.sort(key=lambda r: r["id"])
    print("collected", len(res), "images;", len({r['id'] for r in res}), "unique passes")
    info = P.get(base + "/object_info")
    (COMFY / "input/acfs").mkdir(exist_ok=True)
    crops = {}
    for key, srcf in [("ORIGINAL", P.MASTER)] + [(r["id"], Path(r["file"])) for r in res]:
        shutil.copy(srcf, COMFY / "input/acfs" / f"crop_src_{out.name}_{key}.png")
        h = P.run(base, P.crop_prompt(info, f"acfs/crop_src_{out.name}_{key}.png", f"{out.name}/faces/{key}"))
        ok = h["status"].get("status_str") == "success" and h["outputs"].get("3", {}).get("images")
        crops[key] = str(COMFY / "output" / h["outputs"]["3"]["images"][0]["subfolder"] / h["outputs"]["3"]["images"][0]["filename"]) if ok else None
        if not ok:
            print("no face crop for", key)
    try:
        font = ImageFont.load_default(size=26)
    except TypeError:
        font = ImageFont.load_default()
    s1 = P.grid([("MASTER 09", str(P.MASTER))] + [(r["id"], r["file"]) for r in res], out, f"{out.name}_sheet.jpg", 360, 360, 5, font)
    s2 = P.grid([("MASTER 09", crops["ORIGINAL"])] + [(r["id"], crops[r["id"]]) for r in res], out, f"{out.name}_faces.jpg", 300, 320, 5, font)
    (out / "manifest.json").write_text(json.dumps({"master": str(P.MASTER), "workflow": json.loads((ev / "prompt_sent_by_editor.json").read_text()).get("extra_data", {}).get("extra_pnginfo", {}).get("workflow", {}).get("id", "see evidence"),
                                                   "results": res, "face_crops": crops, "sheets": [s1, s2]}, indent=2))
    print("COLLECT_OK", len(res))


if __name__ == "__main__":
    main()
