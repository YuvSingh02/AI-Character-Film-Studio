#!/usr/bin/env python3
"""Phase 9C: the tested Phase 7C pose-ControlNet working copy of Mick's ORIGINAL Krea 2 IMG workflow (sha checked, never
modified; node templates copied from the upstream krea2_controlnet_pose.json), with the Phase 9B settings:
  model: #1 UNET fp8 -> 100 Krea2OstrisEditModelPatch(kv_cache) -> #28 F05 ckpt 1000 @0.96 -> 105 Elusarca 0.6 -> 101 pose LoRA @0.4|0.6 -> #7
  cond : 103 TextEncodeKrea2OstrisEdit(clip #2, vae #3, image1 = 102 LoadImage skeleton ONLY, Phase 9B prompt) -> 104 (index_timestep_zero) -> #7.positive
  #7: 8 steps, CFG 1, er_sde, simple, seed = Phase 9B seed (fixed); #6 = Phase 9B size; #29 ImageAddNoise 0.02 untouched.
Structural diff vs the original is asserted: only the 7A/7B fields, the 8-step value and the rewired links change; new ids 100-105."""
import argparse, copy, hashlib, json, pathlib
ORIG = "workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"; ORIG_SHA = "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"
UP_SHA = "598e468d6106d9c0072c079a5534502e704b4a418a8f7aa1703474f758b24d3d"
POSE_LORA = "krea/pose/krea2_turbo_openpose_controlnet.safetensors"; EL = "krea/style/krea-smartphone-photo-slider.safetensors"
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--upstream", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--config", default="configs/phase9b_pilot_prompts.json"); ap.add_argument("--strengths", default="0.4,0.6")
ap.add_argument("--skel", default="acfs/p9c_pose_ref{ref}.png"); ap.add_argument("--tag", default="phase9c"); ap.add_argument("--idp", default="P9C")
a = ap.parse_args(); R = pathlib.Path(a.repo)
raw = (R / ORIG).read_bytes(); assert hashlib.sha256(raw).hexdigest() == ORIG_SHA, "original workflow changed"
upraw = pathlib.Path(a.upstream).read_bytes(); assert hashlib.sha256(upraw).hexdigest() == UP_SHA, "upstream workflow differs"
orig = json.loads(raw); up = json.loads(upraw); cfg = json.load(open(R / a.config)); T = {n["type"]: n for n in up["nodes"]}
k = {n["id"]: n for n in orig["nodes"]}[7]["widgets_values"]; assert (k[2], k[3], k[4], k[5]) == (10, 1, "er_sde", "simple"), k
assert cfg["lora_strength"] == 0.96
for it in cfg["images"]: assert it.get("steps", 8) == 8 and it.get("extra_lora", {}).get("strength", 0.6) == 0.6
def tmpl(t, nid, pos, wv):
    n = copy.deepcopy(T[t]); n["id"] = nid; n["pos"] = pos; n["size"] = [320, 120]; n["widgets_values"] = wv; n["mode"] = 0
    for i in n.get("inputs", []): i["link"] = None
    for o in n.get("outputs", []): o["links"] = []
    n.pop("order", None); return n
def build(it, s):
    w = copy.deepcopy(orig); N = {n["id"]: n for n in w["nodes"]}; L = w["links"]; ref = f"{it['shot']:02d}"
    N[1]["widgets_values"][0] = cfg["unet"]; N[28]["widgets_values"][0] = "krea/" + cfg["lora_file"]; assert N[28]["widgets_values"][1] == 0.96
    N[4]["widgets_values"][0] = it["prompt"]; N[6]["widgets_values"][0], N[6]["widgets_values"][1] = it["width"], it["height"]
    N[7]["widgets_values"][0], N[7]["widgets_values"][1], N[7]["widgets_values"][2] = it["seed"], "fixed", 8
    tag = f"p{int(round(s * 100)):03d}"; prefix = f"{a.tag}/{a.idp}_{ref}_s{it['seed']}_{tag}"; N[20]["widgets_values"][0] = prefix
    w["nodes"] += [tmpl("Krea2OstrisEditModelPatch", 100, [380, 120], [True]), tmpl("LoraLoaderModelOnly", 101, [380, 820], [POSE_LORA, s]),
                   tmpl("LoadImage", 102, [140, 960], [a.skel.format(ref=ref), "image"]), tmpl("TextEncodeKrea2OstrisEdit", 103, [580, 640], [it["prompt"]]),
                   tmpl("FluxKontextMultiReferenceLatentMethod", 104, [820, 640], ["index_timestep_zero"]), tmpl("LoraLoaderModelOnly", 105, [380, 680], [EL, 0.6])]
    N = {n["id"]: n for n in w["nodes"]}; nl = [w["last_link_id"]]
    def unlink(lid):
        l = next(x for x in L if x[0] == lid); L.remove(l); N[l[1]]["outputs"][l[2]]["links"].remove(lid); N[l[3]]["inputs"][l[4]]["link"] = None
    def link(o, os_, t, tname, typ):
        nl[0] += 1; ti = next(i for i, x in enumerate(N[t]["inputs"]) if x["name"] == tname)
        L.append([nl[0], o, os_, t, ti, typ]); N[o]["outputs"][os_]["links"].append(nl[0]); N[t]["inputs"][ti]["link"] = nl[0]
    unlink(34); unlink(35); unlink(3)  # 1->28 model, 28->7 model, 4->7 positive (same as Phase 7C)
    link(1, 0, 100, "model", "MODEL"); link(100, 0, 28, "model", "MODEL"); link(28, 0, 105, "model", "MODEL"); link(105, 0, 101, "model", "MODEL"); link(101, 0, 7, "model", "MODEL")
    link(2, 0, 103, "clip", "CLIP"); link(3, 0, 103, "vae", "VAE"); link(102, 0, 103, "image1", "IMAGE")
    link(103, 0, 104, "conditioning", "CONDITIONING"); link(104, 0, 7, "positive", "CONDITIONING")
    w["last_node_id"] = max(w["last_node_id"], 105); w["last_link_id"] = nl[0]; return w, prefix, tag, ref
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); plan = []
for it in cfg["images"]:
    for s in [float(x) for x in a.strengths.split(",")]:
        w, prefix, tag, ref = build(it, s); o2 = {n["id"]: n for n in orig["nodes"]}; w2 = {n["id"]: n for n in w["nodes"]}
        for nid, n in o2.items():
            for key in set(n) | set(w2[nid]):
                if key not in ("inputs", "outputs", "widgets_values"): assert n.get(key) == w2[nid].get(key), (nid, key)
        assert set(w2) - set(o2) == {100, 101, 102, 103, 104, 105}
        f = out / f"{a.tag.replace('phase', '')}_{a.idp}_{ref}_{tag}.json"; f.write_text(json.dumps(w, indent=2))
        plan.append({"file": str(f.resolve()), "step": cfg["checkpoint"], "prompt_id": f"{a.idp}_{ref}_{tag}", "seed": it["seed"], "prefix": prefix,
                     "ref": ref, "pose_strength": s, "src_id": it["id"]})
(out / "plan.json").write_text(json.dumps(plan, indent=1)); print("WORKFLOWS_9C_OK", len(plan))
