# marine-drive.html: motion-captured hero clips (blender/real_anim.js; clips written into the hero by blender/real_mocap.py).
# Run after patch_moves.py (blender/md.sh does).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_anim: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
R("const MOVES=(()=>{",open(ROOT+'/blender/real_anim.js').read()+"const MOVES=(()=>{")
R("getGLB('assets/real/hero/hero.glb?v=1')","getGLB('assets/real/hero/hero.glb?v=2')")
# the ground clips: blended by speed at one stride rate, with a lean into turns
R("T={Idle:0,Walk:0,Run:0,Jump:0,Swing:0,Hover:0,Fly:0}","T={Idle:0,Walk:0,Run:0,Sprint:0,Jump:0,Swing:0,Hover:0,Fly:0}")
R("else{const r=Math.max(0,Math.min(1,(hs-2.5)/2.5)),m=Math.min(1,hs/1);T.Run=r*m;T.Walk=(1-r)*m;T.Idle=1-m}","else ANIM.ground(T,hs)")
R("if(A.Walk)A.Walk.timeScale=Math.max(.5,hs/1.7);if(A.Run)A.Run.timeScale=Math.max(.7,Math.min(1.9,hs/6.3));","ANIM.rate(A,hs);")
R("walk.bank+=((walk.fly?-Math.max(-.9,Math.min(.9,walk.dy*1.6))*fm:0)-walk.bank)*ez","walk.bank+=((walk.fly?-Math.max(-.9,Math.min(.9,walk.dy*1.6))*fm:ANIM.lean(hs))-walk.bank)*ez")
# the moves: clips where there are some, the code poses for the rest
R("if(B){turn(B,a,k.pw,la);turn(B,b,k.w,lb)}",
  "if(B){if(!(a&&ANIM.move(sc,k,k.sa||(k.sa={}),k.pm,k.pt,k.pw,la,dt)))turn(B,a,k.pw,la);if(!ANIM.move(sc,k,k.sb||(k.sb={}),k.m,k.t,k.w,lb,dt))turn(B,b,k.w,lb)}")
R("drop=(a&&a.drop||0)*k.pw*la+(b&&b.drop||0)*k.w*lb","drop=ANIM.drop(k.pm,a)*k.pw*la+ANIM.drop(k.m,b)*k.w*lb")
# a bench or wall seat: sit down quickly, take most of a second to get up
R("4:[1e9,.35,.3],5:[1e9,.35,.3],6:[1e9,.35,.3]","4:[1e9,.35,.3],5:[1e9,.2,.9],6:[1e9,.2,.9]")
# the move time sent to others while seated never goes back into the sitting-down part
R("t:SIT(S.m)?S.t%2.513:","t:SIT(S.m)?(S.t<1.2?S.t:1.2+(S.t-1.2)%1.3):")
# the packet: fractional clip weights, the sprint share in byte 1; other players split their jog and sprint by it
R("CLIPS.forEach((k,i)=>dv.setUint8(24+i,A[k]?Math.round(Math.max(0,Math.min(1,A[k].getEffectiveWeight()))*255):0));","ANIM.pack(dv,CLIPS,sw);")
R("rope:d.getUint8(1)&1,","rope:d.getUint8(1)&1,sp:(d.getUint8(1)>>1)/127,")
R("c.ws=L('ws');c.rs=L('rs');","c.ws=L('ws');c.rs=L('rs');c.sp=L('sp');")
R("if(a.acts.Run)a.acts.Run.timeScale=c.rs||1;a.mixer.update(dt);","if(a.acts.Run)a.acts.Run.timeScale=c.rs||1;ANIM.them(a,c);a.mixer.update(dt);")
open(P,'w').write(s);print('patch_anim: ok')
