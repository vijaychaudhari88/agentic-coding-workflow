---
description: "Update System (Plane A + B): Check upstream adopted mechanisms (zero-clone) or delta-update installed plugins"
---

Run Allrounder's **zero-clone two-plane update system**:
- **Plane A (Maintainer Upstream Watch):** Checks `skills/allrounder-workflow/upstream-sources.json` via `git ls-remote` + GitHub compare metadata, alerting **only** when upstream repos modify files tied to mechanisms we actually adopted.
- **Plane B (User Plugin Delta-Update):** Compares `skills/release-manifest.json` SHA-256 hashes and downloads only changed skill/command files without cloning the full research repository.

### Step-by-Step Instructions
1. **Plane A — Check Upstream Adopted Mechanisms (Monthly / On-Demand):**
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force
   ```
   Review `workflows/allrounder/UPSTREAM_DIGEST.md` for `UPDATE_WORTHWHILE` items, apply only worthwhile improvements to the listed `local_files`, run any repo check script if present, and then advance `last_seen_sha`:
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force --sync-seen
   ```
2. **Plane B — Delta-Update User Harness Plugins (No Repo Clone):**
   ```bash
   python3 skills/allrounder-setup/scripts/install-allrounder.py --update --target auto
   ```
   *(After editing skills locally, regenerate the manifest via `--build-manifest`.)*

### User Narration & Next Step
- Report how many upstream sources changed (`UPDATE_WORTHWHILE` vs `SKIP_UNRELATED`), which plugin files updated via SHA-256 verification, and **`Next ->`** run `/allrounder-p1` or `/allrounder` to verify your workspace with the updated skills.
