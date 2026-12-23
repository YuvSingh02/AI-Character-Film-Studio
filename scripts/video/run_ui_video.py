#!/usr/bin/env python3
"""Queue a list of working-copy workflows through the real ComfyUI editor, one after another, in ONE headless
Chromium session (Playwright, local to the box). For each file: load it with the editor's own Open-workflow
file input, stop on any missing-node/model dialog, press the visible Run button, record the exact POST /prompt
body the editor sent, wait for that prompt to finish, record its outputs. No graph is built or converted here.
Phase 8A video variant of scripts/eval/run_ui_batch.py: 90-min wait per job, collects video outputs
(SaveVideo "images"/"animated", VHS "gifs"), no image-node-specific fields.
Usage: run_ui_video.py --plan <plan.json> --evidence <dir> [--port 8388]
"""
import argparse, json, pathlib, re, sys, time, urllib.request
from playwright.sync_api import sync_playwright


def get(base, path):
    with urllib.request.urlopen(base + path, timeout=30) as r:
        return json.loads(r.read())


ap = argparse.ArgumentParser()
ap.add_argument("--plan", required=True); ap.add_argument("--evidence", required=True)
ap.add_argument("--port", type=int, default=8388)
a = ap.parse_args()
base = f"http://127.0.0.1:{a.port}"
ev = pathlib.Path(a.evidence); (ev / "sent").mkdir(parents=True, exist_ok=True)
plan = json.load(open(a.plan))
done = set()
res_path = ev / "results.jsonl"
if res_path.exists():
    done = {json.loads(l)["file"] for l in res_path.read_text().splitlines() if l.strip() and json.loads(l).get("status") == "success"}
res = open(res_path, "a"); log = open(ev / "ui_batch.log", "a")


def say(*m):
    s = time.strftime("%H:%M:%S ") + " ".join(map(str, m)); print(s, flush=True); log.write(s + "\n"); log.flush()


with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    sent = []
    pg.on("request", lambda r: sent.append(r.post_data) if r.url.endswith("/prompt") and r.method == "POST" else None)
    pg.goto(base + "/", wait_until="networkidle", timeout=120_000)
    pg.wait_for_function("() => window.app && window.app.graph", timeout=120_000); time.sleep(3)
    say("editor up;", len(plan), "items,", len(done), "already done")
    for it in plan:
        if it["file"] in done:
            continue
        fi = pg.locator("input[type=file]#comfy-file-input")
        if fi.count() == 0:
            fi = pg.locator("input[type=file][accept*='json']").first
        fi.set_input_files(it["file"]); time.sleep(3)
        dlg = pg.locator(".p-dialog, [role=dialog]")
        if dlg.count() and any(k in dlg.first.inner_text().lower() for k in ("missing", "not found", "error")):
            pg.screenshot(path=str(ev / "STOP_dialog.png")); say("STOP dialog:", dlg.first.inner_text()[:400]); sys.exit(2)
        before = set(get(base, "/history?max_items=200").keys())
        n0 = len(sent)
        # exact label only: a workflow TAB named "...running..." also contains "Run" (bug seen at R01_running)
        pg.locator("button:visible").filter(has_text=re.compile(r"^\s*Run\s*$")).first.click()
        t0 = time.time()
        while len(sent) == n0 and time.time() - t0 < 60:
            time.sleep(0.5)
        if len(sent) == n0:
            pg.screenshot(path=str(ev / "STOP_no_prompt.png")); say("STOP: editor sent no job for", it["file"]); sys.exit(3)
        body = json.loads(sent[-1])
        name = pathlib.Path(it["file"]).stem
        (ev / "sent" / f"{name}.json").write_text(json.dumps(body["prompt"]))
        pid = None
        while time.time() - t0 < 5400:
            q = get(base, "/queue"); new = set(get(base, "/history?max_items=200").keys()) - before
            if new and not q["queue_running"] and not q["queue_pending"]:
                pid = sorted(new)[0]; break
            time.sleep(2)
        h = get(base, f"/history/{pid}")[pid] if pid else {}
        st = h.get("status", {}).get("status_str")
        imgs = [im for o in h.get("outputs", {}).values() for k in ("images", "gifs", "videos", "animated") for im in (o.get(k) or []) if isinstance(im, dict) and im.get("type") == "output"]
        rec = {"file": it["file"], "id": it["id"], "variant": it["variant"], "precision": it["precision"], "seed": it["seed"], "comfy_prompt": pid,
               "status": st, "seconds": round(time.time() - t0, 1), "outputs": imgs}
        res.write(json.dumps(rec) + "\n"); res.flush()
        say(name, st, rec["seconds"], "s")
        if st != "success":
            say("STOP: job not successful"); sys.exit(4)
    b.close()
say("BATCH_DONE")
