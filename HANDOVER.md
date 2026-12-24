# Afterglow — handover (24 Dec 2026, night)

Start here when picking the game up again (Sahil, or Claude Code). Deeper history: `docs/HANDOFF.md` (23 Dec) and `README.md` (every feature, flag and credit).

## What it is
- **Afterglow** (renamed from "Mumbai at dusk" on 24 Dec). A free-roam, multiplayer browser game in real South Mumbai: Marine Drive, Nariman Point, Churchgate, Wankhede. Three.js (r128 from CDN), city baked from OpenStreetMap.
- Live: https://marine-drive-omega.vercel.app (Vercel project `sahilscipl-9931/marine-drive`). Repo: `SahilSawant11/mumbai-city`.
- Go-live planned for the weekend of 26–27 Dec. Launch voice: a new indie game dev, introvert, private. Nothing salesy.

## Run, build, deploy
- Local: `python3 -m http.server 8765 --bind 127.0.0.1`, open `http://localhost:8765/marine-drive.html`.
- `marine-drive.html` is **generated**. Edit `blender/patch_*.py` and `blender/real_*.js`, then `./blender/md.sh`. Never hand-edit the HTML. `./blender/md_dist.sh` packs it into `dist/marine-drive`.
- Vercel: every push to `main` builds (`vercel.json` runs `md.sh` + `md_dist.sh`) and goes to production. Branches get preview links.
- Room server: Cloudflare Worker + Durable Object `mumbai-dusk-rooms` in `server/` (16 players a room, free plan). Deployed by hand: `cd server && npx wrangler deploy`. The page's `NET_URL` is at the top of `blender/real_net.js`.
- Blender work (models, outfit packs, textures) runs on Sahil's Mac (`/opt/homebrew/bin/blender`) and the results get committed. After `cars_build.py`, run `python3 blender/glb_lean.py split`.
- Useful address flags: `?fps` frame-rate counter, `?lite` phone build on a computer, `?solo` no multiplayer, `?admin` hidden menus, `?promo` trailer shots, `?room=name`, `?t=18.5`, `?zoom=300`. Creator look: `#creator=KEY`.

## Code layout
- `blender/md.sh` — the build order. Each `patch_*.py` adds one feature to the page; later ones run on top of earlier ones.
- `blender/real_*.js` — feature code put into the page:
  - world: `real_crowd` (NPCs), `real_walk`, `real_street`, `real_deco`, `real_roofs`, `real_infill`, `real_grounds`, `real_south`, `real_leaf`, `real_lux` (X1–X3 cars), `real_fire` (fireworks), `real_amb` (city sound)
  - player: `real_anim` (mocap blend), `real_moves` (fight/sit/hug poses), `real_rag` (ragdolls), `real_parkour`, `real_feel` (game feel), `real_drive` + `real_cabin` (driving, driver's seat), `real_physics`, `real_wings` + `real_afterglow` (creator wings)
  - online: `real_net` (multiplayer), `real_social` (chat, tags, profiles, sign-in), `real_voice` (proximity voice, peer-to-peer), `real_match`
  - UI: `real_store`, `real_carshop`, `real_fit` (outfits), `real_map` (minimap), `real_tut` (tutorial)
- `blender/*_build.py` — asset builders (cars, bodies, basics, Icarus/creator look). `assets/real/` — built models and textures.
- `server/worker.js` — rooms, chat filter, reports, voice signalling. `server/supabase.sql` — sign-in tables.
- `docs/store-plan.md` — store and payment code (switched off).

## On main now (checked in git, 24 Dec)
- PR 51: fewer room-server messages, idle players leave the room, pause menu rejoin.
- PR 52: store, everything free; payment code kept but switched off.
- PR 53 + 54: new look and the Afterglow name — Forza-style live-view landing, GTA-style panel-collage loading wall, Ghost-style words-only menu (right side on PC), Sodium colours.
- PR 55: game feel — quicker stops, trailing camera, landing dip and dust, smooth hit shake.
- PR 56: city sound (sea, traffic, softer horns, local train, crows, crowd; Web Audio, half volume by default) and a soft wind rush when flying fast.
- PR 57: traffic cars no longer vanish in view.
- PR 58: creator wings, the Afterglow look (replaces Icarus).
- PR 59: steady street-lamp reflections on the wet road.
- PR 60: Afterglow wings move with you.
- PR 61: lighter traffic, both directions equally busy.

## In progress tonight (merge to main when each is done, Sahil said so on 24 Dec)
- **E-key fighting**: one action key — E fights, gets in cars and lands; phone action button and stick driving. Branch `fight-on-e`, no PR yet (still being worked on).
- **Performance pass for every platform** (not pushed yet). Sahil tried it on a friend's Windows laptop and it was very slow. Goal: smooth on Windows, Mac, iPhone and Android, not just phones. Check with `?fps`. The earlier phone LITE path and `patch_opt.py` / `glb_lean.py` are the place to start.

## Waiting on Sahil's pick (option pages, side by side)
- Hero and heroine faces.
- Her fuller build and navy bikini.
- A minimalist premium outfit lineup.
- A deeper Marine Drive sea edge.
- A realistic Wankhede interior.

## Sahil's own steps
1. `cd server && npx wrangler deploy` so other players see the wings and the free store.
2. Move the game files to Cloudflare (right now the only Worker on the account is the room server).
3. Creator key, if not set yet: `cd server && npx wrangler secret put CREATOR_KEY`, deploy again. Never commit or print the key (`~/mumbai-creator-key.txt` on the Mac).

## Parked ideas
- Swingverse site ideas (on the look canvas, none picked).
- Cricket minigame — Sahil said no for now.
- An X account for the game — only an idea; he creates it, and every post needs his okay.

## Sahil's rules
- **Never add Claude as author or co-author in any commit.** No `Co-Authored-By` or Claude attribution lines. Commit under Sahil's name.
- **Show options side by side before any visual change.** He dislikes guesses.
- By default work goes on a branch with a PR, and into `main` only on his yes (tonight he said to merge each finished piece).
- Made-up names only for cars and outfits (X1, X2, X3); no real brands, badges or logos. Cars must look like real models, not code-made shapes.
- The comic look stays on.
- Terse replies, complete drop-in files, no over-engineering.
- Syntax-check every inline script of the built page before committing.
