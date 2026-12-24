#!/bin/bash
# The store's card pictures (assets/real/shop/*.webp), photographed from the game's own models in headless Chrome.
# One set only: ./blender/shop_pics.sh f (o outfits, c cars, f fireworks).
# Run after ./blender/md.sh and ./blender/md_dist.sh when an outfit, a car or a colour in the store changes, then ./blender/md_dist.sh again.
set -e; cd "$(dirname "$0")/.."; T=$(mktemp -d); mkdir -p assets/real/shop; export ROOT=dist/marine-drive PG=index.html PART=time LATE=300 WAIT=0 DPR=1
for m in ${1:-o c f}; do [ $m = f ] && export W=900 H=900 QS=notut; JS="$(sed "s/__MODE__/$m/" blender/shop_pics.js)" node --experimental-websocket blender/bench.mjs > $T/$m.txt 2>&1 & done; wait
python3 - $T/*.txt <<'P'
import sys,json,base64
n=0
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith('JS {'):
            for k,v in json.loads(l[3:]).items():open('assets/real/shop/'+k+'.webp','wb').write(base64.b64decode(v.split(',')[1]));n+=1
print(n,'pictures')
P
rm -rf "$T"
