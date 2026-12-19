# marine-drive.html: a little more life in flight. Run last (blender/md.sh does).
# Small touches on top of the existing Fly/Hover clips, pitch and bank, all in code, no new assets:
# 1. Banking also kicks in at slow flying speeds (half as much), not only once you're going fast.
# 2. A slight forward lean when drifting slowly in the air, before the full flying pose takes over.
# 3. Hovering breathes: a gentle bob up and down and a slow sway, faded out as you pick up speed.
#    The sway rides on the body's roll, so other players see it; the bob is redone on their side (blender/real_net.js).
# 4. The camera rolls a little with your bank (scaled by how far behind you it is) and, above about 110 km/h,
#    shakes very slightly as if in the wind. Camera only, so it costs nothing.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_flyfeel: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# 1 + 2: bank at slow speed too, slight forward lean while drifting
R("HA.pv.rotation.x+=((fm?fm*(1.38-Math.asin(Math.max(-1,Math.min(1,walk.v.y/(fs||1))))*.9):0)-HA.pv.rotation.x)*ez;"
  "walk.bank+=((walk.fly?-Math.max(-.9,Math.min(.9,walk.dy*1.6))*fm:0)-walk.bank)*ez;HA.pv.rotation.z=walk.bank;",
  "HA.pv.rotation.x+=((fm?fm*(1.38-Math.asin(Math.max(-1,Math.min(1,walk.v.y/(fs||1))))*.9):0)+(walk.fly?(1-fm)*.28*Math.min(1,hs/5):0)-HA.pv.rotation.x)*ez;"
  "walk.bank+=((walk.fly?-Math.max(-.9,Math.min(.9,walk.dy*1.6))*Math.max(fm,Math.min(1,hs/6)*.5):0)-walk.bank)*ez;"
  # 3: hover bob and sway
  "{const t=performance.now()/1000;HA.hv=(HA.hv||0)+((walk.fly?1-fm:0)-(HA.hv||0))*Math.min(1,dt*3);"
  "HA.pv.position.y=1+Math.sin(t*2.3)*.07*HA.hv;HA.pv.rotation.z=walk.bank+Math.sin(t*1.15)*.045*HA.hv}")

# 4: camera roll with the bank, and a faint wind shake at speed
R("cam.lookAt(aim)}}",
  "cam.lookAt(aim)}if(walk.fly){const k=Math.max(0,Math.min(1,(v.length()-30)/45)),t=performance.now()/1000;"
  "cam.rotateZ(walk.bank*.16*Math.cos(walk.yaw-look.yaw));"
  "if(k>0){cam.rotateX((Math.sin(t*23)+Math.sin(t*37)*.6)*.0022*k*k);cam.rotateY((Math.sin(t*29)+Math.sin(t*17)*.5)*.0022*k*k)}}}")

open(P,'w').write(s); print('patch_flyfeel ok',len(s))
