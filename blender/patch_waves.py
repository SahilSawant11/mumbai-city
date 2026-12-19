# marine-drive.html: a livelier Arabian Sea. Run after patch_deco.py (blender/md.sh does).
# - Rolling swells: a finer patch of sea follows the camera and rises and falls with three swells rolling in to the shore.
#   They grow with the same sea breeze as the palms and leaves (calm at dawn, choppy in the evening); the rest of the sea
#   keeps its flat plane but gets the same swell in its shading, so the two meet without a seam.
# - Foam where the sea meets the land: tetrapods, the wall, the Chowpatty sand, found from the land mask the sea already
#   reads. It surges as each crest arrives, and on rough evenings white caps break on the open water.
# - Spray: when a crest reaches the tetrapods near you a burst of spray goes up (bigger in the breeze), and at high water
#   on a rough evening waves slap the wall and throw spray over the top. Blobs written to depth, so the comic look inks them.
# - Tides: the sea rises and falls 0.55 m either way twice a day on the game clock (high at 9 and 9, low at 3 and 3),
#   covering and showing the lower tetrapods. The lamp streaks on the water and the ferries ride with it.
# - Spray on you: stand at the sea edge of the wall when a wave slaps it and drops hit the screen; in comic mode a SPLASH! burst.
# Phones (LITE): a smaller, coarser wave patch, fewer foam samples and less spray. No textures, no downloads.
# Testing: ?rough keeps the evening breeze all day, ?tide=high / ?tide=low (or a number of metres) holds the tide.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_waves: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- shared uniforms: tide height, and the wave patch's centre (x,z), radius, on
R("uWnd:{value:new THREE.Vector4(1,0,.6,0)},","uWnd:{value:new THREE.Vector4(1,0,.6,0)},uTide:{value:0},uSeaC:{value:new THREE.Vector4()},")

# ---- the sea: pull out its fragment shader so the flat plane and the wave patch share it
a=s.index("// Sea\nscene.add(new THREE.Mesh(new THREE.PlaneGeometry(120000,120000).rotateX(-Math.PI/2),new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,\nfragmentShader:`")
e0="scene.children[scene.children.length-1].userData.noCast=true;\n"
b=s.index(e0,a)+len(e0)
blk=s[a:b]
f0=blk.index("fragmentShader:`")+len("fragmentShader:`")
f1=blk.index("`})));")
F=blk[f0:f1]
def FR(x,y):
    global F
    if F.count(x)!=1: raise SystemExit('patch_waves (sea shader): %d x %r'%(F.count(x),x[:80]))
    F=F.replace(x,y)
FR("uniform vec4 uB,uB2;varying vec3 vW;${FOG}${NOISE}${SKYB}",
   "uniform vec4 uB,uB2;uniform vec4 uWnd,uSeaC;uniform vec3 uAmb;varying vec3 vW;\n#ifdef NEAR\nvarying float vSf;\n#endif\n${FOG}${NOISE}${SKYB}${SWELL}\n"
   "float lnd(vec2 p){if(uB.z<=0.)return 0.;vec2 tu=vec2((p.x-uB.x)/uB.z,1.-(p.y-uB.y)/uB.w),cu=vec2((p.x-uB2.x)/uB2.z,1.-(p.y-uB2.y)/uB2.w);float ic=step(0.,uB2.z-.5)*step(0.,cu.x)*step(cu.x,1.)*step(0.,cu.y)*step(cu.y,1.);return mix(texture2D(uTex,clamp(tu,0.,1.)).a,texture2D(uTex2,clamp(cu,0.,1.)).a,ic);}")
FR("void main(){vec2 tu=","void main(){\n#ifdef NEAR\nif(length(vW.xz-uSeaC.xy)>uSeaC.z)discard;\n#else\nif(uSeaC.w>.5&&length(vW.xz-uSeaC.xy)<uSeaC.z)discard;\n#endif\nvec2 tu=")
FR("vec3 N=normalize(vec3((n1-.75)*.42*fb+(n2-.75)*.62*fa+(n3-.5)*.34*fa*fa,7.,(n2-.75)*.75*fa+(vn(a+31.)-.5)*.46*fb));",
   "vec3 N=normalize(vec3((n1-.75)*.42*fb+(n2-.75)*.62*fa+(n3-.5)*.34*fa*fa,7.,(n2-.75)*.75*fa+(vn(a+31.)-.5)*.46*fb));\n"
   "vec3 SW=swell(vW.xz);N=normalize(N+vec3(-SW.y,0.,-SW.z)*2.4*(1.-smoothstep(250.,1100.,dist)));")
