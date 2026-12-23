#!/usr/bin/env python3
"""Phase 8A preflight (no queue, no download): copies the start images to ComfyUI/input/acfs8a_*, checks every node type of
every working copy exists on the server, runs the real editor's graphToPrompt for each (editor_prompt_check.py) and splits
the result into MISSING MODEL FILES (expected before the approved download) and REAL PROBLEMS. Prints P8A_PREFLIGHT_OK."""
import json, shutil, subprocess, sys, urllib.request
from pathlib import Path
import argparse
ap = argparse.ArgumentParser(); ap.add_argument("--phase", default="phase8a"); ap.add_argument("--image-prefix", default="acfs8a_"); A = ap.parse_args()
R = Path("/workspace/acfs"); C = Path("/workspace/acfs-env/ComfyUI"); PH = R / "benchmarks" / A.phase
SRC = PH / ("sources" if A.phase == "phase8a" else "video_sources"); WF = PH / ("wf" if A.phase == "phase8a" else "video_wf")
E = PH / ("preflight" if A.phase == "phase8a" else "video_preflight"); E.mkdir(parents=True, exist_ok=True)
info = json.load(urllib.request.urlopen("http://127.0.0.1:8388/object_info"))
for p in SRC.glob("*_start_720x1280.png"): shutil.copy(p, C / "input" / (A.image_prefix + p.name))  # LoadImage lists top level only
plan = json.load(open(WF / "plan.json")); rep = []; real = 0
MODEL_KEYS = ("unet_name", "lora_name", "clip_name", "vae_name")
for x in plan:
    w = json.load(open(x["file"])); types = {n["type"] for n in w["nodes"]} | {n["type"] for s in (w.get("definitions") or {}).get("subgraphs", []) for n in s["nodes"]}
    sg = {s["id"] for s in (w.get("definitions") or {}).get("subgraphs", [])}
    miss_types = sorted(t for t in types if t not in info and t not in sg and t not in ("MarkdownNote", "Note", "Label (rgthree)", "Reroute"))
    out = E / Path(x["file"]).stem
    r = subprocess.run(["/workspace/pw-venv/bin/python", str(R / "scripts/validation/editor_prompt_check.py"), "--workflow", x["file"], "--out", str(out)], capture_output=True, text=True, timeout=600)
    chk = json.load(open(out / "editor_prompt_check.json")) if (out / "editor_prompt_check.json").exists() else {"problems": [["?", "?", r.stderr[-300:]]]}
    sent = json.load(open(out / "prompt_editor_would_send.json")) if (out / "prompt_editor_would_send.json").exists() else {}
    models = [p for p in chk["problems"] if any(p[2].startswith(k + "=") for k in MODEL_KEYS)]
    other = [p for p in chk["problems"] if p not in models]
    li = [v["inputs"].get("image") for v in sent.values() if v["class_type"] == "LoadImage"]
    rgl = [e["lora"] for v in sent.values() if v["class_type"].startswith("Power Lora Loader") for k, e in v["inputs"].items() if isinstance(e, dict) and e.get("on")]
    real += len(miss_types) + len(other) + (0 if li == [f"{A.image_prefix}{x['id']}_start_720x1280.png"] else 1)
    rep.append(dict(workflow=Path(x["file"]).name, nodes_sent=len(sent), missing_node_types=miss_types, missing_model_files=sorted({p[2] for p in models}),
                    other_problems=other, load_image=li, enabled_power_loras=rgl, toasts=chk.get("toasts", [])))
    print(Path(x["file"]).name, "nodes", len(sent), "missing_types", miss_types, "models_missing", len(models), "other", other, "image", li)
json.dump(rep, open(E / "preflight.json", "w"), indent=1, ensure_ascii=False)
print("P8_PREFLIGHT_OK" if real == 0 else f"P8A_PREFLIGHT_PROBLEMS {real}"); sys.exit(1 if real else 0)
