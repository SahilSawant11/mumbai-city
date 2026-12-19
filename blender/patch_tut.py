# marine-drive.html: a short comic tutorial the first time someone presses Play (blender/real_tut.js). Run last (blender/md.sh does).
# - Four panels: walk, jump and fly, fight moves, chat and voice. Phone and keyboard wording differ. Skip ends it; shown once per device.
# - Then a short name step: name (filled with your current tag) and optional Instagram and X, through SOCIAL's own save. Skip keeps things as they are.
# - "Profile" and "How to play" in the pause menu: edit name and socials any time, or see the tutorial again. Standby (the idle wallpaper) waits while it is open.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_tut: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
R('<button id="fs2" type="button">Full screen</button>','<button id="prof" type="button">Profile</button><button id="howto" type="button">How to play</button><button id="fs2" type="button">Full screen</button>')
# the profile functions the name step needs, from blender/real_social.js
# SOCIAL is a const inside the page's main script block, so the tutorial's own script can't see it unless it is put on self
R('const SOCIAL=(()=>{','const SOCIAL=self.SOCIAL=(()=>{')
R("return{me,hooks,ready,token,message,note,card,profile,","return{me,hooks,ready,token,message,note,card,profile,save,handle,ok:(k,h)=>SITES.some(([q,,,re])=>q===k&&re.test(h)),")
R("busy=!B.classList.contains('walking')||","busy=!B.classList.contains('walking')||B.classList.contains('tut')||")
R('</body>','<script>\n'+open(ROOT+'/blender/real_tut.js').read()+'</script>\n</body>')
open(P,'w').write(s)
