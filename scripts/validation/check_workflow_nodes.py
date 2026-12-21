#!/usr/bin/env python3
"""Check ComfyUI workflows against a running ComfyUI's /object_info (no execution).

For every node in a workflow (top level and inside subgraph definitions):
  * MISSING_NODE   - node type not registered by the server (real blocker)
  * BAD_COMBO      - a combo widget value the server doesn't offer (e.g. sampler name)
  * MISSING_FILE   - a combo value that is a model/file name not present on disk
                     (expected while no weights are downloaded)
Frontend-only node types (notes, labels, reroutes, KJ Get/Set) are skipped.

Usage:
  check_workflow_nodes.py --object-info object_info.json WORKFLOW.json [...]
  check_workflow_nodes.py --url http://127.0.0.1:8188 WORKFLOW.json [...]
Exit code 1 if any MISSING_NODE or BAD_COMBO is found.
"""
import argparse, json, re, sys, urllib.request

FRONTEND_ONLY = {"Note", "MarkdownNote", "Reroute", "PrimitiveNode", "MickmumpitzLabel",
                 "Label (rgthree)", "GetNode", "SetNode", "Fast Groups Bypasser (rgthree)"}
FILE_RE = re.compile(r"\.(safetensors|ckpt|pt|pth|bin|gguf|sft|onnx|png|jpg|jpeg|webp|mp4)$", re.I)
SEED_NAMES = {"seed", "noise_seed"}
# Nodes whose frontend JS re-creates widgets, so the saved widget order differs from /object_info.
# Verified by reading the pack's web/js source (see docs/progress.md, Phase 1 prep).
WIDGET_ORDER_OVERRIDE = {
    "ImageCollectUnpack": ["target_size", "fit", "source"],  # Mickmumpitz web/js/collect.js re-adds `source` last
}


def load_info(a):
    if a.object_info:
        return json.load(open(a.object_info))
    with urllib.request.urlopen(a.url.rstrip("/") + "/object_info", timeout=60) as r:
        return json.load(r)


def widget_specs(info_node):
    """Ordered (name, spec) of inputs that are widgets (not link-only types)."""
    out = []
    for section in ("required", "optional"):
        for name, spec in (info_node.get("input", {}).get(section, {}) or {}).items():
            t = spec[0] if isinstance(spec, (list, tuple)) and spec else spec
            opts = spec[1] if isinstance(spec, (list, tuple)) and len(spec) > 1 and isinstance(spec[1], dict) else {}
            if isinstance(t, list) or t == "COMBO":
                choices = t if isinstance(t, list) else opts.get("options", [])
                out.append((name, "COMBO", choices, opts))
            elif t in ("INT", "FLOAT", "STRING", "BOOLEAN"):
                out.append((name, t, None, opts))
            elif isinstance(t, str) and t.startswith("COMFY_"):
                out.append((name, "DYNAMIC", None, opts))  # V3 dynamic widgets: position can't be inferred
    return out


def check_node(n, info, scope, subgraph_ids, findings):
    t = n.get("type")
    if t in FRONTEND_ONLY or t in subgraph_ids:
        return
    if t not in info:
        findings.append(("MISSING_NODE", scope, n.get("id"), t, ""))
        return
    wv = n.get("widgets_values")
    if not isinstance(wv, list):
        return  # dict-style widgets (VHS, rgthree) are validated by their own frontend
    linked = {i.get("name") for i in n.get("inputs", []) if i.get("link") is not None and i.get("widget")}
    socket_only = {i.get("name") for i in n.get("inputs", []) if not i.get("widget")}
    specs = [sp for sp in widget_specs(info[t]) if sp[0] not in socket_only]
    if t in WIDGET_ORDER_OVERRIDE:
        order = WIDGET_ORDER_OVERRIDE[t]
        specs = sorted(specs, key=lambda sp: order.index(sp[0]) if sp[0] in order else 99)
    if any(sp[1] == "DYNAMIC" for sp in specs):
        return  # dynamic-combo nodes add sub-widgets at runtime; only node presence is checked
    vi = 0
    for name, kind, choices, opts in specs:
        if vi >= len(wv):
            break
        val = wv[vi]; vi += 1
        if (name in SEED_NAMES or opts.get("control_after_generate")) and vi < len(wv) \
                and wv[vi] in ("fixed", "randomize", "increment", "decrement"):
            vi += 1  # skip control_after_generate
        if kind != "COMBO" or name in linked:
            continue
        if not choices:
            if FILE_RE.search(str(val).replace("\\", "/")):
                findings.append(("MISSING_FILE", scope, n.get("id"), t, f"{name}={str(val)!r}"))
            continue
        if val in choices:
            continue
        sval = str(val)
        tag = "MISSING_FILE" if FILE_RE.search(sval.replace("\\", "/")) else "BAD_COMBO"
        findings.append((tag, scope, n.get("id"), t, f"{name}={sval!r}"))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--object-info"); g.add_argument("--url")
    ap.add_argument("workflows", nargs="+")
    a = ap.parse_args()
    info = load_info(a)
    bad = 0
    for wf in a.workflows:
        d = json.load(open(wf, encoding="utf-8"))
        sgs = {s["id"]: s for s in d.get("definitions", {}).get("subgraphs", [])}
        findings = []
        for n in d.get("nodes", []):
            check_node(n, info, "top", sgs, findings)
        for sid, s in sgs.items():
            for n in s.get("nodes", []):
                check_node(n, info, f"sg:{sid[:8]}", sgs, findings)
        uniq = sorted(set(findings))
        counts = {k: sum(1 for f in uniq if f[0] == k) for k in ("MISSING_NODE", "BAD_COMBO", "MISSING_FILE")}
        print(f"## {wf.split('/')[-1]}: missing_nodes={counts['MISSING_NODE']} bad_combos={counts['BAD_COMBO']} missing_files={counts['MISSING_FILE']}")
        seen = set()
        for tag, scope, nid, t, detail in uniq:
            key = (tag, t, detail)
            if key in seen:
                continue
            seen.add(key)
            print(f"  {tag:13s} {t} #{nid} [{scope}] {detail}")
        bad += counts["MISSING_NODE"] + counts["BAD_COMBO"]
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
