#!/usr/bin/env python3
"""Phase 8A: WAN 2.2 I2V 14B working copies (originals never modified; both sha-checked).

A = OFFICIAL QUALITY: the version-matched official ComfyUI template video_wan2_2_14B_i2v.json (shipped with the pinned
    ComfyUI v0.28.2 in comfyui_workflow_templates_json 0.1.9). Only the template's exposed fields change:
    start image, prompt, 720x1280, duration 5 s (=81 frames @16 fps), fixed seed, I2V model files (fp16|fp8, in models/*/wan/),
    negative prompt, save prefix. The unused 4-step LoRA nodes are bypassed (switch stays OFF: 20 steps, CFG 3.5, split 10,
    euler/simple, shift 5 - all asserted unchanged).
B = MICK-STYLE I2V: Mick's original 260713_MICKMUMPITZ_WAN-2-2-VID_1-0.json (T2V). Changes:
    EmptyHunyuanLatentVideo (#5) -> WanImageToVideo + LoadImage (node JSON copied from the official template);
    conditioning routed through WanImageToVideo; T2V model files -> I2V; Windows "wan\\" paths -> "wan/";
    Power Lora Loaders: his character LoRA OFF (not ours; our Krea LoRA is never loaded in WAN),
    lightx2v T2V rank32 -> lightx2v I2V 480p rank32 (same family, same 0.6), Instareal kept (I2V-trained, 0.7/0.6),
    Lenovo (T2V base) and Stock Photography (no model card) OFF; trigger "Instareal" appended to the prompt.
    Kept from Mick (asserted): 8 steps res_2s/beta57 split at 3, CFG 1, NAG 11/0.25/2.5 on low noise, Film Grain, VHS h264 crf 8 @16 fps,
    umt5 fp8 text encoder, wan_2.1_vae."""
import argparse, copy, hashlib, json, pathlib
MICK = "workflows/original/260713_MICKMUMPITZ_WAN-2-2-VID_1-0.json"; MICK_SHA = None  # read from SHA256SUMS
TPL_SHA = "6eea9b627b10fcfaf3e75a43aad2c58d8daabdbf72b32ede1602c668cac376bb"
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--template", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--config", default="configs/phase8a_i2v_pilots.json"); ap.add_argument("--precision", default="fp16", choices=["fp16", "fp8_scaled"])
ap.add_argument("--variants", default="A,B"); ap.add_argument("--tag", default="phase8a", help="save-prefix folder (8B: phase8b)")
ap.add_argument("--image-prefix", default="acfs8a_", help="start-image file prefix in ComfyUI/input (8B: acfs8b_)"); ap.add_argument("--no-template-sha", action="store_true", help="offline test only")
a = ap.parse_args(); R = pathlib.Path(a.repo)
sums = dict(l.split()[::-1] for l in (R / "workflows/original/SHA256SUMS").read_text().splitlines() if l.strip())
mraw = (R / MICK).read_bytes(); assert hashlib.sha256(mraw).hexdigest() == sums[pathlib.Path(MICK).name], "Mick WAN workflow changed"
traw = pathlib.Path(a.template).read_bytes()
if not a.no_template_sha: assert hashlib.sha256(traw).hexdigest() == TPL_SHA, "template is not the version-matched one"
mick, tpl, cfg = json.loads(mraw), json.loads(traw), json.load(open(R / a.config))
NEG = cfg["negative_mick"] + " " + cfg["negative_add"]
HI, LO = f"wan/wan2.2_i2v_high_noise_14B_{a.precision}.safetensors", f"wan/wan2.2_i2v_low_noise_14B_{a.precision}.safetensors"
SG = tpl["definitions"]["subgraphs"][0]; TS = {n["id"]: n for n in SG["nodes"]}; TM = {n["id"]: n for n in tpl["nodes"]}
# asserted official defaults (quality path)
assert TS[128]["widgets_values"][0] == 20 and TS[126]["widgets_values"][0] == 3.5 and TS[127]["widgets_values"][0] == 10, "template quality defaults changed"
assert abs(TS[104]["widgets_values"][0] - 5) < 1e-6 and abs(TS[103]["widgets_values"][0] - 5) < 1e-6 and TS[162]["widgets_values"][0] == 16
assert TS[86]["widgets_values"][5:7] == ["euler", "simple"] and TS[85]["widgets_values"][5:7] == ["euler", "simple"]
MN = {n["id"]: n for n in mick["nodes"]}
assert MN[168]["widgets_values"] == ["enable", 100, "fixed", 8, 1, "res_2s", "beta57", 0, 3, "disable"]
assert MN[169]["widgets_values"] == ["enable", 100, "fixed", 8, 1, "res_2s", "beta57", 3, 999, "disable"]
assert MN[115]["widgets_values"][:3] == [11, 0.25, 2.5] and MN[140]["widgets_values"] == [1, 0.04, 1, 5, 1]
assert MN[194]["widgets_values"]["frame_rate"] == 16 and MN[194]["widgets_values"]["crf"] == 8 and MN[5]["type"] == "EmptyHunyuanLatentVideo"


