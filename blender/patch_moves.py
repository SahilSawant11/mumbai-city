# marine-drive.html: punch, kick, sit and hug (blender/real_moves.js). Run after patch_waves.py (blender/md.sh does).
# - R punches (left and right in turn), T kicks, X sits or stands, H hugs; on phones Punch and Kick sit by Jump, Hug and Sit above Fly.
# - Punches and kicks land on the crowd too: the promenade people (mdCrowd) stagger back, then turn and tell you off; pavement
#   walkers (crowd) stop and lean back.
# - Sit takes the nearest bench or the sea wall top within about 2 m (facing the sea, legs over the edge), otherwise the ground.
# - Swinging is gone: E no longer throws a line.
# - Poses are made in code on top of the hero's clips; the moves go over the network in spare bytes of the packet (real_net.js),
#   so the room server needs no change.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_moves: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# the moves code, before the multiplayer code that uses it
R("// ---- multiplayer (blender/real_net.js",open(ROOT+'/blender/real_moves.js').read()+"// ---- multiplayer (blender/real_net.js")
# the sea wall line, for seats on the wall
R("const WL=[];{const w=C.wall||[];for(let i=0;i<w.length;i+=2)WL.push({x:w[i],z:w[i+1]})}",
  "const WL=[];{const w=C.wall||[];for(let i=0;i<w.length;i+=2)WL.push({x:w[i],z:w[i+1]})}MOVES.wall=WL;")
# each step on foot: the move's clock first, then the controls (still while seated or hugging), the seat or hug spot, the poses
R("bodyY=hero.position.y;if(walk.ride){rideStep(dt);return}","MOVES.pre(dt);bodyY=hero.position.y;if(walk.ride){rideStep(dt);return}")
R("  const ix=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+j.x,iz=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)-j.y;\n",
  "  let ix=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+j.x,iz=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)-j.y;if(MOVES.hold(ix,iz,k)){ix=0;iz=0}\n")
R("p.set(nx,ny,nz);","p.set(nx,ny,nz);MOVES.pin(p,v);")
R("heroPose(dt,hs,run);","heroPose(dt,hs,run);MOVES.me(dt);")
R("ctl.target.set(p.x,p.y+1.6,p.z);","ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);")
# a little camera shake when a hit lands, after the camera is placed
R("cam.fov+=(55+Math.min(25,v.length()*.7)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();","MOVES.shakeCam(cam,dt);cam.fov+=(55+Math.min(25,v.length()*.7)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();")
# the flight trails also streak off the fist or the kicking foot through a punch or kick
R("const trails=dt=>{const k=walk.fly?Math.max(0,Math.min(1,(walk.v.length()-16)/30)):0,u=trM.material.uniforms.uK;u.value+=(k*.55-u.value)*Math.min(1,dt*4);",
  "const trails=dt=>{const k=walk.fly?Math.max(0,Math.min(1,(walk.v.length()-16)/30)):0,u=trM.material.uniforms.uK,ms=MOVES.streak();u.value+=(Math.max(k*.55,ms*.9)-u.value)*Math.min(1,dt*(ms>0||u.value>k*.55+.05?24:4));")
R("['handL','handR'].forEach((n,s)=>{const b=HA[n]||(HA[n]=HA.pv&&HA.pv.getObjectByName(n));if(!b)return;b.getWorldPosition(trV);const H=trH[s];",
  "MOVES.limbs().forEach((n,s)=>{const b=HA[n]||(HA[n]=HA.pv&&HA.pv.getObjectByName(n));if(!b)return;b.getWorldPosition(trV);const H=trH[s];if(H.n!==n){H.length=0;H.n=n}")
# swinging is gone: E no longer throws a line (the climbing pose that shares its clip stays)
R("wantS=(k.KeyE||walk.sw)&&!walk.fly,","wantS=false,")
# say when the clips have just posed the hero (on twos with the comic look), so the moves pose on top of a fresh pose
R("if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0}}else HA.m.update(dt);","if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0;HA.up=1}}else{HA.m.update(dt);HA.up=1}")
# keys list and phone buttons
R("['E','Swing'],['B','Black hole']","['R T','Punch, kick'],['X','Sit'],['H','Hug'],['B','Black hole']")
R('<button id="swing">Fly</button>','<button id="swing">Fly</button><div id="mvs"><button type="button" data-mv="punch">Punch</button><button type="button" data-mv="kick">Kick</button><button type="button" data-mv="hug">Hug</button><button type="button" data-mv="sit">Sit</button></div>')
R("#hint{display:none;",
  "#mvs{display:none}#mvs button{position:fixed;z-index:2;touch-action:none;padding:0;border-radius:50%;background:var(--paper);color:var(--ink);border:3px solid var(--ink);font-weight:800;font-size:13px;width:52px;height:52px}"
  "#mvs [data-mv=punch]{right:118px;bottom:36px;width:74px;height:74px;border-width:4px;font-size:16px}#mvs [data-mv=kick]{right:127px;bottom:122px;width:58px;height:58px;font-size:14px}#mvs [data-mv=hug]{right:40px;bottom:228px}#mvs [data-mv=sit]{right:40px;bottom:290px}"
  "@media(pointer:coarse){.walking:not(.flying) #mvs{display:block}}"
  "body.comic #mvs button{font-family:Bangers,Mukta,system-ui,sans-serif;font-size:17px;letter-spacing:.05em;box-shadow:3px 3px 0 var(--ink)}body.comic #mvs [data-mv=punch]{font-size:21px;background:var(--dots),var(--board)}body.comic #mvs button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}"
  "#hint{display:none;")
