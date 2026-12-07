# Qantas Fleet Tracker: GitHub-only experimental version

This is a static GitHub Pages app with a scheduled GitHub Actions data job. No new accounts or local installations.

## Install in existing `siuappfaan/qft` repository
1. Extract ZIP. Upload `index.html`, `style.css`, `app.js`, `fetch_aircraft.py`, `data/aircraft.json`, and `.github/workflows/update-aircraft.yml` to the exact paths in your existing repository. GitHub web interface may require creating nested folders using 'Create new file' with the full path, or use GitHub's drag-and-drop upload if it preserves paths. Do not upload the outer ZIP folder.
2. In repository Settings > Actions > General, set Workflow permissions to 'Read and write permissions' if permitted. Save. If disabled by policy, ask an administrator.
3. In Actions, select 'Update aircraft positions' > Run workflow. Check logs.
4. In Settings > Pages, set 'Deploy from a branch', branch `main`, folder `/ (root)`. Open `https://siuappfaan.github.io/qft/`.
5. Inspect `data/aircraft.json` in the repository: if `updatedAt` is null, no successful feed retrieval has occurred.

## Critical limitations
- OpenSky may block GitHub Actions/cloud IP addresses, or rate-limit anonymous requests. **This is not guaranteed to work**; check the workflow logs. A failed job leaves last successful data intact with its old timestamp.
- GitHub Actions cron is best effort and can be delayed; 5 minutes is only the requested schedule, not a guarantee.
- QFA callsigns are NOT a verified Qantas mainline list, and aircraft type filtering will remain empty without a verified fleet database. No fake aircraft are generated.
- Ground status is from the feed, not an airport stand or tow identification. Tracks are sampled only while the page is open.
- GitHub Pages publication can lag workflow commits; the website reloads JSON every 60 seconds but new data arrives no faster than the scheduled job.
- Do not upload confidential company data, credentials or proprietary fleet records to a public repository. Check corporate IT rules for access and use.

### Fleet registration reference
Upload `fleet.json` to repository root. The Fleet register lists known registrations, types, MSN, effectivity, variable and line number independently of live positions. The OpenSky feed currently does not provide registrations, so callsigns are never used to guess an aircraft identity. Live map entries will be enriched only when the feed supplies an exact registration. Confirm that fleet reference data is approved for public GitHub publication before uploading.
