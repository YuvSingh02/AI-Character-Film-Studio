#!/usr/bin/env python3
"""Run the approved CCC 4.01 working copy through the real ComfyUI editor (headless Chromium, local to the GPU box).

The script does NOT convert or build any graph. It:
  1. opens the pinned ComfyUI editor at http://127.0.0.1:<port> in headless Chromium (Playwright),
  2. loads the working-copy JSON through the editor's own "Open workflow" file input,
  3. screenshots the canvas and records any missing-node / missing-model dialogs (stops if any appear),
  4. presses the editor's Run (Queue) button,
  5. records the exact POST /prompt body the editor sent (what ComfyUI actually executed),
  6. waits for the job to finish and saves /history and the output file list.

Usage: run_ccc_original_ui.py --workflow <json> --evidence <dir> [--port 8388] [--timeout-min 60]
"""
import argparse, json, pathlib, sys, time, urllib.request

from playwright.sync_api import sync_playwright


def get(base, path):
    with urllib.request.urlopen(base + path, timeout=30) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--port", type=int, default=8388)
    ap.add_argument("--timeout-min", type=int, default=60)
    ap.add_argument("--dry", action="store_true", help="load and screenshot only; do not press Run")
    a = ap.parse_args()
    base = f"http://127.0.0.1:{a.port}"
    ev = pathlib.Path(a.evidence); ev.mkdir(parents=True, exist_ok=True)
    log = open(ev / "ui_run.log", "a")
    def say(*m):
        line = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in m)
        print(line, flush=True); log.write(line + "\n"); log.flush()

    say("system_stats", json.dumps(get(base, "/system_stats")["system"].get("argv")))
    sent = []
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.on("console", lambda m: m.type in ("error", "warning") and say("console", m.type, m.text[:300]))
        def on_req(r):
            if r.url.endswith("/prompt") and r.method == "POST":
                sent.append(r.post_data)
        pg.on("request", on_req)
        pg.goto(base + "/", wait_until="networkidle", timeout=120_000)
        pg.wait_for_function("() => window.app && window.app.graph", timeout=120_000)
        time.sleep(3)
        pg.screenshot(path=str(ev / "01_editor_loaded.png"))
        say("editor up")

        # the editor's own Open-workflow file input
        fi = pg.locator("input[type=file]#comfy-file-input")
        if fi.count() == 0:
            fi = pg.locator("input[type=file][accept*='json']").first
        fi.set_input_files(a.workflow)
        time.sleep(8)
        pg.screenshot(path=str(ev / "02_workflow_opened.png"))
        n = pg.evaluate("() => window.app.graph._nodes.length")
        say("graph nodes after open:", n)

        dialog = pg.locator(".p-dialog, [role=dialog]")
        if dialog.count():
            txt = dialog.first.inner_text()[:3000]
            (ev / "02_dialog.txt").write_text(txt)
            pg.screenshot(path=str(ev / "02b_dialog.png"))
            say("DIALOG after open:", txt.replace("\n", " | ")[:600])
            if any(k in txt.lower() for k in ("missing", "not found", "error")):
                say("STOP: editor reported missing nodes/models; not queuing")
                b.close(); sys.exit(2)
        # toasts (the editor reports missing required inputs as a toast, not a dialog)
        toasts = pg.locator(".p-toast-message")
        for i in range(toasts.count()):
            say("TOAST:", toasts.nth(i).inner_text().replace("\n", " | ")[:400])
        smi = pg.locator("button:has-text('Show missing inputs')")
        if smi.count():
            smi.first.click(); time.sleep(3)
            pg.screenshot(path=str(ev / "02c_missing_inputs.png"))
            panel = pg.locator("body").inner_text()
            (ev / "02c_page_text_after_show_missing.txt").write_text(panel)
            say("clicked Show missing inputs; page text saved")
        if a.dry:
            say("dry run: not pressing Run"); b.close(); return

        hist_before = set(get(base, "/history").keys())
        # the visible toolbar Run button (a hidden legacy "Queue Prompt" button also exists in the DOM)
        btn = pg.locator("button:visible", has_text="Run").first
        btn.click()
        say("pressed Run")
        t0 = time.time()
        while not sent and time.time() - t0 < 60:
            time.sleep(1)
        if not sent:
            pg.screenshot(path=str(ev / "03_no_prompt_sent.png"))
            say("STOP: editor did not send a job within 60 s"); b.close(); sys.exit(3)
        (ev / "prompt_sent_by_editor.json").write_text(sent[0])
        pg.screenshot(path=str(ev / "03_queued.png"))
        body = json.loads(sent[0])
        say("job sent by editor: api nodes =", len(body.get("prompt", {})))

        shot = 0
        while time.time() - t0 < a.timeout_min * 60:
            q = get(base, "/queue")
            new = set(get(base, "/history").keys()) - hist_before
            if not q["queue_running"] and not q["queue_pending"] and new:
                break
            if int(time.time() - t0) // 300 > shot:
                shot += 1; pg.screenshot(path=str(ev / f"04_progress_{shot:02d}.png"))
                say("running", int(time.time() - t0), "s")
            time.sleep(10)
        pg.screenshot(path=str(ev / "05_finished.png"))
        b.close()

    new = sorted(set(get(base, "/history").keys()) - hist_before)
    h = {k: get(base, f"/history/{k}")[k] for k in new}
    (ev / "history.json").write_text(json.dumps(h, indent=1))
    files = []
    for k, v in h.items():
        say("prompt", k, "status", json.dumps(v.get("status", {}).get("status_str")), "completed", v.get("status", {}).get("completed"))
        for nid, out in v.get("outputs", {}).items():
            for im in out.get("images", []):
                files.append({"node": nid, **im})
    (ev / "outputs.json").write_text(json.dumps(files, indent=1))
    say("output images:", len(files), "elapsed s", int(time.time() - t0))


if __name__ == "__main__":
    main()
