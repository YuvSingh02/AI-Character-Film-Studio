#!/usr/bin/env python3
"""Phase 9A extended: the two style LoRAs, pinned to the HF commit seen on 2026-12-24, size + LFS sha256 checked
before download and the local sha256 after. Destination ComfyUI/models/loras/krea/style/. Prints P9A_LORAS_OK."""
import hashlib, os, shutil, sys
from pathlib import Path
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import HfApi, hf_hub_download
D = Path(sys.argv[1] if len(sys.argv) > 1 else "/workspace/acfs-env/ComfyUI/models/loras/krea/style")
L = [("reverentelusarca/elusarcas-krea2-smartphone-photography-lora", "de7c66a2f0", "krea-smartphone-photo-slider.safetensors", 28627768,
      "6468a57747ee8953036aedc28eba2034ad6355789151f4f85ef63260ed3fa2ce"),
     ("gokaygokay/Krea-2-Realism-LoRA", "32f0436ac1", "krea2_realism_lora.safetensors", 469288512,
      "6c38a7934c54a56e0f67753660a4500a094d6dce28a0ee4a0d1dc9f4975d32d2")]
api = HfApi(); D.mkdir(parents=True, exist_ok=True); bad = 0
for repo, rev, f, size, s in L:
    full = next(c.commit_id for c in api.list_repo_commits(repo) if c.commit_id.startswith(rev))
    x = api.get_paths_info(repo, [f], revision=full, expand=True)[0]; assert x.size == size and x.lfs.sha256 == s, f"{f} changed on HF"
    t = D / f
    if not (t.exists() and hashlib.sha256(t.read_bytes()).hexdigest() == s):
        shutil.copy(hf_hub_download(repo, f, revision=full, local_dir="/workspace/p9a_dl"), t)
    got = hashlib.sha256(t.read_bytes()).hexdigest(); ok = got == s; bad += not ok
    print("OK " if ok else "BAD", f, t.stat().st_size, got[:16], repo, full[:10])
print("P9A_LORAS_OK" if not bad else "P9A_LORAS_BAD"); sys.exit(bad)
