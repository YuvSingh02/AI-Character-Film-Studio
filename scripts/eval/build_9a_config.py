#!/usr/bin/env python3
"""Phase 9A benchmark config: 4 arms x 8 shots x 2 seeds = 64 images (owner-approved count, 2026-12-24).
  A   current style (identity + scene + the 8B 'hyperrealistic' quality paragraph), ~1.3 MP, 10 steps (Mick)
  A8  = A with 8 steps (official Krea 2 Turbo count)
  B   photographic prompts (camera-roll language, one action, named light source, camera position, one imperfection;
      no hyperrealistic / 8k / CGI tokens), ~1.3 MP, 10 steps
  C   = B at ~2 MP in Krea buckets (4:5 1264x1584, 9:16 1072x1904)
The identity paragraph is identical in every arm. Seeds 91000 + 10*shot + k (k = 1, 2) are the same in every arm.
Writes configs/phase9a_benchmark_prompts.json."""
import json
ID = ("Z3lv4F05, a beautiful fictional 25-year-old adult woman with shoulder-length dark brown naturally curly hair, expressive brown eyes, "
      "warm natural complexion, soft youthful facial features, naturally feminine proportions and a defined waist. Preserve her established "
      "facial identity and body proportions. Minimal makeup, natural lips, realistic skin texture.")
QA = ("Hyperrealistic contemporary lifestyle photography, authentic human anatomy, realistic skin pores, subtle variations in skin tone, believable "
      "natural body proportions, realistic hands, individual hair strands, physically accurate fabric folds, natural contact shadows, balanced "
      "photographic exposure, subtle sensor grain, natural dynamic range, minimal retouching, no artificial plastic skin, no excessive beauty "
      "filters, no CGI appearance, no watermark, no text, no collage.")
QB = ("Casual photo taken with a recent iPhone main camera, natural smartphone processing, true-to-life colour, slight noise in the shadows, "
      "skin with visible pores, fine facial hair and small natural blemishes, flyaway hairs, real fabric texture and creases, no retouching, "
      "no text or logos.")
