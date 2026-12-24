// ---- fireworks (added by blender/patch_fire.py). Three kinds of light, all moved by the graphics chip from where and when they started
// (drag and gravity, exact), so a burst costs one small upload and then nothing on the processor:
//   streaks: a ribbon along the last part of a star's own path, white-hot at the head, thinning and dimming to the tail
//   sparks:  round points, steady or glittering (negative size)
//   glows:   the flash of a shell breaking, and the smoke it leaves, lit by its colour
// FW.play(pack, from, a): pack is a store id (fw-rocket, fw-golden, fw-newyear), from where, a the way it goes. FW.light() is the player's own (Q).
// Free for everyone: the odd burst over the bay on nights from 26 Dec to 3 Jan, and the full show for five minutes from midnight in India on 1 January.
const FW=(()=>{const N=LITE?5000:14000,NS=LITE?1800:5200,G=new THREE.Group(),uC={value:0},GR=9.8,pools=[];G.visible=false;scene.add(G);
  // a ring of slots; only what changed since the last drawn frame is uploaded
  const pool=(n,A,inst)=>{const g=inst?new THREE.InstancedBufferGeometry():new THREE.BufferGeometry(),at={},P={g,at,n,head:0,lo:1e9,hi:-1};for(const k in A){at[k]=(inst?new THREE.InstancedBufferAttribute(new Float32Array(n*A[k]),A[k]):new THREE.BufferAttribute(new Float32Array(n*A[k]),A[k])).setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,at[k])}
    P.off=()=>{const a=at.aP.array;for(let i=0;i<n;i++)a[i*4]=-1e4;P.lo=0;P.hi=n-1};P.next=()=>{const i=P.head;P.head=(i+1)%n;P.lo=Math.min(P.lo,i);P.hi=Math.max(P.hi,i);return i};
    P.up=()=>{if(P.hi>=0)for(const k in at){const b=at[k];b.updateRange.offset=P.lo*A[k];b.updateRange.count=(P.hi-P.lo+1)*A[k];b.needsUpdate=true}};P.off();pools.push(P);return P};
  const add=(o,P)=>{o.frustumCulled=false;o.renderOrder=4;o.userData.noCast=true;o.onAfterRender=()=>{P.lo=1e9;P.hi=-1};G.add(o);return o},MO={transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide};
  const PT=pool(N,{aO:3,aV:3,aCol:3,aP:4}),SK=pool(NS,{aO:3,aV:3,aCol:3,aC2:3,aP:4,aX:4},true);PT.g.setAttribute('position',PT.at.aO);
  add(new THREE.Points(PT.g,new THREE.ShaderMaterial({...MO,uniforms:{...U,uC},
    vertexShader:`attribute vec3 aO,aV,aCol;attribute vec4 aP;uniform float uC,uPR;varying vec3 vC;void main(){float t=uC-aP.x,k=aP.w,s=abs(aP.z);gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;vC=vec3(0.);if(t<0.||t>aP.y)return;
      float e=(1.-exp(-k*t))/k,f=1.-t/aP.y;vec3 p=aO+aV*e;p.y-=9.8/k*(t-e);vec4 q=viewMatrix*vec4(p,1.);float d=max(1.,-q.z),px=s*uPR*700./d;
      if(aP.z<0.)f*=.12+2.2*step(.68,fract(sin(dot(aV.xy+aO.zx,vec2(12.9,78.2))+floor(uC*18.))*43758.5));
      gl_Position=projectionMatrix*q;gl_PointSize=clamp(px,2.*uPR,64.*uPR);vC=aCol*f*min(1.,.3+px/(3.*uPR))*exp(-d/5200.);}`,
    fragmentShader:`varying vec3 vC;void main(){float r=length(gl_PointCoord-.5)*2.,a=max(0.,1.-r);gl_FragColor=vec4(vC*(a*a*1.6+4.*pow(a,5.)),1.);}`})),PT);
  const RB=new THREE.PlaneGeometry(2,1,1,LITE?6:9);SK.g.index=RB.index;SK.g.setAttribute('position',RB.attributes.position);SK.g.instanceCount=NS;
  // aP: start, life, half width, drag. aX: seconds of path the streak covers (0: a glow facing you), when its colour turns (0..1), seed, kind of glow (1 flash, 2 smoke)
  add(new THREE.Mesh(SK.g,new THREE.ShaderMaterial({...MO,uniforms:{...U,uC},
    vertexShader:`attribute vec3 aO,aV,aCol,aC2;attribute vec4 aP,aX;uniform float uC;varying vec3 vC;varying vec2 vQ;varying vec3 vK;
     vec3 at(float t){float k=aP.w,e=(1.-exp(-k*t))/k;vec3 p=aO+aV*e;p.y-=9.8/k*(t-e);return p;}
     void main(){float t=uC-aP.x,u=t/aP.y,s=.5-position.y;vQ=vec2(position.x,s);vK=vec3(aX.w,aX.z,u);vC=vec3(0.);gl_Position=vec4(2.,2.,2.,1.);if(t<0.||u>1.)return;
      if(aX.w>.5){vec4 q=viewMatrix*vec4(at(t),1.);float w=aP.z*(aX.w>1.5?.55+.75*sqrt(u):.7+.3*u);q.xy+=vec2(position.x,position.y*2.)*w;vC=aCol*exp(q.z/5200.)*(aX.w>1.5?smoothstep(0.,.06,u)*pow(1.-u,1.6):pow(1.-u,2.5));gl_Position=projectionMatrix*q;return;}
      float a=max(0.,t-s*aX.x),g=max(.01,aX.x*.06);vec4 q=viewMatrix*vec4(at(a),1.),r=viewMatrix*vec4(at(a+g),1.);vec2 d=r.xy/-r.z-q.xy/-q.z;float l=length(d);d=l>1e-7?d/l:vec2(0.,1.);
      float D=max(1.,-q.z),w=max(aP.z*(1.-s*.75),D*.00115);q.xy+=vec2(-d.y,d.x)*position.x*w+d*(s<.01?w:0.);
      float f=u<.7?1.:pow(1.-(u-.7)/.3,1.5);vec3 c=mix(aCol,aC2,smoothstep(aX.y-.07,aX.y+.07,u));vC=mix(c,vec3(dot(c,vec3(.4))),exp(-t*5.)*.8)*f*pow(1.-s,1.35)*min(1.,.35+.65*aP.z/(D*.00115))*exp(-D/5200.);gl_Position=projectionMatrix*q;}`,
    fragmentShader:`varying vec3 vC;varying vec2 vQ;varying vec3 vK;${NOISE}void main(){if(vK.x>.5){vec2 q=vec2(vQ.x,1.-2.*vQ.y);float r=length(q),a=max(0.,1.-r);if(vK.x<1.5)gl_FragColor=vec4(vC*(a*a*a*.5+pow(a,9.)*3.),1.);else{float n=vn(q*2.3+vK.y*40.+vK.z)*.6+vn(q*5.+vK.y*17.)*.4;gl_FragColor=vec4(vC*a*smoothstep(.25,.8,n+a*.35),1.);}return;}
      float x=1.-abs(vQ.x);gl_FragColor=vec4(vC*(x*x+.6*pow(x,6.)),1.);}`})),SK);
  // each burst's long broken reflection on the sea, like the necklace's
  const RN=8,ref=[],rg=new THREE.InstancedBufferGeometry(),rq=new THREE.PlaneGeometry(1,1,1,12);rg.index=rq.index;rg.setAttribute('position',rq.attributes.position);
  const rL=new THREE.InstancedBufferAttribute(new Float32Array(RN*4),4),rC=new THREE.InstancedBufferAttribute(new Float32Array(RN*3),3);rg.setAttribute('aL',rL);rg.setAttribute('aCol',rC);rg.instanceCount=RN;
  const rm=new THREE.Mesh(rg,new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,
    vertexShader:`attribute vec4 aL;attribute vec3 aCol;uniform float uTide;varying vec2 vQ;varying vec3 vW,vC;void main(){vec2 d=cameraPosition.xz-aL.xz;float D=max(length(d),1.),h=max(1.5,cameraPosition.y);d/=D;float s0=D*h/(h+aL.y),y=position.y+.5,s=mix(s0*.45,min(D,s0*2.6+20.),y*y);vec2 c=cameraPosition.xz-d*s+vec2(-d.y,d.x)*position.x*aL.w*2.*s/D;
      vQ=position.xy*2.;vW=vec3(c.x,.36+uTide,c.y);vC=aCol;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
    fragmentShader:`uniform sampler2D uTex,uTex2;uniform vec4 uB,uB2;uniform float uT;varying vec2 vQ;varying vec3 vW,vC;${NOISE}//LND
void main(){if(lnd(vW.xz)>.6)discard;float a=pow(max(0.,1.-vQ.x*vQ.x),2.)*pow(max(0.,1.-vQ.y*vQ.y),1.4),r=smoothstep(.42,.75,vn(vec2(vW.x*.22+uT*.4,vW.z*.6-uT*.5))*.6+vn(vW.xz*vec2(.9,.35)+uT*.6)*.4);gl_FragColor=vec4(vC*a*(.04+r*.8),1.);}`}));
  rm.frustumCulled=false;rm.renderOrder=3;rm.userData.noCast=true;rm.visible=false;scene.add(rm);
  let T=1,last=0;const Qd=[],after=(s,f)=>Qd.push([T+s,f]),R=Math.random,c3=new THREE.Vector3(),dim=LITE?.5:1;
  // sparks and streaks. o: b brightness, life, s size, k drag, tr seconds of trail, c2 the colour it turns, at when it turns
  const put=(x,y,z,vx,vy,vz,col,b,t0,life,size,k)=>{const i=PT.next(),a=PT.at;a.aO.setXYZ(i,x,y,z);a.aV.setXYZ(i,vx,vy,vz);a.aCol.setXYZ(i,col.r*b,col.g*b,col.b*b);a.aP.setXYZW(i,T+t0,life,size,k);last=Math.max(last,T+t0+life)};
  const line=(x,y,z,vx,vy,vz,col,o)=>{const i=SK.next(),a=SK.at,b=o.b,q=o.c2||col,l=o.life,t0=o.t0||0;a.aO.setXYZ(i,x,y,z);a.aV.setXYZ(i,vx,vy,vz);a.aCol.setXYZ(i,col.r*b,col.g*b,col.b*b);a.aC2.setXYZ(i,q.r*b,q.g*b,q.b*b);a.aP.setXYZW(i,T+t0,l,o.s,o.k);a.aX.setXYZW(i,o.tr||0,o.c2?o.at||.45:2,R(),o.g||0);last=Math.max(last,T+t0+l)};
  const glow=(x,y,z,w,col,b,life,g,t0)=>line(x,y,z,g===2?3:0,g===2?1.5:0,0,col,{b,life,s:w,k:g===2?.05:5,g,t0});
  // where something thrown at v is after t seconds
  const pos=(p,v,k,t)=>{const e=(1-Math.exp(-k*t))/k;return[p[0]+v[0]*e,p[1]+v[1]*e-GR/k*(t-e),p[2]+v[2]*e]};
  // ---- sound: a thump and its tail, the whistle going up, crackle. It arrives when it would, and softer and duller from further off
  let AC=null,NZ=null;const ac=()=>{if(!AC){AC=new(window.AudioContext||window.webkitAudioContext)();NZ=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate);const D=NZ.getChannelData(0);for(let i=0;i<D.length;i++)D[i]=R()*2-1}if(AC.state==='suspended')AC.resume();return AC};
  const heard=(d,f)=>{if(d<2600)setTimeout(()=>{try{f(ac(),AC.currentTime)}catch(_){}},d/343*1000)};
  const hiss=(A,t,vol,len,lp,hp)=>{const s=A.createBufferSource(),f=A.createBiquadFilter(),h=A.createBiquadFilter(),g=A.createGain();s.buffer=NZ;f.type='lowpass';f.frequency.value=lp;h.type='highpass';h.frequency.value=hp||20;g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(1e-4,t+len);s.connect(f);f.connect(h);h.connect(g);g.connect(A.destination);s.start(t,R());s.stop(t+len)};
  const tone=(A,t,vol,f0,f1,len,type)=>{const o=A.createOscillator(),g=A.createGain();o.type=type||'sine';o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f1,t+len);g.gain.setValueAtTime(1e-4,t);g.gain.linearRampToValueAtTime(vol,t+.008);g.gain.exponentialRampToValueAtTime(1e-4,t+len);o.connect(g);g.connect(A.destination);o.start(t);o.stop(t+len)};
  const boom=(d,big)=>heard(d,(A,t)=>{const v=Math.min(.7,110/(d+90))*(big?1:.65),m=Math.exp(-d/500);tone(A,t,v,big?95:130,32,big?.7:.4);hiss(A,t,v*.8*m+.02,.12,6000*m+400);hiss(A,t+.03,v*.45,big?1.7:1,Math.max(170,1100*m))});
  const crackle=(d,len)=>heard(d,(A,t)=>{const v=Math.min(.16,22/(d+70));for(let i=0;i<34;i++)hiss(A,t+R()*len,v*(.3+R()*.7),.02+R()*.02,9000,1800)});
  const whistle=(d,len)=>heard(d,(A,t)=>tone(A,t,Math.min(.035,4/(d+50)),700+R()*300,2300,len));
  const C=h=>new THREE.Color(h).convertSRGBToLinear(),RED=C(0xff2a22),GOLD=C(0xffa52e),AMB=C(0xff7a1c),PINK=C(0xff3d98),TEAL=C(0x24e0cc),BLUE=C(0x3f7bff),VIO=C(0xa052ff),GRN=C(0x4cf05c),WHT=C(0xfff0d8),PAL=[RED,GOLD,PINK,TEAL,BLUE,GRN,VIO];
  // the light a shell throws on the city, the sea and the smoke: added to the sky light every material already uses
  const fl=[],FA=C3(),FL=C3();
  // one shell breaking at x,y,z, reaching about rad metres. kinds: peony (ball that turns colour round a second colour), willow (long
  // weeping gold), palm (a few thick branches), ring (a planet: ball and ring), crackle (a ball that ends in white pops), strobe
  const burst=(x,y,z,rad,o={})=>{const kd=o.kind||'peony',wil=kd==='willow',palm=kd==='palm',k=wil?.85:palm?1:1.5,a=o.a||PAL[R()*7|0],b=o.b||PAL[R()*7|0],d=cam.position.distanceTo(c3.set(x,y,z)),v=rad*k*1.12,p0=[x,y,z];
    const n=Math.round((o.n||(wil?130:palm?18:kd==='ring'?130:210))*dim),life=wil?4.8:palm?3:2.5,O={b:wil?2.6:palm?6:4.6,life,s:rad*(palm?.022:.0085),k,tr:wil?1.5:palm?.9:.42,c2:wil?AMB:kd==='crackle'?GOLD:palm?null:b,at:wil?.35:.42};
    const e=R()*6.28,ph0=R()*6.28;
    const sph=(i,n)=>{const u=1-2*(i+.5)/n,r=Math.sqrt(1-u*u),q=i*2.39996+ph0;return[r*Math.cos(q)+(R()-.5)*.09,u+(R()-.5)*.09,r*Math.sin(q)+(R()-.5)*.09]};
    for(let i=0;i<n;i++){const q=sph(i,n),sp=v*(wil?.6+R()*.45:palm?.8+R()*.25:.95+R()*.08),V=[q[0]*sp,q[1]*sp+(palm||wil?rad*.18:0),q[2]*sp],L=life*(.82+R()*.18);O.life=L;line(x,y,z,...V,a,O);
      // glitter shed along the way: willows and palms trail sparks that hang and wink
      if(wil||palm){const m=palm?(LITE?6:16):LITE?1:3;for(let j=0;j<m;j++){const t=L*(.12+.8*R()),P=pos(p0,V,k,t);put(...P,(R()-.5)*3,(R()-.5)*3,(R()-.5)*3,palm?a:GOLD,3.4,t,.7+R()*.9,-rad*.018,2)}}
      else if(kd==='crackle'||kd==='strobe'){const m=LITE?1:3,st=kd==='strobe';for(let j=0;j<m;j++){const t=L*(st?.35+.6*R():.8+.2*R()),P=pos(p0,V,k,t),w=st?1:rad*.09;put(P[0]+(R()-.5)*w,P[1]+(R()-.5)*w,P[2]+(R()-.5)*w,0,0,0,WHT,st?6:9,t,st?.12:.09,rad*(st?.035:.045),1)}}}
    // the heart: a smaller ball in the second colour
    if(!wil&&!palm){const m=Math.round(n*.4);O.c2=null;O.b=4.2;O.tr=.3;for(let i=0;i<m;i++){const q=sph(i,m),sp=v*.48;O.life=life*(.6+R()*.15);line(x,y,z,q[0]*sp,q[1]*sp,q[2]*sp,b,O)}}
    if(kd==='ring'){const m=Math.round(70*dim),ti=.35+R()*.4;O.b=5.5;O.tr=.35;O.life=life;for(let i=0;i<m;i++){const q=i/m*6.283,X=Math.cos(q),Z=Math.sin(q),Y=X*ti;line(x,y,z,(X*Math.cos(e)+Z*Math.sin(e))*v*1.45,Y*v*1.45,(Z*Math.cos(e)-X*Math.sin(e))*v*1.45,WHT,O)}}
    glow(x,y,z,rad*1.5,WHT,3.2,.32,1);glow(x,y,z,rad*2.3,a,.62,wil?2.4:1.5,1);if(!LITE)for(let i=0;i<3;i++)glow(x+(R()-.5)*rad*.8,y+(R()-.5)*rad*.6,z+(R()-.5)*rad*.8,rad*(.7+R()*.4),a,.055,5,2,.15);
    fl.push({c:a,t:T,l:wil?2.2:1.3,w:Math.min(1.1,rad*rad/900*90/(d+90))});if(ref.length>=RN)ref.shift();ref.push({x,y,z,c:a,t:T,l:life,w:rad});
    boom(d,rad>40);if(kd==='crackle')crackle(d+life*.8*343,.7);if(wil&&o.gl)crackle(d+343,2.2)};
  // the shell on its way up: solved so it gets there after s seconds, a thick gold tail and the sparks it drops
  const rise=(x0,y0,z0,x,y,z,s,f,col)=>{const k=.35,e=(1-Math.exp(-k*s))/k,V=[(x-x0)/e,(y-y0+GR/k*(s-e))/e,(z-z0)/e],d=Math.hypot(cam.position.x-x0,cam.position.z-z0),w=Math.max(.22,Math.min(1.1,(y-y0)*.006)),p0=[x0,y0,z0];
    line(...p0,...V,col||GOLD,{b:4.5,life:s,s:w,k,tr:.55});const n=LITE?14:46;for(let i=0;i<n;i++){const t=s*i/n,P=pos(p0,V,k,t);put(...P,(R()-.5)*2.4,(R()-.5)*2-1,(R()-.5)*2.4,GOLD,2.2,t,.5+R()*.7,-w*.9,1.5)}
    glow(x0,y0+.6,z0,w*9,GOLD,2,.25,1);hush(d);if(R()<.6)whistle(d,s*.9);after(s,f)};
  const hush=d=>heard(d,(A,t)=>{hiss(A,t,Math.min(.3,26/(d+60)),.35,700);tone(A,t,Math.min(.4,34/(d+60)),110,45,.2)});
  // a fan of comets from the ground, and a fountain that stands and pours
  const fan=(x,y,z,rx,rz,n,h,cols)=>{for(let i=0;i<n;i++){const a=n>1?(i/(n-1)-.5)*1.5:0,v=h*(1+Math.abs(a)*.12),V=[rx*Math.sin(a)*v,Math.cos(a)*v,rz*Math.sin(a)*v],c=cols[i%cols.length],l=1.9+R()*.2;line(x,y,z,...V,c,{b:5,life:l,s:h*.011,k:.8,tr:.7});for(let j=0;j<(LITE?3:9);j++){const t=l*(.15+.75*R()),P=pos([x,y,z],V,.8,t);put(...P,(R()-.5)*2,(R()-.5)*2,(R()-.5)*2,c,3,t,.5+R()*.5,-h*.016,2)}}glow(x,y+1,z,h*.35,cols[0],1.6,.4,1);hush(Math.hypot(cam.position.x-x,cam.position.z-z))};
  const fount=(x,y,z,h,len,col)=>{const n=Math.round(len*(LITE?26:70)),v=Math.sqrt(2*GR*h)*1.25;for(let i=0;i<n;i++){const a=R()*6.283,q=(.04+R()*.13)*v;line(x,y,z,Math.cos(a)*q,v*(.72+R()*.3),Math.sin(a)*q,R()<.25?WHT:col,{b:3.6,life:1.5+R()*.5,s:h*.008,k:.5,tr:.16,c2:AMB,at:.6,t0:R()*len})}for(let i=0;i<len*3;i++)glow(x,y+h*.2,z,h*.5,col,.5,.7,1,i/3);heard(Math.hypot(cam.position.x-x,cam.position.z-z),(A,t)=>hiss(A,t,.05,len,5000,1200))};
  // the range to upload grows until a frame is really drawn (onAfterRender above), so nothing is lost when steps run without one
  // the year written in stars, facing whoever is looking: thrown out from the middle, it stands and glitters, then runs down in gold
  const YR=()=>{const d=new Date(Date.now()+198e5);return String(d.getUTCFullYear()+(d.getUTCMonth()>5?1:0))};
  let pts=null;const word=(x,y,z,w)=>{const t=YR();if(!pts||pts.t!==t){const cv=document.createElement('canvas');cv.width=256;cv.height=96;const q=cv.getContext('2d');q.font='700 112px Teko,Impact,sans-serif';q.textAlign='center';q.textBaseline='middle';q.fillText(t,128,56);const D=q.getImageData(0,0,256,96).data,on=(i,j)=>i>=0&&j>=0&&i<256&&j<96&&D[(j*256+i)*4+3]>120;pts=[];pts.t=t;
      for(let j=0;j<96;j++)for(let i=0;i<256;i++)if(on(i,j)){const ed=!on(i-2,j)||!on(i+2,j)||!on(i,j-2)||!on(i,j+2);if(R()<(ed?.42:.10))pts.push((i-128)/128,(48-j)/128,ed?1:0)}}
    const dx=cam.position.x-x,dz=cam.position.z-z,d=Math.hypot(dx,dz)||1,rx=dz/d,rz=-dx/d,k=3.2,sk=LITE?2:1;
    for(let i=0;i<pts.length;i+=3*sk){const u=(pts[i]+(R()-.5)*.012)*w*k,v=(pts[i+1]+(R()-.5)*.012)*w*k+GR/k*.6,ed=pts[i+2],l=4.2+R()*.7;put(x,y,z,rx*u,v,rz*u,ed?WHT:GOLD,ed?3.4:2.6,0,l,w*(ed?.014:.011),k);
      if(i%6===0)put(x,y,z,rx*u,v,rz*u,WHT,3.5,.8,l-.8,-w*.018,k);if(i%4===0)line(x,y,z,rx*u,v,rz*u,GOLD,{b:2.4,life:l+.5,s:w*.0022,k,tr:.5,c2:AMB,at:.6})}
    glow(x,y,z,w*1.1,GOLD,1.2,1.2,1);fl.push({c:GOLD,t:T,l:4,w:.9});if(ref.length>=RN)ref.shift();ref.push({x,y,z,c:GOLD,t:T,l:4.6,w:60});boom(d,true);crackle(d,3)};
  const PACK={
    // one big two-stage shell, close
    'fw-rocket':(p,a)=>{const s=Math.sin(a),q=Math.cos(a),j=(R()-.5)*14,x=p.x+s*120+q*j,z=p.z+q*120-s*j,y=p.y+56,i=R()*7|0,A=PAL[i],B=PAL[(i+3)%7];rise(p.x+s*9,p.y+.4,p.z+q*9,x,y,z,1.35,()=>{burst(x,y,z,38,{a:A,b:B,kind:'ring',n:240});after(.55,()=>burst(x,y+3,z,24,{a:WHT,b:A,kind:'crackle',n:90}))})},
    // three glittering willows over two gold fountains
    'fw-golden':(p,a)=>{const s=Math.sin(a),q=Math.cos(a);for(const j of[-1,1])fount(p.x+s*24+q*j*11,p.y+.3,p.z+q*24-s*j*11,11,4.5,GOLD);[0,-1,1].forEach((j,i)=>after(.5+i*.7,()=>{const x=p.x+s*125+q*j*44,z=p.z+q*125-s*j*44,y=p.y+(j?56:74);rise(p.x+s*14+q*j*2,p.y+.4,p.z+q*14-s*j*2,x,y,z,1.4,()=>burst(x,y,z,j?38:46,{a:GOLD,kind:'willow',gl:1}))}))},
    // twenty seconds over the bay: fans and pairs, the year, a rising middle, and everything at once
    'fw-newyear':(p,a)=>{let X=140,Z=2960;if(Math.hypot(p.x-X,p.z-Z)>1500||Math.hypot(p.x-X,p.z-Z)<180){X=p.x+Math.sin(a)*360;Z=p.z+Math.cos(a)*360}const d=Math.hypot(p.x-X,p.z-Z)||1,rx=(Z-p.z)/d,rz=(p.x-X)/d,m=Math.max(1,Math.min(1.9,d/330)),
      sh=(t,u,h,r,o)=>after(t,()=>{const x=X+rx*u*m,z=Z+rz*u*m,y=h*m;rise(x,1,z,x+(R()-.5)*16,y,z,1.5,()=>burst(x,y,z,r*m,o),o.a)}),fn=(t,u,n,h,c)=>after(t,()=>fan(X+rx*u*m,1,Z+rz*u*m,rx,rz,n,h*m,c));
      fn(0,-70,5,62,[GOLD]);fn(0,70,5,62,[GOLD]);sh(.2,-85,120,44,{a:RED,b:GOLD});sh(.2,85,120,44,{a:RED,b:GOLD});sh(1.1,0,150,62,{a:GOLD,kind:'willow',gl:1});
      after(3.3,()=>rise(X,1,Z,X,125*m,Z,1.4,()=>word(X,125*m,Z,190*m),WHT));
      fn(8.2,-105,5,55,[TEAL,WHT]);fn(8.5,-35,5,55,[TEAL,WHT]);fn(8.8,35,5,55,[TEAL,WHT]);fn(9.1,105,5,55,[TEAL,WHT]);
      sh(8.6,-95,130,46,{a:BLUE,b:PINK,kind:'ring'});sh(9.3,95,130,46,{a:VIO,b:TEAL,kind:'ring'});sh(10.2,0,165,60,{a:GRN,b:GOLD,kind:'crackle'});sh(11.1,-60,115,50,{a:GOLD,kind:'palm'});sh(11.1,60,115,50,{a:GOLD,kind:'palm'});sh(12,0,140,52,{a:PINK,b:WHT,kind:'strobe'});
      for(let i=0;i<5;i++)fn(13.6,(i-2)*55,5,70,[GOLD,RED]);
      for(let i=0;i<7;i++)sh(13.8+i*.2,((i*3)%7-3)*48,105+(i%3)*32,46,{a:PAL[i%7],b:WHT,kind:i%3===1?'crackle':'',n:150});
      sh(15.5,-80,140,64,{a:GOLD,kind:'willow',gl:1,n:110});sh(15.5,80,140,64,{a:GOLD,kind:'willow',n:110});sh(15.9,0,185,82,{a:GOLD,kind:'willow',gl:1,n:170})}};
  const CD={'fw-rocket':2.5,'fw-golden':5,'fw-newyear':20};
  const play=(k,p,a)=>{if(PACK[k])PACK[k](p,a)};
  // the player's own: set by the store (blender/real_store.js) to a pack they own
  let mine='',ready=0;const btn=document.createElement('button');btn.id='fwb';btn.type='button';btn.innerHTML='<kbd>Q</kbd>Light it';btn.hidden=true;document.body.append(btn);
  const light=()=>{if(!mine||!walk.on||walk.pause||T<ready)return;ready=T+CD[mine];const p=hero.position,a=look.yaw+Math.PI;play(mine,p,a);btn.classList.add('off');after(CD[mine],()=>btn.classList.remove('off'));if(self.NETTX)NETTX({t:'fire',k:mine,x:Math.round(p.x),y:Math.round(p.y),z:Math.round(p.z),a:+Math.atan2(Math.sin(a),Math.cos(a)).toFixed(2)})};
  btn.addEventListener('click',e=>{e.currentTarget.blur();light()});
  addEventListener('keydown',e=>{if(e.code==='KeyQ'&&!e.repeat&&!/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))light()});
  // New Year in India: minutes since midnight on 1 January (negative before), from a clock in milliseconds
  const since=ms=>{const d=new Date(ms+198e5),y=d.getUTCFullYear()+(d.getUTCMonth()>5?1:0);return(ms-(Date.UTC(y,0,1)-198e5))/6e4};
  let amb=8,show=0,hello=false,chk=0,sn=since(Date.now());
  const tick=dt=>{T+=dt;uC.value=T;for(let i=0;i<Qd.length;i++)if(Qd[i][0]<=T){const f=Qd[i][1];Qd.splice(i--,1);f()}
    for(const p of pools)p.up();G.visible=T<last;for(let i=ref.length-1;i>=0;i--)if(T-ref[i].t>ref[i].l)ref.splice(i,1);rm.visible=ref.length>0;
    // take back what was added last time, unless the time of day has set a new value since
    {const A=U.uAmb.value;if(FL.r||FL.g||FL.b){if(Math.abs(A.r-FA.r)+Math.abs(A.g-FA.g)+Math.abs(A.b-FA.b)<1e-5)A.sub(FL)}FL.setRGB(0,0,0);for(let i=fl.length-1;i>=0;i--){const f=fl[i],q=(T-f.t)/f.l;if(q>1){fl.splice(i,1);continue}const w=Math.min(1,q*14)*Math.pow(1-q,2)*f.w*.5*U.uNight.value;FL.r+=(f.c.r*.6+.12)*w;FL.g+=(f.c.g*.6+.12)*w;FL.b+=(f.c.b*.6+.12)*w}A.add(FL);FA.copy(A)}
    if(rm.visible){for(let i=0;i<RN;i++){const r=ref[i],f=r?Math.pow(1-(T-r.t)/r.l,1.6)*Math.min(1,U.uNight.value+.1)*1.1:0;if(r)rL.setXYZW(i,r.x,r.y,r.z,r.w);rC.setXYZ(i,r?r.c.r*f:0,r?r.c.g*f:0,r?r.c.b*f:0)}rL.needsUpdate=rC.needsUpdate=true}
    if(!walk.on)return;
    if((chk-=dt)<0){chk=1;sn=since(Date.now());FW.night(sn>=0&&sn<5?'ny':'',!!(sn>=0&&sn<5));if(sn>=0&&sn<5&&!hello){hello=true;toast('Happy New Year '+new Date(Date.now()+198e5).getUTCFullYear()+'!')}}
    if(sn>=0&&sn<5){if((show-=dt)<0){show=20;play('fw-newyear',hero.position,look.yaw+Math.PI)}}
    else if(sn>-8640&&sn<4320&&U.uNight.value>.7&&(amb-=dt)<0){amb=22+R()*26;const x=120+(R()-.5)*420,z=2990+(R()-.5)*300,y=95+R()*70;rise(x,1,z,x,y,z,1.6,()=>burst(x,y,z,36+R()*24,{kind:['','ring','willow','crackle','palm'][R()*5|0]}))}};
  const nights={};
  return{play,light,tick,since,after,own:id=>{mine=PACK[id]?id:'';btn.hidden=!mine},get mine(){return mine},m:G,
    // night while the store shows fireworks, or at New Year, whatever the game's clock says
    night:(k,on)=>{if(!!nights[k]===on)return;nights[k]=on;const n=Object.values(nights).some(Boolean);if(n!==!!self.FWN){self.FWN=n;dayTick(true)}},
    clear:()=>{Qd.length=0;fl.length=0;for(const p of pools)p.off();ref.length=0;last=0;btn.classList.remove('off')}}})();self.FW=FW;
