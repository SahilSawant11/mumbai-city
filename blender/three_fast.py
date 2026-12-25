# Makes assets/lib/three-r128-fast.js: three.js r128 and the four helpers the game uses, in one file on our own site (MIT, licence kept on top).
# Run by hand only when this file changes; the result is committed. One change to three.js:
#   r128 set up every instanced batch's whole vertex layout again on every draw (about 3,300 calls a frame here for 300 draws).
#   Now it is set up again only when one of its buffers is a different one, when any buffer has been thrown away since,
#   or when the shader reads a value that is shared between shaders (as before). Later three.js versions do the same.
import hashlib,os,urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J='https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/'
get=lambda u:urllib.request.urlopen(u,timeout=60).read()
b=get('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js')
assert hashlib.sha256(b).hexdigest()=='9274bbcec8d96168626c732b5d31c775aa8cfb7eaa0599bec0c175908a2c1ce2','three.js is not the file this was written for'
s=b.decode()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('three_fast: expected %d, found %d: %r'%(n,c,a))
    s=s.replace(a,b)
R("!0===r.isInstancedMesh&&(_=!0),null!==x&&n.update(x,34963),_&&(!function(r,s,a,o){",
  "if(!0===r.isInstancedMesh){const e=n.get(r.instanceMatrix),i=r.instanceColor?n.get(r.instanceColor):void 0,s=e&&e.buffer,o=i&&i.buffer;"
  "(!a||!s||c.shared||c.im!==s||c.ic!==o||c.gone!==t.__gone)&&(_=!0),c.im=s,c.ic=o,c.gone=t.__gone}"
  "null!==x&&n.update(x,34963),_&&(t.__shared=!1,!function(r,s,a,o){")
R("const n=h[e];if(void 0!==n)switch(n.length)","const n=h[e];if(void 0!==n&&(t.__shared=!0),void 0!==n)switch(n.length)")
R("}(r,l,u,y),null!==x&&t.bindBuffer(34963,n.get(x).buffer))}","}(r,l,u,y),c.shared=t.__shared,null!==x&&t.bindBuffer(34963,n.get(x).buffer))}")
i=s.count("t.deleteBuffer(");assert i==1,i
s=s.replace("t.deleteBuffer(","t.__gone=(t.__gone||0)+1,t.deleteBuffer(")
out=[s]+[get(J+u).decode() for u in('controls/OrbitControls.js','loaders/GLTFLoader.js','utils/SkeletonUtils.js','loaders/RGBELoader.js')]
os.makedirs(ROOT+'/assets/lib',exist_ok=True)
open(ROOT+'/assets/lib/three-r128-fast.js','w').write('\n;\n'.join(out));print('three_fast ok')
