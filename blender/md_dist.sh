#!/bin/bash
# Packs everything marine-drive.html needs, and nothing else, into dist/marine-drive
set -e; cd "$(dirname "$0")/.."; D=dist/marine-drive; rm -rf "$D"; mkdir -p $D/{data,models,assets/{md,real/people,real/veh}}
mkdir -p $D/textures $D/assets/sky $D/assets/earth $D/assets/look; cp assets/sky/* $D/assets/sky/; cp assets/look/* $D/assets/look/; cp assets/earth/* $D/assets/earth/; cp textures/wall_{col,aux,msk}{,-phone}.jpg $D/textures/; cp marine-drive.html $D/index.html; cp data/{md,shops-core}.json data/land.png $D/data/
mkdir -p $D/assets/lib $D/assets/icon; cp assets/lib/* $D/assets/lib/; cp assets/icon/* $D/assets/icon/; cp -r assets/real/hero assets/real/bodies assets/real/shop $D/assets/real/; cp models/{street.gltf,roof.gltf,md-landmarks}.json $D/models/; cp assets/md/* $D/assets/md/
cp -r assets/real/prop assets/real/cars $D/assets/real/; cp assets/real/{plants.bin,plants.json} $D/assets/real/; cp assets/real/people/* $D/assets/real/people/; cp assets/real/veh/* $D/assets/real/veh/; rm -f $D/assets/real/veh/Amb* $D/assets/real/cars/cars.glb
python3 blender/glb_lean.py round $D/assets/real/veh/vehicles.glb $D/assets/real/prop/props.glb
# gzipped copies of the big binaries; the page unpacks them in the browser (blender/patch_speed.py)
printf '%s\n' $D/assets/real/plants.bin $D/assets/real/people/*.bin $D/assets/real/veh/vehicles.glb $D/assets/real/prop/props.glb $D/assets/real/hero/hero.glb $D/assets/real/cars/*.glb $D/assets/real/bodies/*/hero.glb $D/assets/real/people/getup.bin | xargs -P 4 -n 1 gzip -9 -k -n -f
du -sh $D; tar cz $D | wc -c