def build_A(p, start):
    w = copy.deepcopy(tpl); M = {n["id"]: n for n in w["nodes"]}; S = {n["id"]: n for n in w["definitions"]["subgraphs"][0]["nodes"]}
    M[97]["widgets_values"][0] = start
    # the subgraph instance exposes inner widgets via properties.proxyWidgets; the inner nodes hold the values
    # (version-matched template: instance widgets_values == []). Edit the inner nodes; mirror into the instance list if present.
    assert S[161]["widgets_values"][0] == 5 and S[131]["widgets_values"][0] is False
    S[93]["widgets_values"][0] = p["prompt"]; S[98]["widgets_values"][0:2] = [720, 1280]
    S[86]["widgets_values"][1] = p["seed"]; S[86]["widgets_values"][2] = "fixed"
    S[95]["widgets_values"][0], S[96]["widgets_values"][0] = HI, LO
    v = M[129].get("widgets_values") or []
    if v:
        v[0] = p["prompt"]; v[1], v[2] = 720, 1280; assert v[3] == 5 and v[11] is False; v[4] = p["seed"]; v[5], v[7] = HI, LO
    S[89]["widgets_values"][0] = NEG
    S[101]["mode"] = S[102]["mode"] = 4  # 4-step LoRA path unused (switch OFF) -> bypass, no LoRA file needed
    M[108]["widgets_values"][0] = f"video/{a.tag}/{p['id']}_A_{a.precision}"
    return w, ["main#97 image", "sg#93 text", "sg#98 720x1280", "sg#95/#96 unet fp16|fp8", "sg#86 seed", "sg#86 seed fixed", "sg#89 negative", "sg#101,#102 bypass", "main#108 prefix"]


