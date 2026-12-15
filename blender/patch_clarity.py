import re
p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
# ---------- resolution: full Retina; only drop if dropping really helps (a 30 fps browser cap is not a slow GPU)
R("Math.min(devicePixelRatio,1.5)","Math.min(devicePixelRatio,2)")
R("if(nowT-lastAdj>1500){lastAdj=nowT;if(ftA>26&&rs>.5){rs=Math.max(.5,rs-.1);fit()}else if(ftA<18&&rs<1){rs=Math.min(1,rs+.1);fit()}}",
  "if(nowT-lastAdj>2500&&nowT>6000){lastAdj=nowT;if(adj.t&&ftA>adj.t*.93){rs=adj.r;adj.hold=nowT+9e4;adj.t=0;fit()}else if(ftA>(adj.cap||24)&&rs>.66&&nowT>adj.hold){adj.t=ftA;adj.r=rs;rs=Math.max(.65,rs-.12);fit()}else adj.t=0}")
R("ftA=16,lastT=performance.now(),lastAdj=0;","ftA=16,lastT=performance.now(),lastAdj=0;const adj={t:0,r:1,hold:0};")
# ---------- light: clear post-rain evening, warm sun against blue shade
R("new THREE.Vector3(-.9,.22,.38)","new THREE.Vector3(-.80,.50,.42)")
R("dusk:{zen:0x232766,hor:0xff9a5c,fog:0x7a5f8c,sun:0xff8040,amb:0x77729f,","dusk:{zen:0x2c62b4,hor:0xffc08a,fog:0x93a0c4,sun:0xffb06a,amb:0x6f80ad,")
R("U[u].value.set(K.dusk[k]).lerp(tmp.set(K.night[k]),n);","U[u].value.set(K.dusk[k]).lerp(tmp.set(K.night[k]),n);U.uSunCol.value.multiplyScalar(1.5-.5*n);")
R("setT(.25);","setT(.08);"); R('step="0.01" value="0.25"','step="0.01" value="0.08"')
R("new THREE.HemisphereLight(0xffd6b8,0x3a3048,1.1),sunL=new THREE.DirectionalLight(0xff9a5a,1.3)","new THREE.HemisphereLight(0x9fb2e0,0x5a4c50,.95),sunL=new THREE.DirectionalLight(0xffbb7c,2.0)")
R("hemi.intensity=1.1-.7*n;sunL.intensity=1.3*(1-n)+.1","hemi.intensity=.95-.55*n;sunL.intensity=2.0*(1-n)+.1")
# ---------- shadows: a tight sharp map round the player plus the wide one
R("uSM:{value:new THREE.Matrix4()},","uSM:{value:new THREE.Matrix4()},uSh2:{value:null},uSM2:{value:new THREE.Matrix4()},")
a=s.index("const SHF=`");b=s.index("\n",a)
s=s[:a]+"""const SHF=`uniform sampler2D uSh,uSh2;uniform mat4 uSM,uSM2;float shF(vec3 w){vec3 a=(uSM2*vec4(w,1.)).xyz*.5+.5;float eg=max(abs(a.x-.5),abs(a.y-.5))*2.,ns=1.,fs=1.;
if(eg<.99){ns=0.;for(int i=0;i<9;i++){vec2 o=vec2(mod(float(i),3.)-1.,floor(float(i)/3.)-1.)*.9/2048.;ns+=step(a.z-.0005,texture2D(uSh2,a.xy+o).x);}ns/=9.;if(eg<.86)return ns;}
vec3 q=(uSM*vec4(w,1.)).xyz*.5+.5;if(q.x>.01&&q.x<.99&&q.y>.01&&q.y<.99&&q.z<1.){fs=0.;for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-.6:.6,i<2?-.6:.6)/2048.;fs+=step(q.z-.0004,texture2D(uSh,q.xy+o).x);}fs=mix(fs*.25,1.,smoothstep(.85,.98,max(abs(q.x-.5),abs(q.y-.5))*2.));}
return mix(ns,fs,smoothstep(.86,.98,eg));}`;
// people, vehicles, trees and stalls receive the same shadows
const shRecv=q=>{for(const k of['uSh','uSh2','uSM','uSM2'])q.uniforms[k]=U[k];if(!q.fragmentShader.includes('getShadowMask()'))return;
  q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\\nvarying vec3 vWs;').replace('#include <project_vertex>',`#include <project_vertex>
    {vec4 ww=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    ww=instanceMatrix*ww;
    #endif
    vWs=(modelMatrix*ww).xyz;}`);
  q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\\nvarying vec3 vWs;\\n'+SHF).replace('getShadowMask()','shF(vWs+vec3(0.,.05,0.))')};
THREE.Material.prototype.onBeforeCompile=shRecv;"""+s[b:]
s,n=re.subn(r"shF\(vW\+vec3\(0\.,\.4,0\.\)\)","shF(vW+vec3(0.,.06,0.))",s);print('ground sh',n)
s,n=re.subn(r"shF\(vW\+(vN|n)\*\.6\)",r"shF(vW+\1*.14)",s);print('wall sh',n)
R("m.onBeforeCompile=q=>{q.uniforms.uNight=U.uNight;","m.onBeforeCompile=q=>{shRecv(q);q.uniforms.uNight=U.uNight;")
a=s.index("const shadowPass=()=>{");b=s.index("const post=()=>{",a)
s=s[:a]+"""const sRT2=new THREE.WebGLRenderTarget(2048,2048,{depthBuffer:true,depthTexture:new THREE.DepthTexture(2048,2048,THREE.UnsignedIntType)});U.uSh2.value=sRT2.depthTexture;
const sCam2=new THREE.OrthographicCamera(-70,70,70,-70,1700,2250);let sf={x:1e9,z:1e9,n:0};
const shRender=(cm,rt,M,half,c,small)=>{const t=2*half/2048;
  // snap in light space so edges do not crawl
  cm.position.set(0,0,0).addScaledVector(U.uSun.value,2000);cm.lookAt(0,0,0);cm.updateMatrixWorld();const v=new THREE.Vector3(c.x,small?c.y:0,c.z).applyMatrix4(cm.matrixWorldInverse);v.x=Math.round(v.x/t)*t;v.y=Math.round(v.y/t)*t;v.z=0;
  v.applyMatrix4(cm.matrixWorld);cm.position.copy(v);if(small){const d=new THREE.Vector3(c.x,c.y,c.z).addScaledVector(U.uSun.value,2000).sub(cm.position).dot(U.uSun.value);cm.position.addScaledVector(U.uSun.value,d)}cm.updateMatrixWorld();
  M.multiplyMatrices(cm.projectionMatrix,cm.matrixWorldInverse);hid.length=0;for(const o of scene.children)if((o.isPoints||o.userData.noCast||o===hero)&&o.visible){hid.push(o);o.visible=false}
  const cms=scene.children.filter(o=>o.userData.cm);for(const m of cms){m.scale.setScalar(.01);m.updateMatrixWorld()}
  scene.overrideMaterial=dMat;ren.setRenderTarget(rt);ren.render(scene,cm);for(const m of cms){m.scale.setScalar(1);m.updateMatrixWorld()}scene.overrideMaterial=null;for(const o of hid)o.visible=true;
  if(small&&walk.on&&HA.meshes.length){const ms=HA.meshes.map(m=>m.material),ac=ren.autoClear;HA.meshes.forEach(m=>{m.material=dMatS});ren.autoClear=false;ren.render(hero,cm);ren.autoClear=ac;HA.meshes.forEach((m,i)=>{m.material=ms[i]})}};
const shadowPass=()=>{const c=walk.on?hero.position:ctl.target;if((c.x-sf.x)**2+(c.z-sf.z)**2>400||sf.n++>90){sf={x:c.x,z:c.z,n:0};shRender(sCam,sRT,U.uSM.value,380,c,false)}
  const f=walk.on?new THREE.Vector3(Math.sin(look.yaw)*-38+c.x,c.y,Math.cos(look.yaw)*-38+c.z):c;shRender(sCam2,sRT2,U.uSM2.value,70,f,true)};
"""+s[b:]
# ---------- post: sharp, with contact shading and wet reflections; no wobble, thin ink
R("wv=vec2(vn(vec2(vU.x*res.x/16.,vU.y*res.y/5.)),vn(vec2(vU.x*res.x/5.,vU.y*res.y/16.)+31.))-.5,uw=vU+wv*uPx*1.6;","uw=vU;")
R("vec3 c=fxaa(uw);vec2 ud=","""vec3 c=fxaa(uw);{vec3 av=(texture2D(tS,uw+vec2(uPx.x,0.)).rgb+texture2D(tS,uw-vec2(uPx.x,0.)).rgb+texture2D(tS,uw+vec2(0.,uPx.y)).rgb+texture2D(tS,uw-vec2(0.,uPx.y)).rgb)*.25;vec3 df=c-av;c=max(c+clamp(df*.55,-.12,.12),0.);}
vec2 ud=""")
R("float edge=smoothstep(.02,.09,e)*(1.-smoothstep(5000.,12000.,d));","""float wet=1.-clamp(texture2D(tS,vU).a,0.,1.);
if(wet>.03&&d<260.){vec4 P4=uIV*vec4(vU*2.-1.,texture2D(tD,vU).x*2.-1.,1.);vec3 P=P4.xyz/P4.w,V=normalize(P-uCam),Rr=reflect(V,normalize(vec3((vn(P.xz*3.)-.5)*.025,1.,(vn(P.xz*3.+9.)-.5)*.025)));float fr=.10+.90*pow(1.-max(-V.y,0.),4.);
  vec3 rc=mix(uFog,uZen,clamp(Rr.y*1.6,0.,1.))*.9;float t=.5+.35*hh(vU*913.);for(int i=0;i<18;i++){vec4 q=uPV*vec4(P+Rr*t,1.);if(q.w<=0.)break;vec2 uv=q.xy/q.w*.5+.5;if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)break;float g=q.w-ld(uv);if(g>0.&&g<t*.55+.6){rc=mix(texture2D(tS,uv).rgb,rc,smoothstep(.85,1.,uv.y));break;}t*=1.36;}
  c=mix(c,rc,clamp(wet*fr*(1.-smoothstep(150.,260.,d)),0.,.9));}
float ao=0.;if(d<400.){float rp=clamp(.75*uFoc/d,2.5,70.),an=hh(vU*777.)*3.1416;for(int i=0;i<6;i++){float aa=an+float(i)*1.0472*.5,rr=rp*(.35+.65*fract(float(i)*.618+.2));vec2 o=vec2(cos(aa),sin(aa))*rr*uPx;float q=((1./ld(ud+o)+1./ld(ud-o))*.5*d-1.)*d;ao+=clamp(q/.35,0.,1.)*(1.-smoothstep(.9,2.6,q));}ao/=6.;c*=1.-.62*ao*(1.-smoothstep(220.,400.,d));}
float edge=smoothstep(.03,.12,e)*(1.-smoothstep(250.,1400.,d));""")
R("c=mix(c,c*.2+vec3(.04,.02,.07),edge*.75);","c=mix(c,c*.25+vec3(.01,.01,.025),edge*.5);")
R("c=c*c*(3.-2.*c)*.35+c*.65;","c=c*c*(3.-2.*c)*.5+c*.5;")
R("c=mix(c,c*vec3(.86,.9,1.12),(1.-l)*.5);c=mix(vec3(l),c,1.28);","c=mix(c,c*vec3(.88,.95,1.12),(1.-l)*.4);c=mix(vec3(l),c,1.20);")
a=s.index("c=mix(c,floor(c*7.+.5)/7.,.1);{vec2 hp");b=s.index("\nvec2 q=vU-.5;c*=1.-.45",a);s=s[:a]+s[b+1:]
R("c*=1.-.45*pow(length(q)*1.25,2.6);","c*=1.-.26*pow(length(q)*1.25,2.6);"); R("-.5)*.035;","-.5)*.014;")
R("uniform float uSp;uniform sampler2D tS,tD,tB;","uniform float uSp,uFoc;uniform mat4 uPV,uIV;uniform vec3 uCam,uFog,uZen;uniform sampler2D tS,tD,tB;")
R("const mFinal=shm({uSp:{value:0},","const mFinal=shm({uSp:{value:0},uFoc:{value:900},uPV:{value:new THREE.Matrix4()},uIV:{value:new THREE.Matrix4()},uCam:{value:new THREE.Vector3()},uFog:U.uFog,uZen:U.uZen,")
R("mFinal.uniforms.uN.value=cam.near;","{const u=mFinal.uniforms;u.uPV.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);u.uIV.value.copy(u.uPV.value).invert();u.uCam.value.copy(cam.position);u.uFoc.value=rtS.height*.5*cam.projectionMatrix.elements[5]}mFinal.uniforms.uN.value=cam.near;")
# ---------- roads just after rain
R("  vec3 col=c*(uAmb*1.05+vec3(.08,.06,.11)+uSunCol*.75*","""  float wz=vn(vW.xz*.075+5.)*.62+vn(vW.xz*.31)*.30+vn(vW.xz*1.3)*.08,pud=smoothstep(.60,.655,wz)*(1.-step(k,.5)*.6)*(1.-smoothstep(120.,260.,length(vW-cameraPosition)));c*=1.-.38*pud-.10*smoothstep(.45,.6,wz);
  if(k>.5){float gr2=vn(vW.xz*18.)*.6+vn(vW.xz*41.)*.4;c*=1.+.22*(gr2-.5)*(1.-smoothstep(12.,45.,length(vW-cameraPosition)));float pt=step(.80,hs(floor(vW.xz/vec2(5.5,7.))+2.));vec2 pb=abs(fract(vW.xz/vec2(5.5,7.))-.5);c*=1.-.14*pt*step(pb.x,.33)*step(pb.y,.28);}
  vec3 col=c*(uAmb*1.05+vec3(.04,.04,.07)+uSunCol*.75*""")
