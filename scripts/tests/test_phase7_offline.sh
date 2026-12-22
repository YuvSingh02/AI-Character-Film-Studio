#!/usr/bin/env bash
# OFFLINE end-to-end test of the Phase 7 tooling, no GPU, no ComfyUI, no network.
# Builds the 26 real working copies, fakes the editor results (synthetic 1920x1080 images + the exact API prompt
# derived from each working copy), then runs eval_sheets --offline, validate_bench, paired_sheets, score_bench,
# fetch_phase7_data (local mirror), the restore dry-run and shell syntax checks. Also proves validate_bench
# catches a wrong seed, a wrong LoRA and a changed prompt.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"; T=$(mktemp -d); C=$T/comfy; D=$T/bench; mkdir -p "$C/output" "$D"
echo "== syntax"; for f in "$REPO"/scripts/setup/restore_phase7.sh "$REPO"/scripts/eval/run_phase7_bench.sh; do bash -n "$f"; done
python3 -m py_compile "$REPO"/scripts/eval/*.py "$REPO"/scripts/setup/fetch_phase7_data.py "$REPO"/scripts/setup/restore_lora.py
echo "== restore dry-run"; REPO=$REPO bash "$REPO/scripts/setup/restore_phase7.sh" --dry-run
echo "== build working copies"
for pair in "b1 101" "b2 202"; do set -- $pair
  python3 "$REPO/scripts/eval/make_krea_eval_workflows.py" --repo "$REPO" --pass-name "$1" --steps 1000 --seed "$2" \
    --prompts-file configs/phase7_bench_prompts.json --out "$D/wf_$1" | tail -1
done
echo "== fake editor results"
python3 - "$REPO" "$C" "$D" <<'PY'
import json, sys, random
from pathlib import Path
from PIL import Image, ImageDraw
R, C, D = map(Path, sys.argv[1:])
def to_api(w):  # the fields the editor sends for these node types (widget order as in the UI)
    N = {n["id"]: n for n in w["nodes"]}; v = lambda i: N[i]["widgets_values"]
    return {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": v(1)[0], "weight_dtype": v(1)[1]}},
            "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": v(2)[0], "type": v(2)[1]}},
            "3": {"class_type": "VAELoader", "inputs": {"vae_name": v(3)[0]}},
            "4": {"class_type": "CLIPTextEncode", "inputs": {"text": v(4)[0]}},
            "6": {"class_type": "EmptyLatentImage", "inputs": {"width": v(6)[0], "height": v(6)[1], "batch_size": v(6)[2]}},
            "7": {"class_type": "KSampler", "inputs": dict(zip(["seed", "steps", "cfg", "sampler_name", "scheduler", "denoise"], [v(7)[0]] + v(7)[2:]))},
            "28": {"class_type": "LoraLoaderModelOnly", "inputs": {"lora_name": v(28)[0], "strength_model": v(28)[1]}},
            "29": {"class_type": "ImageAddNoise", "inputs": {"strength": v(29)[2]}}}
for pas in ("b1", "b2"):
    ev = D / pas; (ev / "sent").mkdir(parents=True)
    with open(ev / "results.jsonl", "w") as res:
        for it in json.load(open(D / f"wf_{pas}/plan.json")):
            w = json.load(open(it["file"])); api = to_api(w)
            (ev / "sent" / (Path(it["file"]).stem + ".json")).write_text(json.dumps(api))
            sub = str(Path(it["prefix"]).parent); fn = Path(it["prefix"]).name + "_00001_.png"
            (C / "output" / sub).mkdir(parents=True, exist_ok=True)
            im = Image.new("RGB", (1920, 1080), (random.randint(0, 255), 90, 140)); ImageDraw.Draw(im).ellipse((800, 300, 1100, 700), fill=(230, 190, 160))
            im.save(C / "output" / sub / fn)
            res.write(json.dumps({"file": it["file"], "step": 1000, "prompt_id": it["prompt_id"], "seed": it["seed"], "status": "success",
                                  "outputs": [{"filename": fn, "subfolder": sub, "type": "output"}],
                                  "lora_sent": api["28"]["inputs"]["lora_name"], "seed_sent": api["7"]["inputs"]["seed"]}) + "\n")
# fake Phase 6 baselines + master face
for pas in ("p1", "p2"):
    for pid in ["E01_angry","E02_sad","E03_fear","E04_disgust","L01_low_full","L02_worms_eye","R01_running","R02_jump","O01_suit","O02_winter","O03_gown","O04_swim","X_leak"]:
        for sub, fn in ((f"eval_krea2/{pas}/1000", f"{pid}_s101_00001_.png"), (f"eval_faces/{pas}", f"1000_{pid}_00001_.png")):
            (C / "output" / sub).mkdir(parents=True, exist_ok=True); Image.new("RGB", (640, 360), (60, 60, 60)).save(C / "output" / sub / fn)
Image.new("RGB", (300, 300), (200, 150, 120)).save(C / "output/eval_faces/p1/MASTER_00001_.png")
print("fake results ok")
PY
echo "== sheets (offline) + validation + paired"
for p in b1 b2; do python3 "$REPO/scripts/eval/eval_sheets.py" --pass-dir "$D/$p" --comfy "$C" --offline | tail -1; done
python3 "$REPO/scripts/eval/validate_bench.py" --repo "$REPO" --comfy "$C" --passes "$D/b1" "$D/b2" --out "$D/validation.json" | tail -1
python3 "$REPO/scripts/eval/paired_sheets.py" --comfy "$C" --repo "$REPO" --p7 "$D/b1" "$D/b2" \
  --p6-scores "$REPO/benchmarks/phase6-eval/p1_scores.json" "$REPO/benchmarks/phase6-eval/p2_scores.json" --out "$D/paired" | tail -1
ls "$D/paired" | wc -l
echo "== negative tests: validation must FAIL on a wrong seed, LoRA and prompt"
python3 - "$D" <<'PY'
import json, sys
from pathlib import Path
D = Path(sys.argv[1]); s = sorted((D / "b1/sent").glob("*.json"))
for f, mut in zip(s[:3], ("seed", "lora", "text")):
    j = json.load(open(f))
    if mut == "seed": j["7"]["inputs"]["seed"] = 999
    if mut == "lora": j["28"]["inputs"]["lora_name"] = "krea/Z3lv4F05_krea2_v1_000001500.safetensors"
    if mut == "text": j["4"]["inputs"]["text"] += " extra"
    f.write_text(json.dumps(j))
PY
if python3 "$REPO/scripts/eval/validate_bench.py" --repo "$REPO" --comfy "$C" --passes "$D/b1" "$D/b2" --out "$D/validation_neg.json" > "$D/neg.txt"; then
  echo "NEGATIVE TEST FAILED: validation passed corrupted jobs"; exit 1; fi
grep -c "^FAIL" "$D/neg.txt" | xargs echo "corrupted jobs caught:"
echo "== scoring (synthetic verdicts = Phase 6 baseline with 2 fixes) "
python3 - "$REPO" "$D" <<'PY'
import json, sys
from pathlib import Path
R, D = map(Path, sys.argv[1:]); b = json.load(open(R / "benchmarks/phase7-bench/phase6_baseline_1000.json"))
s = {"leak": {"s101": "PASS", "s202": "PASS"}, "images": {k: dict(v) for k, v in b["images"].items()}}
s["images"]["O03_gown_s101"]["prompt"] = "PASS"; s["images"]["O03_gown_s202"]["prompt"] = "PASS"
json.dump(s, open(D / "scores.json", "w"))
PY
python3 "$REPO/scripts/eval/score_bench.py" --scores "$D/scores.json" --baseline "$REPO/benchmarks/phase7-bench/phase6_baseline_1000.json" --out "$D/score" | tail -1
grep -q "Overall PASS: 17/24" "$D/score/scores_summary.md" && echo "score arithmetic ok (15 + 2 fixes = 17)"
echo "== fetch_phase7_data against a local mirror"
python3 - "$C" "$T/mirror" "$REPO" <<'PY'
import hashlib, json, shutil, sys
from pathlib import Path
C, M, R = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); man = {}
def add(src, rel):
    t = M / rel; t.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, t)
    man[rel] = {"sha256": hashlib.sha256(t.read_bytes()).hexdigest(), "bytes": t.stat().st_size}
for p in sorted((C / "output").rglob("*.png")):
    rel = p.relative_to(C / "output").as_posix()
    if rel.startswith(("eval_krea2/p", "eval_faces/p")): add(p, "comfyui/output/" + rel)
add(C / "output/eval_faces/p1/MASTER_00001_.png", "repo_untracked/character/approved/master_F05_s2603051.png")
add(C / "output/eval_faces/p1/MASTER_00001_.png", "comfyui/output/other/not_needed.png")
(M / "MANIFEST.sha256.json").write_text(json.dumps(man))
PY
python3 "$REPO/scripts/setup/fetch_phase7_data.py" --repo "$T/repo" --comfy "$T/comfy2" --mirror "$T/mirror" | tail -1
[ ! -e "$T/comfy2/output/other/not_needed.png" ] && echo "minimal: unneeded file not fetched"
echo "ALL_OFFLINE_TESTS_PASSED (workdir $T)"
