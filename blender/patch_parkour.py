# marine-drive.html: parkour (blender/real_parkour.js moves you; the poses are in blender/real_moves.js). Run last by blender/md.sh.
# - Vault: jog or run into something under about 1.25 m (bench, railing, cart) and you vault it.
# - Ledge grab: push into anything whose top is about 0.75 to 3.4 m up and you grab the edge, pull up and stand on top
#   (a quick climb up when it is low). Taller walls still climb the old way.
# - Wall run: jump while running along a building wall; jump again (on phones, flick up) to kick off it.
# - Landing roll: a big drop while moving rolls you out of it at speed; standing still it is a hard landing.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_parkour: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# the code, after the moves it plays
R("// ---- multiplayer (blender/real_net.js",open(ROOT+'/blender/real_parkour.js').read()+"// ---- multiplayer (blender/real_net.js")
# in the air: the wall run carries you instead of the usual gravity and steering
R("else{v.y-=(walk.swing?24:20)*dt;v.addScaledVector(mv,im*dt*(walk.swing?11:5))}","else if(!PK.air(dt,v,im,jp)){v.y-=(walk.swing?24:20)*dt;v.addScaledVector(mv,im*dt*(walk.swing?11:5))}")
# running into a wall: grab its edge if it is in reach, else the old climb
R("if(im>0){v.y=Math.max(v.y,Math.min(15,8+into*.45));walk.climb=.3;walk.onG=false;walk.over=.35}","if(im>0&&!PK.on()&&!PK.wall()&&!PK.ledge(-wx,-wz)){v.y=Math.max(v.y,Math.min(15,8+into*.45));walk.climb=.3;walk.onG=false;walk.over=.35}")
R("if(hitW&&im>0&&!walk.swing&&!walk.fly){v.y=Math.max(v.y,9);","if(hitW&&im>0&&!walk.swing&&!walk.fly&&!PK.on()&&!PK.wall()&&!PK.ledge(mv.x,mv.z)){v.y=Math.max(v.y,9);")
# something low in the way: vault it; something chest to head high: climb onto it
R("if(run&&im>0&&walk.onG&&t<1.7){v.y=6.6;walk.onG=false}","if(im>0&&walk.onG&&!PK.on()&&!PK.roll()){if(t<1.25&&(run||PK.due()||Math.hypot(v.x,v.z)>3.2)){PK.vault(v,t);ny=p.y+v.y*dt}else if(t>.7&&t<3.4)PK.ledge(nx-p.x,nz-p.z)}")
# while climbing, the climb says where you are
R("[nx,ny,nz]=edge(nx,ny,nz,v);","[nx,ny,nz]=PK.on()?PK.step(dt,v):edge(nx,ny,nz,v);")
# touching down: roll out of a big drop
R("else if(ny<=g){ny=g;if(v.y<0)v.y=0;walk.onG=true;walk.dj=true;","else if(ny<=g){if(!walk.onG)PK.land(v);ny=g;if(v.y<0)v.y=0;walk.onG=true;walk.dj=true;")
R("if(walk.swing&&v.y<=0)walk.swing=null}else walk.onG=ny<=g+.05;","if(walk.swing&&v.y<=0)walk.swing=null}else{if(!walk.onG&&ny<=g+.05)PK.land(v);walk.onG=ny<=g+.05}")
# phones: a flick up while wall running kicks off the wall instead of taking off
R("else if(walk.onG)press('Space',160);else fly()","else if(walk.onG||PK.wall())press('Space',160);else fly()")
open(P,'w').write(s)
