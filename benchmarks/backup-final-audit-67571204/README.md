# Final backup audit — instance 67571204 (RTX 6000 Ada 48 GB, Phases 8A + 8B)

1. **Backup:** `scripts/backup/backup_instance.py --prefix backup/instance-67571204-final`.
   - **Contents:** 460 files, 1.16 GB: ComfyUI output/input/user, every untracked repo file, workspace logs plus `instance-evidence/phase8/` (run logs, helper scripts, 7D reference copies), and an environment snapshot.
   - **Verification:** a SHA-256 manifest was built before upload; the whole prefix was then re-downloaded and re-hashed. Result: **BACKUP_VERIFIED** (0 missing, 0 mismatched).
2. **Late files:** created by the restore validation after the backup (7 editor screenshots and the restore logs). Uploaded to `…/late/`; **HF_OK 34 verified, 0 bad**.
3. **Restore validation:**
   - `restore_phase8b_full.sh --check` → **RESTORE_PHASE8B_FULL_OK**. All pins and model sha256 match; all 33 Phase 8B data files are on HF with matching LFS sha256; the 33 rebuilt working copies are byte-identical to GitHub; the 7 video start images are sha-identical.
   - A **fresh GitHub clone** plus `fetch_phase8b_data.py` into an empty folder: 29 files downloaded, 33/33 sha-verified (**P8B_DATA_OK**).
4. **Content audit:** `scripts/backup/audit_instance.py` compared every file under the ComfyUI output, models, loras, the repo's benchmarks, character and datasets folders, and instance-evidence (85.49 GB) against the private HF tree by sha256 or git blob.
   - Result: **597 on HF by content, 170 clean on GitHub, 9 official public models, 0 derived, 0 missing → AUDIT_OK.**
   - The 9 official files are re-downloadable with pinned sha256 (`configs/phase8a_models.json`, `restore_phase8b.sh`): WAN 2.2 I2V high/low FP16, umt5 fp8, wan_2.1_vae, lightx2v I2V rank32, Instareal ×2, Krea 2 Turbo FP8, Qwen3-VL-4B FP8.

**Not audited, by design** (all are copies of backed-up or public files):
- `/workspace/restore_test` (the fresh-clone test);
- `/workspace/box_preserve` (pre-pull copies, included in the backup);
- the `p8_src` / `p8b_refs` / `*_dl` download folders;
- the template ComfyUI in `/workspace/ComfyUI`;
- venvs (rebuilt from pins).

**Verdict: nothing important exists only on this instance. Safe to destroy.**
