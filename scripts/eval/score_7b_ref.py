#!/usr/bin/env python3
"""Phase 7B: reference-match QC (generated vs the owner's private reference photo), separate from identity vs F05.
Reads benchmarks/phase7b/qc_reference.json + qc_scores.json (identity); writes qc/reference_report.md + qc/reference_summary.json."""
import argparse, json
from pathlib import Path
C = ["pose", "clothing", "camera", "lighting_background", "composition", "reference_overall"]
N = {"pose": "Pose", "clothing": "Clothing", "camera": "Camera angle", "lighting_background": "Lighting & background", "composition": "Composition / framing", "reference_overall": "Reference match"}
ap = argparse.ArgumentParser(); ap.add_argument("--ref", required=True); ap.add_argument("--scores", required=True); ap.add_argument("--meta", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
R = json.load(open(a.ref)); S = R["images"]; I = json.load(open(a.scores))["images"]; M = {m["id"]: m for m in json.load(open(a.meta))["images"]}
assert set(S) == set(M) == set(I) and all(S[k][c][0] in ("PASS", "REVIEW", "FAIL") for k in S for c in C)
T = {c: {v: sum(S[k][c][0] == v for k in S) for v in ("PASS", "REVIEW", "FAIL")} for c in C}
both = sorted(k for k in S if S[k]["reference_overall"][0] == "PASS" and I[k]["identity"][0] == "PASS")
Path(a.out).mkdir(parents=True, exist_ok=True); json.dump({"tally": T, "identity_and_reference_pass": both, "basis": R["basis"]}, open(Path(a.out) / "reference_summary.json", "w"), indent=1)
L = ["# Phase 7B — reference match (separate from F05 identity)", "", R["basis"], "",
     f"**Reference match: {T['reference_overall']['PASS']}/12 PASS** · identity PASS **and** reference PASS: **{len(both)}/12** ({', '.join(M[k]['n'] for k in both) or 'none'})", "",
     "| Criterion | PASS | REVIEW | FAIL |", "|---|---|---|---|"] + [f"| {N[c]} | {T[c]['PASS']} | {T[c]['REVIEW']} | {T[c]['FAIL']} |" for c in C]
L += ["", "| # | Ref | Var | Identity (vs F05) | " + " | ".join(N[c] for c in C) + " |", "|---" * (4 + len(C)) + "|"]
for k in sorted(S, key=lambda x: M[x]["n"]):
    L.append(f"| {M[k]['n']} | {M[k]['ref']} | {M[k]['variant']} | {I[k]['identity'][0]} | " + " | ".join(S[k][c][0] for c in C) + " |")
L += ["", "## Reference observations"] + [f"- **Ref {r}:** {t}" for r, t in R["reference_notes"].items()]
L += ["", "## Per-image reasons"] + [f"- **{M[k]['n']} {M[k]['title']}**: " + "; ".join(f"{N[c]}: {S[k][c][0]}" + (f" — {S[k][c][1]}" if S[k][c][1] else "") for c in C) for k in sorted(S, key=lambda x: M[x]["n"])]
(Path(a.out) / "reference_report.md").write_text("\n".join(L) + "\n"); print(L[4]); print("REF_QC_DONE")
