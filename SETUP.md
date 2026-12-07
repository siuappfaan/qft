# Qantas Fleet Tracker v0.3: deployment and diagnostics

## Why the earlier page showed no aircraft
The old GitHub Pages version tried `fetch('https://opensky-network.org/api/states/all')` directly in the browser. OpenSky's browser cross-origin access is not reliably supported and anonymous requests have limits. GitHub Pages is static and cannot proxy requests. The screenshot's 'Feed unavailable' means the fetch failed, not that no Qantas aircraft were flying. This is a likely diagnosis from the code and screenshot, not a verified network trace.

## What changed
- Compact, map-first interface; removed subtitle and nested scrolling.
- The app now explicitly reports 'Setup required' until an approved backend is configured. It does not fake positions.
- A separate `worker.js` example proxies OpenSky and exposes JSON with CORS for your GitHub Pages site. OpenSky may block cloud hosts, so the Worker may also fail. The 60-second refresh is conditional on successful API access.
- Aircraft type and registration require an authoritative fleet registry. QFA callsigns alone are not a verified Qantas mainline fleet.

## Upload to GitHub Pages
Upload `index.html`, `style.css`, `app.js`, `config.js` to the root of your existing GitHub Pages repository (replace old versions). The Leaflet map loads from unpkg.com.

## Enable live feed (requires approved hosting)
1. Obtain approval for an external server-side API connection, and confirm the data provider permits your use.
2. Deploy `worker.js` to an approved Cloudflare Workers account or adapt it to an approved server. Edit the `site` constant to match the **origin** of your GitHub Pages URL, e.g. `https://username.github.io` (no repository path).
3. Verify the Worker endpoint in a browser at `https://YOUR-WORKER.workers.dev/aircraft`. A successful result contains an `items` array. If you see HTTP 403/429/5xx or a warning, the provider/hosting needs attention.
4. Edit `config.js`: `window.FLEET_API_URL = 'https://YOUR-WORKER.workers.dev/aircraft';`
5. Upload the edited `config.js` and refresh your GitHub Pages site (Ctrl+F5).
6. If the API is blocked by corporate policy or OpenSky rejects cloud hosting, switch to an authorised server-side provider. Do not attempt to bypass restrictions.

**Note:** This Worker caches per isolate only, not a global cache. High traffic can exceed free API quotas. For real deployment use a centrally cached backend and API provider approved for commercial use. Do not expose API secrets in GitHub Pages files.

## Remaining limitations
No validated mainline-only filter, no aircraft type metadata from OpenSky, no complete route history, no stand mapping, no towing classification. Ground state is only the ADS-B provider's report.
