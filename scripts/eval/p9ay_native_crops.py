#!/usr/bin/env python3
"""Phase 9A extended-2: 1:1 skin crops (220 px, shown x2 nearest-neighbour) for S1 and S5 seed 1,
columns B8 | E0.6 8st | E0.8 8st | E1.0 8st | E1.0 10st | E1.5 10st. Used to judge artificial grain at native pixels."""
from PIL import Image, ImageDraw, ImageFont
import os
O='/workspace/acfs-env/ComfyUI/output/'; D='benchmarks/phase9a_ext2/sheets/native'; os.makedirs(D,exist_ok=True)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
A=[('phase9ax/B8','B8'),('phase9ay/E06s8','E0.6 8st'),('phase9ay/E08s8','E0.8 8st'),('phase9ay/E10s8','E1.0 8st'),('phase9ax/E10','E1.0 10st'),('phase9ax/E15','E1.5 10st')]
for s,k,seed,box in [('S1',1,91011,(330,520)),('S5',1,91051,(400,330))]:
    t=Image.new('RGB',(6*220*2,220*2+24),(0,0,0)); d=ImageDraw.Draw(t)
    for i,(p,n) in enumerate(A):
        im=Image.open(f'{O}{p}_{s}_{k}_s{seed}_00001_.png').convert('RGB').crop((box[0],box[1],box[0]+220,box[1]+220)).resize((440,440),Image.NEAREST)
        t.paste(im,(i*440,24)); d.text((i*440+6,4),f'{n}  {s} s{seed} 1:1 x2',fill=(255,220,0),font=F)
    t.save(f'{D}/{s}_seed1_skin_1to1.png')
print('NATIVE_OK')
