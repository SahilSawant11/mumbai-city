# marine-drive.html: only Marine Drive (Princess Street flyover end to Nariman Point end), cut out of core-real.html so it can be published.
# Run after patch_real.py. Writes marine-drive.html, data/md.json, models/md-landmarks.json, assets/md/*.webp. blender/md_dist.sh then packs dist/marine-drive.
import json,re,os,subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z0,Z1=2900,5250                      # where you can go, along the bay and round Nariman Point
C=json.load(open(ROOT+'/data/city-core.json'))
cen=lambda q:(sum(q[::2])/(len(q)//2),sum(q[1::2])/(len(q)//2))
ids=[706,707,693,392,393,391,1127,3940,835,1109,1094,1119,383,381,380,384,376,4119,4142,382,372,4123,4134,378,1069,4132,1038,1054,986,969]
K=set(ids)|set(C['hide'])|{68,188}; n=0
for i,b in enumerate(C['b']):
    x,z=cen(b[2:])
    if i in K or (x<1150 and 2150<z<5100) or (b[0]>=24 and x<2300): n+=1; continue
    C['b'][i]=[0,0]+[round(x,1),round(z,1)]*3
C['f']=[f for f in C['f'] if f[1]<1150 and 2150<f[2]<5100]
inb=lambda x,z,m:150-m<x<800+m and Z0-m<z<Z1+m
near=lambda l,m:any(inb(l[i],l[i+1],m) and (l[i+1]<4740 or l[i]<730) for i in range(0,len(l),2))   # round Nariman Point only the roads near the playable part
for k in C['roads']:
    ix=[i for i,l in enumerate(C['roads'][k]) if near(l,260)]
    if C.get('ow') and k in C['ow']: C['ow'][k]=[C['ow'][k][i] for i in ix]
    C['roads'][k]=[C['roads'][k][i] for i in ix]
C['rail']=[l for l in C['rail'] if near(l,400)]
C['bridges']=[l for l in C['bridges'] if near(l,200)]
C.pop('pf',None); C['lm']={}
C['meta']['core']=[-260,2650,1200,2600]   # detailed ground and street props, down to the tip of Nariman Point
json.dump(C,open(ROOT+'/data/md.json','w'),separators=(',',':'))
L=json.load(open(ROOT+'/models/landmarks-core.json'))
for k in('CST','Taj','BMC','Museum','Gateway'): L.pop(k,None)
json.dump(L,open(ROOT+'/models/md-landmarks.json','w'),separators=(',',':'))
print('buildings',n,'roads',{k:len(v) for k,v in C['roads'].items()},'rail',len(C['rail']))
# ---------------------------------------------------------------- scans at 1K webp
os.makedirs(ROOT+'/assets/md',exist_ok=True)
S=re.findall(r"\['t?n?\w+','(\w+_[dn])'",open(ROOT+'/core-real.html').read())
todo=[f for f in S if not os.path.exists(f'{ROOT}/assets/md/{f}.webp')]
if todo:
    py="import bpy,sys\nfor a in %r:\n i=bpy.data.images.load(a[0]);i.colorspace_settings.name='Non-Color';i.scale(1024,int(1024*i.size[1]/i.size[0]));i.filepath_raw=a[1];i.file_format='WEBP';i.save(quality=a[2])"%([(f'{ROOT}/assets/real/{f}.jpg',f'{ROOT}/assets/md/{f}.webp',88 if f.endswith('_n') else 80) for f in todo],)
    subprocess.run(['blender','-b','--factory-startup','--python-expr',py],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
# ---------------------------------------------------------------- page
s=open(ROOT+'/core-real.html').read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
R("'data/city-core.json?v=2'","'data/md.json?v=2'"); R("'models/landmarks-core.json?v=4'","'models/md-landmarks.json?v=4'")
R("['G','Board or leave a train or ferry'],","")
R("getGLB('models/props-core.gltf.json?v=2'),getGLB('models/people-core.gltf.json?v=1'),pplLoad()","pplLoad()"); R(".then(([a,b])=>{a.scene.children.push(...b.scene.children);return a})","")
R("propLoad(PG);","")
R("load('assets/real/'+f+'.jpg'","load('assets/md/'+f+'.webp'")
R("if(beach)beach(solid","if(0)beach(solid"); R("if(colaba){","if(0){")
s=re.sub(r"<title>.*?</title>","<title>Marine Drive, Mumbai</title>",s,count=1)
s=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1Walk and fly around a realistic Marine Drive, Mumbai, in the browser.',s,count=1)
R('<span lang="mr">मुंबई</span> Mumbai at dusk','<span lang="mr">मरीन ड्राइव्ह</span> Marine Drive'); R("h1 span{display:block;font-size:68px;","h1 span{display:block;font-size:50px;")
R("Roam the real streets, on foot or in the air","Mumbai's sea front, on foot or in the air"); R("Loading Mumbai map data…","Loading Marine Drive…",2)
R("#labs{position:fixed;","#labs{display:none;position:fixed;")
# stops on the promenade, eight metres in from the sea wall
W=C['wall']; LA=lambda z:18.97-z/110574; import math; KX=111320*math.cos(math.radians(18.97)); LO=lambda x:72.82+x/KX
P=[(W[i],W[i+1]) for i in range(0,len(W),2)]
def at(z):
    i=min(range(1,len(P)-1),key=lambda i:abs(P[i][1]-z)+(0 if P[i][0]>100 or P[i][1]>2700 else 1e4)); (x0,z0),(x1,z1)=P[i-1],P[i+1]; l=math.hypot(x1-x0,z1-z0); nx,nz=(z1-z0)/l,-(x1-x0)/l
    if nx<0: nx,nz=-nx,-nz
    return P[i][0]+nx*8,P[i][1]+nz*8
V=[]
for en,mr,z,to in(('Flyover end','फ्लायओव्हर',2990,3300),('Wankhede','वानखेडे',3400,3100),('Churchgate end','चर्चगेट',3850,3500),('Nariman Point','नरीमन पॉइंट',4880,4300)):
    (x,zz),(x2,z2)=at(z),at(to); V.append(f"['{en}','{mr}',L({LA(zz-60 if to<z else zz+60):.6f},{LO(x-45):.6f},16),L({LA(z2):.6f},{LO(x2+45):.6f},8),[{LA(zz):.6f},{LO(x):.6f}],[{LA(z2):.6f},{LO(x2):.6f}],0,0,1]")
a=s.index("const VW=[["); b=s.index("START=2;",a); s=s[:a]+"const VW=["+",\n  ".join(V)+"],START=1;"+s[b+8:]
# the edge: a soft stop with a word about it, a ceiling for flying
a=s.index("const HERE=["); edge=[[round(x,1),round(z,1)] for x,z in P if Z0-40<z<Z1+60][::6]
s=s[:a]+"""const EDGE=%s.sort((a,b)=>a[1]-b[1]),edgeX=z=>{let i=1;while(i<EDGE.length-1&&EDGE[i][1]<z)i++;const a=EDGE[i-1],b=EDGE[i],t=Math.max(0,Math.min(1,(z-a[1])/(b[1]-a[1]||1)));return a[0]+(b[0]-a[0])*t};
let edT=0;const edgeEl=document.createElement('div');edgeEl.style.cssText='position:fixed;z-index:2;left:50%%;bottom:120px;transform:translateX(-50%%);font-weight:700;font-size:18px;text-shadow:0 1px 8px rgba(0,0,0,.8);opacity:0;transition:opacity .4s;pointer-events:none;text-align:center';edgeEl.textContent='The map ends here for now';document.body.appendChild(edgeEl);
const edge=(x,y,z,v)=>{const Z=Math.max(%d,Math.min(%d,z)),e=edgeX(Z),X=Math.max(e-260,Math.min(Math.max(e+215,470),x)),Y=Math.min(y,130);if(X!==x)v.x=0;if(Z!==z)v.z=0;if(Y!==y&&v.y>0)v.y=0;const hit=X!==x||Z!==z;if(hit)edT=performance.now();const o=performance.now()-edT<1400&&edT?'1':'0';if(edgeEl.style.opacity!==o)edgeEl.style.opacity=o;return[X,Y,Z]};
"""%(json.dumps(edge),Z0,Z1)+s[a:]
# the first start: on the roof of the first Art Deco block at the north end of Marine Drive (20 m, seaward edge), looking south down the whole Queen's Necklace to Nariman Point
R("const[,,,,[a,o],[fa,fo]]=VW[START],p=L(a,o),f=L(fa,fo);bodyY=1e9;","const p={x:353.5,z:2930},f={x:60,z:4700};bodyY=1e9;")
R("  const g=gAt(nx,nz);\n  if(walk.fly){walk.onG=false;","  [nx,ny,nz]=edge(nx,ny,nz,v);\n  const g=gAt(nx,nz);\n  if(walk.fly){walk.onG=false;")
# ---------------------------------------------------------------- phones: a lighter page so iPhone Safari does not run out of memory and reload
# LITE is on for touch screens, or on any machine with ?lite in the address (to try it on the Mac). Desktop stays as it was.
R("const ren=new THREE.WebGLRenderer({canvas:cv,antialias:false});\nren.setPixelRatio(Math.min(devicePixelRatio,2));",
"""const LITE=matchMedia('(pointer:coarse)').matches||/[?&]lite\\b/.test(location.search),SHR=LITE?1024:2048,NH=LITE?50:70;
let ren;try{const o={alpha:false,depth:true,stencil:true,antialias:false,premultipliedAlpha:true,preserveDrawingBuffer:false,powerPreference:'default'},gl=cv.getContext('webgl2',o)||cv.getContext('webgl',o);if(!gl)throw Error('no WebGL');
  // phones: report a 1024 px texture limit (2048 brought the iPhone reloads back), so three.js shrinks any image or canvas texture bigger than that before upload (the ground paint is held to 1024 below)
  if(LITE){const gp=gl.getParameter.bind(gl);gl.getParameter=q=>q===gl.MAX_TEXTURE_SIZE?Math.min(1024,gp(q)):gp(q)}
  ren=new THREE.WebGLRenderer({canvas:cv,context:gl,antialias:false})}catch(e){msg.textContent='This browser cannot show 3D. Check that WebGL is turned on, or try another browser.';throw e}
ren.setPixelRatio(LITE?Math.min(devicePixelRatio,1.5):Math.min(devicePixelRatio,2));let noGlow=0;""")
# phones: when the frame rate drops, turn the glow off first, then lower resolution, never below 1 pixel per CSS pixel
R("else if(ftA>(adj.cap||24)&&rs>.66&&nowT>adj.hold){adj.t=ftA;adj.r=rs;rs=Math.max(.65,rs-.12);fit()}",
  "else if(LITE&&!noGlow&&ftA>(adj.cap||24)){noGlow=1;for(const r of[rtA,rtC]){ren.setRenderTarget(r);ren.clear(true,false,false)}ren.setRenderTarget(null)}else if(ftA>(adj.cap||24)&&rs>(LITE?1/ren.getPixelRatio()+.01:.66)&&nowT>adj.hold){adj.t=ftA;adj.r=rs;rs=Math.max(LITE?1/ren.getPixelRatio():.65,rs-.12);fit()}")
R("  quad.material=mBright;ren.setRenderTarget(rtA);ren.render(qs,qc);\n  for(const k of[1,2])","  if(!noGlow){quad.material=mBright;ren.setRenderTarget(rtA);ren.render(qs,qc);\n  for(const k of[1,2])")
R("B(rtA,rtD,1/w,0);B(rtD,rtC,0,1/h);B(rtC,rtD,2.2/w,0);B(rtD,rtC,0,2.2/h)}","B(rtA,rtD,1/w,0);B(rtD,rtC,0,1/h);B(rtC,rtD,2.2/w,0);B(rtD,rtC,0,2.2/h)}}")
# the glow targets are cleared when they are resized while the glow is off
R("mFinal.uniforms.uPx.value.set(1/w,1/h);mBright.uniforms.uPx.value.set(1/w,1/h)};","mFinal.uniforms.uPx.value.set(1/w,1/h);mBright.uniforms.uPx.value.set(1/w,1/h);if(noGlow){for(const r of[rtA,rtC]){ren.setRenderTarget(r);ren.clear(true,false,false)}ren.setRenderTarget(null)}};")
# shadow maps: 1024 px on phones (the shaders read the size from SHR); the near map covers 50 m instead of 70 m so its shadows stay close to desktop sharpness
R("new THREE.OrthographicCamera(-70,70,70,-70,1700,2250)","new THREE.OrthographicCamera(-NH,NH,NH,-NH,1700,2250)")
R("shRender(sCam2,sRT2,U.uSM2.value,70,f,true)","shRender(sCam2,sRT2,U.uSM2.value,NH,f,true)")
R("new THREE.WebGLRenderTarget(2048,2048,{depthBuffer:true,depthTexture:new THREE.DepthTexture(2048,2048,","new THREE.WebGLRenderTarget(SHR,SHR,{depthBuffer:true,depthTexture:new THREE.DepthTexture(SHR,SHR,",2)
R("const t=2*half/2048;","const t=2*half/SHR;")
for key,n in (("const SHF=`",6),("q.xy+=jt/2048.",4)):
    i=s.index(key); a=s.rfind('`',0,i+len(key)); b=s.index('`',i+len(key)); seg=s[a:b]
    assert seg.count('2048.')==n,(key,seg.count('2048.')); s=s[:a]+seg.replace('2048.','${SHR}.')+s[b:]
# ground paint stays at 1024 px on phones
R("paint(M.x0,M.z0,WX,WZ,2048)","paint(M.x0,M.z0,WX,WZ,LITE?1024:2048)")
R("Math.min(3072,ren.capabilities.maxTextureSize)","(LITE?1024:Math.min(3072,ren.capabilities.maxTextureSize))",2)
# wall atlas: 384 px tiles become 192 px on phones (two 64-layer arrays, about 100 MB of GPU memory down to 25; 288 px brought the reloads back), and the CPU copy is dropped once uploaded
R("const S=A[0].width/8,n=S*S*4,c=document.createElement('canvas');c.width=A[0].width;c.height=S;","const WA=LITE?A[0].width>>1:A[0].width,S=WA/8,n=S*S*4,c=document.createElement('canvas');c.width=WA;c.height=S;")
R("const D=A.map(i=>{g.drawImage(i,0,-r*S);","const D=A.map(i=>{g.drawImage(i,0,-r*S,WA,WA);")
R("t.unpackAlignment=4;t.needsUpdate=true;return t};tu.tA.value=mk(a)","t.unpackAlignment=4;t.needsUpdate=true;if(LITE)t.onUpdate=()=>{t.image.data=null;t.onUpdate=null};return t};tu.tA.value=mk(a)")
# ---------------------------------------------------------------- multiplayer: other players through the room server in server/ (blender/real_net.js), chat, cards and sign-in (blender/real_social.js)
R('examples/js/loaders/GLTFLoader.js"></script>','examples/js/loaders/GLTFLoader.js"></script>\n<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/utils/SkeletonUtils.js"></script>')
R("HA.a[c.name]=a})};","HA.a[c.name]=a});HA.G=G};")
R("const walkBtn=$('#walk');",open(ROOT+'/blender/real_social.js').read()+open(ROOT+'/blender/real_net.js').read()+"const walkBtn=$('#walk');")
R("if(walk.on)stepWalk(dt);","if(walk.on)stepWalk(dt);if(NET)NET.step(dt);")
R("ren.render(hero,cm);ren.autoClear=ac;HA.meshes.forEach((m,i)=>{m.material=ms[i]})}","ren.render(hero,cm);ren.autoClear=ac;HA.meshes.forEach((m,i)=>{m.material=ms[i]})}if(small&&NET)NET.shadow(cm);")
R("quad.material=mFinal;ren.setRenderTarget(null);ren.render(qs,qc)}","quad.material=mFinal;ren.setRenderTarget(null);ren.render(qs,qc);if(NET)NET.over()}")
# ---------------------------------------------------------------- GTA-style controls: over-the-shoulder camera, jog by default (Shift sprints, Alt walks), weight in starts and turns, Space only jumps, a phone stick that comes to the thumb
R("const look={yaw:0,pitch:.25,dist:7,last:0,drag:null,moved:0};","const look={yaw:0,pitch:.25,dist:7,last:0,drag:null,moved:0,sh:0},aim=new THREE.Vector3();")
R("ctl.enabled=false;look.yaw=walk.yaw+Math.PI;look.pitch=.25;look.dist=7;","ctl.enabled=false;look.yaw=walk.yaw+Math.PI;look.pitch=.16;look.dist=5.2;")
R("['W A S D','Walk'],['Shift','Run'],['Space','Jump, twice to take off'],","['W A S D','Move'],['Shift','Sprint'],['Alt','Walk'],['Space','Jump'],")
# moving: where the camera faces, not where the (shoulder-offset) camera sits
R("run=k.ShiftLeft||k.ShiftRight||Math.hypot(j.x,j.y)>.92;\n  fw.set(ctl.target.x-cam.position.x,0,ctl.target.z-cam.position.z).normalize();",
  "run=k.ShiftLeft||k.ShiftRight||Math.hypot(j.x,j.y)>.92,slow=k.AltLeft||k.AltRight;\n  fw.set(-Math.sin(look.yaw),0,-Math.cos(look.yaw));")
# Space no longer takes off: flying is on F (and the Fly button on phones); no double jump
R("  if(jp&&!walk.onG&&!walk.fly&&!walk.swing)setFly(true);\n","")
R("else{if(jp&&walk.dj&&!walk.swing){v.y=8.5;walk.dj=false}v.y-=","else{v.y-=")
# on foot: jog 4.2 m/s, sprint 8.5, walk 1.6; a half-pushed stick walks. Speeding up takes a moment, stopping a little less
R("else if(walk.onG&&!walk.swing){const sp=im*(run?9:2.8);const gr=Math.hypot(v.x,v.z)>sp+3?3.2:10;",
  "else if(walk.onG&&!walk.swing){const jm=Math.hypot(j.x,j.y),sp=!im?0:run?8.5:slow?1.6:jm>0?4.2*Math.min(1,im/.7):4.2,hv=Math.hypot(v.x,v.z),gr=hv>sp+3?3.2:sp>hv?(run?3.4:5.5):8;")
# a sprinting turn is a wider arc
R("walk.dy=d;walk.yaw+=d*Math.min(1,dt*10)}","walk.dy=d;walk.yaw+=d*Math.min(1,dt*(walk.onG&&hs>6?7:10))}")
R("  ctl.target.set(p.x,p.y+1.5,p.z);\n  if(hs>1.5&&","  ctl.target.set(p.x,p.y+1.6,p.z);\n  if(hs>1.5&&")
# camera over the right shoulder on foot (centred while flying or swinging), pulled in where a wall is beside it
R("cam.position.lerp(dv,1-Math.exp(-dt*14));cam.lookAt(ctl.target)}",
  "{const sh=walk.fly||walk.swing?0:.55*Math.min(1,dd/dist),rx=Math.cos(look.yaw),rz=-Math.sin(look.yaw);look.sh+=((world.topAt(dv.x+rx*sh*1.6,dv.z+rz*sh*1.6)>dv.y-.4?0:sh)-look.sh)*Math.min(1,dt*6);dv.x+=rx*look.sh;dv.z+=rz*look.sh;cam.position.lerp(dv,1-Math.exp(-dt*14));aim.set(ctl.target.x+rx*look.sh,ctl.target.y,ctl.target.z+rz*look.sh);cam.lookAt(aim)}}")
# Alt walks without opening the browser menu
R("walk.keys[e.code]=true;if(/^Arrow|^Space$/.test(e.code))e.preventDefault()});","walk.keys[e.code]=true;if(/^Arrow|^Space$|^Alt/.test(e.code))e.preventDefault()});")
R("addEventListener('keyup',e=>{walk.keys[e.code]=false;if(walk.on&&e.code==='Space')e.preventDefault()});","addEventListener('keyup',e=>{walk.keys[e.code]=false;if(walk.on&&/^(Space|AltLeft|AltRight)$/.test(e.code))e.preventDefault()});")
# phones: a touch on the left of the screen brings the stick to the thumb; the right side still drags the camera. Pushed to the edge it sprints
R("const hold=(el,on,off)=>","""{let jid=null;
 addEventListener('pointerdown',e=>{if(!walk.on||walk.pause||e.pointerType!=='touch'||jid!==null||e.clientX>innerWidth*.45||e.target!==cv&&!joy.contains(e.target))return;
   jid=e.pointerId;const r=joy.getBoundingClientRect(),w=r.width/2,h=r.height/2;joy.style.left=Math.max(8,Math.min(innerWidth*.45-w,e.clientX-w))+'px';joy.style.top=Math.max(8,Math.min(innerHeight-2*h-8,e.clientY-h))+'px';joy.style.bottom='auto';
   e.stopPropagation();e.preventDefault();joyMove(e)},true);
 addEventListener('pointermove',e=>{if(e.pointerId===jid){e.stopPropagation();joyMove(e);knob.style.background=Math.hypot(walk.joy.x,walk.joy.y)>.92?'var(--red)':''}},true);
 const up=e=>{if(e.pointerId!==jid)return;jid=null;e.stopPropagation();joyEnd();knob.style.background='';joy.style.left=joy.style.top=joy.style.bottom='';look.moved=99};
 addEventListener('pointerup',up,true);addEventListener('pointercancel',up,true)}
const hold=(el,on,off)=>""")
# phones: let go of each decoded picture once it is on the GPU, and halve the sky.
# Cars, people, ground and the hero keep about 250 MB of decoded pictures in page
# memory otherwise, which is what made iPhone Safari close the tab.
R("const LITE=matchMedia('(pointer:coarse)').matches||/[?&]lite\\b/.test(location.search),SHR=LITE?1024:2048,NH=LITE?50:70;\n",
  "const LITE=matchMedia('(pointer:coarse)').matches||/[?&]lite\\b/.test(location.search),SHR=LITE?1024:2048,NH=LITE?50:70;\n"
  "// phones: once a picture is on the GPU, drop the decoded copy kept in page memory\n"
  "if(LITE){const LD=THREE.TextureLoader.prototype.load,DOT=document.createElement('canvas');DOT.width=DOT.height=1;\n"
  "  THREE.TextureLoader.prototype.load=function(u,ok,pr,er){const t=LD.call(this,u,ok,pr,er);t.onUpdate=()=>{t.image=DOT;t.onUpdate=null};return t}}\n"
  "// phones: half-size sky (every other texel), and no page copy once uploaded\n"
  "const halfSky=t=>{const I=t.image,W=I.width,w=W>>1,h=I.height>>1,D=I.data,k=D.length/(W*I.height),o=new D.constructor(w*h*k);\n"
  "  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*2*W+x*2)*k,j=(y*w+x)*k;for(let c=0;c<k;c++)o[j+c]=D[i+c]}\n"
  "  t.image={data:o,width:w,height:h};t.onUpdate=()=>{t.image={data:null,width:w,height:h};t.onUpdate=null}};\n")
R("t.generateMipmaps=false;U.tSky.value=t;","t.generateMipmaps=false;if(LITE)halfSky(t);U.tSky.value=t;")
# phones that still run slow: cheaper screen effects, then lower resolution.
# Order when the frame rate falls: glow off, resolution down to 1 screen pixel,
# low effects (no shading of corners, a lighter water reflection), then down to
# 0.7. ?fps in the link shows a frame-rate counter.
R("for(int i=0;i<16;i++){float a=float(i)*2.39996,r=sqrt(float(i)+.5)*.85;","for(int i=0;i<${LITE?8:16};i++){float a=float(i)*2.39996,r=sqrt(float(i)+.5)*${LITE?'1.2':'.85'};")
R("s/=16.;return mix(s,1.,","s/=${LITE?8:16}.;return mix(s,1.,")
R("float ao=0.;if(d<400.){","float ao=0.;if(d<400.&&uLq<.5){")
R("for(int k=0;k<14;k++){","for(int k=0;k<14;k++){if(uLq>.5&&k>2)break;")
R("rc=mix(sc/14.,","rc=mix(sc/(uLq>.5?3.:14.),")
R("let bw=1,bh=1,rs=1,ftA=16,",
  "mFinal.fragmentShader='uniform float uLq;\\n'+mFinal.fragmentShader;mFinal.uniforms.uLq={value:0};\n"
  "const LQ={on:0,set(v){LQ.on=v;mFinal.uniforms.uLq.value=v}};\n"
  "// ?fps: a small counter to see where the time goes on a phone (script time vs the whole frame)\n"
  "if(/[?&]fps\\b/.test(location.search)){const FPSD=document.createElement('div'),gl=ren.getContext(),X=gl.getExtension('WEBGL_debug_renderer_info'),GPU=X?gl.getParameter(X.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);\n"
  "  FPSD.style.cssText='position:fixed;left:6px;top:6px;z-index:99;font:11px/1.35 ui-monospace,monospace;color:#fff;background:rgba(0,0,0,.6);padding:4px 6px;border-radius:6px;pointer-events:none;white-space:pre';document.body.append(FPSD);\n"
  "  ren.info.autoReset=false;let n=0,cs=0,t1=performance.now(),cpu=0;const SL=ren.setAnimationLoop.bind(ren);\n"
  "  ren.setAnimationLoop=cb=>SL(cb&&((t,f)=>{ren.info.reset();const t0=performance.now();cb(t,f);cs+=performance.now()-t0;n++;if(t0-t1>500){const fps=n*1e3/(t0-t1);cpu=cs/n;n=0;cs=0;t1=t0;\n"
  "    FPSD.textContent=fps.toFixed(0)+' fps  frame '+(1e3/fps).toFixed(1)+' ms  script '+cpu.toFixed(1)+' ms\\n'+Math.round(innerWidth*ren.getPixelRatio()*rs)+'x'+Math.round(innerHeight*ren.getPixelRatio()*rs)+'  scale '+rs.toFixed(2)+'  glow '+(noGlow?'off':'on')+'  low fx '+(LQ.on?'on':'off')+'\\n'+ren.info.render.calls+' draws  '+(ren.info.render.triangles/1e3|0)+'k tris\\n'+GPU}}))}\n"
  "let bw=1,bh=1,rs=1,ftA=16,")
R("else if(ftA>(adj.cap||24)&&rs>(LITE?1/ren.getPixelRatio()+.01:.66)&&nowT>adj.hold){adj.t=ftA;adj.r=rs;rs=Math.max(LITE?1/ren.getPixelRatio():.65,rs-.12);fit()}",
  "else if(LITE&&!LQ.on&&ftA>(adj.cap||24)&&(rs<=1/ren.getPixelRatio()+.01||nowT<adj.hold)){LQ.set(1)}else if(ftA>(adj.cap||24)&&rs>(LITE?(LQ.on?.7:1)/ren.getPixelRatio()+.01:.66)&&nowT>adj.hold){adj.t=ftA;adj.r=rs;rs=Math.max(LITE?(LQ.on?.7:1)/ren.getPixelRatio():.65,rs-.12);fit()}")
# ---------------------------------------------------------------- comic look (menu switch, or ?comic): ink outlines from depth, flat colour bands, halftone dots in the shade,
# a bolder dusk grade, misprinted colour edges (not on phones) and the hero animated on twos. All in the last screen pass, so off costs nothing
R('<button id="leave">Back to the title screen</button></footer>','<label><input id="comic" type="checkbox"> Comic look</label><button id="leave">Back to the title screen</button></footer>')
R("uniform sampler2D tS,tD,tB,tB2;uniform vec2 uPx;uniform float uN,uF,uNight,uT;varying vec2 vU;","uniform sampler2D tS,tD,tB,tB2;uniform vec2 uPx;uniform float uN,uF,uNight,uT,uCo,uLt;varying vec2 vU;")
R("float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}","""float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float ink(vec2 p,float w){float d=ld(p),a=ld(p+vec2(w,0.)*uPx),b=ld(p-vec2(w,0.)*uPx),e=ld(p+vec2(0.,w)*uPx),f=ld(p-vec2(0.,w)*uPx);
 float sil=(max(max(a,b),max(e,f))-d)/d,cr=abs(a+b+e+f-4.*d)/d;return max(smoothstep(.035,.09,sil),smoothstep(.02,.05,cr)*.8)*(1.-smoothstep(500.,2200.,d));}""")
R("c=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666))-.055,step(.0031308,c));\nc+=(hh(","""c=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(.41666))-.055,step(.0031308,c));
if(uCo>.5){float l=lu3(c),w=uLt>.5?1.:1.5;vec3 hu=c/max(l,.002);
 float b4=l*4.,lq=(floor(b4)+smoothstep(.35,.65,fract(b4)))/4.;c=mix(c,hu*max(lq,.04),.75);l=lu3(c);
 c=mix(vec3(l),c,1.3);c=mix(c,c*vec3(.80,.95,1.18)+vec3(0.,.015,.04),(1.-l)*.55);c+=vec3(.10,.01,.05)*l*l;
 {float cs=uLt>.5?5.:6.5;vec2 g=mat2(.7071,-.7071,.7071,.7071)*gl_FragCoord.xy/cs,f=fract(g)-.5;float r=sqrt(clamp(1.-l*1.8,0.,1.))*.62,dt=1.-smoothstep(r-.07,r+.07,length(f));c*=1.-dt*.38*smoothstep(.55,.15,l);}
 if(uLt<.5){float m=ink(uw+vec2(2.,1.)*uPx,w),y=ink(uw-vec2(2.,1.)*uPx,w);c=mix(c,vec3(.98,.22,.58),m*.5);c=mix(c,vec3(.10,.78,.92),y*.5);}
 c=mix(c,vec3(.05,.03,.08),ink(uw,w));c=clamp(c,0.,1.);}
c+=(hh(""")
R("uNight:U.uNight,uDay:U.uDay,uT:U.uT},\n`uniform vec4 uBH;","uNight:U.uNight,uDay:U.uDay,uT:U.uT,uCo:{value:0},uLt:{value:LITE?1:0}},\n`uniform vec4 uBH;")
R("HA.m.update(dt);","if(COMIC){HA.tw=(HA.tw||0)+dt;if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0}}else HA.m.update(dt);")
R("let bw=1,bh=1,rs=1,ftA=16,","""let COMIC=false;{const cb=$('#comic'),set=on=>{COMIC=on;cb.checked=on;mFinal.uniforms.uCo.value=on?1:0;document.body.classList.toggle('comic',on);try{localStorage.setItem('mdComic',on?'1':'0')}catch(_){}};
 let st='';try{st=localStorage.getItem('mdComic')||''}catch(_){}set(/[?&]comic\\b/.test(location.search)||st==='1');cb.addEventListener('change',()=>set(cb.checked))}
let bw=1,bh=1,rs=1,ftA=16,""")
open(ROOT+'/marine-drive.html','w').write(s); print('ok',len(s))
