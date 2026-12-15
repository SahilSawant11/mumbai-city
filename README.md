# Mumbai at dusk

A free-roam browser game set in real, present-day Mumbai.

## Run it

    python3 -m http.server 8765 --bind 127.0.0.1

Then open http://localhost:8765/

- `index.html`: the present-day city
- `core.html`: **current focus**, South Mumbai core only, starting with Nariman Point. Build: `blender -b --factory-startup -P blender/landmarks_np.py`, then `python3 blender/patch_core.py` (after `patch_lines.py`). People: `blender/people.py` (crowd) and `blender/hero_core.py` (hero), both using `blender/human.py`, then `blender/glb2json.py` into `models/people-core.gltf.json` and `models/hero-core.gltf.json`; the walk cycle is `blender/walk.js`. Real shops: `data/shops-core.json`, from OpenStreetMap
- `marine-lines.html`: wider city with the Marine Lines pass (built by `blender/patch_lines.py`)
- `block.html`: dense painted block test (Girgaon)
- `future.html`: the shelved 2090 version
- `blender/`: model, texture and page build scripts (they use absolute paths to `~/mumbai-city`)

Map data © OpenStreetMap contributors. People and hero in `core.html` are dressed versions of Blender Studio's Human Base Meshes (CC0), kept as plain mesh data in `blender/src/`. Bandra's hills from NASA SRTM via Mapzen terrain tiles.
