#!/usr/bin/env python3
"""Phase 8B QC sheets (no image is modified). Inputs: the 14 outputs + face crops from p7a_post.py (metadata.json),
the master F05 and two approved Phase 7D references (01Ab full-length cover, 03Bb beach walk) with their face crops.
Writes to --out: contact_sheet.jpg (numbered 1-14, row a / row b by scene), faces_vs_F05.jpg (per scene: F05 master |
7D 01Ab face | candidate a | candidate b), fullbody.jpg (7D full-body references + all 14 at the same height),
review/<id>.jpg (each candidate beside the master face and its own face crop)."""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("--ev", required=True); ap.add_argument("--repo", default="/workspace/acfs")
ap.add_argument("--comfy", default="/workspace/acfs-env/ComfyUI"); ap.add_argument("--refs", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args(); R, C, E, REF, O = map(Path, (a.repo, a.comfy, a.ev, a.refs, a.out)); (O / "review").mkdir(parents=True, exist_ok=True)
cfg = json.load(open(R / "configs/phase8b_aspen_prompts.json")); MD = json.load(open(E / "metadata.json")); meta = {m["id"]: m for m in MD["images"]}
FP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; F = lambda n: ImageFont.truetype(FP, n) if Path(FP).exists() else ImageFont.load_default()
MASTER = R / "character/approved/master_F05_s2603051.png"
def rp(p):  # metadata paths may be relative to ComfyUI/output
    if not p: return None
    p = Path(p); return p if p.is_absolute() else C / "output" / p
def fit(p, w, h, bg=(24, 24, 24)):
    t = Image.new("RGB", (w, h), bg)
    if p and Path(p).exists():
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h), Image.LANCZOS); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else: ImageDraw.Draw(t).text((8, h // 2), "no face found", fill=(255, 90, 90), font=F(18))
    return t
def lab(t, s, size=18):
    d = ImageDraw.Draw(t); d.rectangle((0, 0, t.width, size + 10), fill=(0, 0, 0)); d.text((6, 4), s, fill=(255, 220, 0), font=F(size)); return t
imgs = cfg["images"]; num = {it["id"]: i + 1 for i, it in enumerate(imgs)}
img = lambda i: rp(meta[i]["image"]) if i in meta else None
face = lambda i: rp(meta[i].get("face")) if i in meta else None
# 1 contact sheet
tw, th = 300, 533; sh = Image.new("RGB", (7 * tw, 2 * th), (12, 12, 12))
for it in imgs:
    s, c = int(it["scene"]) - 1, 0 if it["variant"] == "a" else 1
    sh.paste(lab(fit(img(it["id"]), tw, th), f"{num[it['id']]}. {it['id']} s{it['seed']}", 17), (s * tw, c * th))
sh.save(O / "contact_sheet.jpg", quality=92)
# 2 faces vs F05
fs = 256; fr = Image.new("RGB", (4 * fs, 7 * fs), (12, 12, 12))
m_face = rp(MD.get("master_face")) or MASTER; r_face = REF / "faces/01Ab_00001_.png"
for s in range(7):
    sid = f"{s + 1:02d}"
    for j, (p, t) in enumerate([(m_face, "F05 master"), (r_face, "7D 01Ab"), (face(sid + "a"), f"{num[sid + 'a']}. {sid}a"), (face(sid + "b"), f"{num[sid + 'b']}. {sid}b")]):
        fr.paste(lab(fit(p, fs, fs), t, 16), (j * fs, s * fs))
fr.save(O / "faces_vs_F05.jpg", quality=92)
# 3 full body at equal height
H = 640; refs = [(REF / "images/01Ab_s74002_00001_.png", "7D 01Ab ref"), (REF / "images/03Bb_s74018_00001_.png", "7D 03Bb ref")]
rw = 498; fb = Image.new("RGB", (rw + 7 * 360, 2 * H), (12, 12, 12))
for r, (p, t) in enumerate(refs): fb.paste(lab(fit(p, rw, H), t), (0, r * H))
for it in imgs:
    s, c = int(it["scene"]) - 1, 0 if it["variant"] == "a" else 1
    fb.paste(lab(fit(img(it["id"]), 360, H), f"{num[it['id']]}. {it['id']}"), (rw + s * 360, c * H))
fb.save(O / "fullbody.jpg", quality=92)
# 4 review pages
for it in imgs:
    pg = Image.new("RGB", (864 + 300, 1536), (12, 12, 12)); pg.paste(fit(img(it["id"]), 864, 1536), (0, 0))
    pg.paste(lab(fit(m_face, 300, 300), "F05 master", 16), (864, 0)); pg.paste(lab(fit(face(it["id"]), 300, 300), "this face", 16), (864, 310))
    ImageDraw.Draw(pg).text((870, 640), f"{num[it['id']]}. {it['id']}\n{it['title']}\nseed {it['seed']}", fill=(255, 220, 0), font=F(22))
    pg.save(O / "review" / f"{it['id']}.jpg", quality=92)
print("P8B_SHEETS_OK", len(meta), "of", len(imgs))
