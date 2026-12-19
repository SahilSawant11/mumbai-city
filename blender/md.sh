#!/bin/bash
# Rebuilds core-real.html and marine-drive.html
set -e; cd "$(dirname "$0")/.."; python3 blender/patch_real.py; python3 blender/patch_md.py; python3 blender/patch_day.py; python3 blender/patch_comicui.py; python3 blender/patch_life.py; python3 blender/patch_road.py; python3 blender/patch_deco.py; python3 blender/patch_waves.py; python3 blender/patch_moves.py; python3 blender/patch_sky.py; python3 blender/patch_hud.py; python3 blender/patch_voice.py; python3 blender/patch_speed.py; python3 blender/patch_flyfeel.py; python3 blender/patch_launch.py; python3 blender/patch_tut.py
