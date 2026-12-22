#!/usr/bin/env python3
"""Phase 7C pose pilot: working copies of Mick's ORIGINAL Krea 2 IMG workflow (sha checked, never modified) with an
OpenPose ControlNet-LoRA (thedeoxen/Krea-2-pose-controlnet) wired the way the upstream reference workflow
(krea2_controlnet_pose.json) wires it. Node templates are copied from that upstream file, not hand-written.

Kept from Mick: #1 UNET, #2 CLIP, #3 VAE, #4/#5 (negative = zero-out, CFG 1), #6 latent, #7 KSampler
(10 steps, cfg 1, er_sde, simple - asserted), #8 decode, #29 ImageAddNoise, #20 save, #28 LoRA (ckpt 1000 @ 0.96).
Same 7A/7B field edits: #1 unet fp8, #28 lora 1000, #4 text, #6 896x1152, #7 seed fixed, #20 prefix.
Added (ids 100-104):
  100 Krea2OstrisEditModelPatch(kv_cache=True, as upstream)  #1 -> 100 -> #28
  101 LoraLoaderModelOnly(pose LoRA, strength 0.8 | 1.0)      #28 -> 101 -> #7.model
  102 LoadImage(verified skeleton PNG only - never the reference photo)
  103 TextEncodeKrea2OstrisEdit(clip #2, vae #3, image1 102, prompt = the same 7B prompt)
  104 FluxKontextMultiReferenceLatentMethod(index_timestep_zero) 103 -> 104 -> #7.positive
Everything else must be identical (structural diff asserted)."""
import argparse, copy, hashlib, json, pathlib

ORIG = "workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"; ORIG_SHA = "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"
UP_SHA = "598e468d6106"  # prefix of krea2_controlnet_pose.json sha256 (HF rev 1da9762ca4), see benchmarks/phase7c/downloads.json
POSE_LORA = "krea/pose/krea2_turbo_openpose_controlnet.safetensors"
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--upstream", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--config", default="configs/phase7b_instagram_prompts.json")
ap.add_argument("--items", default="ref01_outdoor_black_A:01,ref06_premium_gym_B:06"); ap.add_argument("--strengths", default="0.8,1.0")
ap.add_argument("--skel", default="p7c_pose", help="skeleton file stem in ComfyUI/input/acfs (7C-nf: p7c_pose_nf)"); ap.add_argument("--tag", default="", help="output/id suffix (7C-nf: _nf)")
a = ap.parse_args(); R = pathlib.Path(a.repo)
raw = (R / ORIG).read_bytes(); assert hashlib.sha256(raw).hexdigest() == ORIG_SHA, "original workflow changed"
upraw = pathlib.Path(a.upstream).read_bytes(); assert hashlib.sha256(upraw).hexdigest().startswith(UP_SHA), "upstream workflow differs"
orig = json.loads(raw); up = json.loads(upraw); cfg = json.load(open(R / a.config)); C = {i["id"]: i for i in cfg["images"]}
T = {n["type"]: n for n in up["nodes"]}
k = {n["id"]: n for n in orig["nodes"]}[7]["widgets_values"]
assert (k[2], k[3], k[4], k[5]) == (10, 1, "er_sde", "simple"), k


def tmpl(t, nid, pos, wv):
    n = copy.deepcopy(T[t]); n["id"] = nid; n["pos"] = pos; n["size"] = [320, 120]; n["widgets_values"] = wv; n["mode"] = 0
    for i in n.get("inputs", []): i["link"] = None
    for o in n.get("outputs", []): o["links"] = []
    for x in ("order",): n.pop(x, None)
    return n


