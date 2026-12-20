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
# 4. Phones: Girgaon buildings more than 100 m behind the Marine Drive row (BE) keep their shape, walls, colours, balconies
#    and roof layout, but lose what can't be seen from that far: per-floor mouldings (street and roof bands stay), AC boxes,
#    and some roundness on water tanks, pots and plants. The random layout is untouched, so nothing moves or recolours.
s=open(F).read()
R("   const turn=(x,z,y,pr,col,m=14)=>{","   let LO=false;\n   const turn=(x,z,y,pr,col,m=14)=>{if(LO)m=Math.min(m,7);")
R("N=r>.6?26:18;","N=LO?8:r>.6?26:18;")
R("DB.forEach((b,k)=>{at(b.x,b.z);let sd=4001+k*2861;","DB.forEach((b,k)=>{at(b.x,b.z);LO=LITE&&!/[?&]full(&|$)/.test(location.search)&&b.x-BE(b.z)>100;let sd=4001+k*2861;")
R("if(st!==4)for(let f=F0+1;f<F1;f++)lip(op","if(LO);else if(st!==4)for(let f=F0+1;f<F1;f++)lip(op")
R("box(x0+ux*s+ox*.22,z0+uz*s+oz*.22,ux,uz,.8,.42,y,y+.52,LN(0xc9c4b8))","LO||box(x0+ux*s+ox*.22,z0+uz*s+oz*.22,ux,uz,.8,.42,y,y+.52,LN(0xc9c4b8))")
R("   // lanes: worn paving under everything in the block","   LO=false;\n   // lanes: worn paving under everything in the block")
open(F,"w").write(s);print("patch_lean far ok",len(s))
# 5. Phones: the close-up version of each Marine Drive building (2.5 MB each, 81 MB for all 32) is made when you come
#    within 170 m and let go past 280 m, one per frame at most. It still only shows inside ~100 m, as before; the plain
#    far version is always there. ?full in the link keeps the old way (all made at load).
s=open(F).read()
R("const N=mk(true),F=mk(false);N.visible=false;mdB.push({x:b.x,z:b.z,N,F,r:Math.hypot(b.W,b.D)/2});return[N.geometry.index.count/3,F.geometry.index.count/3]};",
  "const lz=LITE&&!/[?&]full(&|$)/.test(location.search),N=lz?null:mk(true),F=mk(false);if(N)N.visible=false;mdB.push({x:b.x,z:b.z,N,F,r:Math.hypot(b.W,b.D)/2,mk:lz?mk:null});return[N?N.geometry.index.count/3:0,F.geometry.index.count/3]};")
R("const mdLOD=()=>{const c=cam.position;for(const b of mdB){const d=Math.hypot(b.x-c.x,b.z-c.z,c.y*.6)-b.r,n=d<(b.N.visible?105:95);b.N.visible=n;b.F.visible=!n}};",
  "const mdLOD=()=>{const c=cam.position;let one=0;for(const b of mdB){const d=Math.hypot(b.x-c.x,b.z-c.z,c.y*.6)-b.r;\n"
  "  if(b.mk){if(!b.N&&d<170&&!one){one=1;b.N=b.mk(true);b.N.visible=false}else if(b.N&&d>280){scene.remove(b.N);b.N.geometry.dispose();b.N=null}}\n"
  "  const n=!!b.N&&d<(b.N.visible?105:95);if(b.N)b.N.visible=n;b.F.visible=!n}};")
open(F,"w").write(s);print("patch_lean md ok",len(s))
