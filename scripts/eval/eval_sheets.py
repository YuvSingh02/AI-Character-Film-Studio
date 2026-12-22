#!/usr/bin/env python3
"""Phase 6 eval sheets. For one pass: face-crop every result with CCC's AutoCropFaces (same job as all earlier
audits, run_ccc_pilot.crop_prompt), then write
  sheets/<prompt>.jpg   side-by-side deliverable: master F05 face | one column per checkpoint (full image + face)
  review/<prompt>_full.jpg, review/<prompt>_face.jpg   500 px wide pages for the manual audit
Usage: eval_sheets.py --pass-dir benchmarks/phase6-eval/p1
"""
import argparse, json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generation"))
import run_ccc_pilot as P  # noqa: E402  (get, run, crop_prompt, MASTER)

COMFY = Path("/workspace/acfs-env/ComfyUI")
ap = argparse.ArgumentParser(); ap.add_argument("--pass-dir", required=True); ap.add_argument("--port", type=int, default=8388)
a = ap.parse_args()
D = Path(a.pass_dir); base = f"http://127.0.0.1:{a.port}"
rows = [json.loads(l) for l in (D / "results.jsonl").read_text().splitlines() if l.strip()]
rows = [r for r in rows if r["status"] == "success"]
info = P.get(base + "/object_info")
(COMFY / "input/acfs").mkdir(exist_ok=True)
F = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").exists() else ImageFont.load_default()


def face_of(src, key):
    out = COMFY / "output" / f"eval_faces/{D.name}/{key}_00001_.png"
    if not out.exists():
        shutil.copy(src, COMFY / "input/acfs" / f"evalsrc_{D.name}_{key}.png")
        h = P.run(base, P.crop_prompt(info, f"acfs/evalsrc_{D.name}_{key}.png", f"eval_faces/{D.name}/{key}"))
        ims = [im for o in h.get("outputs", {}).values() for im in o.get("images", [])]
        if not ims:
            return None
        out = COMFY / "output" / ims[0]["subfolder"] / ims[0]["filename"]
    return out


master_face = face_of(P.MASTER, "MASTER")
for r in rows:
    o = r["outputs"][0]; r["path"] = str(COMFY / "output" / o["subfolder"] / o["filename"])
    r["face"] = face_of(r["path"], f"{r['step']}_{r['prompt_id']}")
    r["face"] = str(r["face"]) if r["face"] else None
(D / "eval_index.json").write_text(json.dumps(rows, indent=1))
steps = sorted({r["step"] for r in rows}); pids = sorted({r["prompt_id"] for r in rows})
(D / "sheets").mkdir(exist_ok=True); (D / "review").mkdir(exist_ok=True)


def tile(p, w, h, label=None, fnt=None):
    t = Image.new("RGB", (w, h), (30, 30, 30))
    if p:
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h)); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    else:
        ImageDraw.Draw(t).text((8, h // 2), "no face found", fill=(255, 80, 80), font=fnt)
    return t


for pid in pids:
    rs = {r["step"]: r for r in rows if r["prompt_id"] == pid}
    # deliverable sheet
    W, H, FH, lab = 640, 360, 360, 44
    sh = Image.new("RGB", (FH + W * len(steps), lab + H + FH), (18, 18, 18)); d = ImageDraw.Draw(sh)
    d.text((8, 10), f"MASTER F05", fill=(255, 210, 0), font=F(22)); sh.paste(tile(master_face, FH, FH), (0, lab + H))
    for i, st in enumerate(steps):
        x = FH + i * W; r = rs.get(st)
        d.text((x + 8, 10), f"step {st}  {pid}  seed {r['seed'] if r else ''}", fill=(255, 210, 0), font=F(22))
        if r:
            sh.paste(tile(r["path"], W, H), (x, lab)); sh.paste(tile(r["face"], FH, FH, fnt=F(18)), (x + (W - FH) // 2, lab + H))
    sh.save(D / "sheets" / f"{pid}.jpg", quality=88)
    # review pages (500 px wide)
    pg = Image.new("RGB", (500, 860), (0, 0, 0)); d = ImageDraw.Draw(pg)
    for i, st in enumerate(steps):
        x, y = (i % 2) * 250, (i // 2) * 160
        d.text((x + 3, y + 1), f"{pid} {st}", fill=(255, 220, 0), font=F(12))
        if st in rs:
            pg.paste(tile(rs[st]["path"], 248, 140), (x, y + 16))
    pg.save(D / "review" / f"{pid}_full.jpg", quality=92)
    pg = Image.new("RGB", (500, 860), (0, 0, 0)); d = ImageDraw.Draw(pg)
    items = [("MASTER", master_face)] + [(str(st), rs[st]["face"] if st in rs else None) for st in steps]
    for i, (t, p) in enumerate(items):
        x, y = (i % 2) * 250, (i // 2) * 214
        d.text((x + 3, y + 1), f"{pid} {t}", fill=(255, 220, 0), font=F(12))
        pg.paste(tile(p, 196, 196, fnt=F(12)), (x + 27, y + 16))
    pg.save(D / "review" / f"{pid}_face.jpg", quality=92)
print("SHEETS_OK", len(rows), "images,", len(pids), "prompts,", sum(1 for r in rows if not r["face"]), "without face crop")