def build(it, ref, s):
    w = copy.deepcopy(orig); N = {n["id"]: n for n in w["nodes"]}; L = w["links"]
    N[1]["widgets_values"][0] = cfg["unet"]; N[28]["widgets_values"][0] = "krea/" + cfg["lora_file"]
    assert N[28]["widgets_values"][1] == 0.96
    N[4]["widgets_values"][0] = it["prompt"]; N[6]["widgets_values"][0], N[6]["widgets_values"][1] = it["width"], it["height"]
    N[7]["widgets_values"][0], N[7]["widgets_values"][1] = it["seed"], "fixed"
    tag = f"p{int(round(s * 100)):03d}"; prefix = f"phase7c{a.tag}/{it['id']}_s{it['seed']}_{tag}"; N[20]["widgets_values"][0] = prefix
    new = [tmpl("Krea2OstrisEditModelPatch", 100, [380, 120], [True]), tmpl("LoraLoaderModelOnly", 101, [380, 820], [POSE_LORA, s]),
           tmpl("LoadImage", 102, [140, 960], [f"acfs/{a.skel}_ref{ref}.png", "image"]),
           tmpl("TextEncodeKrea2OstrisEdit", 103, [580, 640], [it["prompt"]]),
           tmpl("FluxKontextMultiReferenceLatentMethod", 104, [820, 640], ["index_timestep_zero"])]
    w["nodes"] += new; N = {n["id"]: n for n in w["nodes"]}; nl = [w["last_link_id"]]

    def unlink(lid):
        l = next(x for x in L if x[0] == lid); L.remove(l)
        N[l[1]]["outputs"][l[2]]["links"].remove(lid); N[l[3]]["inputs"][l[4]]["link"] = None

    def link(o, os_, t, tname, typ):
        nl[0] += 1; ti = next(i for i, x in enumerate(N[t]["inputs"]) if x["name"] == tname)
        L.append([nl[0], o, os_, t, ti, typ]); N[o]["outputs"][os_]["links"].append(nl[0]); N[t]["inputs"][ti]["link"] = nl[0]
    unlink(34); unlink(35); unlink(3)  # 1->28 model, 28->7 model, 4->7 positive
    link(1, 0, 100, "model", "MODEL"); link(100, 0, 28, "model", "MODEL"); link(28, 0, 101, "model", "MODEL"); link(101, 0, 7, "model", "MODEL")
    link(2, 0, 103, "clip", "CLIP"); link(3, 0, 103, "vae", "VAE"); link(102, 0, 103, "image1", "IMAGE")
    link(103, 0, 104, "conditioning", "CONDITIONING"); link(104, 0, 7, "positive", "CONDITIONING")
    w["last_node_id"] = max(w["last_node_id"], 104); w["last_link_id"] = nl[0]
    return w, prefix, tag


out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); plan = []
for spec in a.items.split(","):
    iid, ref = spec.split(":"); it = C[iid]
    for s in [float(x) for x in a.strengths.split(",")]:
        w, prefix, tag = build(it, ref, s)
        # structural check: Mick's original nodes unchanged except the 7A/7B fields and the rewired link slots
        o2 = {n["id"]: n for n in orig["nodes"]}; w2 = {n["id"]: n for n in w["nodes"]}
        for nid, n in o2.items():
            m = w2[nid]
            for key in set(n) | set(m):
                if key in ("inputs", "outputs", "widgets_values"): continue
                assert n.get(key) == m.get(key), (nid, key)
        assert set(w2) - set(o2) == {100, 101, 102, 103, 104} and set(o2) <= set(w2)
        assert all(w2[102]["widgets_values"][0].startswith(f"acfs/{a.skel}_ref") for _ in [0])  # skeleton only
        f = out / f"7c{a.tag}_{it['id']}_{tag}.json"; f.write_text(json.dumps(w, indent=2))
        plan.append({"file": str(f.resolve()), "step": cfg["checkpoint"], "prompt_id": f"{it['id']}_{tag}{a.tag}", "seed": it["seed"], "prefix": prefix,
                     "ref": ref, "pose_strength": s, "src_id": it["id"]})
(out / "plan.json").write_text(json.dumps(plan, indent=1)); (out / "plan_01.json").write_text(json.dumps(plan[:1], indent=1))
(out / "plan_rest.json").write_text(json.dumps(plan[1:], indent=1)); print("WORKFLOWS_7C_OK", len(plan))
