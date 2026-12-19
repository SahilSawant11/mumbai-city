# marine-drive.html: keep zooming out from your player until the whole Earth is on screen. Run last (blender/md.sh does).
# Mouse wheel past 30 m, the - and = keys, or a two-finger pinch on phones pull the camera up and back, faster the higher it is.
# One full-screen pass draws the Earth as a true sphere (a ray hits it in the shader, so it is exact from 400 m up to orbit):
# NASA's day and night pictures, a sharper map of the land round Mumbai, a blue haze for the air, and stars.
# Above 400 m it replaces the flat sea outside the city's map; from 6 km the 3D city dissolves into it; from about 70 km the
# city is not drawn at all, so space costs less than the street. Day and night follow the game clock's real sun.
# Pictures (assets/earth/, built by blender/earth_tex.py) load the first time someone zooms past 60 m: about 320 KB, 90 KB on phones.
# Add ?zoom=<km> to the address to start that high (handy for checking).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_earth: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
if 'const EARTH=' in s: raise SystemExit('patch_earth: already applied')

JS=r"""
// ---- zoom out to the whole Earth (blender/patch_earth.py)
const EARTH=(()=>{const RE=6371e3,HA=60e3,LAT0=18.97,LON0=72.82,HL=3.2,HW=3.4;
  const Z={d:0,t:0,on:0,ld:0,full:false,hold:0,last:performance.now()};
  const sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
  // world (+x east, +y up, +z south, origin at 18.97 N 72.82 E) to Earth-fixed axes (x to 0 N 0 E, z to the north pole)
  const la=LAT0*Math.PI/180,lo=LON0*Math.PI/180,E=[-Math.sin(lo),Math.cos(lo),0],Up=[Math.cos(la)*Math.cos(lo),Math.cos(la)*Math.sin(lo),Math.sin(la)],
    No=[-Math.sin(la)*Math.cos(lo),-Math.sin(la)*Math.sin(lo),Math.cos(la)];
  const mW2E=new THREE.Matrix3().set(E[0],Up[0],-No[0],E[1],Up[1],-No[1],E[2],Up[2],-No[2]);
  const blank=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1,THREE.RGBAFormat);blank.needsUpdate=true;
  const u={uO:{value:new THREE.Vector3()},uC:{value:0},uCA:{value:0},uIV:{value:new THREE.Matrix4()},uSun:{value:new THREE.Vector3(0,1,0)},uM:{value:mW2E},
    uA:{value:new THREE.Vector4()},uRect:{value:new THREE.Vector4(-5264,-11452,6316,11057)},tDay:{value:blank},tNight:{value:blank},tReg:{value:blank}};
  const mat=new THREE.ShaderMaterial({uniforms:u,transparent:true,depthTest:false,depthWrite:false,
    vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`precision highp float;
uniform vec3 uO,uSun;uniform float uC,uCA;uniform mat4 uIV;uniform mat3 uM;uniform vec4 uA,uRect;uniform sampler2D tDay,tNight,tReg;varying vec2 vU;
const float PI=3.14159265;
float hs(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,45.164)))*43758.5453);}
void main(){
  vec3 d=normalize((uIV*vec4(vU*2.-1.,1.,0.)).xyz);float b=dot(uO,d);
  float dG=b*b-uC,t=-1.;if(dG>0.&&b<0.)t=uC/(sqrt(dG)-b);
  float dA=b*b-uCA,t0=0.,t1=0.;if(dA>0.){float q=sqrt(dA);t0=max(0.,-b-q);t1=max(0.,-b+q);}
  float te=t>0.?t:t1,L=max(0.,te-t0);
  vec3 m=normalize(uO+d*(t0+L*.5));float sm=dot(m,uSun);
  // the air: blue where the sun is up, orange at the edge of night, dark on the night side
  vec3 air=mix(vec3(.004,.006,.015),vec3(.32,.52,1.),smoothstep(-.15,.35,sm))+vec3(.9,.35,.12)*exp(-pow((sm-.02)/.08,2.))*(t>0.?.15:.5);
  float hz=1.-exp(-L/(t>0.?900e3:180e3));
  vec3 c;float a;
  if(t>0.){
    vec3 n=normalize(uO+d*t),e=uM*n;float lat=asin(clamp(e.z,-1.,1.)),lon=atan(e.y,e.x);
    vec2 g=vec2(lon/(2.*PI)+.5,.5-lat/PI);vec3 dy=texture2D(tDay,g).rgb,nt=texture2D(tNight,g).rgb;
    vec2 r=vec2((degrees(lon)-${(LON0-HW).toFixed(3)})/${(2*HW).toFixed(3)},(${(LAT0+HL).toFixed(3)}-degrees(lat))/${(2*HL).toFixed(3)});
    float ir=smoothstep(0.,.1,r.x)*smoothstep(1.,.9,r.x)*smoothstep(0.,.1,r.y)*smoothstep(1.,.9,r.y);
    dy=mix(dy,texture2D(tReg,clamp(r,0.,1.)).rgb,ir);
    float sd=dot(n,uSun);
    c=dy*dy*max(sd,0.)*1.5*mix(vec3(1.,.6,.4),vec3(1.),smoothstep(.02,.3,sd))+nt*nt*1.8*(1.-smoothstep(-.12,.08,sd));
    // where on the game's own map this is: inside it the 3D city stays until high up
    vec3 w=uO+d*t;float ins=min(min(w.x-uRect.x,uRect.z-w.x),min(w.z-uRect.y,uRect.w-w.z));
    a=max(uA.x,(1.-smoothstep(-1500.,0.,ins))*uA.y);
  }else{
    float st=step(.9988,hs(floor(d*420.)))*(.35+.65*hs(floor(d*420.)+1.7));
    c=vec3(st)*(1.-hz)*.7+vec3(1.,.95,.85)*smoothstep(.9994,.9998,dot(d,uSun))*6.;a=uA.z;
  }
  c=mix(c,air,hz);
  gl_FragColor=vec4(sqrt(max(c,0.)),a*uA.w);
}`});
  const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),mesh=new THREE.Mesh(new THREE.PlaneGeometry(2,2),mat);mesh.frustumCulled=false;qs.add(mesh);
  const load=()=>{if(Z.ld)return;Z.ld=1;let n=0;const tl=new THREE.TextureLoader(),sf=LITE?'-phone':'';
    for(const[k,f]of[['tDay','day'],['tNight','night'],['tReg','region']])tl.load('assets/earth/'+f+sf+'.webp?v=1',x=>{x.flipY=false;x.minFilter=THREE.LinearFilter;x.generateMipmaps=false;u[k].value=x;if(++n===3)Z.on=1})};
  // how far out the whole globe still fits on screen
  const dMax=()=>{const v=(cam.fov||55)*Math.PI/360,h=Math.atan(Math.tan(v)*cam.aspect);return RE/Math.sin(.8*Math.min(v,h))-RE};
  const out=f=>{if(Z.t<=0&&look.dist<29.9){look.dist=Math.min(30,look.dist*f);return}Z.t=Math.min(dMax(),Math.max(Z.t,8)*f);load()};
  const inn=f=>{if(Z.t>0){Z.t/=f;if(Z.t<8)Z.t=0}else look.dist=Math.max(4.5,look.dist/f)};
  addEventListener('wheel',e=>{if(!walk.on||e.target!==cv)return;const y=Math.max(-160,Math.min(160,e.deltaMode===1?e.deltaY*33:e.deltaY));
    if(y>0&&(Z.t>0||look.dist>=29.9)){out(Math.exp(y*.0032));e.stopPropagation()}else if(y<0&&Z.t>0){inn(Math.exp(-y*.0032));e.stopPropagation()}},{capture:true,passive:true});
  const K={};addEventListener('keydown',e=>{if(/^(Minus|Equal|NumpadSubtract|NumpadAdd)$/.test(e.code)&&!/INPUT|TEXTAREA/.test((e.target||{}).tagName||''))K[e.code]=1});
  addEventListener('keyup',e=>{K[e.code]=0});addEventListener('blur',()=>{for(const k in K)K[k]=0});
  // two fingers that land together pinch the zoom
  const T=new Map();let pin=null;
  addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!walk.on||e.target!==cv)return;T.set(e.pointerId,{x:e.clientX,y:e.clientY,t:performance.now()});
    if(T.size===2){const[a,b]=[...T.values()];if(Math.abs(a.t-b.t)<350){pin=Math.hypot(a.x-b.x,a.y-b.y);look.drag=null}}},true);
  addEventListener('pointermove',e=>{const p=T.get(e.pointerId);if(!p)return;p.x=e.clientX;p.y=e.clientY;if(pin&&T.size===2){const[a,b]=[...T.values()],q=Math.hypot(a.x-b.x,a.y-b.y);
    if(q>10&&pin>10){const f=pin/q;if(f>1)out(Math.pow(f,1.6));else inn(Math.pow(1/f,1.6));pin=q}e.stopPropagation()}},true);
  const end=e=>{if(T.delete(e.pointerId)&&T.size<2)pin=null};['pointerup','pointercancel'].forEach(t=>addEventListener(t,end,true));
  {const q=location.search.match(/[?&]zoom=([\d.]+)/);if(q)Z.start=+q[1]*1e3}
  const P=new THREE.Vector3(),Lk=new THREE.Vector3(),fw=new THREE.Vector3(),sv=new THREE.Vector3(),UP=new THREE.Vector3(0,1,0);
  // before the frame: move the camera out, set the Earth's uniforms; says whether the city can be skipped
  const pre=()=>{const nt=performance.now(),dt=Math.min(.1,(nt-Z.last)/1e3);Z.last=nt;
    if(!walk.on){if(Z.d>0){Z.d=Z.t=0;cam.up.set(0,1,0)}Z.full=false;return false}
    if(Z.start&&world){Z.t=Math.min(Z.start,dMax());Z.d=Z.t;Z.start=0;load()}
    if(K.Minus||K.NumpadSubtract)out(Math.exp(dt*1.7));if(K.Equal||K.NumpadAdd)inn(Math.exp(dt*1.7));
    if(Z.t>0)Z.t=Math.min(Z.t,dMax());
    Z.d=Math.exp(Math.log(Z.d+1)+(Math.log(Z.t+1)-Math.log(Z.d+1))*(1-Math.exp(-dt*5)))-1;if(Z.t===0&&Z.d<.5)Z.d=0;
    if(Z.d<=0){if(Z.was){Z.was=0;cam.up.set(0,1,0);cam.far=60000;cam.updateProjectionMatrix()}Z.full=false;return false}
    Z.was=1;const tg=ctl.target,D=look.dist+Z.d,lD=Math.log(D),s=sm(Math.log(300),Math.log(4e4),lD),s2=sm(Math.log(2e5),Math.log(8e6),lD);
    const el=look.pitch+(1.48-look.pitch)*s,cp=Math.cos(el);
    P.set(tg.x+Math.sin(look.yaw)*cp*D,tg.y+Math.sin(el)*D,tg.z+Math.cos(look.yaw)*cp*D);cam.position.copy(P);
    fw.set(-Math.sin(look.yaw),0,-Math.cos(look.yaw));cam.up.copy(UP).lerp(fw,s).normalize();
    Lk.set(tg.x,tg.y-RE*s2,tg.z);cam.lookAt(Lk);cam.far=Math.max(60000,D*3);cam.updateProjectionMatrix();cam.updateMatrixWorld();
    const h=Math.hypot(P.x,P.y+RE,P.z)-RE;
    u.uO.value.set(P.x,P.y+RE,P.z);u.uC.value=P.x*P.x+P.z*P.z+P.y*(P.y+2*RE);u.uCA.value=P.x*P.x+P.z*P.z+(P.y-HA)*(P.y+2*RE+HA);
    {const m=cam.matrixWorld.elements,e=cam.projectionMatrix.elements,a=1/e[0],b=1/e[5];u.uIV.value.set(m[0]*a,m[4]*b,-m[8],0,m[1]*a,m[5]*b,-m[9],0,m[2]*a,m[6]*b,-m[10],0,0,0,0,1)}
    sunAt(hourNow(),sv);u.uSun.value.copy(sv).normalize();
    const k=Z.on?1:0;u.uA.value.set(sm(6e3,3e4,h),sm(400,2500,h),sm(8e3,6e4,h),Math.min(1,(u.uA.value.w||0)+(k?dt*1.5:0)));
    Z.full=u.uA.value.w>=1&&h>7e4;return Z.full};
  const draw=()=>{if(Z.d<=0||u.uA.value.w<=0)return;const ac=ren.autoClear;ren.autoClear=false;ren.setRenderTarget(null);ren.render(qs,qc);ren.autoClear=ac};
  // credit
  {const add=()=>{const c=document.getElementById('cred');if(c&&!c.querySelector('.ecr')){const a=document.createElement('span');a.className='ecr';a.textContent=' · Earth: NASA, Natural Earth';c.appendChild(a)}
   for(const p of document.querySelectorAll('p.credit'))if(!p.querySelector('.ecr')){const a=document.createElement('span');a.className='ecr';a.textContent='Earth pictures from NASA (Blue Marble, Earth at night) and coastlines from Natural Earth, both public domain.';p.append(' ',a)}};
   document.readyState==='loading'?addEventListener('DOMContentLoaded',add):add()}
  return{pre,draw,get far(){return Z.d}}})();
"""
R('const clk=new THREE.Clock();',JS+'const clk=new THREE.Clock();')
# skip the whole city when only space and the globe are on screen; draw the Earth over the finished frame otherwise
R('const post=()=>{','const post=()=>{if(EARTH.pre()){EARTH.draw();return}')
R('ren.setRenderTarget(null);ren.render(qs,qc);if(NET)NET.over()};','ren.setRenderTarget(null);ren.render(qs,qc);EARTH.draw();if(NET&&EARTH.far<200)NET.over()};')
open(P,'w').write(s); print('patch_earth ok',len(s))