R("pool*uNight*.45;\n  gl_FragColor=vec4(mix(col,uFog,fogF(vW)),1.);}`});\n  const RB=","pool*uNight*.45;\n  gl_FragColor=vec4(mix(col,uFog,fogF(vW)),1.-max(.92*pud,k>.5?.22*(1.-smoothstep(90.,220.,length(vW-cameraPosition))):0.));}`});\n  const RB=")
# ---------- walls: masonry, plaster, frames, sills, shutters, real glass
R("  vec3 col=base*(uAmb*(1.05+.2*vN.y)+vec3(.10,.07,.13)*(1.-uNight*.6)+uSunCol*max(dot(vN,uSun),0.)*1.5*shF(vW+vN*.14));","""  float trim=0.,sillSh=0.,shut=0.;vec3 shC=vec3(0.);
  if(roof<.5&&aa<1.){float nr=1.-smoothstep(.015,.06,max(fw.x,fw.y)),md=1.-aa,ms=h(vec2(sd,9.1));
    if(lmk>.5||ms>.80){vec2 bs=lmk>.5?vec2(1.15,.52):vec2(.46,.16),bq=vec2(u,v)/bs;bq.x+=.5*mod(floor(bq.y),2.);vec2 bf=fract(bq),bp=min(bf,1.-bf)*bs;float jt=1.-smoothstep(.008,lmk>.5?.034:.018,min(bp.x,bp.y)),id=h(floor(bq)+sd);
      base*=1.+(lmk>.5?.26:.34)*(id-.5)*md;base=mix(base,base*.52,jt*nr);base*=1.+.16*nr*smoothstep(.10,.02,bs.y-bf.y*bs.y)*(1.-jt);}
    else{float p1=vn(vec2(u*.35+sd,v*.28)),p2=vn(vec2(u*1.7,v*1.1)+sd);float ex=smoothstep(.73,.76,p1*.7+p2*.3)*step(.3,ms)*md;vec2 bq=vec2(u/.46,v/.16);bq.x+=.5*mod(floor(bq.y),2.);vec2 bf=abs(fract(bq)-.5);
      base*=.90+.18*p2;base=mix(base,vec3(.50,.27,.19)*(.75+.5*h(floor(bq)))*(1.-.4*nr*step(.43,max(bf.x*.97,bf.y))),ex*.85);
      float dr=vn(vec2(u*3.1+sd,v*.12))*vn(vec2(u*9.,v*.3));base*=1.-.34*smoothstep(.30,.62,dr)*smoothstep(H*.2,H,v)*md;}
    float ox=abs(f.x-.5),sh0=step(80.,H);
    if(lmk<.5&&gl<.5){float fa2=step(ox,.345)*step(.215,f.y)*step(f.y,.815)*wall;trim=fa2*(1.-win)*md;sillSh=step(ox,.37)*step(.155,f.y)*step(f.y,.215)*wall*md;
      float hs1=h(cell+sd*1.7);shut=step(.34,hs(vec2(sd,2.)))*step(.45,hs1)*step(.30,ox)*step(ox,.445)*step(.25,f.y)*step(f.y,.78)*wall*md;shC=h(vec2(sd,6.))<.5?vec3(.16,.33,.27):vec3(.36,.22,.14);shC*=.72+.5*step(.4,fract(v*9.))*nr+.2*(1.-nr);}
    else if(lmk>.5){float a2=min(1.,step(abs(fa.x-.5),.225)*step(.15,fa.y)*(step(fa.y,.62)+step(length((fa-vec2(.5,.62))*vec2(1.,1.5)),.225)))*wall;trim=a2*(1.-arch)*md;}}
  base=mix(base,min(base*1.28+.05,vec3(.95)),trim);base=mix(base,shC,shut);
  vec3 lt=uAmb*(1.0+.3*vN.y)+vec3(.05,.05,.09)*(1.-uNight*.6)+uSunCol*max(dot(vN,uSun),0.)*1.5*shF(vW+vN*.14);
  vec3 col=base*lt;col*=1.-.45*sillSh*(1.-.0*roof);""")
