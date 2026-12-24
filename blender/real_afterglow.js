// ---- the creator's wings, Afterglow (put in front of WINGS by blender/patch_style.py; WINGS.wear('creator-wings') puts them on).
// Swarm + Afterglow made real. A bird's wing on each shoulder blade: humerus, forearm and hand, with ten primaries on the hand (outer
// ones notched and fanning out with speed), secondaries on the forearm, tertials and scapulars over the elbow and shoulder, and rows of
// greater, median, lesser and marginal coverts plus the alula on top. Each feather is shaded with a shaft, slanted barbs, ragged edges,
// a few splits, downy base, cupping, warm light through it and a slight flutter in the wind.
// Nothing on you on foot. Flying or hovering calls them: the feathers fly in from embers behind you, root first, tumbling and glowing
// until they lock in. In the air a few embers and now and then a loose feather drift off. On landing the tips peel off as loose
// feathers that float down, and the rest burns away from the tips to the root.
// In the air they move with you: big beats on take-off, when climbing or slow, an easy glide when fast and level, a roll into turns,
// tips buzzing at speed, and a lag that overshoots and settles when you speed up, climb or stop (two springs, all in the shader).
// Cost: one instanced draw for the pair (250 feathers, 186 on phones), one for loose feathers (20, 8 on phones), one for embers.
// Made side by side with other designs in a lab (headless WebGL renders of the hero), Dec 2026.
const AFTERGLOW=(()=>{const LT=typeof LITE!=='undefined'&&!!LITE;
  const rad=Math.PI/180;
  // u (0 shoulder, 1 elbow, 2 wrist, 3 tip), start offset, angle open, angle folded (deg), length, width, layer, tone, type
  // (0 primary 1 secondary 2 tertial 3 covert 4 alula 5 scapular), notch (outer primaries), order (when it arrives)
  const feathers=()=>{const F=[];let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647,j=a=>(r()-.5)*a;
    const f=(u,st,o,c,l,w,z,t,ty,em,ord)=>F.push([u,o*rad,c*rad,l*(.97+r()*.06),w,z,t+j(.12),ty,st,em,ord]);const n=(k,g)=>{for(let i=0;i<k;i++)g(k>1?i/(k-1):0)};
    n(10,t=>f(2+t*.98,.02,-90+62*Math.pow(t,1.6)+j(1.5),-100+t*8,(.68+.34*Math.sin(Math.min(t*1.15,1)*Math.PI*.5))*(t>.95?.93:1),.112-.02*t,-.006-t*.006,0,0,Math.max(0,Math.min(1,(t-.45)/.3)),.75+t*.25)); // primaries
    n(13,t=>f(1+t*.98,.015,-96+t*6+j(1.5),-100+j(1),.57+.04*Math.sin(t*3)+j(.02),.10,-.002,.04,1,0,.55+t*.2));                           // secondaries
    n(4,t=>f(.76+t*.3,.01,-104+t*4,-102,.54+.06*(1-t),.10,.003,.06,2,0,.5));                                                               // tertials
    n(6,t=>f(.05+t*.72,0,-110+t*6+j(3),-105,.36+.09*t,.10,.012,.1,5,0,.2+t*.2));                                                            // scapulars
    n(13,t=>f(1.02+t*.96,.04,-95+t*5+j(3),-99,.27+j(.02),.095,.018,.2,3,0,.4+t*.2));                                                          // greater coverts
    n(8,t=>f(2.04+t*.86,.04,-84+52*Math.pow(t,1.5)+j(3),-97,.25-.04*t,.085,.016,.2,3,0,.6+t*.2));                                                         // primary coverts
    n(14,t=>f(.9+t*1.75,.06,-92+t*t*40+j(5),-96,.16+j(.02),.075,.026,.32,3,0,.3+t*.3));                                                     // median coverts
    n(LT?10:18,t=>f(.4+t*2.35,.035,-88+t*t*40+j(7),-94,.10+j(.015),.06,.032,.45,3,0,.2+t*.3));                                           // lesser coverts
    n(LT?14:26,t=>f(.05+t*2.85,-.035,-84+t*t*24+j(6),-88,.085+j(.01),.06,.04,.55,3,0,.1+t*.3));                                               // marginal coverts (the leading edge)
    n(3,t=>f(2,.0,-22+t*12,-60,.16+.04*t,.045,.024,.3,4,0,.55));                                                                            // alula
    if(!LT)n(14,t=>f(.9+t*1.95,.05,-93+t*t*30+j(4),-97,.22+j(.02),.085,-.02,.25,3,0,.4+t*.3));                                            // underwing coverts
    return F};
  let G=null;const geo=()=>{if(G)return G;const F=feathers(),q=new THREE.PlaneGeometry(2,1,1,LT?4:7),g=new THREE.InstancedBufferGeometry(),N=F.length*2,A=new Float32Array(N*4),B=new Float32Array(N*4),C=new Float32Array(N*4);
    F.forEach((a,i)=>{for(const s of[0,1]){const k=(i*2+s)*4;A.set([a[0],a[1],a[2],a[3]],k);B.set([a[4],a[5],a[6],s?-1:1],k);C.set([a[8],a[7],a[7]>=3?-1:a[9],a[10]],k)}});
    g.index=q.index;g.setAttribute('position',q.attributes.position);for(const[k,v]of[['aA',A],['aB',B],['aC',C]])g.setAttribute(k,new THREE.InstancedBufferAttribute(v,4));g.instanceCount=N;G=g;G.userData.n=N;return G};
  const LIGHT={uSun:U.uSun,uSunCol:U.uSunCol,uAmb:U.uAmb,uNight:U.uNight}; // the game's own sun, ambient and night
  const COL={cA:{value:new THREE.Color(0xf4f0ea)},cB:{value:new THREE.Color(0xb3a596)},cC:{value:new THREE.Color(0xfff6e8)},cG:{value:new THREE.Color(0xff8a34)}};
  const COMMON=`float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float h1(float n){return fract(sin(n)*43758.5453);}
   float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+1.),f.x),f.y);}
   vec3 rot(vec3 v,vec3 k,float a){float c=cos(a),s=sin(a);return v*c+cross(k,v)*s+k*dot(k,v)*(1.-c);}
   float prof(float y,float em){if(em<0.)return sqrt(max(0.,1.-pow((y-.56)/.56,2.)))*(.7+.3*y);float p=(.45+.55*smoothstep(0.,.12,y))*sqrt(max(0.,1.-pow(max(y-.56,0.)/.44,2.)));return p*mix(1.,.56,em*smoothstep(.42,.62,y));}`;
  const VS=`attribute vec4 aA,aB,aC;uniform vec4 uP,uQ,uR;uniform float uSc;varying vec3 vW,vN,vE;varying vec2 vF;varying vec4 vS;${COMMON}
   vec2 d(float a){return vec2(cos(a),sin(a));}
   void main(){float o=uP.x,u=aA.x,y=position.y+.5,x=position.x,s=aB.w,ty=aC.y,wind=uP.w,sd=fract(aB.z*7.13+u*3.17+aA.w*5.3+aB.y*41.+aC.w*11.7);
    // the arm; the wrist flexes a little on the upstroke
    float up=max(0.,-sin(uP.y))*uP.z;vec3 L=vec3(.36,.50,.46)*uSc,a=mix(vec3(1.25,-1.15,-1.55),vec3(.55,.22,-.12),o);a.z+=up*.6*o;a.y+=up*.15*o;
    vec2 p=d(a.x)*L.x*min(u,1.)+d(a.y)*L.y*clamp(u-1.,0.,1.)+d(a.z)*L.z*clamp(u-2.,0.,1.);
    // the feather: notched outer primaries fan out with speed; the outer vane is narrow
    float an=mix(aA.z,aA.y,o)+(ty<.5?aC.z*(.05+.12*wind)*o:0.),l=aA.w*uSc*mix(.9,1.,o),W=aB.x*uSc*mix(.8,1.05,o),hw=W*prof(y,aC.z)*(x>0.?.55:1.);
    vec2 f=d(an-.10*y*y),e=vec2(-f.y,f.x),base=p+f*aC.x*uSc,pp=base+f*l*y+e*x*hw;
    float z=aB.y*(1.-.7*y)+(1.-x*x)*hw*.25+y*y*l*(.035+(ty<1.5?.08*uP.z*sin(uP.y-.6):0.));
    // ruffle: covert tips lift, flight feathers flutter and twist, more the faster you go
    float tt=uQ.z;z+=sin(tt*(9.+sd*6.)+sd*40.+y*2.)*(ty>2.5?.03:.01)*(.25+wind)*y*y*l+x*hw*sin(tt*(7.+sd*5.)+sd*20.)*.10*(.15+wind)*y;
    // at speed the tips buzz in the air stream
    z+=sin(tt*(24.+sd*11.)+sd*30.+y*4.)*.016*wind*wind*y*y*l*(ty<.5?1.:ty<2.5?.6:.8);
    float lag=pp.x*.55,ph=uP.y,b=mix(.62,.22,o)+uP.z*sin(ph-lag)*(.55+.25*pp.x)-wind*.10*pp.x+uR.y*(.6+.4*pp.x);z+=uP.z*cos(ph-lag)*y*l*.14;
    float cb=cos(b),sb=sin(b);vec3 q=vec3(pp.x*cb+z*sb,pp.y,-pp.x*sb+z*cb),n=vec3(sb,0.,cb),E=vec3(e.x*cb,e.y,-e.x*sb),an3=vec3(base.x*cb,base.y,-base.x*sb);
    // arriving: from embers behind you, root first, tumbling
    float g=uQ.x,gg=clamp(g*1.5-(aC.w*.75+sd*.25)*.5,0.,1.);gg=gg*gg*(3.-2.*gg);float k=1.-gg;
    if(k>.001){vec3 dr=normalize(vec3(h1(sd*91.)*.8+.1,h1(sd*57.)-.35,-.5-h1(sd*33.))),ax=normalize(vec3(h1(sd*13.)-.5,h1(sd*17.)-.5,h1(sd*19.)-.5));float ag=k*(2.+sd*3.);
     q=an3+rot(q-an3,ax,ag)+dr*k*(.25+sd*.45)+vec3(0.,sin(k*3.+sd*9.)*.12*k,0.);n=rot(n,ax,ag);E=rot(E,ax,ag);}
    // leaving: tips first
    float dv=clamp(uQ.y*1.7-(1.-u/3.)*.55-sd*.3,0.,1.);
    q.x*=s;n.x*=s;E.x*=s;q.x+=s*.11;q.y+=.02;
    // the pair rolls into turns (uR.x) and the wings lift or sag together as you speed up, climb or stop (uR.z)
    {float th=s*uR.z+uR.x,c=cos(th),sn=sin(th);q.xy=vec2(q.x*c-q.y*sn,q.x*sn+q.y*c);n.xy=vec2(n.x*c-n.y*sn,n.x*sn+n.y*c);E.xy=vec2(E.x*c-E.y*sn,E.x*sn+E.y*c);}
    vF=vec2(x,y);vS=vec4(sd,ty,dv,k);vec4 wp=modelMatrix*vec4(q,1.);vW=wp.xyz;vN=normalize(mat3(modelMatrix)*n);vE=normalize(mat3(modelMatrix)*E);gl_Position=projectionMatrix*viewMatrix*wp;}`;
  // a loose feather in the world (instanceMatrix: where and how it turns; aL: length, width, seed, how burnt)
  const LVS=`attribute vec4 aL;varying vec3 vW,vN,vE;varying vec2 vF;varying vec4 vS;${COMMON}
   void main(){float y=position.y+.5,x=position.x,l=aL.x,hw=aL.y*prof(y,0.)*(x>0.?.55:1.);vec3 p=vec3(x*hw,y*l-l*.5,(1.-x*x)*hw*.25+y*y*l*.08);
    mat4 M=modelMatrix*instanceMatrix;vec4 wp=M*vec4(p,1.);vW=wp.xyz;vN=normalize(mat3(M)*vec3(0.,0.,1.));vE=normalize(mat3(M)*vec3(1.,0.,0.));vF=vec2(x,y);vS=vec4(aL.z,3.,aL.w,0.);gl_Position=projectionMatrix*viewMatrix*wp;}`;
  const FS=`uniform vec3 uSun,uSunCol,uAmb,cA,cB,cC,cG;uniform float uNight;uniform vec4 uQ;varying vec3 vW,vN,vE;varying vec2 vF;varying vec4 vS;${COMMON}
   void main(){float x=vF.x,ax=abs(x),y=vF.y,sd=vS.x,ty=vS.y,dv=vS.z,k=vS.w;
    // ragged edge, a few splits between barbs, downy base
    float rag=vn(vec2(y*16.+sd*50.,sign(x)*7.+sd*9.));if(ax>1.-.22*smoothstep(.55,.9,rag)*smoothstep(.12,.5,y))discard;
    float bc=y*(ty<2.5?46.:30.)-ax*(ty<2.5?13.:9.)+sd*7.;
    if(vn(vec2(y*5.+sd*31.,sign(x)*3.+sd*5.))>.8&&ax>.2&&abs(fract(bc*.12)-.5)<.07)discard;
    if(ax>.84&&hs(vec2(floor(bc*2.5),sd*13.+sign(x)))>.45+(1.-ax)*3.)discard;
    if(y<.13&&hs(vF*vec2(41.,83.)+sd)>smoothstep(.0,.13,y)*1.1+.15)discard;
    // burning away
    float bn=vn(vF*vec2(4.,8.)+sd*20.)*.75+hs(vF*31.+sd)*.25,th=dv*1.2-.12;if(dv>0.&&bn<th)discard;float burn=dv>0.?1.-smoothstep(0.,.09,bn-th):0.;
    float fw=fwidth(bc),br=mix(.5,.5+.5*sin(bc*6.2832+vn(vec2(bc*.3,sd*9.))*2.),smoothstep(.6,.12,fw)),sh=1.-smoothstep(.025,.05+.035*(1.-y),ax);
    // colour: warm ivory, sandier and a touch darker to the tip, faint bars on the flight feathers
    vec3 c=mix(cA,cB,smoothstep(.25,1.,y)*.55+h1(sd*3.)*.2);c*=.9+.18*h1(sd*7.);if(ty<2.5)c*=1.-.07*smoothstep(.35,.65,sin(y*17.+sd*6.)*.5+.5);
    c*=mix(1.,.78,smoothstep(.72,1.,y)*.5)*(.92+.08*br)*(ty<2.5?mix(.5,1.,smoothstep(.05,.5,y)):mix(.7,1.,smoothstep(0.,.4,y)))*(.72+.28*smoothstep(1.,.65,ax));c=mix(c,cC,sh*.7);
    vec3 N=normalize(vN+vE*x*.55+vE*(br-.5)*.12),V=normalize(cameraPosition-vW),S=normalize(uSun);if(dot(N,V)<0.)N=-N;
    float nd=dot(N,S),df=max((nd+.35)/1.35,0.),tr=pow(max(dot(-V,S),0.),2.)*(.55+.45*(1.-ax))*(1.-sh*.6)+max(-nd,0.)*.25,fr=pow(1.-abs(dot(N,V)),3.);
    vec3 sc=mix(vec3(dot(uSunCol,vec3(.33))),uSunCol,.6);vec3 col=c*(uAmb*(1.1+.4*N.y)+vec3(.04)+sc*df*.75)+c*vec3(1.,.7,.45)*sc*tr*.55+uSunCol*pow(max(dot(normalize(S+V),N),0.),28.)*.10*(.4+.6*sh)+uAmb*fr*.35;
    col+=c*vec3(1.,.7,.42)*smoothstep(.2,.9,uNight)*.12;
    // afterglow: warm light through the tips in the air, embers while arriving, burning edges while leaving
    col+=cG*(smoothstep(.55,1.,y)*(1.-ax*.6)*uQ.w*.22+k*k*.95*(.5+.5*(1.-ax))+burn*1.8);
    gl_FragColor=vec4(col,1.);}`;
  const mk=(vs,u)=>{const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...LIGHT,...COL,...u},vertexShader:vs,fragmentShader:FS});m.extensions={derivatives:true};return m};
  // motes: small warm sparks, few
  const PN=LT?24:60,LN=LT?8:20;
  const PVS=`attribute float aL,aS;uniform float uPx;varying float vL;void main(){vL=aL;vec4 mv=modelViewMatrix*vec4(position,1.);gl_PointSize=aL>0.?uPx*(.4+.6*aL)*(.6+.8*fract(aS*7.))/max(-mv.z,.5):0.;gl_Position=projectionMatrix*mv;}`;
  const PFS=`varying float vL;void main(){float r=length(gl_PointCoord*2.-1.),a=pow(max(0.,1.-r),2.2)*smoothstep(0.,.3,vL);gl_FragColor=vec4(mix(vec3(1.,.42,.12),vec3(1.,.78,.45),vL)*a,a);}`;
  const motes=()=>{const g=new THREE.BufferGeometry(),P=new Float32Array(PN*3),Lf=new Float32Array(PN),Sd=new Float32Array(PN);for(let i=0;i<PN;i++)Sd[i]=Math.random();
    g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('aL',new THREE.BufferAttribute(Lf,1));g.setAttribute('aS',new THREE.BufferAttribute(Sd,1));
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,uniforms:{uPx:{value:55}},vertexShader:PVS,fragmentShader:PFS});
    const o=new THREE.Points(g,m);o.frustumCulled=false;return{o,P,Lf,V:new Float32Array(PN*3),age:new Float32Array(PN),k:0,acc:0}};
  const loose=()=>{const q=new THREE.PlaneGeometry(2,1,1,LT?3:5),g=new THREE.BufferGeometry();g.index=q.index;g.setAttribute('position',q.attributes.position);const A=new Float32Array(LN*4);
    g.setAttribute('aL',new THREE.InstancedBufferAttribute(A,4));const m=new THREE.InstancedMesh(g,mk(LVS,{uQ:{value:new THREE.Vector4()}}),LN);m.frustumCulled=false;const Z=new THREE.Matrix4().makeScale(0,0,0);for(let i=0;i<LN;i++)m.setMatrixAt(i,Z);
    return{o:m,A,F:Array.from({length:LN},()=>({on:false,p:new THREE.Vector3(),v:new THREE.Vector3(),q:new THREE.Quaternion(),w:new THREE.Vector3(),age:0,life:1,ph:0})),k:0}};
  // where a feather sits now (same numbers as the shader, roughly), for loose feathers and motes
  const v2=a=>[Math.cos(a),Math.sin(a)],lerp=(a,b,t)=>a+(b-a)*t;
  const at=(w,u,side,out)=>{const o=w.o,sc=.92,L=[.36*sc,.50*sc,.46*sc],A=[lerp(1.25,.55,o),lerp(-1.15,.22,o),lerp(-1.55,-.12,o)];let x=0,y=0;
    for(let i=0;i<3;i++){const t=Math.min(Math.max(u-i,0),1),d=v2(A[i]);x+=d[0]*L[i]*t;y+=d[1]*L[i]*t}const an=u>2?lerp(-100,-88+74*(u-2),o)*rad:lerp(-100,-94,o)*rad,d=v2(an),ln=(u>2?.85:.5)*sc*Math.random();x+=d[0]*ln;y+=d[1]*ln;
    const b=lerp(.62,.22,o)+w.b*Math.sin(w.ph-x*.55)*(.55+.25*x)-w.sp*.1*x;return out.set((x*Math.cos(b))*side+side*.11,y+.02,-x*Math.sin(b)).applyMatrix4(w.m.matrixWorld)};
  const live=new Set(),tmp=new THREE.Vector3(),M4=new THREE.Matrix4(),S1=new THREE.Vector3(1,1,1),dq=new THREE.Quaternion(),ZM=new THREE.Matrix4().makeScale(0,0,0);
  // put the pair on a hero model (on false takes it off): the chest bone and its bind matrix, as FIT.wing gives them
  const off=w=>{w.m.parent&&w.m.parent.remove(w.m);scene.remove(w.mo.o);scene.remove(w.lo.o);live.delete(w);w.root.userData.afterglow=null};
  const wear=(root,on,bone,Lm)=>{const old=root.userData.afterglow;if(old){if(on&&old.bone===bone)return old;off(old)}if(!on||!bone)return null;
    const m=new THREE.Mesh(geo(),mk(VS,{uSc:{value:.92},uP:{value:new THREE.Vector4()},uQ:{value:new THREE.Vector4()},uR:{value:new THREE.Vector4()}}));m.frustumCulled=false;m.userData.noCast=true;m.matrixAutoUpdate=false;
    m.matrix.copy(Lm).multiply(new THREE.Matrix4().makeTranslation(0,1.36,-.12));bone.add(m);const mo=motes(),lo=loose();mo.o.userData.noCast=lo.o.userData.noCast=true;scene.add(mo.o);scene.add(lo.o);
    const w={m,root,bone,mo,lo,o:.3,ph:0,b:0,sp:0,g:0,dv:1,gl:0,t:0,air:false,n:0,p:new THREE.Vector3(),fa:0,v:[0,0,0],ac:[0,0,0],hd:0,bank:0,ls:0,lsv:0,ld:0,ldv:0,boost:0};root.userData.afterglow=w;live.add(w);return w};
  const drop=(w,n,vel)=>{for(let i=0;i<n;i++){const L=w.lo,j=L.k=(L.k+1)%LN,F=L.F[j],u=Math.random()<.6?2+Math.random():.9+Math.random()*1.1;at(w,u,Math.random()<.5?1:-1,F.p);
    F.on=true;F.age=0;F.life=2.2+Math.random()*1.6;F.ph=Math.random()*6.28;F.v.set((Math.random()-.5)*.6,.15+Math.random()*.4,(Math.random()-.5)*.6).add(vel||tmp.set(0,0,0));
    F.q.setFromEuler(new THREE.Euler(Math.random()*6,Math.random()*6,Math.random()*6));F.w.set(Math.random()-.5,Math.random()-.5,Math.random()-.5).multiplyScalar(2.5);
    const l=u>2?.55+Math.random()*.35:.2+Math.random()*.3;L.A.set([l*.92,l*.12,Math.random(),0],j*4)}w.lo.o.geometry.attributes.aL.needsUpdate=true};
  // state: 'walk', 'hover' or 'fly'; speed in m/s
  // how they behave comes from the clips playing on that model (acts: name -> action): flying or hovering calls them, landing lets them go;
  // in the store (wingShow) they stay spread and still
  const tick=dt=>{for(const w of[...live]){let r=w.root;while(r.parent)r=r.parent;if(!r.isScene){if(++w.n>600)off(w);w.mo.o.visible=w.lo.o.visible=false;continue}w.n=0;w.mo.o.visible=w.lo.o.visible=true;
    const A=w.root.userData.acts||{},gw=k=>A[k]&&A[k].getEffectiveWeight?A[k].getEffectiveWeight():0,fly=gw('Fly'),hov=gw('Hover'),show=!!w.root.userData.wingShow;
    w.m.getWorldPosition(tmp);const idt=1/Math.max(dt,1e-3),has=w.p.lengthSq()>0,nv=has?[(tmp.x-w.p.x)*idt,(tmp.y-w.p.y)*idt,(tmp.z-w.p.z)*idt]:[0,0,0];w.p.copy(tmp);
    if(Math.hypot(nv[0],nv[1],nv[2])>80)nv.fill(0); // a jump in place (respawn, teleport) is no motion
    // physics: smoothed velocity and acceleration, how fast you turn, and two springs that let the wings lag and settle
    const kv=Math.min(1,dt*8),ka=Math.min(1,dt*5);for(let i=0;i<3;i++){const o=w.v[i];w.v[i]+=(nv[i]-o)*kv;w.ac[i]+=((w.v[i]-o)*idt-w.ac[i])*ka}
    const v=Math.hypot(w.v[0],w.v[1],w.v[2]),hs=Math.hypot(w.v[0],w.v[2]);let turn=0;if(hs>2){const hd=Math.atan2(w.v[0],w.v[2]);let dh=hd-w.hd;dh-=Math.round(dh/6.28318)*6.28318;turn=dh*idt;w.hd=hd}
    const state=show?'show':fly+hov>.35?(fly>hov?'fly':'hover'):'walk',speed=show?0:Math.min(v,60),air=state!=='walk';w.t+=dt;
    if(air&&!w.air){w.boost=1;if(w.dv>.98)w.g=0}w.boost=Math.max(0,w.boost-dt*.7);if(air)w.dv=Math.max(0,w.dv-dt*3);
    if(!air&&w.air&&w.g>.5&&!w.wasShow)drop(w,LT?6:14,tmp.set(0,0,0));w.air=air;w.wasShow=show;
    const fl=state==='fly',up=Math.max(0,w.v[1]),af=hs>1?(w.ac[0]*w.v[0]+w.ac[2]*w.v[2])/hs:0;
    // flying: big beats on take-off and when climbing or slow, an easy glide when fast and level
    const O=fl?1:state==='hover'?.9:state==='show'?.86:.55,B=state==='hover'?.6:fl?Math.min(.75,.12+Math.min(.4,up*.09)+w.boost*.5+(speed<7?.18:0)):state==='show'?.05:0;
    const bT=fl?Math.max(-.55,Math.min(.55,-turn*Math.min(hs,25)*.02)):0,sT=air&&!show?Math.max(-.4,Math.min(.4,af*.035)):0,dT=air&&!show?Math.max(-.3,Math.min(.3,-w.ac[1]*.025)):0;
    w.bank+=(bT-w.bank)*Math.min(1,dt*3);w.lsv+=((sT-w.ls)*40-w.lsv*7)*dt;w.ls+=w.lsv*dt;w.ldv+=((dT-w.ld)*36-w.ldv*6)*dt;w.ld+=w.ldv*dt;w.o+=(O-w.o)*Math.min(1,dt*(O>w.o?5:1.5));w.b+=(B-w.b)*Math.min(1,dt*4);
    w.ph+=dt*(state==='hover'?7.5:fl?2.2+w.b*9:state==='show'?1.6:1);w.sp+=(speed-w.sp)*Math.min(1,dt*4);w.gl+=((state==='fly'?1:state==='hover'?.5:0)-w.gl)*Math.min(1,dt*3);
    if(air)w.g=Math.min(1,w.g+dt*(show?3:1.05));else w.dv=Math.min(1,w.dv+dt*1.0);
    const u=w.m.material.uniforms;u.uP.value.set(w.o,w.ph%6.28318,w.b+.01,Math.min(1,w.sp/30));u.uQ.value.set(w.g,air?0:w.dv,w.t,w.gl);u.uR.value.set(w.bank,w.ls,w.ld,0);w.m.visible=!(w.dv>=1&&!air)&&w.g>0;
    w.m.updateMatrixWorld(true);
    // in the air: a few motes and now and then a feather
    const on=air&&!show&&w.g>.9?w.gl:0,M=w.mo;M.acc+=on*(LT?5:9)*dt;while(M.acc>=1){M.acc-=1;const i=M.k=(M.k+1)%PN;at(w,1+Math.random()*2,Math.random()<.5?1:-1,tmp);M.P.set([tmp.x,tmp.y,tmp.z],i*3);M.age[i]=0;M.Lf[i]=1;M.V.set([(Math.random()-.5)*.2,.1+Math.random()*.2,(Math.random()-.5)*.2],i*3)}
    for(let i=0;i<PN;i++){if(M.Lf[i]<=0)continue;M.age[i]+=dt;M.Lf[i]=Math.max(0,1-M.age[i]/1.2);const k=i*3;for(let c=0;c<3;c++){M.V[k+c]*=Math.exp(-1.5*dt);M.P[k+c]+=M.V[k+c]*dt}}
    M.o.geometry.attributes.position.needsUpdate=true;M.o.geometry.attributes.aL.needsUpdate=true;
    w.fa=(w.fa||0)+on*(LT?.5:.9)*dt;if(w.fa>=1){w.fa-=1;drop(w,1,tmp.set(0,0,0))}
    // loose feathers: float down like leaves, swaying and turning, then burn out
    const L=w.lo;for(let i=0;i<LN;i++){const F=L.F[i];if(!F.on)continue;F.age+=dt;const a=F.age/F.life;if(a>=1){F.on=false;L.o.setMatrixAt(i,ZM);continue}
      F.ph+=dt*(2.2+i%3*.4);F.v.multiplyScalar(Math.exp(-1.6*dt));F.v.y+=(-.55-F.v.y)*Math.min(1,dt*1.2);F.p.addScaledVector(F.v,dt);F.p.x+=Math.sin(F.ph)*.5*dt;F.p.z+=Math.cos(F.ph*.7)*.35*dt;
      dq.setFromAxisAngle(tmp.copy(F.w).normalize(),F.w.length()*dt*(.4+.6*Math.abs(Math.sin(F.ph))));F.q.multiply(dq);M4.compose(F.p,F.q,S1);L.o.setMatrixAt(i,M4);L.A[i*4+3]=Math.max(0,(a-.45)/.55)}
    L.o.instanceMatrix.needsUpdate=true;L.o.geometry.attributes.aL.needsUpdate=true;L.o.material.uniforms.uQ.value.set(1,0,w.t,0)}};
  return{wear,tick}})();
