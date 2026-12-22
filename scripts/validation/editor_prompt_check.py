#!/usr/bin/env python3
"""Ask the real ComfyUI editor which job it WOULD send for a workflow, without queuing anything.

Loads the workflow through the editor's own Open-workflow file input (headless Chromium, local box), calls the
frontend's app.graphToPrompt() (the same function the Run button uses), saves the API prompt, and validates every
literal input against the server's /object_info: combo membership, INT/FLOAT min/max, BOOLEAN type.
Nothing is queued, so no model is loaded and nothing is generated or downloaded.

Usage: <pw-venv python> editor_prompt_check.py --workflow <json> --out <dir> [--port 8388]
"""
import argparse, json, pathlib, time, urllib.request
from playwright.sync_api import sync_playwright


def get(u):
    return json.loads(urllib.request.urlopen(u, timeout=60).read())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workflow", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8388); a = ap.parse_args()
    base = f"http://127.0.0.1:{a.port}"; out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    info = get(base + "/object_info")
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True); pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(base + "/", wait_until="networkidle", timeout=120_000)
        pg.wait_for_function("() => window.app && window.app.graph", timeout=120_000); time.sleep(3)
        pg.locator("input[type=file]#comfy-file-input").set_input_files(a.workflow); time.sleep(8)
        toasts = [pg.locator(".p-toast-message").nth(i).inner_text() for i in range(pg.locator(".p-toast-message").count())]
        res = pg.evaluate("async () => { const r = await window.app.graphToPrompt(); return r.output; }")
        pg.screenshot(path=str(out / "editor_loaded.png")); b.close()
    (out / "prompt_editor_would_send.json").write_text(json.dumps(res, indent=1))
    problems = []
    for nid, node in res.items():
        spec = info.get(node["class_type"], {}).get("input", {})
        allspec = {**spec.get("required", {}), **spec.get("optional", {})}
        if not allspec:
            problems.append((nid, node["class_type"], "class not on server")); continue
        for k, v in node["inputs"].items():
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str):
                continue  # link
            s = allspec.get(k)
            if s is None:
                continue
            t, opt = s[0], (s[1] if len(s) > 1 and isinstance(s[1], dict) else {})
            if isinstance(t, list):
                if v not in t: problems.append((nid, node["class_type"], f"{k}={v!r} not in combo"))
            elif t == "INT" or t == "FLOAT":
                if not isinstance(v, (int, float)) or isinstance(v, bool): problems.append((nid, node["class_type"], f"{k}={v!r} not a number"))
                elif ("min" in opt and v < opt["min"]) or ("max" in opt and v > opt["max"]): problems.append((nid, node["class_type"], f"{k}={v} out of range"))
            elif t == "BOOLEAN" and not isinstance(v, bool):
                problems.append((nid, node["class_type"], f"{k}={v!r} not boolean"))
    rep = {"nodes": len(res), "toasts": toasts, "problems": problems}
    (out / "editor_prompt_check.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))
    print("EDITOR_PROMPT_OK" if not problems else "EDITOR_PROMPT_PROBLEMS")


if __name__ == "__main__":
    main()
