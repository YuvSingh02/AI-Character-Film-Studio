#!/usr/bin/env python3
"""Phase 2: generate the character candidates from the Krea working copy.

- Converts the UI-format working copy to an API prompt using the live server's /object_info
  (so widget values map exactly as the frontend would; bypassed nodes are passed through).
- Starts an isolated ComfyUI on a free port, queues one job per (candidate, seed), waits for each,
  records timing, then stops the server.
- Writes a manifest and numbered contact sheets (JPEG) for owner selection.

Usage: python run_phase2_candidates.py --comfy /workspace/acfs-env/ComfyUI --out <dir>
"""
import argparse, json, os, socket, subprocess, sys, time, urllib.request, uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WF = REPO / "workflows/working/260713_MICKMUMPITZ_KREA-2-IMG_1-0__phase2-candidates.json"
CFG_DEFAULT = REPO / "configs/phase2_candidates.json"
LINK_TYPES = {"MODEL", "CLIP", "VAE", "CONDITIONING", "LATENT", "IMAGE", "MASK", "NOISE", "SAMPLER", "SIGMAS", "GUIDER"}


def free_port(start=8388):
    for p in range(start, start + 12):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise SystemExit("no free port")


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read())


def post(url, data):
    req = urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def to_api(wf, info):
    nodes = {n["id"]: n for n in wf["nodes"]}
    links = {l[0]: l for l in wf["links"]}  # id, from_node, from_slot, to_node, to_slot, type

    def source(node_id, slot):
        """Follow a link back, passing through bypassed (mode 4) nodes by matching type."""
        n = nodes[node_id]
        inp = n["inputs"][slot]
        l = links[inp["link"]]
        src, src_slot = l[1], l[2]
        while nodes[src]["mode"] == 4:
            typ = nodes[src]["outputs"][src_slot]["type"]
            nxt = next(i for i in nodes[src]["inputs"] if i["type"] == typ and i.get("link") is not None)
            l = links[nxt["link"]]
            src, src_slot = l[1], l[2]
        return [str(src), src_slot]

    api = {}
    for nid, n in nodes.items():
        if n["mode"] in (2, 4) or n["type"] not in info or not (n.get("inputs") or n.get("outputs")):
            continue
        spec = info[n["type"]]["input"]
        order = list(spec.get("required", {}).items()) + list(spec.get("optional", {}).items())
        vals = list(n.get("widgets_values") or [])
        inputs, vi = {}, 0
        linked = {i["name"]: i for i in n.get("inputs", []) if i.get("link") is not None}
        for name, desc in order:
            typ = desc[0]
            opts = desc[1] if len(desc) > 1 and isinstance(desc[1], dict) else {}
            is_widget = isinstance(typ, list) or typ in ("INT", "FLOAT", "STRING", "BOOLEAN", "COMBO")
            if name in linked:
                slot = n["inputs"].index(linked[name])
                inputs[name] = source(nid, slot)
                if is_widget:
                    vi += 1 + (1 if opts.get("control_after_generate") else 0)
                continue
            if is_widget and vi < len(vals):
                inputs[name] = vals[vi]
                vi += 1
                if opts.get("control_after_generate") or (name in ("seed", "noise_seed") and vi < len(vals) and vals[vi] in ("fixed", "randomize", "increment", "decrement")):
                    vi += 1
        api[str(nid)] = {"class_type": n["type"], "inputs": inputs}
    return api


