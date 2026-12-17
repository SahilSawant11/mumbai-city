#!/bin/bash
# The standard views of the full map, always from the same spots. usage: core_views.sh page.html out-folder [time 0..1]
cd "$(dirname "$0")/.."; C="for(let i=0;i<30;i++)crowd(.1,true);for(let i=0;i<60;i++)moveCars(.05);setT(${3:-0})"
for v in "marine|go(431.2,3386.6,-3.037,0,.12,4)" "nariman|go(384,4571,1.041,.3,.12,4)" "churchgate|go(439,3817.3,-.134,0,.1,4)" "csmt|go(1572.4,3325.5,.038,1.2,.1,5)" "girgaon|go(151.6,2574.5,.546,0,.1,4)" "colaba|go(1310.4,4968,-1.107,2.4,.1,5)" "bay|vw(18.9315,72.8215,14,18.9262,72.8205,45)" "air|vw(18.9300,72.8190,130,18.9400,72.8280,10)"; do
PG=$1 node --experimental-websocket blender/core_shot.mjs $2 "${v%%|*}" "${v#*|};$C" | grep -v ready; done
