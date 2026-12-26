# marine-drive.html: about a quarter fewer triangles, same picture. Runs last in md.sh.
# Tetrapods: three.js r128 never skips instanced meshes that are out of view unless told to, so the whole sea wall's pile was drawn
#    every frame, once for the picture and once for the near shadow map. Each 100 m chunk is now skipped when it is out of view.
# Tried and dropped: cutting more batches into (smaller) map squares. Few triangles saved, many more draw calls, no gain measured.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_tris: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
R("for(const g of[GN,GF])g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,-.6,0),RS);",
  "for(const g of[GN,GF])g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,-.6,0),RS+3);")
R("for(const m of[mN,mF])m.userData.noCast=true;L.addLevel(mN,0);",
  "for(const m of[mN,mF]){m.userData.noCast=true;m.frustumCulled=true}L.addLevel(mN,0);")
open(P,'w').write(s); print('patch_tris ok',len(s))
