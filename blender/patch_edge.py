# marine-drive.html: a real drop at the Marine Drive sea wall (option C, picked by Sahil on 24 Dec). Run last by blender/md.sh.
# - The city ground followed the map's coastline, which runs about 4 m out past the sea wall, so a flat strip of ground covered the
#   tetrapods at walking height. The land map is now cut along the wall line (60 m out to sea), so the ground ends under the seat
#   and the sea (which reads the same map) fills in: the whole tetrapod pile shows below the wall.
# - Calmer foam along the wall: a soft band painted from the wall line damps the shoreline foam there, so the water reads dark and
#   deep instead of a pale apron. Faded out over the last ~160 m at each end, so Chowpatty and Nariman Point keep their surf.
# - Tide clock moved 4 hours: high at 1 am and 1 pm, low at 7 am and 7 pm, so dusk is low tide and the drop is deepest then.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_edge: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- land map stops at the sea wall line
R("g.putImageData(id,0,0);g.globalCompositeOperation='source-atop';",
  "g.putImageData(id,0,0);"
  "{const w=C.wall||[],n=w.length/2;if(n>2){const N=[];for(let i=0;i<n;i++){const a=Math.max(0,i-1),b=Math.min(n-1,i+1),dx=w[2*b]-w[2*a],dz=w[2*b+1]-w[2*a+1],L=Math.hypot(dx,dz)||1;let nx=dz/L,nz=-dx/L;if(nx>0){nx=-nx;nz=-nz}N.push([w[2*i],w[2*i+1],nx,nz])}"
  "g.globalCompositeOperation='destination-out';g.fillStyle='#000';g.beginPath();N.forEach(([x,z],i)=>{const X=(x-bx)*sx,Y=(z-bz)*sz;i?g.lineTo(X,Y):g.moveTo(X,Y)});"
  "for(let i=n-1;i>=0;i--){const[x,z,nx,nz]=N[i];g.lineTo((x+nx*60-bx)*sx,(z+nz*60-bz)*sz)}g.closePath();g.fill()}}"
  "g.globalCompositeOperation='source-atop';")

# ---- foam damping band along the wall: uniforms first (before any shader compiles), the band painted once the map is known
R("const SEA={R:","U.uEdge={value:new THREE.DataTexture(new Uint8Array(4),1,1)};U.uEdgeB={value:new THREE.Vector4(0,0,1,1)};\nconst SEA={R:")
R("U.uTex.value=paint(M.x0,M.z0,WX,WZ,LITE?1024:2048);U.uB.value.set(M.x0,M.z0,WX,WZ);",
  "U.uTex.value=paint(M.x0,M.z0,WX,WZ,LITE?1024:2048);U.uB.value.set(M.x0,M.z0,WX,WZ);"
  "{const w=C.wall||[],n=w.length/2;if(n>44){let x0=1e9,z0=1e9,x1=-1e9,z1=-1e9;for(let i=0;i<n;i++){x0=Math.min(x0,w[2*i]);x1=Math.max(x1,w[2*i]);z0=Math.min(z0,w[2*i+1]);z1=Math.max(z1,w[2*i+1])}x0-=200;z0-=200;x1+=200;z1+=200;"
  "const TW=256,TH=Math.ceil(TW*(z1-z0)/(x1-x0)),cv=document.createElement('canvas');cv.width=TW;cv.height=TH;const g=cv.getContext('2d'),k=TW/(x1-x0);g.fillStyle='#000';g.fillRect(0,0,TW,TH);"
  "g.globalCompositeOperation='lighter';g.lineCap=g.lineJoin='round';g.strokeStyle='rgba(255,255,255,.17)';"
  "for(const m of[40,90,140,190,240,300]){g.lineWidth=m*k;g.beginPath();for(let i=20;i<n-20;i++){const X=(w[2*i]-x0)*k,Y=(w[2*i+1]-z0)*k;i>20?g.lineTo(X,Y):g.moveTo(X,Y)}g.stroke()}"
  "const t=new THREE.CanvasTexture(cv);t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;U.uEdge.value=t;U.uEdgeB.value.set(x0,z0,x1-x0,z1-z0)}}")
R("const SEAF=`uniform vec3 uSun",
  "const SEAF=`uniform sampler2D uEdge;uniform vec4 uEdgeB;float mdK(vec2 p){vec2 u=(p-uEdgeB.xy)/uEdgeB.zw;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return 0.;return texture2D(uEdge,u).r;}\nuniform vec3 uSun")
R("c=mix(c,fc,clamp(fm,0.,1.)*.88);}","c=mix(c,fc,clamp(fm,0.,1.)*.88*(1.-.75*mdK(vW.xz)));c*=1.-.18*mdK(vW.xz);}")

# ---- tide clock: low tide at dusk
R(".55*Math.cos((h-9)*Math.PI/6)",".55*Math.cos((h-13)*Math.PI/6)")
R("// tide: 0.55 m either way, high at 9 am and 9 pm on the game clock.","// tide: 0.55 m either way, high at 1 am and 1 pm, low at 7 am and 7 pm (dusk) on the game clock (blender/patch_edge.py).")
R("High tide comes at 9 am and 9 pm. Sit on the sea wall then and the spray reaches you.","High tide comes at 1 pm and 1 am. Sit on the sea wall then and the spray reaches you.")

open(P,'w').write(s)
print('patch_edge ok',len(s))
