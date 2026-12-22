#!/bin/bash
# Packs everything marine-drive.html needs, and nothing else, into dist/marine-drive
set -e; cd "$(dirname "$0")/.."; D=dist/marine-drive; rm -rf "$D"; mkdir -p $D/{data,models,assets/{md,real/people,real/veh}}
mkdir -p $D/textures $D/assets/sky $D/assets/earth; cp assets/sky/* $D/assets/sky/; cp assets/earth/* $D/assets/earth/; cp textures/wall_{col,aux,msk}{,-phone}.jpg $D/textures/; cp marine-drive.html $D/index.html; cp data/{md,shops-core}.json data/land.png $D/data/
cp -r assets/real/hero assets/real/creator assets/real/bodies $D/assets/real/; cp models/{street.gltf,roof.gltf,md-landmarks}.json $D/models/; cp assets/md/* $D/assets/md/
cp -r assets/real/prop assets/real/cars $D/assets/real/; cp assets/real/{plants.bin,plants.json} $D/assets/real/; cp assets/real/people/* $D/assets/real/people/; cp assets/real/veh/* $D/assets/real/veh/; rm -f $D/assets/real/veh/Amb*
# gzipped copies of the big binaries; the page unpacks them in the browser (blender/patch_speed.py)
for f in $D/assets/real/plants.bin $D/assets/real/people/*.bin $D/assets/real/veh/vehicles.glb $D/assets/real/prop/props.glb $D/assets/real/hero/hero.glb $D/assets/real/creator/hero.glb $D/assets/real/cars/cars.glb; do gzip -9 -k -n -f "$f"; done
du -sh $D; tar cz $D | wc -c