# ---- the crowd can be hit (MOVES sets a.ow on a promenade person, a.hu on a pavement walker)
R("  // the waving passer-by: you stand still and face somebody close",
"""  // hit by the player (blender/real_moves.js): stagger back, then turn and tell them off; the rest of the group stares
  const hurt=(g,dt)=>{let left=false;for(const a of g.A){const w=a.ow;a.v=0;a.look=1;
      if(!w){a.fy=Math.atan2(hp.x-a.x,hp.z-a.z);if(!a.sit)set(a,CLP.look);turn(a,dt,4);continue}
      w.t+=dt;if(w.t<.35&&!a.fix&&!a.sit){const k=dt*(1-w.t/.35)*4.5*w.f,nx=a.x+w.dx*k,nz=a.z+w.dz*k;if(objTop(nx,nz,.16)<=.75){a.x=nx;a.z=nz;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1]}}
      // a kick puts them on their back for a moment (not those sitting); a punch rocks them back
      const kd=w.f>1.2&&!a.sit,st=kd?2.2:.45;a.tl=kd?MOVES.down(w.t):w.t<.45?Math.sin(Math.PI*w.t/.45)*(a.sit?.15:.4):0;if(!kd||w.t>2.2)a.fy=Math.atan2(hp.x-a.x,hp.z-a.z);turn(a,dt,w.t<st?2:6);set(a,w.t<st?(a.sit?2:CLP.idle):a.sit?CLP.sittalk:CLP.talk);
      if(w.t>st+2.8){a.ow=null;a.tl=0;if(a.fix&&a.home!=null)a.fy=a.home}else left=true}
    if(!left)g.A.forEach(a=>{a.look=0;a.tl=0})};
  // the waving passer-by: you stand still and face somebody close""")
R("if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}",
  "let hu=false;for(const a of g.A)if(a.ow)hu=true;if(hu)hurt(g,Math.min(g.lod,.2));else if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}")
R("o.position.set(a.x,a.y,a.z);o.rotation.set(0,a.yaw,0);o.scale.setScalar(a.sc)","o.position.set(a.x,a.y,a.z);o.rotation.set(-(a.tl||0),a.yaw,0,'YXZ');o.scale.setScalar(a.sc)")
# pavement walkers: stop for 2 s, face you, lean back and give way a little; where they are, for aiming
R("crowd=(dt,first)=>{pdt=Math.min(dt,.05);","crowd=(dt,first)=>{crowd.Q=Q;pdt=Math.min(dt,.05);")
R("if(k<NW&&a.w>=0){const w=W[a.w];a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*4.1;","if(k<NW&&a.w>=0){const w=W[a.w],hu=a.hu>0;if(hu)a.hu-=dt;else{a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*4.1}")
R("else{const y=hgt(x,z)+.54;if(walk.on)shove(x,z,y);co.position.set(x,y,z);co.rotation.set(0,Math.atan2(dx*a.dir,dz*a.dir),0);sc=a.sc}}",
  "else{const y=hgt(x,z)+.54;if(walk.on)shove(x,z,y);const e=2-(a.hu||0),dd=hu?.7*Math.min(1,e/.2)*Math.min(1,a.hu/.6):0;co.position.set(x+(a.kx||0)*dd,y,z+(a.kz||0)*dd);a.px=co.position.x;a.pz=co.position.z;a.py=y;co.rotation.set(hu?-(a.kd?MOVES.down(3-a.hu):Math.max(0,a.hu-1.4)*.55):0,hu?a.hy:Math.atan2(dx*a.dir,dz*a.dir),0,'YXZ');sc=a.sc}}")
open(P,'w').write(s); print('patch_moves ok',len(s))
