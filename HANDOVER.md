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
  - player: `real_anim` (mocap blend), `real_moves` (fight/sit/hug poses), `real_rag` (ragdolls), `real_parkour`, `real_feel` (game feel), `real_act` (E / phone action button, stick driving), `real_drive` + `real_cabin` (driving, driver's seat), `real_physics`, `real_wings` + `real_afterglow` (creator wings)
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
- PR 62: graphics tiers for every platform and one 60 fps governor (details below).
- PR 63: one action key. E taps punch (jab, cross, hook), hold kicks; next to a car, train or ferry it gets you in, inside it gets you out, flying it lands. F still gets in; R, T and the click no longer fight; X sits, H hugs. Phones: one round action button bottom right that says what it will do (Hit, Drive, Board, Out, Land); screen taps no longer fight; cars drive with the same floating stick (up go, down brake/reverse, sideways steer) plus Drift and View. `blender/real_act.js` + `patch_act.py`, last step of `md.sh`.
- Wankhede inside (Sahil picked option B, "Match night"): match nights 6:30 to 11 pm on the game clock. Stands fill from 5 pm; striped grass, crowd in real kit colours, seats in blue, green and grey, LED boards with made-up sponsors, live score on both big screens (made-up teams), LED floodlight glare, faint beams (half on phones, none on low), crowd roar near the ground. Other times: covers on, empty stands, no players, dark boards. `blender/real_wankhede.js` + `patch_wankhede.py` (last in `md.sh`), colours in `blender/wankhede.py`. Options page with before/after frames: https://claude.ai/artifact/M6jtGL6Zxub9wQhdYHr1K3. Not done: ground staff on empty days, stumps still show through the covers.
- Marine Drive sea edge (Sahil picked option C, `blender/patch_edge.py`, runs last in `md.sh`): the city ground used to run about 4 m out past the sea wall and cover the tetrapods; the land map is now cut at the wall line, so the ground ends under the seat and the whole tetrapod pile shows below it. Calmer foam along the wall (faded out near Chowpatty and Nariman Point). Tide clock moved: high at 1 am and 1 pm, low at 7 am and 7 pm, so dusk is low tide. Players' walkable ground still follows the old map there (a vault over the seat lands on the tetrapods). Options A and B, lowering the water along the wall itself, are on the options page if a deeper drop is wanted later.

## In progress
Nothing open on GitHub as of 24 Dec, 10:50 PM IST. Everything from tonight (PRs 51–63) is on main. Neither PR 62 nor 63 has been tried on a real device yet: check `?fps` and the phone controls on the Windows laptop, a Mac, an iPhone and an Android.

## Speed and quality tiers (24 Dec, `blender/patch_tiers.py`, runs last in `md.sh`)
- Why it was slow on the Windows laptop: every computer got the full build at up to 2x pixels whatever its GPU, the slow-down fallback only shrank the 3D picture (the heavy last screen pass with outlines, reflections, corner shading, mist and glow stayed full size), and laptops with two GPUs ran the game on the weak one.
- Tier picked at start from the GPU name: 0 low (software rendering), 1 medium (Intel HD/UHD, Iris Plus, Radeon Vega APUs: the light phone build), 2 high (Iris Xe, Arc, Apple M base, Radeon 680M/780M, GeForce MX: full build, pixel cap 1.5, was 1.75 until 26 Dec: Sahil picked it from side-by-side shots, 79 to 93 fps on an M4), 3 ultra (discrete GeForce/Radeon, Apple M Pro/Max: full build, cap 2). Phones keep the light build; weak phones low.
- Computers ask for the fast GPU (`powerPreference: high-performance`).
- One governor for every tier aims at 60 fps: steps the whole frame's resolution down, then cheaper corner shading and reflections, then more resolution, then the glow; when the processor is the limit it thins crowd and traffic first. It tries a step back up when frames hold at 60, undoes it if stutter returns and waits twice as long before trying again. If a computer can't keep up at the bottom of its tier, the next visit starts one tier lower (stored on the device, Auto only).
- Fixed 26 Dec: standing still for 8 s caps the game at 30 fps on purpose, and the governor took that for a slow computer. On every tier below Ultra it fell to the bottom step (47% resolution, no glow) within 20 s and saved a lower tier for the next visit. It now ignores idle time, and tiers saved before the fix are forgotten (`agQauto2`).
- Pause menu: Graphics (Auto, Low, Medium, High, Ultra), remembered on the device, applies on the next start.
- All shaders compile under the loading screen (no first-sight stalls on Windows).
- Tiers below ultra skip frames over ~95 fps on 120/144 Hz screens (less heat).
- Flags: `?q=0..3` forces a tier, `?low`, `?lite` (medium), `?high` (ultra). `?fps` shows tier, step, resolution, glow and crowd share.
- Not measured on a real GPU yet (the cloud machine has none): check `?fps` on the Windows laptop, a Mac, an iPhone and an Android.

## Loading screen: one painting (28 Dec, `blender/patch_newlook.py`)
- The picture wall is gone. One full-screen view of the Necklace, shot in the game, goes from golden hour to blue hour to night as the city loads, with a thin progress line. The first 60% of the line counts files, the rest is timed.
- Pictures: `assets/look/load-0..2.webp` (2560x1440) and `-phone.webp` (1080x2160). `s0.jpg` stays: it is the link preview picture.

## Smooth loading and lighter frames (25 Dec, `blender/patch_smooth.py`, runs last in `md.sh`)
Measured in Chrome on an Apple M4, with the processor slowed 4x to stand in for a phone or an ordinary laptop. Same picture before and after.
- Longest freeze while loading: 7.9 s to 1.8 s (phone build), 9.5 s to 1.9 s (full build). Total loading time is about the same on a repeat visit, and about 2.5 s shorter on a first one (M4: 9.6 s to about 7 s): shaders now compile side by side.
- Every shader, picture and material is used once under the loading screen, so pressing Play no longer hitches (151 ms to 18 ms on the M4) and the automatic quality no longer drops because of loading.
- three.js r128 is served from `assets/lib/three-r128-fast.js` (made by `blender/three_fast.py`) with one fix: instanced batches kept rebuilding their vertex layout, 3,300 calls a frame, now about 700.
- Leaves: one ground look-up each per frame instead of up to four (eight on slow devices).
- Bugs fixed on the way: a possible crash on the first frame (a seated group with no speaker), a hero mesh the browser refused to draw into the shadow map every frame, and the sea-wall crows, which were never drawn on any device.
- Not tried on a real phone or a Windows laptop yet: open the page with `?fps`.

## Triangles (26 Dec, `blender/patch_tris.py`, runs last in `md.sh`)
- The whole sea wall's tetrapods were drawn every frame, seen or not, in the picture and again in the near shadow map. Chunks out of view are now skipped. Same picture.
- Roof start at noon, tier 2: 7.6 to 5.8 million triangles a frame. On an M4 the frame time did not change measurably; weaker graphics chips not measured.
- Where the frame goes (M4, frame cap off, noon, 1440x900 window): about 18 ms at 2x pixels, 14 at 1.5x, 10.5 at 1x. Nearly all of it is drawing the city; the after-effects are about 1.3 ms. No single material stands out, and drawing front to back did not help. The next real gain is fewer pixels or cheaper surface shaders.
- When comparing runs, fix the clock (`?t=12`): the near shadow pass is off at night, which changes everything.

## Dropped downloads (26 Dec, `blender/patch_retry.py`, runs last in `md.sh`)
- One failed file used to leave the loading screen spinning for good. Every file is now tried up to five times (7.5 s of waits in all), pictures too; if it still fails, the loading wall says "Could not download the city. Check your connection, then reload the page."
- Tested with a server that drops connections: every file dropped four times still loads (18 s), one dead file shows the message, one dead texture does not stop the game.

## Surface shaders (26 Dec, `blender/patch_shade.py`, runs last in `md.sh`)
- Walls, sea, road, far city and landmarks skip work whose result is multiplied by zero. Same picture: a frozen frame drawn both ways matched on every pixel (roof, looking left, street; noon and night on High, noon and 7 pm on Medium, noon on Low).
- Worth about 1% of the city's draw time on an M4. Weaker graphics chips not measured.
- Where the city's draw time goes at the 1.5x cap (M4, 6 pm, roof): 9 ms, of which about 6 is the same at any resolution (geometry and setup). Flat grey surfaces would only save 3.4 ms, so shaders are not the next target. Geometry is, street view: walls 1.1 ms, trees 0.6, cars 0.5, tetrapods 0.4.

## Sea stripes on phones, sub-pixel squares (26 Dec, `blender/patch_peak.py`, runs last in `md.sh`)
- Horizontal stripes on the sea on Android: the shaders' noise used `fract(sin(x)*43758.5)` with x in the hundreds of thousands out on the water, and many phone GPUs compute sin() of big numbers roughly, so rows of noise repeat. Now a sin-free hash (Hoskins hash12), a little cheaper too. Same kind of noise; the exact random pattern differs.
- The far sea was one 120 km quad (two triangles); now a 40 x 40 grid so its world position interpolates cleanly on phones.
- Map squares of repeated things are skipped when their biggest piece would be under 2 px tall at the current resolution.
- The big sun shadow map (whole city from the sun) was redrawn in one frame every ~1.5 s, on each small sun move and every 20 m: a regular stutter on slower devices. It is now drawn over 4 frames into a spare map, heaviest pieces spread evenly, and swapped in when complete (`FAR` in the page). Same shadows, up to 4 frames later.
- Not seen on a real Android yet: check the sea at dusk and with `?fps`.

## City tiles, sea ink, stars (26 Dec, `blender/patch_geo.py`, runs last in `md.sh`)
- Sahil's Android (Mali-G68, 26 Dec, live main after PR 72): 28 fps, 5.1 M triangles, 445 draws, script 19.5 ms, already at the lowest resolution step, so triangles and the processor were the limit, not pixels. (It showed tier 2 because Graphics was set to High in the pause menu; phones still get the light build.)
- Big single meshes (all buildings in one mesh, Art Deco kit, roads, landmark blocks) were drawn whole in the picture and in both shadow maps. Each is now cut into ~24 map tiles sharing the vertex data, and only tiles in view are drawn. Tested on a city-sized mesh: every triangle in exactly one tile, a ground-level view draws ~56% of it, the near shadow map 4 tiles of 28. If the parent's geometry is replaced the tiles are dropped and it draws whole again. `?whole` turns tiles off.
- Sea lines: the comic ink (found from depth) outlined the creases between rows of the near wave patch, whose rows get metres wide at its edge (72 rows on phones). The sea now opts out of ink (alpha 2 in the HDR picture). Needs the half-float picture, which Chrome on recent phones has.
- Stars (reflected in the sea at night) now use a sin-free hash.
- Automatic quality thins crowd and traffic sooner when the processor is the limit (script over half the frame and over 12 ms).

## Phone triangle budget, sea crests (26 Dec, `blender/patch_phone.py`, runs last in `md.sh`; phones / light build only)
- Second Android (Adreno 618): 8 to 18 fps, 3 to 5.7 M triangles. The city was built in Node with three.js (harness kept outside the repo) to count triangles per object from a phone at street level. Picture only, before shadows: promenade 4.20 M to 3.35 M, Nariman Point 3.49 M to 2.12 M, Churchgate 4.10 M to 3.36 M; draws up by 16 to 36 (smaller map squares).
- What looks different on phones: detailed rain and gulmohar trees to 140 m (was 230), denser ones to 45 m (was 70), never the 99,000-triangle closest version; round tree tops 80 triangles (was 180) and their far shape from 200 m. Far parked cars, scooters, bikes, carts and benches to just over half the distance, half as many. Pigeons and crows simpler unless one is within ~11 m. Median hedges to 80 m (was 130), leafy close up to 18 m. Small repeated things in 600 m map squares.
- Sea crests: softer swell shading on phones that fades sooner; on every device the sea gets a third of the comic colour banding.
- Computers keep everything as before (apart from the sea banding).

## Close-up detail only close by, less per-frame busywork (26 Dec, `blender/patch_weak.py`, runs last in `md.sh`; light build only)
- The light build is every phone plus computers on the low tiers (`LITE=TOUCH||QT<2`). High-tier computers are unchanged.
- Full-detail versions only close by: Marine Drive building fronts within 55-62 m (was 95-105), traffic 20 m (38), parked and Marine Drive cars 18-22 m (34-45), scooters/bikes/carts/benches 15 m (26), stalls and props 28 m (48), promenade palms 30 m (70), denser trees 22 m (45).
- Promenade hedges: coarser leafy box, 400 leaf tufts (was 900), plain hedge from 40 m. Tetrapods: plain from 60 m with four-sided legs, and out of both shadow maps (the LOD wrapper had made them cast).
- Small repeated boxes (AC units, window boxes, slabs) are cut into map squares on the light build too (threshold 40k triangles a batch, was 100k): 426 squares from 8 batches.
- Wind physics: 120 leaves (340), 10 footballs (26), 200 dust specks (420); a leaf re-reads the ground after moving 25 cm, a pigeon after 30 cm.
- Measured in the Node harness (phone, 5 pm): main picture 3.52M to 3.08M triangles on the promenade, 2.26M to 1.93M at Nariman Point, 3.43M to 2.85M at Churchgate; close-up shadow pass 1.10M to 0.74M; game script per frame 6.3 to 3.2 ms (desktop CPU, rendering stubbed).
- Harness tip: pass the time as `QS='?t=17'` (with the `?`), or shadows switch off when the fast day cycle reaches night.

## Weak Intel graphics, nights (27 Dec, `blender/patch_low.py`, runs last in `md.sh`)
- Sahil's friend's laptop, Intel UHD 630 / Direct3D 11: 11 fps, 88 ms frame (script 19 ms), 1152x648 at scale 0.60, 3.58M triangles, night, camera among leaves. Graphics-bound, mostly per pixel.
- Intel HD / UHD graphics (not UHD 7xx, Iris, Arc) start on Low (tier 0) instead of Medium; the learnt-tier fallback already did this on a second visit.
- Resolution floors at the bottom of a tier: Low 42% (was 50%), Medium 50% (was 60%). Phones keep 75%.
- Night (uNight >= .85): shadow maps were already not redrawn, but every pixel still read the stale ones. Now both shadow matrices point far away for the night (shF and softS return 1 without reading), and dusk forces a fresh far map (`post.nt`, `sunMoved`). All devices.
- Light build: close-up shadow PCF 3x3 (9 reads, was 4x4 = 16).

## Waiting on Sahil's pick (option pages, side by side)
- Hero and heroine faces.
- Her fuller build and navy bikini.
- A minimalist premium outfit lineup.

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
