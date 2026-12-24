# Afterglow (repo: mumbai-city)

Free-roam multiplayer browser game in real South Mumbai at dusk (Three.js r128, city from OpenStreetMap). Renamed from "Mumbai at dusk" on 24 Dec 2026. Live: https://marine-drive-omega.vercel.app

**Read `HANDOVER.md` first** for where everything stands: what's on main, what's open, what waits on Sahil. `README.md` documents every feature, flag and credit; `docs/HANDOFF.md` is the 23 Dec history.

## Rules (Sahil's, always)
- Never add Claude as author or co-author in any commit: no `Co-Authored-By`, no Claude attribution lines. Commit as Sahil.
- Show visual options side by side before any visual change. No guessing on looks.
- Work on a branch with a PR; merge to `main` only on Sahil's yes. Every push to `main` goes straight to production.
- Never commit or print the creator key.
- Made-up names only for cars and outfits (X1, X2, X3); no real brands, badges or logos.
- Terse replies, complete drop-in files, no over-engineering.

## Build
- `marine-drive.html` is generated: edit `blender/patch_*.py` and `blender/real_*.js`, then run `./blender/md.sh` (build order lives there). Never hand-edit the HTML.
- `./blender/md_dist.sh` packs `dist/marine-drive` (what Vercel serves; `vercel.json` runs both scripts).
- Local: `python3 -m http.server 8765 --bind 127.0.0.1`, open `/marine-drive.html`. `?fps` shows the frame rate, `?q=0..3` forces a graphics tier (`?lite` the phone build), `?solo` turns multiplayer off.
- Room server: `server/` (Cloudflare Worker `mumbai-dusk-rooms`), deployed by hand with `cd server && npx wrangler deploy`.
- Syntax-check every inline script of the built page before committing.
