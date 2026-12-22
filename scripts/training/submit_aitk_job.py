#!/usr/bin/env python3
"""Create and start the training job through the AI Toolkit UI's own API (the same calls the
UI's "Create Job" / "Start" buttons make: POST /api/jobs, GET /api/queue/<gpu>/start,
GET /api/jobs/<id>/start). Token from AI_TOOLKIT_AUTH (never printed).
After start, compares the .job_config.json the UI worker wrote against the YAML."""
import argparse, json, os, time, urllib.request
import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True)
ap.add_argument("--base", default="http://127.0.0.1:8675")
ap.add_argument("--gpu", default="0")
ap.add_argument("--out", required=True)
ap.add_argument("--toolkit", default="/workspace/acfs-env/ai-toolkit")
a = ap.parse_args()
H = {"Authorization": "Bearer " + os.environ["AI_TOOLKIT_AUTH"], "Content-Type": "application/json"}


def call(path, body=None):
    req = urllib.request.Request(a.base + path, data=None if body is None else json.dumps(body).encode(),
                                 headers=H, method="GET" if body is None else "POST")
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


cfg = yaml.safe_load(open(a.config))
name = cfg["config"]["name"]
os.makedirs(a.out, exist_ok=True)
job = call("/api/jobs", {"name": name, "gpu_ids": a.gpu, "job_config": cfg})
json.dump(job, open(f"{a.out}/job_created.json", "w"), indent=1)
call(f"/api/queue/{a.gpu}/start")
call(f"/api/jobs/{job['id']}/start")
print("JOB_STARTED", job["id"], name, flush=True)
p = f"{a.toolkit}/output/{name}/.job_config.json"
for _ in range(60):
    if os.path.exists(p):
        break
    time.sleep(5)
written = json.load(open(p))
pw = written["config"]["process"][0]; pc = cfg["config"]["process"][0]
diff = sorted(k for k in set(pw) | set(pc) if pw.get(k) != pc.get(k))
json.dump({"differing_process_keys": diff}, open(f"{a.out}/config_diff.json", "w"), indent=1)
print("CONFIG_DIFF", diff)  # expected: ['sqlite_db_path'] only (set by the UI worker)
