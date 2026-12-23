PHASE 7D — INSTAGRAM CONTENT PRODUCTION

We are creating our first professional Instagram content collection for our fictional adult AI influencer F05.

Repository:
YuvSingh02/AI-Character-Film-Studio

Private storage:
yuvraj1205/ai-character-film-studio-private

Read docs/RESUME.md, Phase 7A, 7B and 7C evidence, configs/primary_lora.json and the existing generation scripts before proceeding.

We are returning to our successful Phase 7A text-to-image workflow.

OBJECTIVE

Create 10 Instagram carousel posts containing 38 distinct photographs, targeting American and European fashion, travel and lifestyle audiences.

These should look like authentic photographs from a young adult influencer's personal camera roll. Mix attractive fashion photography, spontaneous moments, travel photographs, friends, food and environmental details.

Avoid repetitive modelling poses, excessive cinematic grading, artificial perfection and the appearance of a commercial stock-photo collection.

TECHNICAL SETTINGS

Use our existing verified configuration:

- Mickmumpitz's original Krea 2 image workflow
- Krea 2 Turbo FP8
- Character LoRA checkpoint 1000
- Z3lv4F05_krea2_v1_000001000.safetensors
- LoRA strength 0.96
- Trigger Z3lv4F05
- Resolution 896 × 1152
- 10 steps
- CFG 1
- er_sde sampler
- simple scheduler
- Batch size 1
- Fixed, unique, recorded seeds
- Original workflow remains untouched
- Use working copies through the real ComfyUI editor

No ControlNet.
No pose guidance.
No additional identity models.
No face swapping.
No retraining.
No additional style LoRAs.
No video generation.

Use the existing Phase 7A minimal restore method:
bash scripts/setup/restore_phase7.sh --mode=7a

Inspect the existing environment first. Never download duplicate files.

CHARACTER CONSISTENCY

For EVERY photograph containing F05, prepend this exact character description:

"An authentic personal photograph of Z3lv4F05, a beautiful 25-year-old adult woman with shoulder-length naturally dark brown curly hair, defined individual curls, warm natural complexion, expressive brown eyes, naturally shaped eyebrows, soft youthful facial features, a naturally feminine figure with a defined waist and realistic body proportions. Minimal everyday makeup, natural lips, genuine skin texture."

Preserve the identity and natural proportions of our approved F05 master.

Do not introduce artificial facial features, exaggerated body proportions, new tattoos or piercings.

For group photographs, explicitly distinguish F05 from her fictional adult friends through different hairstyles, outfits and facial features. Use the trigger only for F05.

For photographs without F05, omit the character prefix, trigger and disable the character LoRA.

QUALITY PREFIX AND SUFFIX

Every character photograph must include its complete outfit and location description independently. Never reference another photograph using phrases such as "same outfit as previous image".

Append the following quality description to each appropriate prompt:

"Authentic contemporary lifestyle photography, photographed casually by a friend using a modern smartphone, realistic perspective, believable ambient lighting, natural skin tones, subtle skin imperfections, individually resolved strands of hair, realistic fabric tension and folds, anatomically natural hands and fingers, accurate contact shadows, real-world background details, natural colour reproduction, gentle smartphone sharpening, subtle sensor grain, candid composition, believable exposure, unretouched photographic realism. A single coherent photograph filling the entire frame."

Adapt only the lighting and camera description when a specific shot calls for direct flash, mirror photography or a landscape.

Preserve the natural character of smartphone photographs. Avoid excessive background blur, plastic skin, extreme HDR, artificial glamour retouching, text overlays, watermarks, collages and Instagram interface elements.

Maintain continuity of clothing, accessories, weather and location WITHIN each individual carousel.

Below are the 38 creative shot prompts. Expand each into a standalone complete generation prompt using the approved character and quality descriptions above.

==================================================
POST 01 — ASPEN WINTER GETAWAY
==================================================

Location: Aspen, Colorado.
Outfit: Cream cropped fluffy faux-fur jacket, fitted black leggings, black padded snow boots, small black faux-fur winter headband, natural curls visible.
Lighting: Bright winter afternoon, soft reflected snow light.

