// ---- fireworks (added by blender/patch_fire.py). Every spark is a point whose whole path the graphics chip works out from where and
// when it started (drag and gravity, exact), so a burst costs one small upload and then nothing on the processor.
// FW.play(pack, from, a): pack is a store id (fw-rocket, fw-golden, fw-newyear), from where, a the way it goes. FW.light() is the player's own (Q).
// Free for everyone: the odd burst over the bay on nights from 26 Dec to 3 Jan, and the full show for five minutes from midnight in India on 1 January.
const FW=(()=>{const N=LITE?6000:16000,A={aO:3,aV:3,aCol:3,aP:4},g=new THREE.BufferGeometry(),at={};
  for(const k in A){at[k]=new THREE.BufferAttribute(new Float32Array(N*A[k]),A[k]).setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,at[k])}
  g.setAttribute('position',at.aO);for(let i=0;i<N;i++)at.aP.array[i*4]=-1e4;
  const uC={value:0},GR=9.8,m=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:{...U,uC},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:`attribute vec3 aO,aV,aCol;attribute vec4 aP;uniform float uC,uPR;varying vec3 vC;void main(){float t=uC-aP.x,k=aP.w,s=abs(aP.z);gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;vC=vec3(0.);if(t<0.||t>aP.y)return;
      float e=(1.-exp(-k*t))/k,f=1.-t/aP.y;vec3 p=aO+aV*e;p.y-=9.8/k*(t-e);vec4 q=viewMatrix*vec4(p,1.);float d=max(1.,-q.z),px=s*uPR*700./d;
      if(aP.z<0.)f*=.25+1.5*step(.55,fract(sin(dot(aV.xy,vec2(12.9,78.2))+floor(uC*14.))*43758.5));
      gl_Position=projectionMatrix*q;gl_PointSize=clamp(px,2.2*uPR,72.*uPR);vC=aCol*f*sqrt(f)*min(1.,.45+px/(4.*uPR))*exp(-d/5200.);}`,
    fragmentShader:`varying vec3 vC;void main(){float r=length(gl_PointCoord-.5)*2.,a=max(0.,1.-r);gl_FragColor=vec4(vC*(a*a*2.2+3.*pow(a,6.)),1.);}`}));
  m.frustumCulled=false;m.renderOrder=4;m.userData.noCast=true;m.visible=false;scene.add(m);
  // each burst's long broken reflection on the sea, like the necklace's
  const RN=8,ref=[],rg=new THREE.InstancedBufferGeometry(),rq=new THREE.PlaneGeometry(1,1,1,12);rg.index=rq.index;rg.setAttribute('position',rq.attributes.position);
  const rL=new THREE.InstancedBufferAttribute(new Float32Array(RN*4),4),rC=new THREE.InstancedBufferAttribute(new Float32Array(RN*3),3);rg.setAttribute('aL',rL);rg.setAttribute('aCol',rC);rg.instanceCount=RN;
  const rm=new THREE.Mesh(rg,new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,
    vertexShader:`attribute vec4 aL;attribute vec3 aCol;uniform float uTide;varying vec2 vQ;varying vec3 vW,vC;void main(){vec2 d=cameraPosition.xz-aL.xz;float D=max(length(d),1.),h=max(1.5,cameraPosition.y);d/=D;float s0=D*h/(h+aL.y),y=position.y+.5,s=mix(s0*.45,min(D,s0*2.6+20.),y*y);vec2 c=cameraPosition.xz-d*s+vec2(-d.y,d.x)*position.x*aL.w*2.*s/D;
      vQ=position.xy*2.;vW=vec3(c.x,.36+uTide,c.y);vC=aCol;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
    fragmentShader:`uniform sampler2D uTex,uTex2;uniform vec4 uB,uB2;uniform float uT;varying vec2 vQ;varying vec3 vW,vC;${NOISE}//LND
void main(){if(lnd(vW.xz)>.6)discard;float a=pow(max(0.,1.-vQ.x*vQ.x),2.)*pow(max(0.,1.-vQ.y*vQ.y),1.4),r=smoothstep(.42,.75,vn(vec2(vW.x*.22+uT*.4,vW.z*.6-uT*.5))*.6+vn(vW.xz*vec2(.9,.35)+uT*.6)*.4);gl_FragColor=vec4(vC*a*(.04+r*.8),1.);}`}));
  rm.frustumCulled=false;rm.renderOrder=3;rm.userData.noCast=true;rm.visible=false;scene.add(rm);
  // paper lanterns drifting up over the bay at night
  const LN=LITE?28:60,lp=new Float32Array(LN*3);for(let i=0;i<LN;i++){lp[i*3]=-520+Math.random()*760;lp[i*3+1]=Math.random()*190;lp[i*3+2]=2750+Math.random()*1500}
  const lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.BufferAttribute(lp,3));
  const lm=new THREE.Points(lg,new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:`uniform float uT,uPR,uNight;varying float vA;void main(){float y=mod(position.y+uT*.7,190.),s=position.x;vec3 p=vec3(position.x+sin(uT*.05+s)*18.+y*.25,y+8.,position.z+cos(uT*.04+s*1.7)*18.);vec4 q=viewMatrix*vec4(p,1.);float d=-q.z;vA=smoothstep(.55,.9,uNight)*smoothstep(0.,14.,y)*(1.-smoothstep(150.,190.,y))*(.75+.25*sin(uT*3.+s*9.));gl_Position=projectionMatrix*q;gl_PointSize=vA<.01?0.:clamp(2.6*uPR*700./d,2.2*uPR,40.*uPR);}`,
    fragmentShader:`varying float vA;void main(){vec2 q=(gl_PointCoord-.5)*2.;q.x*=1.35;float r=dot(q,q);gl_FragColor=vec4(vec3(1.,.42,.10)*vA*(smoothstep(.34,.22,r)*.9*(1.1-q.y*-.5)+.22*max(0.,1.-r)),1.);}`}));
  lm.frustumCulled=false;lm.userData.noCast=true;scene.add(lm);

  let T=1,head=0,last=0,lo=1e9,hi=-1;const Qd=[],after=(s,f)=>Qd.push([T+s,f]),R=Math.random,c=new THREE.Color();
  const put=(x,y,z,vx,vy,vz,col,b,t0,life,size,k)=>{const i=head;head=(head+1)%N;lo=Math.min(lo,i);hi=Math.max(hi,i);at.aO.setXYZ(i,x,y,z);at.aV.setXYZ(i,vx,vy,vz);at.aCol.setXYZ(i,col.r*b,col.g*b,col.b*b);at.aP.setXYZW(i,T+t0,life,size,k);last=Math.max(last,T+t0+life)};
  const star=(x,y,z,vx,vy,vz,col,o)=>{for(let q=0;q<o.tr;q++)put(x,y,z,vx,vy,vz,col,o.b*(1-q/o.tr*.85),q*o.lag,o.life*(.8+R()*.2)-q*o.lag,(o.gl?-1:1)*o.s*(1-q/o.tr*.5),o.k)};
  // sound arrives when it would, and softer from further off
  let AC=null,NZ=null;const boom=(d,big)=>{if(d>2600)return;setTimeout(()=>{try{if(!AC){AC=new(window.AudioContext||window.webkitAudioContext)();NZ=AC.createBuffer(1,AC.sampleRate*1.6,AC.sampleRate);const D=NZ.getChannelData(0);for(let i=0;i<D.length;i++)D[i]=(R()*2-1)*Math.exp(-i/AC.sampleRate*4)}
    if(AC.state==='suspended')AC.resume();const t=AC.currentTime,s=AC.createBufferSource(),f=AC.createBiquadFilter(),G=AC.createGain();s.buffer=NZ;f.type='lowpass';f.frequency.value=Math.max(160,1500*Math.exp(-d/420));G.gain.value=Math.min(.55,70/(d+60))*(big?1:.7);s.connect(f);f.connect(G);G.connect(AC.destination);s.start(t)}catch(_){}},d/343*1000)};
  const C=h=>new THREE.Color(h).convertSRGBToLinear(),RED=C(0xff3b30),GOLD=C(0xffb43a),PINK=C(0xff4fa0),TEAL=C(0x35e0d0),BLUE=C(0x4f8dff),GRN=C(0x62f06a),WHT=C(0xfff0d8),PAL=[RED,GOLD,PINK,TEAL,BLUE,GRN];
  // one shell: a ball, a ring or a weeping willow of stars around x,y,z
  const burst=(x,y,z,rad,o={})=>{const wil=o.kind==='willow',k=wil?.95:1.25,n=Math.round((o.n||(wil?110:180))*(LITE?.55:1)),a=o.a||PAL[R()*6|0],b=o.b||a,v=rad*k,O={tr:LITE?3:wil?8:5,lag:wil?.09:.04,life:wil?4.6:2.5,s:o.s||rad*.034,b:wil?3.4:5,k,gl:o.gl};
    const e=R()*6.28,ti=R()*1.2-.6;
    for(let i=0;i<n;i++){let u=1-2*(i+.5)/n,ph=i*2.39996,r=Math.sqrt(1-u*u),X=r*Math.cos(ph),Y=u,Z=r*Math.sin(ph),sp=v*(.94+R()*.1),col=a;
      if(o.kind==='ring'){const q=i/n*6.283;X=Math.cos(q);Z=Math.sin(q);Y=X*ti;const w=Z;Z=w*Math.cos(e)-X*Math.sin(e);X=X*Math.cos(e)+w*Math.sin(e)}
      else if(!wil&&i%3===0){sp*=.52;col=b}else if(wil)sp*=.55+R()*.5;star(x,y,z,X*sp,Y*sp,Z*sp,col,O)}
    put(x,y,z,0,0,0,WHT,7,0,.3,rad*.9,1);if(ref.length>=RN)ref.shift();ref.push({x,y,z,c:a,t:T,l:O.life,w:rad});
    boom(cam.position.distanceTo(c3.set(x,y,z)),rad>40)};
  const c3=new THREE.Vector3();
  // the range to upload grows until a frame is really drawn, so nothing is lost when steps run without one
  m.onAfterRender=()=>{lo=1e9;hi=-1};
  // the rocket on its way up: solved so it gets there after s seconds
  const rise=(x0,y0,z0,x,y,z,s,f)=>{const k=.35,e=(1-Math.exp(-k*s))/k,vx=(x-x0)/e,vz=(z-z0)/e,vy=(y-y0+GR/k*(s-e))/e,n=LITE?8:18;for(let q=0;q<n;q++)put(x0,y0,z0,vx+(R()-.5)*q*.12,vy,vz+(R()-.5)*q*.12,GOLD,2.4*(1-q/n),q*.022,s-q*.022,.9,k);after(s,f)};
  // words written in stars, facing whoever is looking
  const YR=()=>{const d=new Date(Date.now()+198e5);return String(d.getUTCFullYear()+(d.getUTCMonth()>5?1:0))};
  let pts=null;const word=(x,y,z,w)=>{const t=YR();if(!pts||pts.t!==t){const cv=document.createElement('canvas');cv.width=128;cv.height=40;const q=cv.getContext('2d');q.font='700 44px Teko,Impact,sans-serif';q.textAlign='center';q.textBaseline='middle';q.fillText(t,64,23);const D=q.getImageData(0,0,128,40).data;pts=[];pts.t=t;for(let j=0;j<40;j+=2)for(let i=0;i<128;i+=2)if(D[(j*128+i)*4+3]>120)pts.push((i-64)/64,(20-j)/64)}
    const dx=cam.position.x-x,dz=cam.position.z-z,d=Math.hypot(dx,dz)||1,rx=dz/d,rz=-dx/d,k=2.4,o={tr:LITE?1:2,lag:.05,life:4.4,s:w*.022,b:5,k};
    for(let i=0;i<pts.length;i+=2){const u=pts[i]*w*k,v=pts[i+1]*w*k;star(x,y,z,rx*u,v+GR/k*.9,rz*u,i%6?GOLD:WHT,o)}boom(d,true)};
  const PACK={
    'fw-rocket':(p,a)=>{const s=Math.sin(a),q=Math.cos(a),j=(R()-.5)*14,x=p.x+s*110+q*j,z=p.z+q*110-s*j,y=p.y+38,i=R()*6|0;rise(p.x+s*9,p.y+.4,p.z+q*9,x,y,z,1.25,()=>{burst(x,y,z,22,{a:PAL[i],b:PAL[(i+2)%6],n:170});burst(x,y,z,28,{a:WHT,kind:'ring',n:50})})},
    'fw-golden':(p,a)=>{const s=Math.sin(a),q=Math.cos(a);[0,-1,1].forEach((j,i)=>after(i*.75,()=>{const x=p.x+s*110+q*j*38,z=p.z+q*110-s*j*38,y=p.y+(j?42:52);rise(p.x+s*9+q*j,p.y+.4,p.z+q*9-s*j,x,y,z,1.4,()=>burst(x,y,z,30,{a:GOLD,kind:'willow',gl:i===0,n:120}))}))},
    'fw-newyear':(p,a)=>{let X=140,Z=2960;if(Math.hypot(p.x-X,p.z-Z)>1500||Math.hypot(p.x-X,p.z-Z)<180){X=p.x+Math.sin(a)*360;Z=p.z+Math.cos(a)*360}const d=Math.hypot(p.x-X,p.z-Z)||1,rx=(Z-p.z)/d,rz=(p.x-X)/d,sh=(t,u,h,r,o)=>after(t,()=>{const x=X+rx*u,z=Z+rz*u;rise(x,1,z,x+(R()-.5)*20,h,z,1.6,()=>burst(x,h,z,r*1.45,o))});
      sh(0,-90,130,48,{a:RED,b:GOLD});sh(.5,90,130,48,{a:TEAL,b:WHT});sh(1.6,0,165,62,{a:GOLD,kind:'willow'});after(3.6,()=>rise(X,1,Z,X,140,Z,1.6,()=>word(X,140,Z,175)));
      for(let i=0;i<9;i++)sh(6.6+i*.75,((i*83)%9-4)*42,100+R()*70,36+R()*24,{b:PAL[i%6],kind:i%4===3?'ring':''});
      for(let i=0;i<9;i++)sh(14.4+i*.22,(i-4)*48,115+(i%3)*32,i%2?44:58,i%2?{a:PAL[i%6],b:WHT}:{a:GOLD,kind:'willow',gl:1,n:70})}};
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
    if(hi>=0){for(const k in at){const b=at[k];b.updateRange.offset=lo*A[k];b.updateRange.count=(hi-lo+1)*A[k];b.needsUpdate=true}}
    m.visible=T<last;for(let i=ref.length-1;i>=0;i--)if(T-ref[i].t>ref[i].l)ref.splice(i,1);rm.visible=ref.length>0;
    if(rm.visible){for(let i=0;i<RN;i++){const r=ref[i],f=r?Math.pow(1-(T-r.t)/r.l,1.6)*Math.min(1,U.uNight.value+.1)*1.1:0;if(r)rL.setXYZW(i,r.x,r.y,r.z,r.w);rC.setXYZ(i,r?r.c.r*f:0,r?r.c.g*f:0,r?r.c.b*f:0)}rL.needsUpdate=rC.needsUpdate=true}
    lm.visible=U.uNight.value>.5;if(!walk.on)return;
    if((chk-=dt)<0){chk=1;sn=since(Date.now());FW.night(sn>=0&&sn<5?'ny':'',!!(sn>=0&&sn<5));if(sn>=0&&sn<5&&!hello){hello=true;toast('Happy New Year '+new Date(Date.now()+198e5).getUTCFullYear()+'!')}}
    if(sn>=0&&sn<5){if((show-=dt)<0){show=20;play('fw-newyear',hero.position,look.yaw+Math.PI)}}
    else if(sn>-8640&&sn<4320&&U.uNight.value>.7&&(amb-=dt)<0){amb=22+R()*26;const x=120+(R()-.5)*420,z=2990+(R()-.5)*300,y=95+R()*70;rise(x,1,z,x,y,z,1.6,()=>burst(x,y,z,34+R()*22,{b:PAL[R()*6|0],kind:R()<.35?'willow':''}))}};
  const nights={};
  return{play,light,tick,since,after,own:id=>{mine=PACK[id]?id:'';btn.hidden=!mine},get mine(){return mine},m,
    // night while the store shows fireworks, or at New Year, whatever the game's clock says
    night:(k,on)=>{if(!!nights[k]===on)return;nights[k]=on;const n=Object.values(nights).some(Boolean);if(n!==!!self.FWN){self.FWN=n;dayTick(true)}},
    clear:()=>{Qd.length=0;at.aP.array.fill(-1e4);lo=0;hi=N-1;ref.length=0;last=0;btn.classList.remove('off')}}})();self.FW=FW;
