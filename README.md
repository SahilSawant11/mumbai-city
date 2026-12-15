# Mumbai at dusk

A free-roam browser game set in real, present-day Mumbai.

## Run it

    python3 -m http.server 8765 --bind 127.0.0.1

Then open http://localhost:8765/

- `index.html`: the present-day city
- `marine-lines.html`: real Marine Lines, current focus (built by `blender/patch_lines.py`)
- `block.html`: dense painted block test (Girgaon)
- `future.html`: the shelved 2090 version
- `blender/`: model, texture and page build scripts (they use absolute paths to `~/mumbai-city`)

Map data © OpenStreetMap contributors. Bandra's hills from NASA SRTM via Mapzen terrain tiles.
