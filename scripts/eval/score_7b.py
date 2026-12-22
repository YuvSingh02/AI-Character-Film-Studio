#!/usr/bin/env python3
"""Phase 7B QC summary from the manual verdict file (benchmarks/phase7b/qc_scores.json).
Seven independent criteria + an overall verdict, each PASS / REVIEW / FAIL with a reason.
Identity is judged ONLY against the F05 master face, never against the reference person.
Writes qc_summary.json and qc_report.md."""
import argparse, json, sys
from pathlib import Path
CRIT = ["identity", "pose", "clothing", "camera", "lighting_background", "phone_realism", "anatomy", "overall"]
NAMES = {"identity": "Character identity (vs F05)", "pose": "Pose similarity", "clothing": "Clothing similarity", "camera": "Camera angle",
         "lighting_background": "Lighting & background", "phone_realism": "Smartphone realism", "anatomy": "Anatomy & hands", "overall": "Overall"}
ap = argparse.ArgumentParser(); ap.add_argument("--scores", required=True); ap.add_argument("--meta", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
D = json.load(open(a.scores)); S = D["images"]; M = {m["id"]: m for m in json.load(open(a.meta))["images"]}
bad = [(k, c) for k, d in S.items() for c in CRIT if d.get(c, [None])[0] not in ("PASS", "REVIEW", "FAIL")]
if bad or set(S) != set(M):
    sys.exit(f"STOP: incomplete scores {bad[:5]}; ids equal: {set(S) == set(M)}")
T = {c: {v: sum(1 for d in S.values() if d[c][0] == v) for v in ("PASS", "REVIEW", "FAIL")} for c in CRIT}
Path(a.out).mkdir(parents=True, exist_ok=True)
json.dump({"n": len(S), "tally": T, "basis": D.get("basis", "")}, open(Path(a.out) / "qc_summary.json", "w"), indent=1)
L = ["# Phase 7B QC — Instagram reference scenes, checkpoint 1000, 12 images", "", f"Basis: {D.get('basis', '')}", "",
     f"**Character identity: {T['identity']['PASS']}/12 PASS** · **Overall: {T['overall']['PASS']}/12 PASS**", "",
     "| Criterion | PASS | REVIEW | FAIL |", "|---|---|---|---|"] + [f"| {NAMES[c]} | {T[c]['PASS']} | {T[c]['REVIEW']} | {T[c]['FAIL']} |" for c in CRIT]
L += ["", "| # | Ref | Var | Seed | Size | " + " | ".join(NAMES[c] for c in CRIT) + " |", "|---" * (5 + len(CRIT)) + "|"]
for k in sorted(S, key=lambda x: M[x]["n"]):
    m = M[k]; L.append(f"| {m['n']} | {m['ref']} | {m['variant']} | {m['seed']} | {m['width']}x{m['height']} | " + " | ".join(S[k][c][0] for c in CRIT) + " |")
L += ["", "## Per-image assessment"]
for k in sorted(S, key=lambda x: M[x]["n"]):
    L.append(f"- **{M[k]['n']} {M[k]['title']}** (s{M[k]['seed']}): " + "; ".join(f"{NAMES[c]}: {S[k][c][0]}" + (f" — {S[k][c][1]}" if S[k][c][1] else "") for c in CRIT))
(Path(a.out) / "qc_report.md").write_text("\n".join(L) + "\n"); print("\n".join(L[4:5])); print("QC7B_DONE")
