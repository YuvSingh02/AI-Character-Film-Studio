#!/usr/bin/env python3
"""Phase 7A: one working copy of Mick's ORIGINAL Krea 2 IMG workflow per image (configs/phase7a_lifestyle_prompts.json).
Starts from workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json (sha256 checked, never modified) and changes only:
  #1  UNETLoader           unet_name           -> krea2_turbo_fp8_scaled (D1)
  #28 LoraLoaderModelOnly  lora_name           -> krea/Z3lv4F05_krea2_v1_000001000.safetensors (strength 0.96 = Mick's, kept)
  #4  CLIPTextEncode       text                -> owner prompt (prefix + scene + quality paragraph, verbatim)
  #6  EmptyLatentImage     width, height       -> 896 x 1152 portrait (batch 1 = Mick's)
  #7  KSampler             seed, control       -> 71001..71020, fixed (10 steps / cfg 1 / er_sde / simple = Mick's, asserted)
  #20 SaveImage            filename_prefix     -> phase7a/<id>_s<seed>
A structural diff asserts that nothing else differs. Writes plan.json for run_ui_batch.py.
7D: an image with "character": false also gets #28 mode 4 (LoRA bypassed), and "pilot": true images go to plan_pilot.json.
9A: an image may set "steps" (arm A8 = 8) and "extra_lora" {name, strength}: one LoraLoaderModelOnly copied from #28,
chained #28 -> new -> #7 (checked after the 8-field diff; nothing else changes).
9A (old note): an image may set "steps" (arm A8 = 8, the official Turbo count); that is the only extra field allowed.
7B reuse: --config configs/phase7b_instagram_prompts.json --tag phase7b (per-image width/height; same 8 fields)."""
import argparse, copy, hashlib, json, pathlib

ORIG = "workflows/original/260713_MICKMUMPITZ_KREA-2-IMG_1-0.json"
ORIG_SHA = "e36c85f2a15f5ce0a701af4db1f5cfe85f4bdad7e205609831dc5580fefbe8af"


