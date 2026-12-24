# marine-drive.html: fewer room-server messages, so Cloudflare's free plan covers about twice the players. Run last (blender/md.sh does).
# 1. While you move, your state goes out 5 times a second instead of 10 (still once a second while you stand still).
#    Others draw you 0.25 s behind instead of 0.12 s, so there are always two packets to blend between.
# 2. You leave the room while you're away, and join again on your own when you come back:
#    - no key, click, touch or mouse move for 2 minutes, or
#    - 30 seconds in the pause menu, the store or the big map (short visits to the menu stay online).
#    The pause menu keeps its Players, Chat and Voice buttons meanwhile; tapping one closes the menu and joins again.
#    Not while your Voice is on, so a quiet chat isn't cut. Coming back joins at once (the phone's 6-second wait is only for the
#    first join), the same way as coming back to a hidden tab.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_netlite: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- 1. 5 a second while moving
R("DELAY=.12,SIZE=48","DELAY=.25,SIZE=48")
R("now-sendT>=100){sendT=now;pack();","now-sendT>=200){sendT=now;pack();")

# ---- 2. leave the room while away
R("if(!ws&&!document.hidden&&now>=retryAt&&(!lite||now-t0>6000))connect();",
  "const aw=away(now);self.NET_AWAY=aw;if(ws&&aw)roomLeave();if(!ws&&!aw&&!document.hidden&&now>=retryAt&&(!lite||now-t0>6000))connect();")
# while you're out of the room for being away, the pause menu keeps showing Players, Chat and Voice as they were; tapping one
# closes the menu, which joins again at once
R("const sync=()=>{const b=bar(),on=","const sync=()=>{if(self.NET_AWAY)return;const b=bar(),on=")
R("document.addEventListener('visibilitychange',()=>{if(document.hidden&&ws){const w=ws;ws=null;me=0;clear();VOICE.reset();wait=1;retryAt=0;try{w.close()}catch(_){}}});",
  "// leave the room (and come back straight away when you return, no growing wait)\n"
  "  const roomLeave=()=>{const w=ws;ws=null;me=0;clear();VOICE.reset();wait=1;retryAt=0;try{w.close()}catch(_){}};\n"
  "  let lastIn=performance.now(),menuAt=0;['keydown','pointerdown','pointermove','touchstart','wheel'].forEach(e=>addEventListener(e,()=>{lastIn=performance.now()},{passive:true,capture:true}));\n"
  "  const away=now=>{const menu=walk.pause||document.body.classList.contains('mapopen');if(!menu)menuAt=0;else if(!menuAt)menuAt=now;"
  "if(typeof VOICE!=='undefined'&&VOICE&&VOICE.on)return false;return now-lastIn>120000||(menuAt>0&&now-menuAt>30000)};\n"
  "  document.addEventListener('visibilitychange',()=>{if(document.hidden&&ws)roomLeave()});")

open(P,'w').write(s); print('patch_netlite ok',len(s))