01A — COVER
A full-length photograph standing outside a luxury alpine chalet built from natural grey stone and dark timber. Fresh white snow surrounds her boots. She holds the edges of her cream fluffy jacket with both hands, one knee slightly bent, shoulders relaxed, looking directly at the camera with a subtle confident smile. Snow-covered pine trees and wooden balconies behind her. Camera held at chest height from approximately three metres away. Entire head and boots visible.

01B
A spontaneous waist-up photograph standing beside a wooden chalet railing overlooking snow-covered mountains. She turns her upper body toward the camera, softly smiling, a few dark curls moving in the cold breeze. One hand resting on the railing, the other holding a takeaway coffee cup. Snow reflecting gentle light onto her face.

01C
A candid photograph while walking through a snowy mountain village. Mid-stride, looking back toward the friend taking the picture, smiling naturally. Warm shop windows, snowbanks, wooden architecture and distant mountain peaks. Slightly imperfect handheld framing.

01D — ENVIRONMENT ONLY
A smartphone photograph taken from a wooden chalet balcony. Snow-covered pine trees, distant alpine mountains, pale blue winter sky, a ceramic mug of hot chocolate on the wooden railing, soft steam rising, late afternoon sunlight catching the snowy peaks. No people.

==================================================
POST 02 — CHRISTMAS CAFÉ DATE
==================================================

Location: A small boutique café in Manhattan during Christmas.
Outfit: Soft ivory oversized cable-knit sweater, blue straight-leg jeans, small gold hoop earrings.
Lighting: Warm indoor lighting mixed with cold daylight through windows.

02A — COVER
Seated beside a large café window with a decorated Christmas tree behind her. She leans slightly forward across a small wooden table, one hand wrapped around a warm ceramic cappuccino cup, looking directly at the camera with a relaxed smile. Natural curls framing her face, comfortable posture, festive lights softly glowing behind her.

02B
A candid photograph taken from across the table as she laughs gently while looking toward her friend. A small Christmas cake with white icing and strawberries sits on a ceramic plate. One elbow resting casually on the table. Slightly off-centre composition, natural expression.

02C — FOOD DETAIL
A casual overhead smartphone photograph of two ceramic coffee cups, a strawberry Christmas cake, a snowman-shaped cookie, gingerbread biscuits, folded paper napkins and a cream tablecloth with miniature red patterns. A decorated Christmas tree partially visible beside the table. No people or readable writing.

02D
Standing outside the café wearing a long camel wool coat over her ivory sweater, holding a takeaway coffee. Christmas wreaths, warm shop lights, a slightly wet New York sidewalk, softly blurred pedestrians in the distance. She glances toward the camera with a quiet smile.

==================================================
POST 03 — CALIFORNIA BEACH SUNSET
==================================================

Location: Malibu, California.
Outfit: Fitted olive-green long-sleeve henley top, light-wash relaxed jeans, barefoot.
Lighting: Warm late-afternoon sunlight.

03A — COVER
A spontaneous waist-up photograph on the beach, standing near the shoreline with both elbows lifted slightly as she gently moves her curls away from her neck. Relaxed joyful smile, eyes looking toward the camera. Wind moving individual curls. Wet sand, rolling waves and a distant coastline behind her. Slightly tilted handheld smartphone framing, natural sunlight falling across one cheek.

03B
Full-body photograph walking barefoot along the edge of shallow ocean water, jeans rolled above her ankles, holding her sandals in one hand. She turns toward the camera with a small smile. Reflections in wet sand and gentle foam around her feet.

03C
Seated sideways on a beige beach blanket, knees bent comfortably, one hand supporting her on the sand. Looking toward the ocean before glancing back at the camera. Loose curls blowing naturally, warm sunset reflected on her skin.

03D — ENVIRONMENT ONLY
A peaceful coastal photograph of a Californian beach at sunset. A small breaking wave, footprints leading along the wet sand, distant surfers, pastel orange horizon and a soft blue sky. Natural phone exposure with realistic highlights and shadows.

