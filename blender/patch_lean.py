# Lighter loading, mostly for phones. Runs last in md.sh. Nothing here changes how the city looks.
# 1. Phones load the wall atlases at half size (textures/wall_*-phone.jpg, 1536 px). They used to fetch the 3072 px
#    pictures (about 113 MB once the browser unpacks them) and then halve them on a canvas.
# 2. The parks/pitches/water/sand mask for the Girgaon block only scans cells inside that block. It used to walk every
#    square metre of every park and sea outline in the city and throw almost all of it away (about a fifth of the load).
# 3. The Art Deco building kit lets go of its plain number lists once its mesh is made (about 22 MB kept for nothing).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=ROOT+"/marine-drive.html";s=open(F).read()
def R(a,b,n=1):
  global s
  c=s.count(a);assert c==n,(c,a[:110]);s=s.replace(a,b)
# 1
R("i.src='textures/'+n+'.jpg?v=1'}),blank=","i.src='textures/'+n+(LITE?'-phone':'')+'.jpg?v=1'}),blank=")
R("const WA=LITE?A[0].width>>1:A[0].width,","const WA=LITE&&A[0].width>2048?A[0].width>>1:A[0].width,")
# 2
R("const fill=(q,v)=>{let a=1e9,b=-1e9,c=1e9,d=-1e9;for(let i=0;i<q.length;i+=2){a=Math.min(a,q[i]);b=Math.max(b,q[i]);c=Math.min(c,q[i+1]);d=Math.max(d,q[i+1])}for(",
  "const fill=(q,v)=>{let a=1e9,b=-1e9,c=1e9,d=-1e9;for(let i=0;i<q.length;i+=2){a=Math.min(a,q[i]);b=Math.max(b,q[i]);c=Math.min(c,q[i+1]);d=Math.max(d,q[i+1])}a=Math.max(a,BR[0]);b=Math.min(b,BR[2]-1);c=Math.max(c,BR[1]);d=Math.min(d,BR[3]-1);for(")
# 3
R("const km=new THREE.Mesh(g,bm.material);km.frustumCulled=false;scene.add(km)}",
  "const km=new THREE.Mesh(g,bm.material);km.frustumCulled=false;scene.add(km);KB.P=KB.N=KB.U=KB.B=KB.C=KB.I=[]}")
open(F,"w").write(s);print("patch_lean ok",len(s))
