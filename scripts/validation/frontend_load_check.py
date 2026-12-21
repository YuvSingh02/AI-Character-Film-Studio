#!/usr/bin/env python3
"""Phase 1 gate G6: load each workflow in the real ComfyUI frontend (headless Chromium).

For every workflow JSON given on the command line this script:
  1. opens the ComfyUI page served at --url,
  2. calls window.app.loadGraphData(workflow) exactly as the UI does when a file is dropped,
  3. lists every node type in the root graph and in all subgraph definitions that the
     frontend has no registered class for (LiteGraph.registered_node_types),
  4. records any dialog whose text mentions missing nodes / models,
  5. saves a screenshot.

It never queues a prompt (no /prompt POST), so nothing is executed and no model is loaded.
Prints "ALL_LOADED_NO_MISSING" only if every workflow loaded and no node type is missing.
Missing *model files* are reported as information only (Phase 1 downloads no weights).

Requires: pip install playwright  (browser: `playwright install chromium`, or --chromium PATH)
"""
import argparse
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

# Node types drawn only by the frontend or by frontend extensions; they never have a Python class.
FRONTEND_ONLY = {"MarkdownNote", "Note", "Reroute", "PrimitiveNode", "MickmumpitzLabel",
                 "Label (rgthree)", "GetNode", "SetNode"}

COLLECT_JS = r"""
() => {
  const reg = (window.LiteGraph && window.LiteGraph.registered_node_types) || {};
  const out = {types: {}, unregistered: [], subgraphs: 0, nodes: 0};
  const seen = new Set();
  const walk = (graph, where) => {
    if (!graph || seen.has(graph)) return;
    seen.add(graph);
    for (const n of (graph._nodes || graph.nodes || [])) {
      out.nodes++;
      const t = n.type;
      out.types[t] = (out.types[t] || 0) + 1;
      const isSubgraphNode = !!n.subgraph || (n.isSubgraphNode && n.isSubgraphNode());
      if (!isSubgraphNode && !(t in reg)) out.unregistered.push({type: t, id: n.id, where});
      if (n.subgraph) walk(n.subgraph, where + "/" + (n.title || n.id));
    }
  };
  walk(window.app.graph, "root");
  const subs = window.app.graph.subgraphs;
  if (subs) {
    for (const [id, sg] of (subs.entries ? subs.entries() : Object.entries(subs))) {
      out.subgraphs++;
      walk(sg, "subgraph:" + (sg.name || id));
    }
  }
  return out;
}
"""

DIALOG_JS = r"""
() => Array.from(document.querySelectorAll('[role="dialog"], .p-dialog, .comfy-modal'))
  .filter(d => d.offsetParent !== null)
  .map(d => (d.innerText || "").slice(0, 2000))
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--chromium", default=None, help="Chromium executable (optional)")
    ap.add_argument("--timeout", type=int, default=120000, help="ms")
    ap.add_argument("workflows", nargs="+")
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    failures, report = 0, []

    with sync_playwright() as p:
        kw = {"headless": True, "args": ["--no-sandbox"]}
        if a.chromium:
            kw["executable_path"] = a.chromium
        browser = p.chromium.launch(**kw)
        for wf_path in a.workflows:
            wf_path = pathlib.Path(wf_path)
            name = wf_path.stem
            wf = json.loads(wf_path.read_text(encoding="utf-8"))
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            posted = []
            page.on("request", lambda r: posted.append(r.url) if r.method == "POST" and r.url.rstrip("/").endswith("/prompt") else None)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(a.url, wait_until="domcontentloaded", timeout=a.timeout)
            page.wait_for_function("() => window.app && window.app.graph && window.LiteGraph", timeout=a.timeout)
            page.wait_for_timeout(3000)  # let extensions register their node classes
            load_err = None
            try:
                page.evaluate("async (wf) => { await window.app.loadGraphData(wf, true, true, null); }", wf)
            except Exception as e:  # noqa: BLE001 - record and continue
                load_err = str(e)
            page.wait_for_timeout(3000)
            info = page.evaluate(COLLECT_JS) if load_err is None else {"types": {}, "unregistered": [], "nodes": 0, "subgraphs": 0}
            dialogs = page.evaluate(DIALOG_JS)
            page.screenshot(path=str(out / f"{name}.png"))
            missing = [u for u in info["unregistered"] if u["type"] not in FRONTEND_ONLY]
            missing_dialog = [d for d in dialogs if "missing" in d.lower() and "node" in d.lower()]
            model_dialog = [d for d in dialogs if "missing" in d.lower() and "model" in d.lower()]
            ok = load_err is None and not missing and not missing_dialog and not posted
            failures += 0 if ok else 1
            rec = {"workflow": wf_path.name, "ok": ok, "load_error": load_err, "nodes_seen": info["nodes"],
                   "subgraphs_seen": info["subgraphs"], "missing_node_types": missing,
                   "missing_nodes_dialog": missing_dialog, "missing_models_dialog_info_only": model_dialog,
                   "prompt_posts": posted, "page_errors": errors[:20]}
            report.append(rec)
            print(f"{'OK  ' if ok else 'FAIL'} {wf_path.name}: nodes={info['nodes']} subgraphs={info['subgraphs']} "
                  f"missing_types={len(missing)} missing_node_dialog={len(missing_dialog)} "
                  f"model_dialog(info)={len(model_dialog)} prompt_posts={len(posted)}"
                  + (f" load_error={load_err}" if load_err else ""))
            for m in missing:
                print(f"     missing type: {m['type']} (node {m['id']} in {m['where']})")
            page.close()
        browser.close()

    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    if failures == 0:
        print("ALL_LOADED_NO_MISSING")
    else:
        print(f"FAILED {failures}/{len(a.workflows)}")
    sys.exit(0 if failures == 0 else 1)


if __name__ == "__main__":
    main()