# (shot, aspect, A scene (current style), B scene (photographic))
S = [
 (1, "4:5", "A close portrait of her sitting by a large apartment window, soft daylight on her face, white linen shirt, calm closed-mouth smile, blurred living room behind her.",
  "Close-up of her sitting by a big apartment window, the window on her left lighting one side of her face, the other side falling into soft shadow. She has just turned toward the phone and gives a small closed-mouth smile. White linen shirt, slightly creased. Shot from about one metre at eye level; the background room is soft and a little cluttered."),
 (2, "4:5", "A half-body photograph of her laughing at a small table in a cosy café, holding a ceramic cup, beige knit sweater, warm interior light, other tables in the background.",
  "Half-body snapshot of her at a small café table, caught mid-laugh with her eyes crinkled, one hand still holding a ceramic latte cup. Beige knit sweater. Warm overhead pendant light plus daylight from the street window behind her. Taken by a friend across the table, phone at chest height, the frame slightly tilted, a blurred customer at the edge of the frame."),
 (3, "9:16", "A full-body photograph of her walking on a sunny city street, light blue jeans, white t-shirt, beige trench coat, white sneakers, shop fronts behind her.",
  "Full-body photo of her walking toward the camera on a sunny city pavement, mid-step, looking slightly to the side, beige trench coat open over a white t-shirt and light blue jeans, white sneakers. Hard midday sun with short shadows on the ground. Taken by a friend from about four metres, phone at waist height; parked bikes and plain shop fronts behind her, no readable signs."),
 (4, "9:16", "A mirror selfie of her in a bright bathroom, holding a phone in front of her chest, black ribbed tank top and grey sweatpants, full body visible in the mirror.",
  "Mirror selfie in a small bright bathroom: she holds a phone with a plain black case in front of her chest, hip slightly out, looking at the screen. Black ribbed tank top and grey sweatpants. Light from the ceiling lamp and the open door, small water spots on the mirror, a towel on the hook beside her. The phone hides part of her chin; the mirror shows her full body."),
 (5, "4:5", "A night photograph of her on a city sidewalk lit by a camera flash, black leather jacket, silver hoop earrings, playful smile, dark street behind her.",
  "Night snapshot on a city pavement with the phone's on-camera flash as the main light: bright, flat light on her face and black leather jacket, a hard shadow behind her, the street behind her falling almost to black with a few out-of-focus street lights. Silver hoop earrings, a playful grin, eyes slightly squinting at the flash. Taken from about one and a half metres."),
 (6, "4:5", "A photograph of her standing in a grassy park at golden hour, flowing cream summer dress, warm sunlight in her hair, relaxed smile.",
  "Golden-hour photo of her standing in a grassy park, the low sun behind her lighting the edges of her curls and making the cream summer dress glow, her face in soft open shade. She pushes a curl away from her face with one hand and smiles. Taken from slightly below eye level; mild lens flare at the top corner, a few people far behind her."),
 (7, "4:5", "An evening photograph of her sitting on a sofa in a cosy living room, warm table lamp light, oversized grey sweater, holding a book, relaxed expression.",
  "Evening photo at home: she sits cross-legged on a sofa with a paperback open on her knee, oversized grey sweater, the only light a warm table lamp to her right, so the room behind her is dim and slightly grainy. She looks up at the camera, relaxed, as if interrupted mid-page. Phone held by someone standing, a slightly high angle."),
 (8, "9:16", "A full-body photograph of her standing at the edge of an outdoor swimming pool on a sunny day, opaque black two-piece swimsuit, wet hair, turquoise water behind her.",
  "Full-body photo of her standing barefoot on the warm stone edge of an outdoor pool on a sunny afternoon, wearing an opaque black two-piece swimsuit with a separate top and matching bottoms, her curls wet and heavy after a swim, droplets on her shoulders. Bright sun from the side, turquoise water and a few sun loungers behind her. Taken by a friend from about three metres, phone at waist height."),
]
RES = {"A": {"4:5": (1024, 1280), "9:16": (864, 1536)}, "C": {"4:5": (1264, 1584), "9:16": (1072, 1904)}}
arms = [("A", "a", 10, "A"), ("A8", "a", 8, "A"), ("B", "b", 10, "A"), ("C", "b", 10, "C")]
imgs = []
for arm, style, steps, res in arms:
    for shot, ar, sa, sb in S:
        for k in (1, 2):
            w, h = RES[res][ar]
            prompt = " ".join([ID, sa, QA]) if style == "a" else " ".join([ID, sb, QB])
            it = dict(id=f"{arm}_S{shot}_{k}", n=f"{arm}_S{shot}_{k}", title=f"arm {arm} shot {shot} seed {k}", arm=arm, shot=shot, aspect=ar, seed=91000 + 10 * shot + k, width=w, height=h,
                      megapixels=round(w * h / 1e6, 2), prompt_style=style, character=True, prompt=prompt)
            if steps != 10: it["steps"] = steps
            imgs.append(it)
for it in imgs:
    it["pilot"] = it["id"] == "C_S3_1"  # highest resolution (1072x1904, 2.04 MP) runs alone first
for w, h in [v for r in RES.values() for v in r.values()]: assert w % 16 == 0 and h % 16 == 0
cfg = dict(phase="9A realism benchmark: A, A8, B, C x 8 shots x 2 seeds = 64", checkpoint=1000, lora_file="Z3lv4F05_krea2_v1_000001000.safetensors",
           lora_strength=0.96, trigger="Z3lv4F05", unet="krea2_turbo_fp8_scaled.safetensors", width=1024, height=1280, steps=10, cfg=1,
           sampler="er_sde", scheduler="simple", batch_size=1, identity=ID, quality_A=QA, quality_B=QB, budget=64, images=imgs)
json.dump(cfg, open("configs/phase9a_benchmark_prompts.json", "w"), indent=1, ensure_ascii=False)
print("9A_CONFIG_OK", len(imgs), sorted({(i['arm'], i['width'], i['height']) for i in imgs}))
