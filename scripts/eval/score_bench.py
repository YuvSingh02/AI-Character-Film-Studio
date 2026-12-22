#!/usr/bin/env python3
"""Score the Phase 7 benchmark from the manual verdict file and compare with the Phase 6 baseline (checkpoint 1000).
Each of the 24 images has three verdicts (PASS / REVIEW / FAIL):
  identity  - matches master F05, reads as an adult woman of about mid-twenties, no ageing drift, no gender flip
  prompt    - single subject, framing/angle, the prompt-specific cue, outfit and setting
  realism   - skin, hands, anatomy, lighting
overall = PASS if all three PASS, FAIL if any FAIL, otherwise REVIEW.
Reports overall PASS (target >= 17/24), identity consistency and prompt accuracy SEPARATELY, realism, the paired
change per image vs Phase 6, and the leak check (not part of the 24). Writes scores_summary.json/.md.
"""
import argparse, json, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--scores", required=True); ap.add_argument("--baseline", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--target", type=int, default=17)
a = ap.parse_args()
S, B = json.load(open(a.scores)), json.load(open(a.baseline))
V = ("PASS", "REVIEW", "FAIL"); rank = {"PASS": 2, "REVIEW": 1, "FAIL": 0}


def overall(d):
    v = [d["identity"], d["prompt"], d["realism"]]
    return "FAIL" if "FAIL" in v else ("PASS" if all(x == "PASS" for x in v) else "REVIEW")


bad = [k for k, d in S["images"].items() if any(d.get(c) not in V for c in ("identity", "prompt", "realism"))]
if bad or set(S["images"]) != set(B["images"]):
    sys.exit(f"STOP: incomplete or mismatched scores: {bad[:5]} / keys equal: {set(S['images']) == set(B['images'])}")


def tally(D, field):
    return {v: sum(1 for d in D.values() if (overall(d) if field == "overall" else d[field]) == v) for v in V}


res = {"n": len(S["images"]), "target": a.target}
for f in ("overall", "identity", "prompt", "realism"):
    res[f] = {"phase7": tally(S["images"], f), "phase6": tally(B["images"], f)}
pairs = {}
for k, d in S["images"].items():
    o7, o6 = overall(d), overall(B["images"][k])
    pairs[k] = {"phase6": o6, "phase7": o7, "change": "better" if rank[o7] > rank[o6] else ("worse" if rank[o7] < rank[o6] else "same"),
                "identity": f"{B['images'][k]['identity']} -> {d['identity']}", "prompt": f"{B['images'][k]['prompt']} -> {d['prompt']}",
                "notes": d.get("notes", "")}
res["pairs"] = pairs
res["leak"] = {"phase6": B.get("leak"), "phase7": S.get("leak")}
p7 = res["overall"]["phase7"]["PASS"]; res["target_met"] = p7 >= a.target
Path(a.out).mkdir(parents=True, exist_ok=True)
json.dump(res, open(Path(a.out) / "scores_summary.json", "w"), indent=1)
L = [f"# Phase 7 benchmark score (checkpoint 1000, seeds 101+202)", "",
     f"**Overall PASS: {p7}/24** (Phase 6: {res['overall']['phase6']['PASS']}/24). Target {a.target}/24: **{'MET' if res['target_met'] else 'NOT MET'}**", "",
     "| Measure | Phase 6 PASS / REVIEW / FAIL | Phase 7 PASS / REVIEW / FAIL |", "|---|---|---|"]
for f, name in (("overall", "Overall"), ("identity", "Identity consistency"), ("prompt", "Prompt accuracy"), ("realism", "Realism")):
    a6, a7 = res[f]["phase6"], res[f]["phase7"]
    L.append(f"| {name} | {a6['PASS']} / {a6['REVIEW']} / {a6['FAIL']} | {a7['PASS']} / {a7['REVIEW']} / {a7['FAIL']} |")
L += ["", f"Leak check (not in the 24): Phase 6 {B.get('leak')} -> Phase 7 {S.get('leak')}", "",
      "| Image | Phase 6 | Phase 7 | Change | Identity | Prompt | Notes |", "|---|---|---|---|---|---|---|"]
for k in sorted(pairs):
    p = pairs[k]; L.append(f"| {k} | {p['phase6']} | {p['phase7']} | {p['change']} | {p['identity']} | {p['prompt']} | {p['notes']} |")
(Path(a.out) / "scores_summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:12]))
print("SCORE_DONE", p7, "/24", "TARGET_MET" if res["target_met"] else "TARGET_NOT_MET")
