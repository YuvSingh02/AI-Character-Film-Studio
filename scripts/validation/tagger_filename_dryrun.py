#!/usr/bin/env python3
"""CPU dry-run of how Dataset Tagger 1.5 / Tag Review name caption files on Linux.

Replicates, line for line, the nodes inside the tagger's "LLM CAPTIONING" subgraph:
  CCC_ImageBatchLoader  -> IMAGE_PATH = os.path.join(image_dir, file_name)  (Mickmumpitz dataset_creation.py)
  CR Text Replace #2    -> text.replace(<Path_Location>, "").replace("png", "").replace("\\", "")
  CR Text Replace #8    -> text.replace(".", "")                              (Comfyroll nodes_utils_text.py L252-254)
  Save Text File #103   -> path=<Path_Location>, prefix=<result>, padding 0, ext   (WAS @44de705 generate_filename,
                           file_path = os.path.join(path, prefix + ext))
No ComfyUI, GPU or model is needed.
"""
import os, sys

def caption_path(image_dir, file_name, path_location, ext=".txt"):
    img_path = os.path.join(image_dir, file_name)                        # ImageBatchLoader
    t = img_path.replace(path_location, "").replace("png", "").replace("\\", "")   # CR Text Replace #2
    t = t.replace(".", "")                                               # CR Text Replace #8
    return os.path.join(path_location, f"{t}{ext}")                      # WAS Save Text File, padding 0

def expected(image_dir, file_name, ext=".txt"):
    return os.path.join(image_dir, os.path.splitext(file_name)[0] + ext)

# (image_dir, file_name, path_location, must_pass). must_pass=True = our project convention:
# Path_Location ends with "/", images are .png, file stems have no "." and no "png".
CASES = [
    ("/workspace/ComfyUI/output/CCC/hero/hero_DATASET", "hero_DATASET001.png", "/workspace/ComfyUI/output/CCC/hero/hero_DATASET", False),
    ("/workspace/ComfyUI/output/CCC/hero/hero_DATASET", "hero_DATASET001.png", "/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", True),
    ("/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", "hero_DATASET001.png", "/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", True),
    ("/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", "hero_DATASET001.jpg", "/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", False),
    ("/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", "hero.v2_001.png", "/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", False),
    ("/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", "pngirl_001.png", "/workspace/ComfyUI/output/CCC/hero/hero_DATASET/", False),
]

if __name__ == "__main__":
    fails = 0
    for image_dir, fn, loc, must in CASES:
        got, want = caption_path(image_dir, fn, loc), expected(image_dir, fn)
        ok = got == want
        fails += (must and not ok) or (not must and ok)
        label = ("PASS" if ok else "FAIL") + (" (convention)" if must else " (known-bad input)")
        print(f"{label}  dir={image_dir!r} path_location={loc!r} file={fn!r}\n      -> {got}" + ("" if ok else f"\n      expected {want}"))
    sys.exit(1 if fails else 0)