R("col*=mix(1.,.4,win)*mix(1.,.8,roof)*(.74+.26*smoothstep(0.,18.,v))*(1.-.22*stain)","""{vec3 vv=normalize(vW-cameraPosition),rf=reflect(vv,vN);float fz=.16+.84*pow(1.-max(dot(-vv,vN),0.),3.),cu=step(.55,h(cell+sd*.37))*step(abs(abs(f.x-.5)-.22),.08);
    vec3 rs2=mix(uFog*.75,uZen,clamp(rf.y*1.5+.1,0.,1.));rs2=mix(rs2,uSunCol*.8,.35*smoothstep(.5,1.,dot(rf,uSun)));vec3 gs=mix(vec3(.035,.045,.06),vec3(.42,.36,.30)*lt*.35,cu*(1.-aa))+rs2*fz*.8;col=mix(col,gs,win*(1.-gl)*(1.-.35*aa));}
  col*=mix(1.,.86,roof)*(.80+.20*smoothstep(0.,14.,v))*(1.-.22*stain)*(1.-.35*(1.-smoothstep(0.,.9,v))*(1.-roof))""")
# distant and near trees in deeper, natural greens
R("new THREE.InstancedMesh(PROPS[k],new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),700)","new THREE.InstancedMesh(PROPS[k],new THREE.MeshLambertMaterial({color:k==='Rain'?0x93a66e:0xa8b482,vertexColors:true,side:THREE.DoubleSide}),700)")
# ---------- playing: clear the screen
R(".walking #hud p,.walking #hud small{display:none}",".walking #hud,.walking #views button,.walking #bar label{display:none!important}.walking #bar{justify-content:flex-end;opacity:.8}.walking #hint{font-size:12.5px;opacity:.82}")
open(p,'w').write(s)
