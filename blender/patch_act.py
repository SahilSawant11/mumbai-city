# marine-drive.html: one action key for fighting and getting in (blender/real_act.js has the code). Run last by blender/md.sh.
# Computer: E does every fight move (tap punch, keep tapping for jab, cross, hook; hold to kick), gets you in and out of cars,
#   boards trains and ferries, and lands when flying. R, T and the mouse click no longer fight; X still sits, H still hugs, F still gets in.
# Phone: one round action button bottom right (the same as E), taps on the screen no longer punch or kick. Cars drive with the
#   same floating stick you walk with (up go, down brake and reverse, sideways steer), plus a small Drift button; the old pad is gone.
# Fights look less odd: you turn to face who you hit in a tenth of a second instead of snapping, the step in is shorter,
#   a kick keeps its own legs (it used to run them because of its own step in), and punching on the spot keeps the stance's legs.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_act: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# ---- the code, before the page's own key handler
R("addEventListener('keydown',e=>{if(!walk.on||e.target.tagName==='INPUT')return;if(e.code==='Escape')",
  open(ROOT+'/blender/real_act.js').read()+"addEventListener('keydown',e=>{if(!walk.on||e.target.tagName==='INPUT')return;if(e.code==='Escape')")
# ---- keys: E is the action; R, T and the click no longer fight
R("if(e.code==='KeyE'&&!e.repeat){if(walk.fly)setFly(false);else if(askT||walk.ride||walk.boat||walk.drive)board();else MOVES.act.sit();return}",
  "if(e.code==='KeyE'){e.preventDefault();if(!e.repeat)ACT.down('k');return}")
R("addEventListener('keyup',e=>{walk.keys[e.code]=false;","addEventListener('keyup',e=>{walk.keys[e.code]=false;if(e.code==='KeyE')ACT.up('k');")
R("const f={KeyR:punch,KeyT:kick,KeyX:sit,KeyH:hug}[e.code]","const f={KeyX:sit,KeyH:hug}[e.code]")
R("cv.addEventListener('click',()=>{if(walk.on&&!walk.pause&&look.pt==='mouse'&&look.moved<4&&!walk.fly&&!walk.drive&&!walk.ride&&!walk.boat)MOVES.act.punch()});\n","")
R("// Keys R punch (left and right in turn), T kick, X sit or stand, H hug; on phones the four buttons sit by Jump and Fly.",
  "// Keys: E punches (tap, and keep tapping: jab, cross, hook) and kicks (hold), see blender/real_act.js; X sit or stand, H hug. Phones: the action button.")
# ---- phones: taps on the screen no longer fight (a double tap still lands when flying)
R("   if(n-tapT<300){clearTimeout(tapTimer);tapT=0;if(walk.fly)fly();else mv('kick')}\n   else{tapT=n;tapTimer=setTimeout(()=>{tapT=0;if(!walk.fly)mv('punch')},260)}return}",
  "   if(n-tapT<300){tapT=0;if(walk.fly)fly()}else tapT=n;return}")
R("toast(p.name+' wants a hug. '+(TOUCH?'Tap Hug.':'Press H.'))","toast(p.name+' wants a hug. '+(TOUCH?'Hold a finger on the screen.':'Press H.'))")
# ---- phones: drive with the stick; the old pad is hidden (real_act.js), the stick stays on while driving
R("body.driving #joy,body.driving #jump,body.driving #act{display:none!important}","body.driving #jump{display:none!important}")
R("addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!walk.on||walk.drive||e.target!==cv||jid!==null)return;",
  "addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!walk.on||e.target!==cv||jid!==null)return;")
R("addEventListener('pointerdown',e=>{if(!walk.on||walk.drive||walk.pause||e.pointerType!=='touch'||jid!==null",
  "addEventListener('pointerdown',e=>{if(!walk.on||walk.pause||e.pointerType!=='touch'||jid!==null")
R("+TC.go-TC.br)),str=Math.max(-1,Math.min(1,(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+TC.x/(1+Math.abs(c.vf||0)*.012)))",
  "+TC.go-TC.br+(self.ACT?ACT.thr():0))),str=Math.max(-1,Math.min(1,(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+(TC.x+(self.ACT?ACT.str():0))/(1+Math.abs(c.vf||0)*.012)))")
R("toast(ph?'Slide the left pad to steer. Hold Go or Brake.':'W A S D to drive, Space to drift, E to get out')",
  "toast(ph?'Stick up to go, down to brake, sideways to steer.':'W A S D to drive, Space to drift, E to get out')")
# ---- the controls card
R("['Double tap','Hit, or land']","['Round button','Hit, hold to kick, get in']")
R("[K('E'),'Get in, sit, land'],['Click','Hit'],","[K('E'),'Hit, hold to kick'],[K('E'),'Get in, land'],[K('X'),'Sit'],")
# ---- the fight itself (blender/real_moves.js)
# a kick plays its own legs whatever the step in does; punches keep the stance's legs unless you are pushing the stick
R("FULL=m=>HOLD(m)||m===12||m>=13&&m<=19","FULL=m=>HOLD(m)||m===12||m===3||m>=13&&m<=19")
R("const lw=S.m===12?1:1-Math.min(1,Math.hypot(walk.v.x,walk.v.z)/2.5);","const lw=S.m===12||(S.in||0)<.15?1:1-Math.min(1,Math.hypot(walk.v.x,walk.v.z)/2.5);")
R("const hold=(ix,iz,k)=>{","const hold=(ix,iz,k)=>{S.in=Math.hypot(ix,iz);")
# turn to the target quickly instead of snapping; a shorter step in
R("if(t.d>.05){walk.yaw=Math.atan2(t.dx,t.dz);hero.rotation.y=walk.yaw}if(lunge&&t.d>R-.2){const k=Math.min(4.5,(t.d-R+.5)*4.5);",
  "if(t.d>.05)S.face=Math.atan2(t.dx,t.dz);if(lunge&&t.d>R-.2){const k=Math.min(3.4,(t.d-R+.5)*4);")
R("  const ACT={punch,kick,sit,hug};",
  """  const ACT={punch,kick,sit,hug};
  // facing who you hit: a quick turn (about a tenth of a second) after the stick has had its say; in the guard only while standing still
  const face=dt=>{if(S.face==null)return;if(!(PUNCH(S.m)||S.m===3||S.m===10&&(S.in||0)<.15)){S.face=null;return}
    const d=Math.atan2(Math.sin(S.face-walk.yaw),Math.cos(S.face-walk.yaw));walk.yaw+=d*(1-Math.exp(-dt*24))};
  // in a fight: a fight move on, or a hit given or taken in the last 2.5 s, with someone in reach (E then fights, not gets in)
  const fighting=()=>{if(!(PUNCH(S.m)||S.m===3||S.m===10||S.m===9||performance.now()-(S.fT||0)<2500))return false;return targets(2.6).length>0};""")
R("const strike=(t,m)=>{","const strike=(t,m)=>{S.fT=performance.now();")
R("const hitMe=(dx,dz)=>{","const hitMe=(dx,dz)=>{S.fT=performance.now();")
R("act:ACT,wall:null,","act:ACT,face,fighting,can:()=>able()&&walk.onG,wall:null,")
R("hero.rotation.y=walk.yaw;\n  // pose\n  heroPose(dt,hs,run);MOVES.me(dt);","MOVES.face(dt);hero.rotation.y=walk.yaw;\n  // pose\n  heroPose(dt,hs,run);MOVES.me(dt);")
open(P,'w').write(s);print('patch_act ok',len(s))
