# marine-drive.html: a short comic tutorial the first time someone presses Play (blender/real_tut.js). Run last (blender/md.sh does).
# - Four panels: walk, jump and fly, fight moves, chat and voice. Phone and keyboard wording differ. Skip ends it; shown once per device.
# - "How to play" in the pause menu shows it again. Standby (the idle wallpaper) waits while it is open.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_tut: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
R('<button id="fs2" type="button">Full screen</button>','<button id="howto" type="button">How to play</button><button id="fs2" type="button">Full screen</button>')
R("busy=!B.classList.contains('walking')||","busy=!B.classList.contains('walking')||B.classList.contains('tut')||")
R('</body>','<script>\n'+open(ROOT+'/blender/real_tut.js').read()+'</script>\n</body>')
open(P,'w').write(s)