FR("gl_FragColor=vec4(LIN(c),1.);}",
   """
#ifdef NEAR
{float sa=.08+.55*uWnd.z,hn=SW.x*vSf/(1.25*sa),fd=1.-smoothstep(70.,230.,dist),c0=lnd(vW.xz),sh=0.;
#ifdef LITEF
for(int i=0;i<4;i++){float an=float(i)*1.5708+.4;sh=max(sh,lnd(vW.xz+vec2(cos(an),sin(an))*7.));}
#else
for(int i=0;i<8;i++){float an=float(i)*.7854+.4,r=mod(float(i),2.)<.5?5.:11.;sh=max(sh,lnd(vW.xz+vec2(cos(an),sin(an))*r)*(r<6.?1.:.75));}
#endif
 vec2 fl=uWnd.xy*uT*.35;float m1=vn(vW.xz*.42-fl),m2=vn(vW.xz*1.3+fl*1.7+5.),eg=smoothstep(.12,.5,c0)*fd;
 float fm=smoothstep(.25,.8,sh)*fd*smoothstep(.62,.92,m1*.55+m2*.35+smoothstep(-.3,.9,hn)*.45+eg*.5-.25*(1.-uWnd.z))+eg*.65;
 fm+=smoothstep(.8,1.,hn)*smoothstep(.55,1.,uWnd.z)*smoothstep(.55,.8,m2)*fd*.8;
 vec3 fc=uAmb*.95+uSunCol*.55*clamp(uSun.y*2.+.15,0.,1.)+vec3(1.,.62,.28)*.06*uNight;c=mix(c,fc,clamp(fm,0.,1.)*.88);}
#endif
gl_FragColor=vec4(LIN(c),1.);}""")
NEW="""// Sea: a flat plane to the horizon, and a finer patch around the camera that rolls with the swell (blender/patch_waves.py)
// three swells rolling in on the breeze (uWnd: xy towards the land, z strength). x height, yz slope. Mirrored by swellH() in JS
const SWELL=`vec3 sw1(vec2 p,vec2 d,float A,float k,float w,float o){float ph=k*dot(d,p)-w*uT+o,c=.5+.5*cos(ph);return vec3(A*(2.*c*c-.75),-2.*A*c*sin(ph)*k*d);}
vec3 swell(vec2 p){vec2 d0=uWnd.xy,d1=vec2(d0.x*.94-d0.y*.34,d0.x*.34+d0.y*.94),d2=vec2(d0.x*.88+d0.y*.47,d0.y*.88-d0.x*.47);float a=.08+.55*uWnd.z;
 return sw1(p,d0,.55*a,.1745,1.3083,0.)+sw1(p,d1,.30*a,.2992,1.7124,1.7)+sw1(p,d2,.15*a,.5027,2.2195,4.1);}`;
const swellH=(x,z,t)=>{const W=U.uWnd.value,a=.08+.55*W.z,X=W.x,Z=W.y;let h=0;
  for(const[dx,dz,A,k,w,o]of[[X,Z,.55,.1745,1.3083,0],[X*.94-Z*.34,X*.34+Z*.94,.30,.2992,1.7124,1.7],[X*.88+Z*.47,Z*.88-X*.47,.15,.5027,2.2195,4.1]]){const c=.5+.5*Math.cos(k*(dx*x+dz*z)-w*t+o);h+=A*a*(2*c*c-.75)}return h};
// tide: 0.55 m either way, high at 9 am and 9 pm on the game clock. ?tide=high|low|metres holds it
const SEA={R:LITE?170:280,N:LITE?72:120,tideObjs:[],rough:/[?&]rough\\b/.test(location.search),tide:null};
{const q=location.search.match(/[?&]tide=([a-z0-9.-]+)/);if(q)SEA.tide=q[1]==='high'?.55:q[1]==='low'?-.55:Math.max(-.55,Math.min(.55,+q[1]||0))}
const tideAt=h=>SEA.tide!=null?SEA.tide:.55*Math.cos((h-9)*Math.PI/6);
const SEAF=`"""+F+"""`;
const seaBig=new THREE.Mesh(new THREE.PlaneGeometry(120000,120000).rotateX(-Math.PI/2),new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,fragmentShader:SEAF}));
seaBig.userData.noCast=true;scene.add(seaBig);
// the wave patch: a grid packed tight near the middle (about 0.3 m) and loose at the edge, where the swell has died away
const seaNear=(()=>{const g=new THREE.PlaneGeometry(2,2,SEA.N,SEA.N).rotateX(-Math.PI/2),p=g.attributes.position,f=u=>Math.sign(u)*Math.pow(Math.abs(u),1.7)*SEA.R;
  for(let i=0;i<p.count;i++)p.setXYZ(i,f(p.getX(i)),0,f(p.getZ(i)));g.deleteAttribute('normal');
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:U,defines:LITE?{NEAR:1,LITEF:1}:{NEAR:1},fragmentShader:SEAF,
    vertexShader:`uniform vec4 uWnd,uSeaC;uniform float uT,uTide;varying vec3 vW,vN;varying vec2 vUv;varying float vSf;${SWELL}
void main(){vec3 p=position;vSf=1.-smoothstep(uSeaC.z*.54,uSeaC.z*.97,length(p.xz));p.xz+=uSeaC.xy;p.y=uTide+swell(p.xz).x*vSf;vW=p;vN=vec3(0.,1.,0.);vUv=uv;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`}));
  m.frustumCulled=false;m.userData.noCast=true;scene.add(m);return m})();
// every frame: the patch follows the camera in 8 m steps, and the sea and what floats on it sit at the tide
const seaFollow=()=>{const c=cam.position,on=c.y<SEA.R*.8,st=8,y=U.uTide.value;seaNear.visible=on;U.uSeaC.value.set(Math.round(c.x/st)*st,Math.round(c.z/st)*st,SEA.R*.92,on?1:0);
  seaBig.position.y=y;for(const o of SEA.tideObjs)o.position.y=y};
"""
s=s[:a]+NEW+s[b:]

