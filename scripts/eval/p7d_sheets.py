#!/usr/bin/env python3
"""Phase 7D sheets and selection (images are only resized for display, originals are copied unchanged).
  candidates : one numbered sheet per carousel with every candidate (A/B) + its face crop + the F05 master face, for QC
  final      : from benchmarks/phase7d/qc_scores.json: approved/PostN/ copies, one contact sheet per carousel, cover overview,
               F05 face-consistency sheet, qc_report.md, regeneration.md
qc_scores.json: {"images": {"01Aa": {"identity": ["PASS|REVIEW|FAIL|NA", "why"], "body": .., "clothing": .., "anatomy": .., "realism": ..,
                 "instagram": .., "continuity": ..}}, "selected": {"01A": "01Aa" or null}, "regenerate": {"01A": "why"}}"""
import argparse, hashlib, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["candidates", "final"]); ap.add_argument("--repo", default="/workspace/acfs"); ap.add_argument("--out", default="/workspace/p7d_out")
a = ap.parse_args(); R, O = Path(a.repo), Path(a.out); P = R / "benchmarks/phase7d"
cfg = json.load(open(R / "configs/phase7d_instagram_prompts.json")); meta = json.load(open(P / "run/metadata.json")); M = {m["id"]: m for m in meta["images"]}
C = {i["id"]: i for i in cfg["images"]}; posts = sorted({i["post"] for i in cfg["images"]}); BG = (14, 14, 14)
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default(n)
def tile(p, w, h):
    t = Image.new("RGB", (w, h), (28, 28, 28))
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); k = min(w / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return t
def grid(cells, cols, w, h, path):  # cells: (label, image path)
    rows = -(-len(cells) // cols); L = 40; s = Image.new("RGB", (cols * (w + 8), rows * (h + L)), BG); d = ImageDraw.Draw(s)
    for j, (lab, p) in enumerate(cells):
        x, y = (j % cols) * (w + 8), (j // cols) * (h + L); d.text((x + 6, y + 8), lab, fill=(255, 210, 0), font=F(22)); s.paste(tile(p, w, h), (x, y + L))
    path.parent.mkdir(parents=True, exist_ok=True); s.save(path, quality=90)
if a.mode == "candidates":
    for p in posts:
        ids = [i for i in C if C[i]["post"] == p]
        grid([(f"{i} s{C[i]['seed']}", M[i]["image"]) for i in ids], 4, 448, 576, O / f"candidates/post{int(p)}.jpg")
        ch = [i for i in ids if C[i]["character"]]
        grid([("F05 master", meta["master_face"])] + [(i, M[i]["face"]) for i in ch], 4, 448, 448, O / f"candidates/post{int(p)}_faces.jpg")
    print("CANDIDATE_SHEETS_OK"); sys.exit()
CR = ["identity", "body", "clothing", "anatomy", "realism", "instagram", "continuity"]
Q = json.load(open(P / "qc_scores.json")); S, sel, regen = Q["images"], Q["selected"], Q["regenerate"]; shots = list(dict.fromkeys(i["shot"] for i in cfg["images"]))
bad = [(i, c) for i in C for c in CR if S.get(i, {}).get(c, [None])[0] not in ("PASS", "REVIEW", "FAIL", "NA")]
if bad or set(sel) != set(shots): sys.exit(f"STOP incomplete scores {bad[:5]} {set(shots) - set(sel)}")
for s in shots:
    if not sel[s] and s not in regen: sys.exit(f"STOP {s} neither selected nor listed for regeneration")
    if sel[s] and C[sel[s]]["shot"] != s: sys.exit(f"STOP {s} selects {sel[s]}")
    if sel[s] and any(S[sel[s]][c][0] == "FAIL" for c in CR): sys.exit(f"STOP {s}: a selected image has a FAIL")
shutil.rmtree(O / "approved", ignore_errors=True); man = {}
for p in posts:
    cells = []
    for s in [s for s in shots if s.startswith(p) and sel[s]]:
        m = M[sel[s]]; t = O / f"approved/Post{int(p)}/{s}_s{m['seed']}.png"; t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(m["image"], t)
        h = hashlib.sha256(t.read_bytes()).hexdigest(); assert h == m["sha256"]; man[t.relative_to(O / "approved").as_posix()] = h; cells.append((s, t))
    if cells: grid(cells, 4, 448, 576, O / f"sheets/post{int(p)}_final.jpg")
grid([(f"{int(p)}. {C[p + 'Aa']['post_name'].title()[:28]}", O / f"approved/Post{int(p)}/{p}A_s{M[sel[p + 'A']]['seed']}.png" if sel[p + "A"] else None) for p in posts], 5, 448, 576, O / "sheets/covers_overview.jpg")
def face(i):  # group shots: the largest-face crop can be the friend, face_index picks the crop of F05
    k = Q.get("face_index", {}).get(i)
    return str(Path(M[i]["face"]).parent / f"count_{i}_{k:05d}_.png") if k else M[i]["face"]
fc = [(s, face(sel[s])) for s in shots if sel[s] and C[sel[s]]["character"]]
grid([("F05 master", meta["master_face"])] + fc, 6, 320, 320, O / "sheets/f05_face_consistency.jpg")
(O / "approved/SHA256SUMS").write_text("".join(f"{h}  {f}\n" for f, h in man.items())); shutil.copy(O / "approved/SHA256SUMS", P / "approved.sha256")
L = ["# Phase 7D QC", "", f"Approved: **{len(man)}/38** shots. Regeneration list: **{len(regen)}**.", "", "| Criterion | PASS | REVIEW | FAIL | n/a |", "|---|---|---|---|---|"]
L += [f"| {c} | " + " | ".join(str(sum(S[i][c][0] == v for i in C)) for v in ("PASS", "REVIEW", "FAIL", "NA")) + " |" for c in CR]
L += ["", "| Image | Seed | " + " | ".join(CR) + " | Selected |", "|---" * (len(CR) + 3) + "|"] + [f"| {i} | {C[i]['seed']} | " + " | ".join(S[i][c][0] for c in CR) + f" | {'yes' if sel[C[i]['shot']] == i else ''} |" for i in C]
L += ["", "## Reasons (not PASS)"] + [f"- **{i}**: " + "; ".join(f"{c} {S[i][c][0]}: {S[i][c][1]}" for c in CR if S[i][c][0] in ("REVIEW", "FAIL")) for i in C if any(S[i][c][0] in ("REVIEW", "FAIL") for c in CR)]
(P / "qc_report.md").write_text("\n".join(L) + "\n"); (P / "regeneration.md").write_text("# Shots requiring regeneration\n\nEvery shot has a selected image; the ones below are usable but worth another try.\n\n" + ("\n".join(f"- **{k}**: {v}" for k, v in regen.items()) or "None") + "\n")
print("FINAL_OK approved", len(man), "regenerate", len(regen))

import zipfile
rej = [i for i in C if i not in sel.values()]; z = O / "F05_Instagram_Phase7D.zip"; top = "F05_Instagram_Phase7D"
with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as f:
    for x in man: f.write(O / "approved" / x, f"{top}/{x}")
    for i in rej: f.write(M[i]["image"], f"{top}/Not selected/{i}_s{C[i]['seed']}.png")
    for x in sorted((O / "sheets").glob("*.jpg")): f.write(x, f"{top}/Contact sheets/{x.name}")
    for x in ("qc_report.md", "regeneration.md", "approved.sha256", "run/metadata.json", "run/results.jsonl", "run/run_phase7d.log", "run/vram.csv"): f.write(P / x, f"{top}/Report/{Path(x).name}")
print("ZIP_OK", len(man), "approved", len(rej), "not selected", z.stat().st_size, hashlib.sha256(z.read_bytes()).hexdigest())
