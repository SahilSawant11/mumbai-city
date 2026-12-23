# Handoff: Mumbai at dusk (state at 23 Dec 2026)

For picking the work up in a new session (Claude Duet or Claude Code). Read this first.

## The project
- Live: https://marine-drive-omega.vercel.app (Vercel project sahilscipl-9931/marine-drive).
- Repo: github.com/SahilSawant11/mumbai-city. Every push to `main` builds (vercel.json runs `blender/md.sh` + `blender/md_dist.sh`) and goes to production.
- `marine-drive.html` is generated: edit `blender/patch_*.py` and `blender/real_*.js`, run `./blender/md.sh`, never hand-edit the HTML.
- Anything that needs Blender (models, textures, outfit packs) runs on Sahil's Mac (`/opt/homebrew/bin/blender`) and gets committed.
- Room server (Cloudflare, `mumbai-dusk-rooms`) is deployed by hand: `cd server && npx wrangler deploy`.

## Rules (Sahil's)
- Nothing merges to `main` without Sahil's explicit yes. Branch, PR, Vercel preview, then ask.
- Terse replies; complete drop-in files; show visual options side by side.
- Never commit or print the creator key (`~/mumbai-creator-key.txt` on the Mac). Unlock in game with `#creator=KEY`.
- Car names: minimal (X1, X2, X3), no desi names. Cars must look like real models (Porsche / Rolls / G-Wagon feel), not code-made shapes.
- The comic look stays on always.

## Go-live: weekend of 26–27 Dec 2026
1. Done: parkour, inside-car view, female hero + outfits, men's outfits, new cars.
2. Optimisation pass: done on branch `optimise-pass` (`blender/patch_opt.py`, `blender/glb_lean.py`); merge when Sahil says yes.
3. Creator character redesign: Sahil dislikes the PR 40 hero suit. Get his reference pictures first.
4. Sahil's own steps: sign-in switches, Razorpay keys (RZP_KEY_ID, RZP_KEY_SECRET, RZP_WEBHOOK_SECRET, SB_SERVICE_KEY; see docs/store-plan.md), prices, business details for legal pages, iPhone and Android checks.
5. Go live.

## What shipped (all merged and live)
- **PR 41, cars:** `blender/cars_build.py` converts three free vinish.dev models (CC BY 4.0, credited in README) into `assets/real/cars/cars.glb`: X1 coupe (key `Vayu`), X2 limo (`Shahi`), X3 4x4 (`Sahyadri`). Right-hand drive, palette-shaded so traffic colours and dents work. Inside view: V key or View button (`real_drive.js`). Model sources: https://models.vinish.dev/realistic-cars/{rear-engine-sports-coupe,luxury-limousine,boxy-off-roader}.glb
- **PR 42, female hero:** `blender/bodies_build.py` builds outfit packs from Rocketbox people (MIT) into `assets/real/bodies/<id>/`. Six free "Her:" outfits (face: Female_Adult_12).
- **PR 43:**
  - Parkour: `blender/real_parkour.js` + `blender/patch_parkour.py` (run last in md.sh); poses are move codes 13–19 in `blender/real_moves.js`. Vault (under 1.25 m), ledge grab/climb (top 0.75–3.4 m up), wall run on building walls with jump to kick off (phones: flick up), landing roll from big drops.
  - Seven free "Him:" outfits (hero's own face, Male_Adult_17).
  - Cars renamed X1/X2/X3; smoother paint (detail kept on the outside, cabin cut harder).
  - Comic look forced on (switch hidden) in `blender/patch_md.py`.

## Known rough edges
- After `cars_build.py`, run `python3 blender/glb_lean.py split`: the page loads the split files, not `cars.glb`.
- A roll can switch straight into a vault if a low obstacle is right where you land.
- Wall run works only on building walls.
- Tall walls still use the old superhero climb.
- The "terracotta things need depth" item is waiting on Sahil's screenshot.

## Testing
- Local server on `localhost:8765` serving the repo, then:
  `PG=marine-drive.html node --experimental-websocket blender/core_shot.mjs <outdir> name "js" ...` (the JS runs in page scope; helpers `go()`, `stepWalk()`, `carLines`).
- Midday light in tests: `TM.m='s';TM.h=12;dayTick(true)`.
- Syntax check every inline script of the built page before committing.
