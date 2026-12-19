#!/bin/bash
# Packs everything marine-drive.html needs, and nothing else, into dist/marine-drive
set -e; cd "$(dirname "$0")/.."; D=dist/marine-drive; rm -rf "$D"; mkdir -p $D/{data,models,assets/{md,real/people,real/veh}}
mkdir -p $D/textures $D/assets/sky $D/assets/earth; cp assets/sky/* $D/assets/sky/; cp assets/earth/* $D/assets/earth/; cp textures/wall_{col,aux,msk}.jpg $D/textures/; cp marine-drive.html $D/index.html; cp data/{md,shops-core}.json data/land.png $D/data/
cp -r assets/real/hero $D/assets/real/; cp models/{street.gltf,roof.gltf,md-landmarks}.json $D/models/; cp assets/md/* $D/assets/md/
cp -r assets/real/prop $D/assets/real/; cp assets/real/{plants.bin,plants.json} $D/assets/real/; cp assets/real/people/* $D/assets/real/people/; cp assets/real/veh/* $D/assets/real/veh/; rm -f $D/assets/real/veh/Amb*
du -sh $D; tar cz $D | wc -c