==================================================
POST 04 — WILDFLOWERS AND GOLDEN HOUR
==================================================

Location: A wildflower meadow in the California countryside.
Outfit: Burnt-orange fitted sleeveless midi dress, small gold earrings, delicate sandals.
Lighting: Warm evening sunlight, clear blue sky.

04A — COVER
Photographed from slightly below waist height, looking upward toward her against a vivid blue sky. She holds a large freshly picked bouquet of white daisies with yellow centres in one hand and extends a playful peace sign toward the camera with the other. She smiles naturally, shoulders relaxed, dark curls gently moving in the breeze. Wildflower stems visible at the bottom of the frame.

04B
A three-quarter side photograph standing among tall meadow grass, holding the loosely gathered daisy bouquet against her waist. She turns her face back toward the photographer and smiles softly. The low evening sun outlines her curls and illuminates the orange fabric.

04C
A closer, candid photograph seated in meadow grass, holding the bouquet beneath her chin, looking directly at the camera with a warm understated smile. Soft evening light, some flowers slightly out of focus in the foreground, authentic summer memory.

==================================================
POST 05 — CHRISTMAS PARTY WITH FRIENDS
==================================================

Location: A stylish New York apartment decorated for Christmas.
Outfit: Deep burgundy satin midi dress, delicate gold earrings, black heels.
Lighting: Warm interior lamps, Christmas lights and occasional direct camera flash.

05A — COVER
A direct-flash evening portrait, standing beside a decorated Christmas tree and an elegant fireplace. She holds a small black handbag at her side, body turned slightly away, face looking directly toward the lens. Calm confident expression, natural curls, realistic satin reflections, warm dark background and a subtle flash shadow on the wall.

05B — GROUP
A candid flash photograph of two fictional adult female friends standing shoulder to shoulder beside a Christmas tree. F05 stands on the left wearing her burgundy satin dress with dark natural curls. Her friend on the right is a visibly distinct adult woman with straight blonde hair wearing a simple black evening dress. Both smiling naturally toward the camera, relaxed friendly posture, realistic party atmosphere.

05C
A spontaneous seated photograph on a cream sofa, ankles crossed, smiling toward someone just beside the camera. A Christmas tree, wrapped presents and warm lamps visible behind her. Natural wrinkles in the satin dress, imperfect casual composition.

05D — DETAIL
A stylish but realistic photograph of a Christmas dinner table with candles, evergreen branches, red ribbons, sparkling water glasses, white ceramic plates and softly glowing fairy lights in the background. Slightly uneven framing like a quick photograph taken before dinner. No people.

==================================================
POST 06 — MIAMI HOTEL WEEKEND
==================================================

Location: Art Deco boutique hotel in South Beach, Miami.
Outfit: Bright cherry-red satin camisole with thin straps, charcoal denim miniskirt, small black shoulder bag, black sandals.
Lighting: Bright tropical midday sunlight.

06A — COVER
Standing on a sunlit cream stone pathway outside a white coastal hotel with curved balconies, blue-tinted glass railings and tropical palm plants. She stands slightly off-centre with one leg forward and one hand loosely holding the handbag strap. She looks confidently into the camera with a subtle smile. Entire outfit visible, natural hard sunlight and realistic shadow edges on the pavement.

06B
Walking away from the hotel entrance toward the camera, one hand brushing a curl from her face. Palm trees, vintage coastal architecture and bright blue sky. Slightly candid street-fashion composition, relaxed movement.

06C
Seated at an outdoor hotel café under a cream patio umbrella. One elbow resting lightly on a small circular table, iced coffee beside her, looking directly toward the camera. Soft reflected daylight under the umbrella, red satin top catching warm highlights.

06D — HOTEL DETAIL
A vertical smartphone photograph looking upward at a white Art Deco hotel with curved balconies, tropical palm leaves across the foreground, bright blue sky and afternoon sunshine. Natural architectural perspective. No visible brand names, no people.

==================================================
POST 07 — TROPICAL VACATION
==================================================

