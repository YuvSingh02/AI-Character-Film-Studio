#!/usr/bin/env python3
"""CPU-only static audit of ComfyUI workflow JSON files.

Reads a workflow (never modifies it) and reports: every node (top level and
inside subgraph definitions), its mode (active / muted / bypassed), the custom
node pack it comes from (properties.cnr_id / aux_id / ver), embedded model
metadata (properties.models), every widget value that looks like a model file
or a filesystem path, and the full text of Note / MarkdownNote nodes.

Usage: python3 audit_workflow.py WORKFLOW.json [--json OUT.json]
"""
import json, re, sys, argparse
from collections import Counter, defaultdict

MODE = {0: "active", 1: "on_event", 2: "muted", 3: "on_trigger", 4: "bypassed"}
FILE_RE = re.compile(r"\.(safetensors|ckpt|pt|pth|bin|gguf|onnx|sft)$", re.I)
PATH_RE = re.compile(r"(^[A-Za-z]:[\\/])|(^/)|(\\\\)|(^\.{1,2}/)|([\\/][^\\/]+[\\/])")
NOTE_TYPES = {"Note", "MarkdownNote", "Label (rgthree)", "Fast Groups Bypasser (rgthree)"}


def walk_strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for x in v:
            yield from walk_strings(x)
    elif isinstance(v, dict):
        for x in v.values():
            yield from walk_strings(x)


def audit(path):
    d = json.load(open(path, encoding="utf-8"))
    subgraphs = {s["id"]: s for s in d.get("definitions", {}).get("subgraphs", [])}
    out = {"file": path, "nodes": [], "notes": [], "models_meta": [], "files": [],
           "paths": [], "packs": Counter(), "subgraph_instances": []}

    def handle(n, scope, parent_mode):
        t = n.get("type")
        mode = n.get("mode", 0)
        eff = mode if mode != 0 else parent_mode
        props = n.get("properties", {}) or {}
        pack = props.get("cnr_id") or props.get("aux_id") or ("subgraph" if t in subgraphs else "?")
        ver = props.get("ver", "")
        wv = n.get("widgets_values")
        rec = {"scope": scope, "id": n.get("id"), "type": t, "title": n.get("title", ""),
               "mode": MODE.get(mode, mode), "effective_mode": MODE.get(eff, eff),
               "pack": pack, "ver": ver, "widgets": wv}
        out["nodes"].append(rec)
        out["packs"][(pack, ver)] += 1
        if t in subgraphs:
            out["subgraph_instances"].append({"scope": scope, "id": n.get("id"), "subgraph": subgraphs[t]["name"], "sg_id": t, "mode": MODE.get(mode, mode)})
        for m in props.get("models", []) or []:
            out["models_meta"].append({**m, "node": n.get("id"), "type": t, "scope": scope, "mode": MODE.get(eff, eff)})
        if t in NOTE_TYPES or "note" in (t or "").lower():
            txt = "\n".join(s for s in walk_strings(wv) if isinstance(s, str))
            if txt.strip():
                out["notes"].append({"scope": scope, "id": n.get("id"), "type": t, "title": n.get("title", ""), "text": txt})
            return
        for s in walk_strings(wv):
            if FILE_RE.search(s.strip()):
                out["files"].append({"file": s, "node": n.get("id"), "type": t, "title": n.get("title", ""), "scope": scope, "mode": MODE.get(eff, eff)})
            elif len(s) < 300 and PATH_RE.search(s) and "\n" not in s:
                out["paths"].append({"value": s, "node": n.get("id"), "type": t, "scope": scope, "mode": MODE.get(eff, eff)})

    for n in d.get("nodes", []):
        handle(n, "top", 0)
    for sid, s in subgraphs.items():
        for n in s.get("nodes", []):
            handle(n, f"sg:{s['name']}:{sid[:8]}", 0)
    out["packs"] = {f"{k[0]}@{k[1]}": v for k, v in out["packs"].items()}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow")
    ap.add_argument("--json")
    a = ap.parse_args()
    r = audit(a.workflow)
    if a.json:
        json.dump(r, open(a.json, "w"), indent=1, default=str)
    print("# ", a.workflow)
    print("packs:", json.dumps(r["packs"], indent=0))
    modes = Counter((x["scope"] == "top", x["mode"]) for x in r["nodes"])
    print("modes (top?, mode):", dict(modes))
    print("model files:")
    for f in r["files"]:
        print(f"  [{f['mode']}] {f['scope'][:30]} #{f['node']} {f['type']} '{f['title']}': {f['file']}")
    print("models metadata:")
    seen = set()
    for m in r["models_meta"]:
        k = (m.get("name"), m.get("url"), m.get("directory"))
        if k in seen: continue
        seen.add(k)
        print(f"  {m.get('name')} -> {m.get('directory')} | {m.get('url')}")
    print("paths:")
    for p in r["paths"]:
        print(f"  [{p['mode']}] #{p['node']} {p['type']}: {p['value']}")
