# marine-drive.html: drive any car (blender/real_drive.js). Run last (blender/md.sh does).
# - Walk up to a traffic car (or a car you left, or one other code parked with DRIVE.park) and press G, F or tap the prompt to get in;
#   the same gets you out on the driver's side. W/S or the joystick drive and brake, A/D steer, Space (on phones, hold the right side) drifts,
#   H honks. A chase camera, a speedo, engine sound.
# - The traffic car you take leaves the traffic; traffic waits behind player cars instead of driving through them.
# - Your car goes to other players in spare bytes of the packet (real_net.js), so the room server needs no change.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_drive: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# the driving code, before the multiplayer code that uses it
DRV=open(ROOT+'/blender/real_drive.js').read()
if DRV.count("//CABIN\n")!=1:raise SystemExit("patch_drive: no //CABIN line in real_drive.js")
DRV=DRV.replace("//CABIN\n",open(ROOT+'/blender/real_cabin.js').read())
R("// ---- multiplayer (blender/real_net.js",DRV+"// ---- multiplayer (blender/real_net.js")
# each frame on foot: driving takes over the step, like riding the train
R("bodyY=hero.position.y;if(walk.ride){rideStep(dt);return}","bodyY=hero.position.y;if(walk.drive&&self.DRIVE){DRIVE.step(dt);return}if(walk.ride){rideStep(dt);return}")
# the prompt: a car within reach (checked even where there are no trains)
R("if(trainNear&&!(askN++%8)){const n=walk.fly&&walk.v.length()>12?null:trainNear(hero.position);",
  "if(!(askN++%8)){const n=!trainNear||walk.fly&&walk.v.length()>12?null:trainNear(hero.position);")
R("?'Board the harbour ferry':'')}","?'Board the harbour ferry':self.DRIVE?DRIVE.prompt():'')}")
# G (and the prompt) gets in or out first; F gets in when a car is in reach, else flies; while driving F gets out and keys only drive
R("const board=()=>{","const board=()=>{if(self.DRIVE&&DRIVE.board())return;")
R("if(e.code==='KeyG'&&!e.repeat)board();if(walk.ride)return;",
  "if(e.code==='KeyG'&&!e.repeat)board();if(walk.ride)return;if(walk.drive){if(e.code==='KeyF'&&!e.repeat)board();walk.keys[e.code]=true;if(/^Arrow|^Space$/.test(e.code))e.preventDefault();return}")
R("if(e.code==='KeyF'&&!e.repeat)setFly(!walk.fly);","if(e.code==='KeyF'&&!e.repeat){if(!(self.DRIVE&&DRIVE.board()))setFly(!walk.fly)}")
# the divider's bushes, for cars to push through
R("const K1=new THREE.InstancedMesh(PROPS.KIT.kerb,","self.MDHEDGE=hedge;const K1=new THREE.InstancedMesh(PROPS.KIT.kerb,")
# carts, stalls, scooters and bins a car can knock over: the street props, the station carts, and their tilt when drawn
R("Rail:[]},signs=[],parked=[];","Rail:[]},signs=[],parked=[];self.MDIT=It;")
R("lod('Cart',carts);carts.forEach(c=>solid(","lod('Cart',carts);(self.MDCARTS=self.MDCARTS||[]).push(...carts);carts.forEach(c=>solid(")
R("o.rotation.set(0,t.a,0);o.scale.setScalar(t.s||1);o.updateMatrix();S.m.setMatrixAt(n,o.matrix);","o.rotation.set(t.rx||0,t.a,t.rz||0,'YXZ');o.scale.setScalar(t.s||1);o.updateMatrix();S.m.setMatrixAt(n,o.matrix);")
R("if((c.x-nx0)**2+(c.z-nz0)**2<225)return;","if((c.x-nx0)**2+(c.z-nz0)**2<225&&!self.MDLODF)return;self.MDLODF=0;")
# on foot: you stop against people and player cars
R("p.set(nx,ny,nz);MOVES.pin(p,v);","p.set(nx,ny,nz);MOVES.pin(p,v);if(self.DRIVE)DRIVE.foot(p,v);")
# leaving the game parks your car where it is
R("const exitWalk=()=>{pause(false);walk.ride=walk.boat=null;","const exitWalk=()=>{pause(false);walk.ride=walk.boat=null;if(self.DRIVE)DRIVE.reset();")
# no punches, kicks, hugs or getting hit while in a car
R("const able=()=>walk.on&&!walk.pause&&!walk.fly&&!walk.swing&&!walk.ride&&!walk.boat;","const able=()=>walk.on&&!walk.pause&&!walk.fly&&!walk.swing&&!walk.ride&&!walk.boat&&!walk.drive;")
R("const hitMe=(dx,dz)=>{if(!walk.on||walk.fly||walk.ride||walk.boat","const hitMe=(dx,dz)=>{if(!walk.on||walk.fly||walk.ride||walk.boat||walk.drive")
# traffic: waits for player cars; the walking-hero check is off while you drive; player cars drawn once per frame
R("if(walk.on){const hp=hero.position,","if(self.DRIVE)DRIVE.block(k,x,z,dx,dz,S);if(walk.on&&!walk.drive){const hp=hero.position,")
R("a.needsUpdate=true;carBody.instanceMatrix.needsUpdate=","if(self.DRIVE){DRIVE.idle(dt);DRIVE.draw()}a.needsUpdate=true;carBody.instanceMatrix.needsUpdate=")
# network: your car out, others' cars in
R("dv.setFloat32(44,a.z,true)};","dv.setFloat32(44,a.z,true);if(self.DRIVE)DRIVE.pack(dv)};")
R("tg:d.getUint8(34),hs:d.getUint8(35)};","tg:d.getUint8(34),hs:d.getUint8(35)};if(self.DRIVE)DRIVE.unpack(d,s);")
R("c.tg=b.tg;return c};","c.tg=b.tg;c.drv=b.drv;return c};")
R("else a.rope.visible=false};","else a.rope.visible=false;if(self.DRIVE)DRIVE.them(p,c,dt)};")
open(P,'w').write(s)
# the controls in the pause menu (and the hint card that shows when you get in): an "In a car" list, and two lines for touch
s=open(P).read()
R('<section><h3>In the air</h3><dl id="ka"></dl></section>','<section><h3>In the air</h3><dl id="ka"></dl></section><section><h3>In a car</h3><dl id="kc"></dl></section>')
R("keyList($('#ka'),KA);","keyList($('#ka'),KA);keyList($('#kc'),[['G','Get in, get out'],['W S','Drive, brake, reverse'],['A D','Steer'],['Space','Drift'],['H','Horn'],['V','Inside or chase view']]);")
if '<dt>Board</dt><dd>Tap the prompt</dd>' in s:
    R('<dt>Board</dt><dd>Tap the prompt</dd>','<dt>Board</dt><dd>Tap the prompt</dd><dt>Drive</dt><dd>Tap the prompt by a car, steer with the stick</dd><dt>Drift</dt><dd>Hold on the right while driving</dd>')
open(P,'w').write(s)
