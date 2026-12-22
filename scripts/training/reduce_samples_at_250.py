#!/usr/bin/env python3
"""Owner change 2026-12-22: cut preview prompts 7 -> 3 WITHOUT losing training progress.

AI Toolkit saves (LoRA + optimizer.pt) BEFORE sampling at a save step, and on restart resumes from
the latest checkpoint (step from metadata, optimizer state reloaded; no baseline samples when step > 1).
So: wait until step 250 is saved and the optimizer is written, stop the job through the UI API,
update only `sample.samples` in the job config, then restart the same job. Nothing else changes.
Prints RESUMED_OK or STOPPED_NO_CHANGE.
"""
import json, os, sys, time, urllib.request
from safetensors import safe_open

BASE = "http://127.0.0.1:8675"; JOB = sys.argv[1]; EV = sys.argv[2]
OUT = "/workspace/acfs-env/ai-toolkit/output/Z3lv4F05_krea2_v1"
CKPT = f"{OUT}/Z3lv4F05_krea2_v1_000000250.safetensors"
KEEP = [  # unchanged texts from configs/phase6_krea2_lora.yaml (#1, #2, #5)
    "Z3lv4F05, front view, neutral expression, white t-shirt, plain white studio background",
    "Z3lv4F05, close-up portrait, angry expression, frowning, plain gray background",
    "Z3lv4F05 running on a beach, gray tracksuit, full body, morning light",
]
H = {"Authorization": "Bearer " + os.environ["AI_TOOLKIT_AUTH"], "Content-Type": "application/json"}
log = open(f"{EV}/reduce_samples.log", "a")


def say(*m):
    s = time.strftime("%H:%M:%S ") + " ".join(map(str, m)); print(s, flush=True); log.write(s + "\n"); log.flush()


def call(path, body=None):
    r = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                               headers=H, method="GET" if body is None else "POST")
    return json.loads(urllib.request.urlopen(r, timeout=120).read())


def logtail():
    with open(f"{OUT}/log.txt", "rb") as f:
        f.seek(max(0, os.path.getsize(f"{OUT}/log.txt") - 200000)); return f.read().decode("utf8", "ignore")


# 1) wait for the step-250 save, then for the optimizer write that follows it
while not os.path.exists(CKPT):
    time.sleep(10)
t_ck = os.path.getmtime(CKPT)
while not (os.path.exists(f"{OUT}/optimizer.pt") and os.path.getmtime(f"{OUT}/optimizer.pt") >= t_ck
           and "Saved optimizer" in logtail().split("Saved checkpoint to " + CKPT)[-1]):
    time.sleep(5)
time.sleep(10)  # let the file handles close
with safe_open(CKPT, "pt") as f:
    meta = f.metadata() or {}
step = json.loads(meta.get("training_info", "{}")).get("step") if meta.get("training_info") else None
say("step-250 checkpoint + optimizer saved; metadata step =", step)
if step != 250:
    say("STOPPED_NO_CHANGE: metadata step is not 250, leaving the job running unchanged"); sys.exit(1)

# 2) stop gracefully (during the step-250 previews, after the save)
call(f"/api/jobs/{JOB}/stop")
for _ in range(120):
    if call(f"/api/jobs?id={JOB}")["status"] in ("stopped", "error", "completed"):
        break
    time.sleep(5)
job = call(f"/api/jobs?id={JOB}"); say("job status after stop:", job["status"])

# 3) change only the sample prompts, same job id/name
cfg = json.loads(job["job_config"])
before = json.dumps(cfg, sort_keys=True)
cfg["config"]["process"][0]["sample"]["samples"] = [{"prompt": p} for p in KEEP]
call("/api/jobs", {"id": JOB, "name": job["name"], "gpu_ids": job["gpu_ids"], "job_config": cfg})
json.dump({"before_samples": json.loads(before)["config"]["process"][0]["sample"]["samples"],
           "after_samples": cfg["config"]["process"][0]["sample"]["samples"]}, open(f"{EV}/samples_change.json", "w"), indent=1)

# 4) restart and confirm it resumed from 250
call(f"/api/queue/{job['gpu_ids']}/start"); call(f"/api/jobs/{JOB}/start")
resumed = False
for _ in range(180):
    time.sleep(10)
    t = logtail()
    if any(f" {n}/3000" in t for n in range(251, 300)):
        resumed = True; break
say("resume log check:", "found steps >250" if resumed else "no step >250 yet")
say("RESUMED_OK" if resumed else "RESUME_UNCONFIRMED")