def diff(a, b, p=""):
    if type(a) != type(b):
        return [p]
    if isinstance(a, dict):
        return [x for k in set(a) | set(b) for x in diff(a.get(k), b.get(k), f"{p}/{k}")]
    if isinstance(a, list):
        return [p] if len(a) != len(b) else [x for i, (u, v) in enumerate(zip(a, b)) for x in diff(u, v, f"{p}/{i}")]
    return [] if a == b else [p]


ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--out", required=True)
ap.add_argument("--config", default="configs/phase7a_lifestyle_prompts.json"); ap.add_argument("--tag", default="phase7a")
a = ap.parse_args(); R = pathlib.Path(a.repo)
raw = (R / ORIG).read_bytes(); assert hashlib.sha256(raw).hexdigest() == ORIG_SHA, "original workflow changed"
orig = json.loads(raw); cfg = json.load(open(R / a.config))
idx = {n["id"]: i for i, n in enumerate(orig["nodes"])}; N0 = {n["id"]: n for n in orig["nodes"]}
k = N0[7]["widgets_values"]
assert (k[2], k[3], k[4], k[5]) == (cfg["steps"], cfg["cfg"], cfg["sampler"], cfg["scheduler"]), f"Mick KSampler differs from spec: {k}"
assert N0[6]["widgets_values"][2] == cfg["batch_size"] and N0[28]["widgets_values"][1] == cfg["lora_strength"]
allowed = {f"/nodes/{idx[1]}/widgets_values/0", f"/nodes/{idx[28]}/widgets_values/0", f"/nodes/{idx[4]}/widgets_values/0",
           f"/nodes/{idx[6]}/widgets_values/0", f"/nodes/{idx[6]}/widgets_values/1",
           f"/nodes/{idx[7]}/widgets_values/0", f"/nodes/{idx[7]}/widgets_values/1", f"/nodes/{idx[20]}/widgets_values/0"}
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); plan = []
for it in cfg["images"]:
    w = copy.deepcopy(orig); N = {n["id"]: n for n in w["nodes"]}
    N[1]["widgets_values"][0] = cfg["unet"]
    N[28]["widgets_values"][0] = "krea/" + cfg["lora_file"]
    N[4]["widgets_values"][0] = it["prompt"]
    N[6]["widgets_values"][0], N[6]["widgets_values"][1] = it.get("width", cfg["width"]), it.get("height", cfg["height"])  # 7B: per-image portrait/landscape
    N[7]["widgets_values"][0], N[7]["widgets_values"][1] = it["seed"], "fixed"
    if it.get("steps") is not None and it["steps"] != N[7]["widgets_values"][2]:  # 9A arm A8 only: official Turbo step count
        N[7]["widgets_values"][2] = it["steps"]
    prefix = f"{a.tag}/{it['id']}_s{it['seed']}"; N[20]["widgets_values"][0] = prefix
    lora_on = it.get("character", True)
    if not lora_on:
        N[28]["mode"] = 4  # bypass: UNET goes straight to the KSampler
    ok = allowed if lora_on else allowed | {f"/nodes/{idx[28]}/mode"}
    if it.get("steps") is not None: ok = ok | {f"/nodes/{idx[7]}/widgets_values/2"}
    d = set(diff(orig, w)); assert d <= ok, sorted(d - ok)
    if it.get("extra_lora"):  # 9A extended: one style LoRA chained AFTER the character LoRA (#28 -> new -> KSampler #7)
        assert lora_on, "extra LoRA needs the character LoRA"
        ex = it["extra_lora"]; nid = w["last_node_id"] + 1; lid = w["last_link_id"] + 1
        old = next(l for l in w["links"] if l[1] == 28 and l[3] == 7)  # [id, from, slot, to, slot, type]
        new = copy.deepcopy(N[28]); new["id"] = nid; new["widgets_values"] = [ex["name"], ex["strength"]]; new["pos"] = [N[28]["pos"][0], N[28]["pos"][1] + 160]
        new["inputs"][0]["link"] = old[0]; new["outputs"][0]["links"] = [lid]; new.pop("order", None)
        N[28]["outputs"][0]["links"] = [old[0]]; old[3], old[4] = nid, 0
        N[7]["inputs"][[i for i, x in enumerate(N[7]["inputs"]) if x["name"] == "model"][0]]["link"] = lid
        w["links"].append([lid, nid, 0, 7, [i for i, x in enumerate(N[7]["inputs"]) if x["name"] == "model"][0], "MODEL"])
        w["nodes"].append(new); w["last_node_id"], w["last_link_id"] = nid, lid
        assert [n["id"] for n in w["nodes"]].count(nid) == 1 and sum(1 for l in w["links"] if l[3] == 7 and l[5] == "MODEL") == 1
    f = out / f"{a.tag.replace('phase', '')}_{it['id']}.json"; f.write_text(json.dumps(w, indent=2))
    plan.append({"file": str(f.resolve()), "step": cfg["checkpoint"], "prompt_id": it["id"], "seed": it["seed"], "prefix": prefix, "changed": sorted(d), "pilot": it.get("pilot", False)})
(out / "plan.json").write_text(json.dumps(plan, indent=1))
(out / "plan_01.json").write_text(json.dumps(plan[:1], indent=1))
(out / "plan_rest.json").write_text(json.dumps(plan[1:], indent=1))
if any(p["pilot"] for p in plan):
    (out / "plan_pilot.json").write_text(json.dumps([p for p in plan if p["pilot"]], indent=1))
    (out / "plan_batch.json").write_text(json.dumps([p for p in plan if not p["pilot"]], indent=1))
print(f"WORKFLOWS_{a.tag.replace('phase', '').upper()}_OK", len(plan), "changed fields per file:", len(plan[0]["changed"]))
