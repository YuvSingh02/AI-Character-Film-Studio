#!/usr/bin/env python3
"""Phase 7D: build configs/phase7d_instagram_prompts.json from the owner's brief (docs/phase7d_brief.md) and verify it.
Shot text, character description and quality suffix are taken verbatim from the brief. Each prompt is standalone:
  character: prefix + outfit + location + shot text ("F05" -> trigger) + lighting + suffix (light/camera words adapted only for flash and mirror shots)
  no F05   : location + shot text + lighting + suffix without the words about people; LoRA node bypassed
Usage: build_7d_config.py [--check]   (--check: verify the existing file equals a fresh build)"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; T = (R / "docs/phase7d_brief.md").read_text(); OUT = R / "configs/phase7d_instagram_prompts.json"
TRIG = "Z3lv4F05"
prefix = re.search(r'"(An authentic personal photograph of .*?)"', T).group(1)
suffix = re.search(r'"(Authentic contemporary lifestyle photography.*?)"', T).group(1)
ENV = suffix
for s in (" by a friend", " natural skin tones, subtle skin imperfections, individually resolved strands of hair, realistic fabric tension and folds, anatomically natural hands and fingers,"):
    assert s in ENV, s; ENV = ENV.replace(s, "")
def adapt(*pairs):
    o = suffix
    for a, b in pairs:
        assert a in o, a; o = o.replace(a, b)
    return o
BY, AMB = "photographed casually by a friend using a modern smartphone", "believable ambient lighting"
FLASH = adapt((AMB, "direct on-camera flash with natural falloff"))
SELFIE = adapt((BY, "photographed by herself in a mirror using a modern smartphone"))
CAMFLASH = adapt((BY, "photographed by herself in a mirror using a small compact digital camera"), (AMB, "direct compact-camera flash with natural falloff"),
                 ("gentle smartphone sharpening", "early-2000s digital camera rendering"))
SPECIAL = {"05A": FLASH, "05B": FLASH, "07B": SELFIE, "09A": CAMFLASH}
W = "She is wearing "
POST = {  # outfit sentence, location sentence, lighting sentence
 "01": ("a cream cropped fluffy faux-fur jacket, fitted black leggings, black padded snow boots and a small black faux-fur winter headband, with her natural curls visible.", "Location: Aspen, Colorado, in winter.", "Bright winter afternoon, soft reflected snow light."),
 "02": ("a soft ivory oversized cable-knit sweater, blue straight-leg jeans and small gold hoop earrings.", "Location: a small boutique café in Manhattan, New York, during Christmas.", "Warm indoor lighting mixed with cold daylight through the windows."),
 "03": ("a fitted olive-green long-sleeve henley top and light-wash relaxed jeans, and she is barefoot.", "Location: a beach in Malibu, California.", "Warm late-afternoon sunlight."),
 "04": ("a burnt-orange fitted sleeveless midi dress, small gold earrings and delicate sandals.", "Location: a wildflower meadow in the California countryside.", "Warm evening sunlight, clear blue sky."),
 "05": ("a deep burgundy satin midi dress, delicate gold earrings and black heels.", "Location: a stylish New York apartment decorated for Christmas.", "Warm interior lamps and Christmas lights."),
 "06": ("a bright cherry-red satin camisole with thin straps, a charcoal denim miniskirt, a small black shoulder bag and black sandals.", "Location: an Art Deco boutique hotel in South Beach, Miami.", "Bright tropical midday sunlight."),
 "07": ("a sage-green two-piece swimsuit with a lightweight white linen wrap skirt and minimal accessories.", "Location: a secluded tropical coastal resort.", "Natural tropical daylight."),
 "08": ("a white asymmetric fitted top, beige tailored trousers, a tan shoulder bag and small gold earrings.", "Location: a charming outdoor café and shopping street in Los Angeles.", "Natural warm daylight."),
 "09": ("a black oversized faux-fur coat, a black faux-fur headband, fitted black trousers and black leather boots.", "Location: an elegant boutique hotel in Aspen, Colorado, in winter.", "Warm hotel lighting."),
 "10": ("a black fitted ribbed top, light cream linen trousers and minimal gold jewellery.", "Location: a quiet lakeside park in the countryside.", "Soft afternoon daylight filtered through trees.")}
OUTFIT = {"02D": "a long camel wool coat over a soft ivory oversized cable-knit sweater, blue straight-leg jeans and small gold hoop earrings.",
          "07B": "a sage-green two-piece swimsuit and minimal accessories.", "07C": "a sage-green two-piece swimsuit and minimal accessories."}
LIGHT = {"01C": "Bright winter afternoon light with warm light from the shop windows.", "01D": "Late winter afternoon sunlight, soft reflected snow light.",
         "02D": "Cold winter daylight mixed with warm shop lights.", "05A": "Direct camera flash with warm interior lamps and Christmas lights in the background.",
         "05B": "Direct camera flash with warm interior lamps and Christmas lights in the background.", "09A": "Warm hotel lighting and direct compact-camera flash.",
         "09B": "Cold blue winter daylight."}
FRIEND = {"05B": "The friend has a different face from Z3lv4F05: a longer oval face, light blue eyes and fair skin.",
          "08A": "The friend has a different face from Z3lv4F05: a longer oval face, light blue eyes, fair skin and straight honey-blonde hair, wearing a soft blue sleeveless dress.",
          "08C": "The friend has a different face from Z3lv4F05: a longer oval face, light blue eyes, fair skin and straight honey-blonde hair, wearing a soft blue sleeveless dress."}
PILOT = ["01A", "04A", "07A", "08A"]

names = dict(re.findall(r"^POST (\d\d) — (.+)$", T, re.M)); images, seed = [], 74001
for m in re.finditer(r"^(\d\d[A-D])(?: — ([A-Z' ]+))?\n(.+)$", T, re.M):
    sid, label, text = m.group(1), m.group(2) or "", m.group(3).strip(); post = sid[:2]; o, loc, li = POST[post]
    env = any(k in label for k in ("ENVIRONMENT", "DETAIL"))
    if env:
        scene = " ".join([loc, text, LIGHT.get(sid, li)]); prompt = f"{scene} {ENV}"
    else:
        text = text.replace("F05", TRIG)
        text = " ".join([text, FRIEND[sid]]) if sid in FRIEND else text
        who = f"{TRIG} is wearing " if sid in FRIEND else W
        scene = " ".join([who + OUTFIT.get(sid, o), loc, text, LIGHT.get(sid, li)]); prompt = f"{prefix} {scene} {SPECIAL.get(sid, suffix)}"
    for v in ("",) if env else ("a", "b"):
        images.append({"n": sid + v, "id": f"{sid}{v}", "shot": sid, "post": post, "post_name": names[post], "variant": v, "label": label, "title": f"P{post}",
                       "character": not env, "group": "GROUP" in label or sid == "08A", "seed": seed, "pilot": v == "a" and sid in PILOT, "scene": scene, "prompt": prompt}); seed += 1
cfg = {"phase": "7D Instagram content collection (10 carousels, 38 shots)", "owner_spec": "docs/phase7d_brief.md", "checkpoint": 1000,
       "lora_file": "Z3lv4F05_krea2_v1_000001000.safetensors", "lora_strength": 0.96, "trigger": TRIG, "unet": "krea2_turbo_fp8_scaled.safetensors",
       "width": 896, "height": 1152, "steps": 10, "cfg": 1, "sampler": "er_sde", "scheduler": "simple", "batch_size": 1,
       "character_prefix": prefix, "quality_suffix": suffix, "budget": 68, "images": images}
# checks
char = {i["shot"] for i in images if i["character"]}; env = {i["shot"] for i in images if not i["character"]}
def ok(c, msg):
    if not c: sys.exit("CONFIG_BAD " + msg)
    print("ok  ", msg)
ok(len(names) == 10 and len(char | env) == 38, "10 posts, 38 shots")
ok(len(char) == 30 and len(env) == 8, "30 character shots, 8 without F05")
ok(len(images) == 68 == cfg["budget"], "68 images in the budget")
ok([i["seed"] for i in images] == list(range(74001, 74069)), "seeds 74001-74068, unique and in order")
ok(all(i["prompt"].startswith(prefix) and i["prompt"].count("An authentic personal photograph") == 1 for i in images if i["character"]), "exact character description first in every F05 prompt")
ok(all(TRIG not in i["prompt"] and "F05" not in i["prompt"] and "woman" not in i["prompt"] for i in images if not i["character"]), "no trigger or character text in the 8 other prompts")
ok(not any(re.search(r"same (outfit|as)|previous (image|photo)|(?<!Z3lv4)F05", i["prompt"]) for i in images), "no cross-references, no bare 'F05'")
ok([i["shot"] for i in images if i["pilot"]] == PILOT, "4 pilot images")
new = json.dumps(cfg, indent=1, ensure_ascii=False) + "\n"
if "--check" in sys.argv:
    ok(OUT.read_text() == new, "config file equals a fresh build")
else:
    OUT.write_text(new)
print("CONFIG_7D_OK")
