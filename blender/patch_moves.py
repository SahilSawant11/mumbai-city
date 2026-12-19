# marine-drive.html: punch, kick, sit and hug (blender/real_moves.js). Run after patch_waves.py (blender/md.sh does).
# - R punches (left and right in turn), T kicks, X sits or stands, H hugs; on phones the Moves button (next to Jump) opens the four.
# - Sit takes the nearest bench or the sea wall top within about 2 m (facing the sea, legs over the edge), otherwise the ground.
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
# say when the clips have just posed the hero (on twos with the comic look), so the moves pose on top of a fresh pose
R("if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0}}else HA.m.update(dt);","if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0;HA.up=1}}else{HA.m.update(dt);HA.up=1}")
# keys list and phone buttons
R("['E','Swing'],['B','Black hole']","['E','Swing'],['R T','Punch, kick'],['X','Sit'],['H','Hug'],['B','Black hole']")
R('<button id="swing">Fly</button>','<button id="swing">Fly</button><button id="moves" type="button" aria-expanded="false">Moves</button><div id="mvs"><button type="button" data-mv="hug">Hug</button><button type="button" data-mv="sit">Sit</button><button type="button" data-mv="kick">Kick</button><button type="button" data-mv="punch">Punch</button></div>')
R("#hint{display:none;",
  "#moves{display:none;position:fixed;right:120px;bottom:40px;z-index:2;touch-action:none;width:68px;height:68px;border-radius:50%;background:var(--paper);color:var(--ink);border:4px solid var(--ink);font-weight:800;font-size:15px}"
  "#mvs{display:none;position:fixed;right:118px;bottom:122px;z-index:2;flex-direction:column;gap:8px}#mvs button{width:72px;height:46px;border-radius:23px;background:var(--paper);color:var(--ink);border:3px solid var(--ink);font-weight:800;font-size:16px;touch-action:none}"
  "@media(pointer:coarse){.walking:not(.flying) #moves{display:block}.walking:not(.flying) #mvs.on{display:flex}}"
  "body.comic #moves,body.comic #mvs button{font-family:Bangers,Mukta,system-ui,sans-serif;font-size:19px;letter-spacing:.05em;box-shadow:3px 3px 0 var(--ink)}body.comic #moves:active,body.comic #mvs button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}"
  "#hint{display:none;")
open(P,'w').write(s); print('patch_moves ok',len(s))