Location: A secluded tropical coastal resort.
Outfit: Sage-green two-piece swimsuit, lightweight white linen wrap skirt where appropriate, minimal accessories.
Lighting: Natural tropical daylight.

07A — COVER
A three-quarter length photograph standing on a coastal viewpoint overlooking turquoise waves and an isolated sandy cove surrounded by dense tropical vegetation. She wears a sage-green swimsuit with a white linen wrap skirt tied at the waist. One hand holding the edge of the wrap, looking toward the camera with a relaxed smile. Her face is clearly visible. Realistic ocean colours, sunlight and natural coastal wind.

07B
A casual smartphone mirror selfie in a rustic tropical hotel room. She wears the sage-green two-piece swimsuit, standing naturally in front of a tall vintage wooden-framed mirror. Smartphone held beside her face so both eyes remain visible. An open window with greenery, folded towels, pale plaster walls and natural daylight behind her. Physically believable reflection and realistic phone grip.

07C
A candid waist-up photograph standing in shallow turquoise ocean water, facing the camera, smiling softly. Wet curls, tiny water droplets on shoulders, gentle ripples and natural sunlight reflecting from the surface. Distant tropical coastline and a relaxed holiday atmosphere.

07D — ENVIRONMENT ONLY
A high viewpoint photograph looking down onto an isolated tropical beach, turquoise breaking waves, white foam, limestone cliffs covered with dense green foliage, a few distant beach umbrellas and a narrow winding footpath. Natural daylight and realistic smartphone colours.

==================================================
POST 08 — GIRLS' DAY OUT
==================================================

Location: A charming outdoor café and shopping street in Los Angeles.
Outfit: White asymmetric fitted top, beige tailored trousers, tan shoulder bag, small gold earrings.
Friend: Fictional adult woman with straight honey-blonde hair, soft blue sleeveless dress.

08A — COVER
A cheerful photograph of two fictional adult female friends standing together outside a small café with dark green window frames and a wooden terrace. F05 stands on the left with her dark curls, white asymmetric top and beige trousers. Her blonde friend stands on the right in a soft blue dress. Both hold small kraft-paper shopping bags and look toward the camera with genuine smiles. Natural daylight, relaxed body language, distinct faces.

08B
A solo candid waist-up photograph of F05 seated at a café table, smiling toward her friend behind the camera. She rests her forearm on the table next to an iced matcha latte. Warm sunshine through nearby trees creates soft, irregular shadows on the pavement.

08C — GROUP
A spontaneous photograph of F05 and her blonde friend walking side by side past a boutique storefront, laughing quietly during a conversation. F05 is closest to the camera with her face visible in three-quarter view. Both women have clearly distinct facial features, hairstyles and clothing.

08D — FOOD DETAIL
A photograph looking down at a small outdoor café table with two iced drinks, a croissant, fresh strawberries, avocado toast, a pair of sunglasses and two shopping bags resting beside the chairs. Natural midday shadows. No visible faces, no readable brand names.

==================================================
POST 09 — WINTER FASHION AND MIRROR SELFIES
==================================================

Location: An elegant Aspen boutique hotel.
Outfit: Black oversized faux-fur coat, black faux-fur headband, fitted black trousers, black leather boots.
Lighting: Warm hotel lighting and direct compact-camera flash.

09A — COVER
A realistic mirror portrait captured using a small black compact digital camera with its flash firing. F05 wears a luxurious black faux-fur coat and a matching winter headband, with dark curls clearly visible around her cheeks. The camera is held beside her face, leaving both eyes unobstructed. She looks into the mirror with a calm, confident expression. Warm beige textured walls, dark wooden doorframe, bright flash reflection beside her face, authentic early-2000s digital camera aesthetic.

09B
An outdoor winter fashion photograph standing beside a snow-covered wooden fence, wearing the black faux-fur coat, fitted trousers and boots. Her hands are tucked into her coat pockets, one knee relaxed, looking directly into the camera. Snow-covered mountains in the distance, cold blue daylight contrasting with her warm complexion.