# ---- tide from the clock, the patch every frame
R("dayH=h;lifeAt(h);","dayH=h;lifeAt(h);U.uTide.value=tideAt(h);")
R("U.uT.value+=dt;dayTick();","U.uT.value+=dt;dayTick();seaFollow();")
# lamp streaks and the ferries ride the tide
R("mkPts(refl,()=>sod,ptsMat(22,1,.55));","SEA.tideObjs.push(mkPts(refl,()=>sod,ptsMat(22,1,.55)));")
R("attribute vec2 aL;uniform float uFogD;","attribute vec2 aL;uniform float uFogD,uTide;")
R("vW=vec3(c.x,.34,c.y)","vW=vec3(c.x,.34+uTide,c.y)")
R("F.y=Math.sin(t*.9+F.k*2)*.07-.02","F.y=Math.sin(t*.9+F.k*2)*.07-.02+U.uTide.value")
# ?rough: the evening breeze all day
R("U.uWnd.value.z=curve(WIND,h);","U.uWnd.value.z=SEA.rough?1:curve(WIND,h);")

# ---- spray off the tetrapods and the wall, and the splash on you
R("    const roadTick=(dt,t,on)=>{KC.visible=KF.visible=DM.visible=LM.visible=on;",
"""    // spray (blender/patch_waves.py): each burst is a slot of uniforms, its drops fly in the vertex shader. Watch the swell
    // at a row of points along the wall near you: when a crest passes the outer tetrapods (or, at high water, the wall itself) a burst may go up
    const NB=LITE?6:10,SPN=LITE?96:200,SBA=[],SBB=[],SB={i:0,ph:new Float32Array(WL.length*2),pd:new Float32Array(WL.length*2),cd:0};
    for(let k=0;k<NB;k++){SBA.push(new THREE.Vector4(0,-99,0,-99));SBB.push(new THREE.Vector4(1,0,0,0))}
    const SPM=(()=>{const g=new THREE.InstancedBufferGeometry(),q=new THREE.PlaneGeometry(1,1),S=new Float32Array(SPN*4),K2=new Float32Array(SPN);g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('uv',q.attributes.uv);
      for(let i=0;i<SPN;i++){for(let j=0;j<4;j++)S[i*4+j]=Math.random();K2[i]=i%NB}g.setAttribute('aS',new THREE.InstancedBufferAttribute(S,4));g.setAttribute('aK',new THREE.InstancedBufferAttribute(K2,1));g.instanceCount=SPN;
      const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:{...U,uBA:{value:SBA},uBB:{value:SBB}},defines:{NB},
        vertexShader:`attribute vec4 aS;attribute float aK;uniform vec4 uBA[NB],uBB[NB],uWnd;uniform float uT;varying vec2 vQ;varying float vA,vR;
void main(){int k=int(aK+.5);vec4 A=uBA[k],B=uBB[k];float age=uT-A.w-aS.w*.18,life=.9+aS.x*.8*(.6+.4*B.z);vQ=uv;vR=aS.y;vA=0.;
 if(age<0.||age>life){gl_Position=vec4(0.,0.,-2.,1.);return;}
 vec2 n=B.xy,t=vec2(-n.y,n.x);float sp=(2.5+aS.y*5.5)*B.z;
 vec3 v=B.w>.5?vec3(-n.x,0.,-n.y)*(.6+aS.z*1.6)*B.z+vec3(t.x,0.,t.y)*(aS.x-.5)*2.5+vec3(0.,sp*1.15,0.):vec3(n.x,0.,n.y)*(aS.z-.4)*sp*.45+vec3(t.x,0.,t.y)*(aS.x-.5)*sp*.7+vec3(0.,sp,0.);
 vec3 p=A.xyz+vec3(t.x,0.,t.y)*(aS.z-.5)*2.4+v*age+vec3(0.,-4.6*age*age,0.)+vec3(uWnd.x,0.,uWnd.y)*uWnd.z*1.3*age*age;p.y=max(p.y,A.y-.4);
 float sz=(.22+aS.z*.3)*(1.+age*1.8)*(.7+.5*B.z);vA=1.-smoothstep(life*.45,life,age);
 vec4 mv=viewMatrix*vec4(p,1.);mv.xy+=(uv-.5)*sz;gl_Position=projectionMatrix*mv;}`,
        fragmentShader:`uniform vec3 uAmb,uSunCol,uSun;uniform float uNight;varying vec2 vQ;varying float vA,vR;
void main(){vec2 q=vQ*2.-1.;float an=atan(q.y,q.x),r=length(q);if(r>.78+.14*sin(an*5.+vR*20.)+.08*sin(an*9.-vR*13.))discard;
 if(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+vR*7.)*43758.5)>vA)discard;
 vec3 c=vec3(.93,.97,1.)*(uAmb*1.05+uSunCol*.6*clamp(uSun.y*2.+.2,0.,1.)+vec3(1.,.62,.28)*.10*uNight)*(.82+.18*(1.-r));gl_FragColor=vec4(pow(max(c,vec3(0.)),vec3(2.2)),1.);}`}));
      m.frustumCulled=false;m.userData.noCast=true;scene.add(m);details.push(m);return m})();
    // drops on the screen (CSS, no pictures); in comic mode a SPLASH! burst too
    const SPL=document.createElement('div');SPL.id='splash';SPL.innerHTML='<b><span>SPLASH!</span><small lang="mr">छपाक!</small></b>'+'<i></i>'.repeat(LITE?10:16);document.body.appendChild(SPL);
    const splashFX=()=>{SPL.querySelectorAll('i').forEach(d=>{d.style.cssText=`--x:${(Math.random()*94).toFixed(1)}%;--y:${(Math.random()*78).toFixed(1)}%;--s:${(18+Math.random()*46)|0}px;--d:${(40+Math.random()*130)|0}px;animation-delay:${(Math.random()*.15).toFixed(2)}s`});
      SPL.querySelector('b').style.cssText=`--bx:${(36+Math.random()*28)|0}%;--by:${(30+Math.random()*22)|0}%`;SPL.classList.remove('on');void SPL.offsetWidth;SPL.classList.add('on')};
    const burst=(p,x,y,z,pw,kind,c)=>{let k=-1;for(let n=0;n<NB;n++){const j=(SB.i+n)%NB;if(U.uT.value-SBA[j].w>1.9){k=j;break}}if(k<0)return;SB.i=k+1;SBA[k].set(x,y,z,U.uT.value);SBB[k].set(p.nx,p.nz,pw,kind);
      if(kind&&walk.on&&SB.cd<=0&&c.y<3.6&&Math.hypot(x-c.x,z-c.z)<5&&Math.random()<.5){const o=-((c.x-p.x)*p.nx+(c.z-p.z)*p.nz);if(o>-1.7&&o<1.8){SB.cd=8;splashFX()}}};
    const seaTick=dt=>{SB.cd-=dt;if(!WL.length)return;const c=walk.on?hero.position:ctl.target,T=U.uT.value,Z=U.uWnd.value.z,tide=U.uTide.value,sa=.08+.55*Z;
      let j=0,b=1e18;for(let i=0;i<WL.length;i++){const d=(WL[i].x-c.x)**2+(WL[i].z-c.z)**2;if(d<b){b=d;j=i}}SPM.visible=b<120*120;if(!SPM.visible)return;
      const kE=12-5*(tide+.55)/1.1;
      for(let i=Math.max(0,j-7);i<Math.min(WL.length,j+8);i++){const p=WL[i];
        for(let w=0;w<2;w++){const k=w?1.4:kE+(i*7%5)*.4,x=p.x+p.nx*k,z=p.z+p.nz*k,y=swellH(x,z,T),q=i*2+w,d=y-SB.ph[q];
          if(SB.pd[q]>0&&d<=0){const top=SB.ph[q]+tide;
            if(!w){if(SB.ph[q]>sa*.35&&Math.random()<Z*.28-.04)burst(p,x,Math.max(-.25,top),z,Math.min(1.3,.45+Z*.8*(.6+.4*Math.random())),0,c)}
            else if(top>.5&&Z>.5&&Math.random()<Math.min(1,(top-.5)*2.5)*(Z-.5)*.9)burst(p,x,.95,z,.7+Z*.5,1,c)}
          SB.pd[q]=d;SB.ph[q]=y}}};
    const roadTick=(dt,t,on)=>{KC.visible=KF.visible=DM.visible=LM.visible=on;if(!on)SPM.visible=false;""")
