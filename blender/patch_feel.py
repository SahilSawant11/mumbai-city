# marine-drive.html: a game-feel pass on moving and fighting (blender/real_feel.js has the effects). Run last by blender/md.sh.
# 1. On foot you stop when you let go: braking is about twice as quick as before (a sprint used to slide on for ~2 m),
#    starting off is a bit snappier, and a landing roll still carries its speed.
# 2. Flying drifts less once you let go.
# 3. The camera's aim point trails the hero a little and eases with jumps, and landing dips it (FEEL.aim).
# 4. Dust on landings, hard stops and sharp turns at a sprint; a slight lean into speeding up and braking.
# 5. The hit shake is smooth noise instead of per-frame jitter, with a quick pinch of the view (FEEL.shake).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_feel: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# the code, just before the step that uses it
R("let askN=0;\nconst stepWalk=dt=>{",open(ROOT+'/blender/real_feel.js').read()+"let askN=0;\nconst stepWalk=dt=>{")
R("MOVES.pre(dt);bodyY=hero.position.y;","MOVES.pre(dt);FEEL.step(dt);bodyY=hero.position.y;")
# 1: braking and starting on foot
R("hv=Math.hypot(v.x,v.z),gr=hv>sp+3?3.2:sp>hv?(run?3.4:5.5):8;",
  "hv=Math.hypot(v.x,v.z),gr=PK.roll()?3.2:!im?(hv>4?7:12):hv>sp+3?3.2:sp>hv?(run?4.2:7):9;FEEL.onFoot(v,mv,im,hv,p,dt);")
# 2: flight braking
R("v.lerp(dv,1-Math.exp(-dt*(im||up?2.3:1.9)))}","v.lerp(dv,1-Math.exp(-dt*(im||up?2.3:2.5)))}")
# 3 + 4: landings (the falling speed is kept before the ground check zeroes it)
R("[nx,ny,nz]=PK.on()?PK.step(dt,v):edge(nx,ny,nz,v);\n  const g=gAt(nx,nz);",
  "[nx,ny,nz]=PK.on()?PK.step(dt,v):edge(nx,ny,nz,v);\n  const g=gAt(nx,nz),fG=walk.onG,fVy=v.y;")
R("p.set(nx,ny,nz);MOVES.pin(p,v);","p.set(nx,ny,nz);MOVES.pin(p,v);if(!fG&&walk.onG)FEEL.land(-fVy,p,v,g);")
R("ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);if(self.STORE&&STORE.at)","ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);FEEL.aim(ctl.target,dt);if(self.STORE&&STORE.at)")
# 4: the lean, on top of the flight pitch
R("+(walk.fly?(1-fm)*.28*Math.min(1,hs/5):0)-HA.pv.rotation.x)*ez;","+(walk.fly?(1-fm)*.28*Math.min(1,hs/5):0)+FEEL.tilt()-HA.pv.rotation.x)*ez;")
# 5: the hit shake
R("const shakeCam=(c,dt)=>{if(!(S.shake>0))return;const a=S.shake*S.shake;c.position.x+=(Math.random()-.5)*a*.16;c.position.y+=(Math.random()-.5)*a*.12;c.rotateZ((Math.random()-.5)*a*.05)};",
  "const shakeCam=(c,dt)=>FEEL.shake(c,dt,S.shake);")
open(P,'w').write(s);print('patch_feel ok',len(s))
