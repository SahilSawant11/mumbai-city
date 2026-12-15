#!/bin/bash
# shot.sh name "js run after entering play mode" : GPU headless screenshot into blender/preview
cd "$(dirname "$0")/.."; python3 -I - "$1" "$2" <<'PY'
import sys
s=open(__import__('os').environ.get('PG','index.html')).read();a="if(location.hash==='#walk')enterWalk()";assert s.count(a)==1
open('_t.html','w').write(s.replace(a,a+';'+sys.argv[2]))
PY
perl -e 'alarm 220; exec @ARGV' "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --use-angle=metal --enable-gpu --window-size=1100,700 --user-data-dir=/tmp/mumbai-shot --virtual-time-budget=${3:-25000} --enable-logging=stderr --screenshot="$PWD/blender/preview/$1.png" "http://localhost:8765/_t.html?$1$RANDOM#walk" 2>&1 | grep CONSOLE | grep -viE 'ReadPixels|GPU stall' | head -40
rm -f _t.html