R("leafTick(dt,c,spd);rFirst=false};","leafTick(dt,c,spd);seaTick(dt);rFirst=false};")

# ---- CSS for the splash
def star(n,ro,ri):
    import math
    pts=[]
    for k in range(n*2):
        r=ro if k%2==0 else ri; a=math.pi*k/n-math.pi/2
        pts.append('%.1f%% %.1f%%'%(50+50*r*math.cos(a),50+50*r*math.sin(a)))
    return 'polygon('+','.join(pts)+')'
ST=star(12,1,.68)
CSS=("#splash{position:fixed;inset:0;z-index:1;pointer-events:none;overflow:hidden;opacity:0}#splash.on{animation:splA 1.7s ease-out forwards}"
 "#splash i{position:absolute;left:var(--x);top:var(--y);width:var(--s);height:calc(var(--s)*1.2);border-radius:50% 50% 50% 50%/58% 58% 42% 42%;"
 "background:radial-gradient(circle at 36% 30%,rgba(255,255,255,.9),rgba(215,235,248,.32) 38%,rgba(170,200,222,.16) 66%,rgba(255,255,255,.5) 70%,transparent 74%)}"
 "#splash.on i{animation:splD 1.7s ease-in forwards}"
 "#splash b{display:none}"
 "body.comic #splash i{background:#d9f2ff;border:3px solid var(--ink);box-shadow:inset -4px -5px 0 rgba(60,140,200,.35)}"
 "body.comic #splash b{display:grid;place-items:center;align-content:center;position:absolute;left:var(--bx);top:var(--by);width:min(58vw,360px);aspect-ratio:1.3;background:var(--ink);clip-path:"+ST+";transform:translate(-50%,-50%) rotate(-8deg) scale(0)}"
 "body.comic #splash b::before{content:'';position:absolute;inset:9px;background:#8fd8ff;clip-path:"+ST+"}"
 "body.comic #splash b span{position:relative;font:400 clamp(34px,9vw,64px)/1 var(--fh);letter-spacing:.04em;color:#fff;-webkit-text-stroke:2px var(--ink);text-shadow:4px 4px 0 var(--ink)}"
 "body.comic #splash b small{position:relative;font:800 clamp(14px,3.4vw,22px)/1.2 Mukta,system-ui,sans-serif;color:var(--ink)}"
 "body.comic #splash.on b{animation:splP 1.1s cubic-bezier(.2,1.6,.4,1) forwards}"
 "@keyframes splA{0%{opacity:0}5%{opacity:1}72%{opacity:1}100%{opacity:0}}"
 "@keyframes splD{0%{transform:scale(.3)}10%{transform:scale(1)}100%{transform:translateY(var(--d)) scale(.92)}}"
 "@keyframes splP{0%{transform:translate(-50%,-50%) rotate(-8deg) scale(0)}35%{transform:translate(-50%,-50%) rotate(-4deg) scale(1.12)}55%{transform:translate(-50%,-50%) rotate(-6deg) scale(1)}100%{transform:translate(-50%,-50%) rotate(-6deg) scale(1)}}"
 "@media (prefers-reduced-motion:reduce){#splash.on b,#splash.on i{animation:none}}\n")
R("#msg{position:fixed;inset:0;z-index:3",CSS+"#msg{position:fixed;inset:0;z-index:3")

open(P,'w').write(s)
print('patch_waves: ok')