def build_B(p, start):
    w = copy.deepcopy(mick); N = {n["id"]: n for n in w["nodes"]}; L = w["links"]; nl = [w["last_link_id"]]
    li = copy.deepcopy(TM[97]); li["id"] = 300; li["widgets_values"] = [start, "image"]; li["pos"] = [-900, 300]
    wi = copy.deepcopy(TS[98]); wi["id"] = 301; wi["widgets_values"] = [720, 1280, 81, 1]; wi["pos"] = [-300, 300]
    for n in (li, wi):
        n.pop("order", None); n["mode"] = 0
        for i in n.get("inputs", []): i["link"] = None
        for o in n.get("outputs", []): o["links"] = []
    w["nodes"] = [n for n in w["nodes"] if n["id"] != 5] + [li, wi]; N = {n["id"]: n for n in w["nodes"]}

    def unlink(lid):
        l = next(x for x in L if x[0] == lid); L.remove(l)
        if l[1] in N: N[l[1]]["outputs"][l[2]]["links"].remove(lid)
        if l[3] in N: N[l[3]]["inputs"][l[4]]["link"] = None

    def link(o, os_, t, tname, typ):
        nl[0] += 1; ti = next(i for i, x in enumerate(N[t]["inputs"]) if x["name"] == tname)
        L.append([nl[0], o, os_, t, ti, typ]); N[o]["outputs"][os_].setdefault("links", []).append(nl[0]); N[t]["inputs"][ti]["link"] = nl[0]
    l325 = next(x for x in L if x[0] == 325); L.remove(l325); N[168]["inputs"][l325[4]]["link"] = None  # #5 latent -> #168 (node #5 removed)
    for lid in (316, 318, 319, 320): unlink(lid)   # text conditioning now goes through WanImageToVideo
    link(3, 0, 301, "positive", "CONDITIONING"); link(4, 0, 301, "negative", "CONDITIONING"); link(8, 0, 301, "vae", "VAE"); link(300, 0, 301, "start_image", "IMAGE")
    for k in (168, 169): link(301, 0, k, "positive", "CONDITIONING"); link(301, 1, k, "negative", "CONDITIONING")
    link(301, 2, 168, "latent_image", "LATENT")
    N[106]["widgets_values"][0] = HI; N[104]["widgets_values"][0] = LO
    N[22]["widgets_values"][0] = N[22]["widgets_values"][0].replace("\\", "/"); N[8]["widgets_values"][0] = N[8]["widgets_values"][0].replace("\\", "/")
    for nid, inst, insl in ((136, 0.7, None), (135, 0.6, 0.45)):
        for e in N[nid]["widgets_values"]:
            if not isinstance(e, dict) or "lora" not in e: continue
            e["lora"] = e["lora"].replace("\\", "/")
            if "Multiple_Characters" in e["lora"]: e["on"] = False
            elif "lightx2v" in e["lora"]: e["lora"] = "wan/lightx2v_I2V_14B_480p_cfg_step_distill_rank32_bf16.safetensors"; assert e["strength"] == 0.6
            elif "Instareal" in e["lora"]: assert e["strength"] == inst and e["on"]
            elif "Lenovo" in e["lora"] or "stock_photography" in e["lora"]: e["on"] = False
    N[3]["widgets_values"][0] = p["prompt"] + " Instareal"; N[4]["widgets_values"][0] = NEG
    N[197]["widgets_values"] = [p["seed"], "fixed"]
    N[194]["widgets_values"]["filename_prefix"] = f"{a.tag}/{p['id']}_B_{a.precision}"; N[194]["widgets_values"].pop("videopreview", None)
    w["last_node_id"] = max(w["last_node_id"], 301); w["last_link_id"] = nl[0]
    return w, ["-#5 EmptyHunyuanLatentVideo", "+#300 LoadImage", "+#301 WanImageToVideo 720x1280x81", "links: cond via #301, latent #301->#168",
               "#106/#104 I2V models", "#136/#135 LoRA list (char off, lightx2v I2V, Lenovo/Stock off, paths /)", "#3 prompt+Instareal", "#4 negative", "#197 seed fixed", "#194 prefix"]


out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); plan = []
for p in cfg["pilots"]:
    start = f"{a.image_prefix}{p['id']}_start_720x1280.png"  # LoadImage lists only top-level input files
    for v in a.variants.split(","):
        w, ch = (build_A if v == "A" else build_B)(p, start)
        f = out / f"{a.tag.replace('phase', '')}_{p['id']}_{v}_{a.precision}.json"; f.write_text(json.dumps(w, indent=1, ensure_ascii=False))
        plan.append(dict(file=str(f.resolve()), id=p["id"], variant=v, precision=a.precision, seed=p["seed"], changes=ch))
(out / "plan.json").write_text(json.dumps(plan, indent=1)); print(f"WORKFLOWS_{a.tag.replace('phase', '').upper()}_OK", len(plan))
