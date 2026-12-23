#!/usr/bin/env python3
"""Structural LoRA compatibility check, headers only (no GPU, no tensors loaded).
For every LoRA pair (down/up or lora_A/lora_B) and every diff/diff_b tensor: find the base weight it targets in each
model file and check up@down shape == base shape. Prints coverage per model and LORA_KEYS_OK / LORA_KEYS_BAD.
Targets in WAN 2.1's CLIP-image cross-attention (k_img/v_img/norm_k_img/img_emb), which WAN 2.2 I2V does not have,
are counted separately as not applicable (ComfyUI skips them and logs "lora key not loaded").
Usage: lora_key_check.py --lora L.safetensors --model M1.safetensors [--model M2 ...] --out report.json"""
import argparse, json, re, struct
def header(p):
    with open(p, "rb") as f: n = struct.unpack("<Q", f.read(8))[0]; h = json.loads(f.read(n))
    h.pop("__metadata__", None); return {k: v["shape"] for k, v in h.items()}
def norm(k):
    for pre in ("model.diffusion_model.", "diffusion_model.", "transformer.", "model."):
        if k.startswith(pre): k = k[len(pre):]
    return k
ap = argparse.ArgumentParser(); ap.add_argument("--lora", required=True); ap.add_argument("--model", action="append", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
L = header(a.lora); groups = {}
for k, s in L.items():
    m = re.match(r"(.+)\.(lora_down|lora_up|lora_A|lora_B|alpha|diff|diff_b)(?:\.weight)?$", k)
    if not m: groups.setdefault("__unparsed__", []).append(k); continue
    groups.setdefault(norm(m.group(1)), {})[m.group(2)] = s
rep = {"lora": a.lora, "lora_tensors": len(L), "targets": len([g for g in groups if g != "__unparsed__"]), "unparsed": groups.get("__unparsed__", [])[:20], "models": {}}
bad_all = 0
for mp in a.model:
    B = {norm(k): s for k, s in header(mp).items()}; ok = miss = shape_bad = na = 0; ex = []; na_names = set()
    US = {k[:-7].replace(".", "_"): k[:-7] for k in B if k.endswith(".weight")}  # kohya names: lora_unet_blocks_0_cross_attn_k
    for t0, g in groups.items():
        if t0 == "__unparsed__": continue
        t = US.get(t0[len("lora_unet_"):], t0) if t0.startswith("lora_unet_") else t0
        if re.search(r"(k_img|v_img|norm_k_img|img_emb)", t) and not any(x.startswith(t) for x in B):
            na += 1; na_names.add(re.sub(r"blocks\.\d+\.", "blocks.N.", t)); continue  # WAN 2.1 CLIP-image branch; WAN 2.2 has none
        d, u = g.get("lora_down") or g.get("lora_A"), g.get("lora_up") or g.get("lora_B")
        if d and u:
            w = B.get(t + ".weight")
            if w is None: miss += 1; ex.append(("missing", t)); continue
            exp = [u[0], d[1]] + (d[2:] if len(d) > 2 else [])
            if list(w[:2]) == exp[:2]: ok += 1
            else: shape_bad += 1; ex.append(("shape", t, w, exp))
        for kind, suf in (("diff", ".weight"), ("diff_b", ".bias")):
            if kind in g:
                w = B.get(t + suf)
                if w is None: miss += 1; ex.append(("missing", t + suf))
                elif list(w) == list(g[kind]): ok += 1
                else: shape_bad += 1; ex.append(("shape", t + suf, w, g[kind]))
    blocks = sorted({int(m.group(1)) for k in B for m in [re.match(r"blocks\.(\d+)\.", k)] if m})
    rep["models"][mp] = dict(matched=ok, missing=miss, shape_mismatch=shape_bad, not_applicable_wan21_image_branch=na,
                             not_applicable_names=sorted(na_names), examples=ex[:15], base_blocks=len(blocks))
    bad_all += miss + shape_bad
    print(mp.split("/")[-1], "matched", ok, "missing", miss, "shape_mismatch", shape_bad, "n/a(wan2.1 image branch)", na, sorted(na_names), "blocks", len(blocks))
json.dump(rep, open(a.out, "w"), indent=1); print("LORA_KEYS_OK" if not bad_all and not rep["unparsed"] else "LORA_KEYS_BAD")
