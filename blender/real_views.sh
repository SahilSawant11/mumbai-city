#!/bin/bash
# The standard set of before/after views of marine-real.html
cd "$(dirname "$0")/.."; node --experimental-websocket blender/real_shot.mjs blender/preview/real a "r.go()" c "r.go();r.fix(6,2.2,30,30,5,-8,60)" d "r.fix(20,1.8,20,12,1.2,-10,50)" e "r.fix(-9,14,60,24,3,-30,55)" f "r.fix(26.5,1.7,-30,30,3,20,60)" g "r.fix(-5,1.6,-20,-9,.9,12,55)" 2>&1 | cut -c1-900