def contact_sheets(items, out_dir, per_sheet=12, cols=4, tw=408, th=540):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.load_default(size=26)
    except TypeError:
        font = ImageFont.load_default()
    sheets = []
    for s in range(0, len(items), per_sheet):
        chunk = items[s:s + per_sheet]
        rows = (len(chunk) + cols - 1) // cols
        lab = 40
        sheet = Image.new("RGB", (cols * tw, rows * (th + lab)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for k, it in enumerate(chunk):
            im = Image.open(it["file"]).convert("RGB")
            im.thumbnail((tw, th))
            x, y = (k % cols) * tw, (k // cols) * (th + lab)
            sheet.paste(im, (x + (tw - im.width) // 2, y + lab))
            d.text((x + 10, y + 6), f"{it['n']:02d}  {it['id']}  seed {it['seed']}", fill=(255, 210, 0), font=font)
        p = out_dir / f"contact_sheet_{s // per_sheet + 1}.jpg"
        sheet.save(p, quality=88)
        sheets.append(str(p))
    return sheets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI")
    ap.add_argument("--out", default=str(REPO / "character/candidates"))
    ap.add_argument("--config", default=str(CFG_DEFAULT))
    ap.add_argument("--tag", default="phase2")
    ap.add_argument("--start", type=int, default=1, help="first image number (keeps numbers unique across rounds)")
    a = ap.parse_args()
    CFG = Path(a.config)
    comfy, out = Path(a.comfy), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(CFG.read_text())
    wf = json.loads(WF.read_text())
    port = free_port()
    env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    log = open(out / "comfy_server.log", "w")
    srv = subprocess.Popen([str(comfy / "venv/bin/python"), "main.py", "--listen", "127.0.0.1", "--port", str(port), "--disable-auto-launch"],
                           cwd=comfy, stdout=log, stderr=subprocess.STDOUT, env=env)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                st = get(base + "/system_stats")
                if str(port) in st["system"]["argv"]:
                    break
            except Exception:
                pass
            if srv.poll() is not None:
                raise SystemExit("ComfyUI exited, see comfy_server.log")
            time.sleep(2)
        else:
            raise SystemExit("ComfyUI did not come up")
        info = get(base + "/object_info")
        template = to_api(wf, info)
        (out / "api_prompt_template.json").write_text(json.dumps(template, indent=2))
        assert "28" not in template, "LoRA node must be bypassed"
        assert template["7"]["inputs"]["model"] == ["1", 0], "KSampler must take the UNET directly"
        items, n = [], a.start - 1
        client = str(uuid.uuid4())
        for c in cfg["candidates"]:
            text = cfg["shared_template"].format(identity=c["identity"])
            for seed in c["seeds"]:
                n += 1
                p = json.loads(json.dumps(template))
                p["4"]["inputs"]["text"] = text
                p["6"]["inputs"].update(width=1088, height=1440, batch_size=1)
                p["7"]["inputs"]["seed"] = seed
                prefix = f"{a.tag}/{n:02d}_{c['id']}_s{seed}"
                p["20"]["inputs"]["filename_prefix"] = prefix
                t0 = time.time()
                pid = post(base + "/prompt", {"prompt": p, "client_id": client})["prompt_id"]
                while True:
                    h = get(f"{base}/history/{pid}")
                    if pid in h and h[pid].get("status", {}).get("completed") is not None:
                        break
                    time.sleep(1)
                st = h[pid]["status"]
                if st.get("status_str") != "success":
                    raise SystemExit(f"job {n} failed: {json.dumps(st)[:800]}")
                img = h[pid]["outputs"]["20"]["images"][0]
                f = comfy / "output" / img["subfolder"] / img["filename"]
                dt = round(time.time() - t0, 1)
                items.append({"n": n, "id": c["id"], "seed": seed, "file": str(f), "seconds": dt, "prompt": text,
                              "width": 1088, "height": 1440, "steps": p["7"]["inputs"]["steps"], "cfg": p["7"]["inputs"]["cfg"],
                              "sampler": p["7"]["inputs"]["sampler_name"], "scheduler": p["7"]["inputs"]["scheduler"]})
                print(f"{n:02d} {c['id']} seed {seed}: {dt}s -> {f.name}", flush=True)
        sheets = contact_sheets(items, out)
        (out / "manifest.json").write_text(json.dumps({"model": "krea2_turbo_fp8_scaled", "lora": "none (bypassed)", "items": items, "contact_sheets": sheets}, indent=2))
        print("SHEETS", *sheets)
        print("PHASE2_GENERATION_OK", len(items), "images")
    finally:
        srv.terminate()
        try:
            srv.wait(30)
        except Exception:
            srv.kill()


if __name__ == "__main__":
    main()
