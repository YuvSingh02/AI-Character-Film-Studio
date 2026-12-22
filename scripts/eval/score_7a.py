#!/usr/bin/env python3
"""Phase 7A QC summary from the manual verdict file (benchmarks/phase7a/qc_scores.json).
Nine independent criteria per image, each PASS / REVIEW / FAIL with a reason:
  identity, body, skin_realism, expression, clothing, pose_camera, anatomy, background, usability
Rules: uncertain identity is never PASS (REVIEW at best). Targets: identity >= 17/20, usability >= 14/20.
Writes qc_summary.json and qc_report.md."""
import argparse, json, sys
from pathlib import Path

CRIT = ["identity", "body", "skin_realism", "expression", "clothing", "pose_camera", "anatomy", "background", "usability"]
NAMES = {"identity": "Facial identity", "body": "Body consistency", "skin_realism": "Skin texture & realism", "expression": "Expression accuracy",
         "clothing": "Clothing accuracy", "pose_camera": "Pose & camera angle", "anatomy": "Hands, fingers & anatomy",
         "background": "Background realism", "usability": "Overall usability"}
ap = argparse.ArgumentParser(); ap.add_argument("--scores", required=True); ap.add_argument("--meta", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
S = json.load(open(a.scores))["images"]; M = {m["id"]: m for m in json.load(open(a.meta))["images"]}
bad = [(k, c) for k, d in S.items() for c in CRIT if d.get(c, [None])[0] not in ("PASS", "REVIEW", "FAIL")]
if bad or set(S) != set(M):
    sys.exit(f"STOP: incomplete scores {bad[:5]}; ids equal: {set(S) == set(M)}")
T = {c: {v: sum(1 for d in S.values() if d[c][0] == v) for v in ("PASS", "REVIEW", "FAIL")} for c in CRIT}
res = {"n": len(S), "tally": T, "targets": {"identity": 17, "usability": 14},
       "met": {"identity": T["identity"]["PASS"] >= 17, "usability": T["usability"]["PASS"] >= 14}}
Path(a.out).mkdir(parents=True, exist_ok=True); json.dump(res, open(Path(a.out) / "qc_summary.json", "w"), indent=1)
L = ["# Phase 7A QC — checkpoint 1000, 20 lifestyle images", "",
     f"**Facial identity: {T['identity']['PASS']}/20 PASS** (target 17: {'MET' if res['met']['identity'] else 'NOT MET'}) · "
     f"**Overall usability: {T['usability']['PASS']}/20 PASS** (target 14: {'MET' if res['met']['usability'] else 'NOT MET'})", "",
     "| Criterion | PASS | REVIEW | FAIL |", "|---|---|---|---|"]
L += [f"| {NAMES[c]} | {T[c]['PASS']} | {T[c]['REVIEW']} | {T[c]['FAIL']} |" for c in CRIT]
L += ["", "| # | Scene | Seed | " + " | ".join(NAMES[c] for c in CRIT) + " |", "|---" * (3 + len(CRIT)) + "|"]
for k in sorted(S, key=lambda x: M[x]["n"]):
    L.append(f"| {M[k]['n']} | {M[k]['title']} | {M[k]['seed']} | " + " | ".join(S[k][c][0] for c in CRIT) + " |")
L += ["", "## Reasons (non-PASS)"]
for k in sorted(S, key=lambda x: M[x]["n"]):
    rs = [f"{NAMES[c]}: {S[k][c][0]} — {S[k][c][1]}" for c in CRIT if S[k][c][0] != "PASS" and len(S[k][c]) > 1 and S[k][c][1]]
    if rs:
        L.append(f"- **{M[k]['n']} {M[k]['title']}**: " + "; ".join(rs))
(Path(a.out) / "qc_report.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:4])); print("QC_DONE")
