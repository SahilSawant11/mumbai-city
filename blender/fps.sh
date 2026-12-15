#!/bin/bash
# fps.sh file.html "js" : real-time frame timing, GPU headless
cd "$(dirname "$0")/.."; python3 -I - "$1" "$2" <<'PY'
import sys
s=open(sys.argv[1]).read();j=open('blender/road.js').read();a="if(location.hash==='#walk')enterWalk()"
open('_t.html','w').write(s.replace(a,a+";"+j+sys.argv[2]+";let mx=0,lt=0;const f=t=>{if(lt)mx=Math.max(mx,t-lt);lt=t;requestAnimationFrame(f)};setTimeout(()=>requestAnimationFrame(f),4000);setInterval(()=>{console.log('FPS avg ms',ftA.toFixed(1),'worst',mx.toFixed(0),'scale',rs.toFixed(1),'z',hero.position.z|0);mx=0},3000)"))
PY
perl -e 'alarm 26; exec @ARGV' "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --use-angle=metal --enable-gpu --window-size=1440,900 --user-data-dir=/tmp/mumbai-shot --remote-debugging-port=9333 --enable-logging=stderr "http://localhost:8765/_t.html?$RANDOM#walk" 2>&1 | grep -oE "(FPS|TRI|Uncaught)[^\"]*" | tail -6; rm -f _t.html
