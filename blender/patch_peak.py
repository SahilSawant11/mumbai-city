# marine-drive.html: the sea's stripes on phones, and less drawing of things too small to see. Runs last in md.sh.
# 1. Noise: the shaders' random numbers came from fract(sin(x)*43758.5) with x in the hundreds of thousands out on the sea.
#    Many phone GPUs (Adreno, Mali) work out sin() of big numbers roughly, so whole rows of the noise came out the same:
#    horizontal stripes on the water. It is now a hash with no sin() (Dave Hoskins' hash12), which stays even at any size
#    and is a little cheaper too. Same kind of noise everywhere, so the look is the same; the random pattern itself differs.
# 2. The far sea was one 120 km square of two triangles, so its world position was spread across tens of kilometres per
#    triangle, which phones interpolate with less care. It is now a 40 x 40 grid (3 km squares), 3,200 triangles.
# 3. Map squares of repeated things (patch_opt.py) are skipped when even the biggest piece in the square would be under
#    2 pixels tall at the current resolution. Nothing you can make out goes; far squares stop costing triangles.
#    ?whole turns the map squares off, as before.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_peak: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# 1
R("const NOISE=`float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}",
  "const NOISE=`float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}")
# 2
R("const seaBig=new THREE.Mesh(new THREE.PlaneGeometry(120000,120000).rotateX(","const seaBig=new THREE.Mesh(new THREE.PlaneGeometry(120000,120000,40,40).rotateX(")
# 3
R("const t=S.radius*m4.getMaxScaleOnAxis();\n      a=Math.min(a,v.x-t);","const t=S.radius*m4.getMaxScaleOnAxis();R=Math.max(R,t);\n      a=Math.min(a,v.x-t);")
R("c.s.center.set((a+p)/2,(b+q)/2,(d+r)/2);c.s.radius=Math.hypot(p-a,q-b,r-d)/2+1;","c.s.center.set((a+p)/2,(b+q)/2,(d+r)/2);c.s.radius=Math.hypot(p-a,q-b,r-d)/2+1;c.r=R;")
R("      if(e.far)for(const q of e.C)q.m.geometry=q.s.center.distanceTo(c)-q.s.radius>e.far?q.f:q.g}",
  "      for(const q of e.C){const dq=q.s.center.distanceTo(c)-q.s.radius;q.m.visible=dq<q.r*KD;if(e.far)q.m.geometry=dq>e.far?q.f:q.g}}")
# how far a piece of radius 1 stays at least 2 pixels tall: view height in pixels / (2 * tan(fov / 2) * 2 px), radius doubled for its height
R("    for(let i=L.length;i--;){const e=L[i],o=e.src;if(o.count!==e.n)",
  "    const KD=Math.max(200,(typeof rtS!=='undefined'?rtS.height:innerHeight)/(2*Math.tan(cam.fov*Math.PI/360)));\n    for(let i=L.length;i--;){const e=L[i],o=e.src;if(o.count!==e.n)")
open(P,'w').write(s);print('patch_peak ok',len(s))
