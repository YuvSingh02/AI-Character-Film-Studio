#!/usr/bin/env python3
"""Paired comparison sheets, Phase 6 vs Phase 7, checkpoint 1000. One sheet per prompt:
  MASTER F05 face | P6 seed 101 | P7 seed 101 | P6 seed 202 | P7 seed 202   (full image on top, face crop below)
Optional verdict labels from scored files. Writes <out>/<prompt>.jpg and <out>/_overview.jpg (small, all prompts).
Phase 6 files come from the restored backup (ComfyUI/output/eval_krea2/p{1,2}/1000, eval_faces/p{1,2}/1000_*).
"""
import argparse, glob, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--p7", nargs=2, required=True, help="Phase 7 pass dirs for seed 101 and 202 (with eval_index.json)")
ap.add_argument("--p6-scores", nargs=2, help="phase6 p1/p2 score files (labels)")
ap.add_argument("--p7-scores", help="phase7 scores.json (labels)")
ap.add_argument("--out", required=True)
a = ap.parse_args()
C = Path(a.comfy); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()


def first(pat):
    g = sorted(glob.glob(str(pat))); return g[0] if g else None


def p6(pas, pid):
    return (first(C / f"output/eval_krea2/{pas}/1000/{pid}_s*_*.png"), first(C / f"output/eval_faces/{pas}/1000_{pid}_*.png"))


p7 = []
for d in a.p7:
    p7.append({r["prompt_id"]: (r["path"], r["face"]) for r in json.load(open(Path(d) / "eval_index.json"))})
master = first(C / "output/eval_faces/p1/MASTER_*.png") or str(Path(a.repo) / "character/approved/master_F05_s2603051.png")
lab6 = [json.load(open(f))["scores"] for f in a.p6_scores] if a.p6_scores else [{}, {}]
lab7 = json.load(open(a.p7_scores))["images"] if a.p7_scores else {}


def v6(i, pid):
    s = lab6[i].get(pid, {}).get("1000"); return s[0] if s else ""


def v7(seed, pid):
    s = lab7.get(f"{pid}_s{seed}"); return s.get("overall", "") if s else ""


def tile(p, w, h):
    t = Image.new("RGB", (w, h), (30, 30, 30))
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h)); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else:
        ImageDraw.Draw(t).text((10, h // 2), "missing", fill=(255, 80, 80), font=F(20))
    return t


pids = sorted(set(p7[0]) | set(p7[1]))
W, H, FH, LAB = 640, 360, 300, 46
thumbs = []
for pid in pids:
    cols = [("Phase 6  seed 101  " + v6(0, pid), *p6("p1", pid)), ("Phase 7  seed 101  " + v7(101, pid), *p7[0].get(pid, (None, None))),
            ("Phase 6  seed 202  " + v6(1, pid), *p6("p2", pid)), ("Phase 7  seed 202  " + v7(202, pid), *p7[1].get(pid, (None, None)))]
    sh = Image.new("RGB", (FH + W * 4, LAB + H + FH + 40), (18, 18, 18)); d = ImageDraw.Draw(sh)
    d.text((8, 8), pid, fill=(255, 210, 0), font=F(24)); d.text((8, LAB + H + 8), "MASTER F05", fill=(255, 210, 0), font=F(20))
    sh.paste(tile(master, FH, FH), (0, LAB + H + 40))
    for i, (t, full, face) in enumerate(cols):
        x = FH + i * W
        d.text((x + 8, 12), t, fill=(120, 200, 255) if "7" in t[:8] else (220, 220, 220), font=F(20))
        sh.paste(tile(full, W, H), (x, LAB)); sh.paste(tile(face, FH, FH), (x + (W - FH) // 2, LAB + H + 40))
    sh.save(out / f"{pid}.jpg", quality=88); thumbs.append(sh)
ov_w = 1200; rows = [t.resize((ov_w, int(t.height * ov_w / t.width))) for t in thumbs]
ov = Image.new("RGB", (ov_w, sum(r.height for r in rows)), (0, 0, 0)); y = 0
for r in rows:
    ov.paste(r, (0, y)); y += r.height
ov.save(out / "_overview.jpg", quality=85)
print("PAIRED_SHEETS_OK", len(pids))
