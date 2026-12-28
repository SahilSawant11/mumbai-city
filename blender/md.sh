#!/bin/bash
# Rebuilds core-real.html and marine-drive.html
set -e; cd "$(dirname "$0")/.."; python3 blender/patch_real.py; python3 blender/patch_md.py; python3 blender/patch_day.py; python3 blender/patch_comicui.py; python3 blender/patch_life.py; python3 blender/patch_road.py; python3 blender/patch_deco.py; python3 blender/patch_waves.py; python3 blender/patch_moves.py; python3 blender/patch_getup.py; python3 blender/patch_anim.py; python3 blender/patch_sky.py; python3 blender/patch_hud.py; python3 blender/patch_voice.py; python3 blender/patch_speed.py; python3 blender/patch_flyfeel.py; python3 blender/patch_launch.py; python3 blender/patch_tut.py; python3 blender/patch_map.py; python3 blender/patch_style.py; python3 blender/patch_drive.py; python3 blender/patch_tetra.py; python3 blender/patch_walk.py; python3 blender/patch_cars.py; python3 blender/patch_earth.py; python3 blender/patch_lean.py; python3 blender/patch_parkour.py; python3 blender/patch_spawn.py
python3 blender/patch_opt.py; python3 blender/patch_fresh.py; python3 blender/patch_fire.py; python3 blender/patch_netlite.py; python3 blender/patch_newlook.py; python3 blender/patch_feel.py
python3 blender/patch_amb.py
python3 blender/patch_refl.py
python3 blender/patch_tiers.py
python3 blender/patch_act.py
python3 blender/patch_wankhede.py
python3 blender/patch_edge.py
python3 blender/patch_smooth.py
python3 blender/patch_tris.py
python3 blender/patch_retry.py
python3 blender/patch_shade.py
python3 blender/patch_peak.py
python3 blender/patch_geo.py
python3 blender/patch_phone.py
python3 blender/patch_weak.py
python3 blender/patch_low.py
python3 blender/patch_icon.py
python3 blender/patch_join.py
python3 blender/patch_switch.py
python3 blender/patch_credit.py
python3 blender/patch_spray.py
