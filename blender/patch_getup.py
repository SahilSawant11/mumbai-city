# marine-drive.html: knocked-down crowd people get up the way people do (recorded motion, blender/people_getup.py ->
# assets/real/people/getup.bin). Run after patch_moves.py (blender/md.sh does).
# Once a ragdoll has settled the person is put where they will stand up, already in the clip's first (lying) frame, so the
# ragdoll fades straight into it: on the back they sit up, squat and stand with their hands on their knees; face down they roll
# over, get onto their hands and knees, then a knee, and stand. The harder they were hurt the slower they get up, then they
# stand dazed and wobbling for a moment, longer when badly hurt. Knockdowns without a free ragdoll still tip over as before.
# For other code: CROWD_GETUP = {back:[clip, frames, base seconds], front:[...]} and gu(a,w) (get-up seconds for a person).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_getup: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# the clips: after the fight motions in the same texture (frames 396 on), clip slots 23 and 24
R("const FCL={fguard:[346,8,1.25],fwalk:[354,16,0],fpunch:[370,12,0],fhit:[382,10,0],fdown:[392,4,.6]};",
  "const FCL={fguard:[346,8,1.25],fwalk:[354,16,0],fpunch:[370,12,0],fhit:[382,10,0],fdown:[392,4,.6],getb:[396,30,0],getf:[426,40,0]};")
R("fetch('assets/real/people/fight.bin?v=1').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)]).then(([J,B,FB])=>{",
  "fetch('assets/real/people/fight.bin?v=1').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null),fetch('assets/real/people/getup.bin?v=1').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)]).then(([J,B,FB,GB])=>{"
  "if(FB&&GB){const u=new Uint8Array(FB.byteLength+GB.byteLength);u.set(new Uint8Array(FB));u.set(new Uint8Array(GB),FB.byteLength);FB=u.buffer;CROWD_GETUP.ok=1}")
R("fpunch:c.talk,fhit:c.look,fdown:c.idle}}}","fpunch:c.talk,fhit:c.look,fdown:c.idle,getb:c.idle,getf:c.idle}}}if(!CROWD_GETUP.ok){const c=J.clips;J.clips={...c,getb:c.idle,getf:c.idle}}")
R("uniform vec3 uCl[24];","uniform vec3 uCl[26];")
R("uCl:{value:Array.from({length:24},","uCl:{value:Array.from({length:26},")
R("const FG=18,FW=19,FP=20,FH=21,FD=22,TAU=6.2832;","const FG=18,FW=19,FP=20,FH=21,FD=22,GB=23,GF=24,TAU=6.2832;")
s=s.replace("const pplLoad=()=>","// getting up (blender/people_getup.py): clip, frames, seconds at full health; where the clip ends from the lying feet [x, z, turn]\nvar CROWD_GETUP={ok:0,back:[23,30,2.6,.062,-.024,-.164],front:[24,40,3.4,.135,.528,-2.651]};\nconst pplLoad=()=>",1)
# the ragdoll has settled: put them where they'll stand, in the lying first frame of the get-up (else the old lying pose)
R("const Q=RAG.lie(w.rg);a.x=Q.x;a.z=Q.z;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1];a.yaw=a.fy=Q.yaw;w.sg=Q.back?1:-1;a.tl=w.sg*1.45;a.prev=100+w.rg;a.clip=FD;a.bl=0;w.st2=1}",
  "const Q=RAG.lie(w.rg);w.sg=Q.back?1:-1;a.x=Q.x;a.z=Q.z;a.yaw=Q.yaw;a.tl=w.sg*1.45;a.prev=100+w.rg;a.clip=FD;"
  "if(CROWD_GETUP.ok){const G=w.sg>0?CROWD_GETUP.back:CROWD_GETUP.front,c=Math.cos(Q.yaw),sn=Math.sin(Q.yaw);a.x+=(c*G[3]+sn*G[4])*a.sc;a.z+=(-sn*G[3]+c*G[4])*a.sc;a.yaw+=G[5];a.tl=0;a.clip=G[0];a.ph=0;w.gu=G;const h=RAG.head(w.rg,HV);w.hd=h?[h.x,h.y,h.z]:null}"
  "a.fy=a.yaw;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1];a.bl=0;w.st2=1}")
# lying, then getting up: the clip plays over U seconds (only a jolt tips them while they lie)
R("const k=w.rg>=0?MOVES.down(Math.max(w.t,.3),L,U):MOVES.down(w.t,L,U);a.tl=w.sg*(k+(w.jo>0?Math.sin(w.jo*30)*.08:0));a.rl=0;if(a.rgs==null)fset(a,w.t<L+.15?FD:FG,.5);",
  "if(w.gu&&w.st2){const G=w.gu,u=Math.max(0,Math.min(1,(w.t-L)/U)),k=1.45*(1-u);a.tl=w.sg*(w.jo>0&&u<.05?Math.sin(w.jo*30)*.08:0);a.rl=0;if(a.rgs==null)a.prev=a.clip=G[0];a.ph=TAU*u*(G[1]-1)/G[1];"
  "if(w.hd&&u<.35)MOVES.stars(a,w.hd[0],w.hd[1]-1.25*a.sc,w.hd[2],0,0,a.sc);return k}"
  "const k=w.rg>=0?MOVES.down(Math.max(w.t,.3),L,U):MOVES.down(w.t,L,U);a.tl=w.sg*(k+(w.jo>0?Math.sin(w.jo*30)*.08:0));a.rl=0;if(a.rgs==null)fset(a,w.t<L+.15?FD:FG,.5);")
# how long getting up takes: the clip's own time, slower the more hurt (and after a knockout); dazed for longer too
R("else if(st==='down'){lay(w.lie,.9);if(w.t>w.lie+.9){a.tl=0;w.st='daze';w.t=0;w.dd=1.2}}",
  "else if(st==='down'){const U=gu(a,w,1);lay(w.lie,U);if(w.t>w.lie+U){a.tl=0;w.st='daze';w.t=0;w.dd=1.2+(w.gu?(1-a.hp/100)*1.6:0);w.gu=null}}")
R("else if(st==='ko'){lay(w.lie,1.4);if(w.t>w.lie+1.4){a.tl=0;w.st='daze';w.t=0;w.dd=2.6}}",
  "else if(st==='ko'){const U=gu(a,w,1.3);lay(w.lie,U);if(w.t>w.lie+U){a.tl=0;w.st='daze';w.t=0;w.dd=2.6+(w.gu?1:0);w.gu=null}}")
R("const RT=2.2,lay=(L,U)=>{","const RT=2.2,gu=(a,w,x)=>w.gu?w.gu[2]*x*(1+.7*(1-Math.max(0,a.hp)/100)):x>1?1.4:.9,lay=(L,U)=>{")
open(P,'w').write(s);print('patch_getup: ok')