09C
A casual close portrait taken from across a hotel lounge table. Black coat loosely around her shoulders, curls framing her face, soft smile, warm fireplace glow, a ceramic coffee cup near the bottom of the frame. Natural low-light sensor grain.

==================================================
POST 10 — ROMANTIC COUNTRYSIDE PICNIC
==================================================

Location: A quiet lakeside park in the countryside.
Outfit: Black fitted ribbed top, light cream linen trousers, minimal gold jewellery.
Lighting: Soft afternoon daylight filtered through trees.

10A — COVER
A close three-quarter portrait beside a calm lake under leafy trees. She turns her head over one shoulder toward the camera with a gentle smile. Her dark curls fall naturally around her face, individual strands illuminated by filtered sunlight. Soft green foliage and reflected lake water behind her. Intimate, spontaneous smartphone photography.

10B
Seated comfortably on a cream picnic blanket with legs folded to one side, a woven basket and fresh fruit beside her. She looks toward the camera while holding a strawberry in one hand. Relaxed posture, realistic wrinkles in the linen trousers, sunlight filtering through tree branches.

10C
A medium-length photograph walking slowly beside the lake, holding a small bouquet of wildflowers. She turns slightly toward the camera, with a subtle natural smile. A wooden lakeside path and sunlit trees in the background.

10D — FOOD DETAIL
A close handheld photograph of a summer picnic spread. A blue ceramic plate with fresh tomato, cucumber, olives and white cheese, sliced sourdough bread, strawberries, sparkling water glasses, small glass flower vases and a folded linen napkin. Dappled sunlight and realistic reflections. No people.

==================================================
GENERATION AND COST CONTROL
==================================================

The 38 shots consist of:
- 30 photographs containing F05
- 8 food, scenery or environmental photographs

Prepare a machine-readable configuration and automatically verify the counts before running.

Generate initially:
- Two different fixed seeds for each character photograph.
- One fixed seed for each environment-only photograph.

Total initial generation budget: 68 photographs.

Use unique seeds starting at 74001.

Do not generate additional variations automatically.

First generate four pilot images covering:
- 01A winter portrait
- 04A wildflowers
- 07A tropical vacation
- 08A group photograph

These four are included in the 68-image budget.

Verify character identity, prompt adherence and technical correctness. Stop if there is a systemic problem such as missing LoRA, incorrect model, broken workflow or repeated severe identity drift. Otherwise continue with the approved batch without waiting for another confirmation once I explicitly authorize generation.

QUALITY CONTROL

Compare each F05 photograph against the approved master, using full photographs and face crops.

Score separately:
1. Facial identity.
2. Natural body consistency.
3. Clothing accuracy.
4. Pose and anatomy.
5. Photographic realism.
6. Instagram suitability.
7. Continuity within its carousel.

For group photographs, check that the second person does not inherit F05's face.

For environmental photographs, check realism and continuity with surrounding shots.

Do not automatically reject a photograph solely because the person is looking away or smiling. Mark identity uncertainty separately from visible identity drift.

Select the best candidate for each shot. Never force a failed image into the final collection.

Create:
- One numbered contact sheet per carousel.
- One overview of all ten proposed carousel covers.
- One F05 face-consistency comparison sheet.
- A separate folder for approved images.
- A list of shots requiring regeneration.
- A complete generation and cost report.

BACKUP

Push scripts, prompt configurations, seeds, settings, text-only QC reports and progress documentation to GitHub.

Keep all photographs, face crops, contact sheets and generation evidence private in Hugging Face.

Verify backups by downloading and comparing SHA-256 checksums.

Update docs/RESUME.md.

Do not publish anything to Instagram.
Do not destroy the GPU.
Do not modify the original workflows.

CURRENT AUTHORIZATION:

For now, prepare and validate EVERYTHING possible offline. Check the prompt configuration, workflow builder, existing restore scripts, generation budget and estimated GPU time.

Do not rent a GPU, download model weights or generate anything until I confirm that the instance is rented and explicitly authorize generation.
