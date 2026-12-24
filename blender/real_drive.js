// ---- driving (blender/real_drive.js): walk up to any car and press G (or F, or tap the prompt) to get in, the same to get out.
// Arcade handling (grip, a little slide, handbrake drifts), a chase camera, engine and horn, and other players see you drive.
// Crashes do damage: the panels on the side you hit dent in, glass cracks then breaks, paint scrapes, sparks fly; a hurt car smokes,
// steers off line and loses power; past that it catches fire, then blows up and is left a burnt shell.
// Cars ride on four wheels over low kerbs and push through the bushes on the divider; benches, seats, walls, tall barriers and the sea stop them.
// People the car hits go down and get hurt (through the fighting code), and carts, tea stalls, scooters and bins get knocked flying.
// On foot you can't walk through people or player cars.
// Any car model can be driven: the traffic types are registered here, and other code can add its own with DRIVE.model(key,{geo,mat,size,...})
// and leave one by the road with DRIVE.park(key,{x,z,a,col}) (or DRIVE.spawn(key,col) beside you). Your car, its damage included, goes over
// the network in spare bytes of the packet (bit 2 of byte 1, bytes 36-47), so the room server needs no change.
const DRIVE=(()=>{
  const NAMES=['car','taxi','bus','sedan','SUV','coupe','car'],
        // top speed (m/s) and pull for each traffic type
        HD=[[31,8.5],[31,8.5],[19,3.6],[37,9.5],[34,8.5],[47,12.5],[45,11.5]];
  const MODELS={},byId={},hash=k=>{let h=7;for(let i=0;i<k.length;i++)h=(h*31+k.charCodeAt(i))%240;return 16+h};
  const model=(key,o)=>{const M={key,geo:o.geo,mat:o.mat,size:o.size||[1.8,.8,4.5],top:o.top||38,acc:o.acc||9,name:o.name||'car',tint:o.tint!==false,y:o.y||0,id:o.id!=null?o.id:hash(key)};MODELS[key]=M;byId[M.id]=M;return M};
  // the shop's own cars (blender/patch_cars.py), when they are in the page: drivable like the rest, same shader so they dent the same
  let luxDone=false;const lux=()=>{if(luxDone||typeof LUX==='undefined'||!LUX.D||!LUX.geo||!LUX.mat||!PROPS.Car)return;luxDone=true;
    for(const k of Object.keys(LUX.D)){if(MODELS[k])continue;const d=LUX.D[k];try{const M=model(k,{geo:LUX.geo(k,false),mat:LUX.mat(vehMat('Car')),size:[(d.W||.9)*2+.2,.8,d.L||4.6],top:/wagon|suv|g6|g-/i.test(k+(d.name||''))?40:47,acc:12,name:d.name||'car'});M.lux=k}catch(_){}}};
  // the showroom car a model is, if it is one (the traffic list registers them again by the same name)
  const LK=M=>M.lux||(typeof LUX!=='undefined'&&LUX.D&&LUX.D[M.key]?(M.lux=M.key):null);
  const base=()=>{lux();if(MODELS.Car||!PROPS.Car)return;VK.forEach((n,i)=>{if(PROPS[n])model(n,{geo:PROPS[n],mat:vehMat(n),size:SZ[i],top:HD[i][0],acc:HD[i][1],name:NAMES[i],tint:i!==1&&i!==2,id:i})})};
  // the model's real extent (the size list is the far-away box): length, width, roof
  const ext=M=>{if(M.bx)return M.bx;const g=M.geo;if(!g.boundingBox&&g.computeBoundingBox)g.computeBoundingBox();const b=g.boundingBox;
    return M.bx=b?{hl:(b.max.z-b.min.z)/2,hw:(b.max.x-b.min.x)/2,cz:(b.max.z+b.min.z)/2,cx:(b.max.x+b.min.x)/2,top:b.max.y}:{hl:M.size[2]/2,hw:M.size[0]/2,cz:0,cx:0,top:1.4}};
  let me=null,lastDist=7,tipShown=false,fireTip=false,hornT=0,hb=false,HIT=null;const parked=[],remote=[],RREC=new Set();let remoteLast=[];
  // ---- drawing: undamaged cars share one small instanced mesh per model; a damaged car gets its own copy to dent
  const pool=new Map(),OWNED=new Set(),o3=new THREE.Object3D(),cl=new THREE.Color(),CAP=12;
  const inst=M=>{let q=pool.get(M.key);if(!q){const m=new THREE.InstancedMesh(M.geo,M.mat,CAP);for(let j=0;j<CAP;j++)m.setColorAt(j,cl.set(0xffffff));m.count=0;m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(m);contact(m,M.size[0]*1.42,M.size[2]*1.14,.8,.05);q={m,n:0};pool.set(M.key,q)}return q};
  const pose=c=>{o3.position.set(c.x,c.y+c.M.y,c.z);o3.rotation.set(c.pitch||0,c.a,c.roll||0,'YXZ');o3.scale.set(1,1,1);o3.updateMatrix();return o3.matrix};
  const put=c=>{if((c.x-cam.position.x)**2+(c.z-cam.position.z)**2>700*700)return;const k=c.M.tint?c.col:0xffffff;
    if(c.own){const m=c.own.m;m.setMatrixAt(0,pose(c));m.setColorAt(0,cl.set(k));m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true;m.visible=true;c.own.on=true;return}
    const q=inst(c.M);if(q.n>=CAP)return;q.m.setMatrixAt(q.n,pose(c));q.m.setColorAt(q.n,cl.set(k));q.n++};
  // keep: draw again in the same frame (after you moved), with the other players' cars from the last draw
  const draw=keep=>{for(const q of pool.values())q.n=0;for(const O of OWNED)O.on=false;for(const c of parked)put(c);if(me)put(me);for(const c of keep?remoteLast:remote)put(c);
    if(!keep){remoteLast=remote.slice();remote.length=0}
    for(const q of pool.values()){q.m.count=q.n;q.m.instanceMatrix.needsUpdate=true;if(q.m.instanceColor)q.m.instanceColor.needsUpdate=true}for(const O of OWNED)if(!O.on)O.m.visible=false};
  // ---- damage looks: the car's own material gets scrapes, cracked and broken glass and soot, side by side with the dents
  const DMG=`{float zf=smoothstep(uHL.y*.25,uHL.y*.95,vL.z-uHL.z),zr=smoothstep(uHL.y*.25,uHL.y*.95,uHL.z-vL.z),zl=smoothstep(uHL.x*.2,uHL.x*.9,vL.x),zq=smoothstep(uHL.x*.2,uHL.x*.9,-vL.x);
    float k=max(max(zf*uZ.x,zr*uZ.y),max(zl*uZ.z,zq*uZ.w))/3.,n1=vn(vL.xz*7.+vL.y*4.),n2=vn(vL.xy*19.+vL.z*5.+11.);
    float sc=step(1.-k*.85,n1*.55+n2*.45)*pt;c=mix(c,LIN(vec3(.46,.46,.48))*(.45+.6*n2),sc*.9);c*=1.-k*.3*n1*(1.-gs);
    float cr=gs*step(.3,k)*(1.-smoothstep(.0,.05,abs(n2-.5)))+gs*step(.3,k)*(1.-smoothstep(.0,.04,abs(n1-.5)));c=mix(c,vec3(.8,.82,.85),clamp(cr,0.,1.)*.75);
    c=mix(c,vec3(.008,.009,.012),gs*step(.78,k));
    c=mix(c,LIN(vec3(.035,.032,.03))*(.5+.9*n1),uB);c+=vec3(1.,.28,.04)*uB*step(.985,n2)*(.5+.5*sin(uT*9.+n1*20.))*step(uB,.999);}`;
  const dmgMat=M=>{const b=M.mat;if(!b||!b.isShaderMaterial||b.fragmentShader.indexOf('gl_FragColor=vec4(c,1.);')<0||b.vertexShader.indexOf('vH=position.y;')<0)return b;const E=ext(M);
    return new THREE.ShaderMaterial({uniforms:{...b.uniforms,uZ:{value:new THREE.Vector4()},uB:{value:0},uHL:{value:new THREE.Vector3(E.hw,E.hl,E.cz)}},side:b.side,
      vertexShader:b.vertexShader.replace('varying vec3 vW,vN,vC;','varying vec3 vW,vN,vC,vL;').replace('vH=position.y;','vH=position.y;vL=position;'),
      fragmentShader:b.fragmentShader.replace('varying vec3 vW,vN,vC;','varying vec3 vW,vN,vC,vL;uniform vec4 uZ;uniform float uB;uniform vec3 uHL;').replace('gl_FragColor=vec4(c,1.);',DMG+'gl_FragColor=vec4(c,1.);')})};
  const own=c=>{if(c.own)return c.own;const M=c.M,g=(c===me&&LK(M)&&LUX.hi&&LUX.hi(LK(M))||M.geo).clone(),mat=dmgMat(M),m=new THREE.InstancedMesh(g,mat,1);m.count=1;m.frustumCulled=false;m.setColorAt(0,cl.set(0xffffff));m.visible=false;scene.add(m);
    const sh=contact(m,M.size[0]*1.42,M.size[2]*1.14,.8,.05);c.own={m,g,o:g.attributes.position.array.slice(),mat,sh,base:mat===M.mat,on:false};OWNED.add(c.own);return c.own};
  const unown=c=>{const O=c&&c.own;if(!O)return;scene.remove(O.m);if(O.sh)scene.remove(O.sh);O.g.dispose();if(!O.base&&O.mat.dispose)O.mat.dispose();OWNED.delete(O);c.own=null};
  const fr=v=>v-Math.floor(v);
  // dents from the four zone levels (0-3 each): the same numbers give the same shape on every screen
  const dent=c=>{const O=own(c),P=O.g.attributes.position,a=P.array,o=O.o,E=ext(c.M),Z=c.zl,B=c.burn||0;
    for(let i=0;i<a.length;i+=3){let x=o[i],y=o[i+1],z=o[i+2];const lx=(x-E.cx)/E.hw,lz=(z-E.cz)/E.hl,h=fr(Math.sin(x*12.9898+y*78.233+z*37.719)*43758.5453),n=.5+.5*h,hy=Math.max(0,Math.min(1,y/E.top));
      if(Z[0]&&lz>.3){const w=(lz-.3)/.7;z-=w*w*Z[0]*.075*n*E.hl;y+=w*Z[0]*.04*(h-.3)*hy;x*=1-w*Z[0]*.025}
      if(Z[1]&&lz<-.3){const w=(-lz-.3)/.7;z+=w*w*Z[1]*.065*n*E.hl;y+=w*Z[1]*.03*(h-.4)*hy}
      if(Z[2]&&lx>.25){const w=(lx-.25)/.75*(1-Math.min(.8,Math.abs(lz)*.5));x-=w*Z[2]*.075*n*(.35+hy)}
      if(Z[3]&&lx<-.25){const w=(-lx-.25)/.75*(1-Math.min(.8,Math.abs(lz)*.5));x+=w*Z[3]*.075*n*(.35+hy)}
      if(B&&hy>.62)y-=(hy-.62)*.32*B*n;a[i]=x;a[i+1]=y;a[i+2]=z}
    P.needsUpdate=true;if(O.g.computeVertexNormals)O.g.computeVertexNormals();if(O.mat.uniforms&&O.mat.uniforms.uZ){O.mat.uniforms.uZ.value.set(Z[0],Z[1],Z[2],Z[3]);O.mat.uniforms.uB.value=B}c.zk=Z.join()+B};
  // ---- smoke, fire, sparks, leaves: one small pool of soft dots for every car
  const NP=320,PP=new Float32Array(NP*3),PC=new Float32Array(NP*4),PS=new Float32Array(NP),PT=[];let pts=null;
  for(let i=0;i<NP;i++)PT.push({l:0});
  const fxInit=()=>{if(pts)return;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(PP,3));g.setAttribute('aC',new THREE.BufferAttribute(PC,4));g.setAttribute('aS',new THREE.BufferAttribute(PS,1));
    pts=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:{uPx:{value:500}},transparent:true,depthWrite:false,
      vertexShader:`attribute vec4 aC;attribute float aS;uniform float uPx;varying vec4 vC;void main(){vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=min(256.,aS*uPx/max(.5,-m.z));vC=aC;}`,
      fragmentShader:`varying vec4 vC;void main(){vec2 q=gl_PointCoord*2.-1.;float d=dot(q,q);if(d>1.)discard;gl_FragColor=vec4(vC.rgb,vC.a*(1.-d)*(1.-d));}`}));
    pts.frustumCulled=false;pts.userData.noCast=true;pts.renderOrder=3;scene.add(pts)};
  let pN=0;const emit=(t,x,y,z,vx,vy,vz,life,s)=>{fxInit();const p=PT[pN];pN=(pN+1)%NP;Object.assign(p,{t,x,y,z,vx,vy,vz,l:life,L:life,s})};
  const fxStep=dt=>{if(!pts)return;let any=false;for(let i=0;i<NP;i++){const p=PT[i];if(p.l<=0){PS[i]=0;continue}any=true;p.l-=dt;const u=1-p.l/p.L,j=i*4;
      if(p.t===2){p.vy-=12*dt}else if(p.t===3){p.vy-=4*dt;p.vx*=.97;p.vz*=.97}else{p.vy+=(p.t===1?2.2:.9)*dt;p.vx*=.985;p.vz*=.985}
      p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;PP[i*3]=p.x;PP[i*3+1]=p.y;PP[i*3+2]=p.z;
      if(p.t===0){const g=p.s<0?.07:.55;PC[j]=PC[j+1]=PC[j+2]=g*(1-u*.3);PC[j+3]=(1-u)*.42*Math.min(1,u*6);PS[i]=(.8+u*3.2)*Math.abs(p.s)}
      else if(p.t===1){PC[j]=2.2;PC[j+1]=.9-u*.6;PC[j+2]=.15;PC[j+3]=(1-u)*.9;PS[i]=(1.2-u*.6)*p.s}
      else if(p.t===2){PC[j]=2.6;PC[j+1]=1.6-u;PC[j+2]=.5;PC[j+3]=1-u;PS[i]=.09}
      else if(p.s===2){PC[j]=.35;PC[j+1]=.24;PC[j+2]=.14;PC[j+3]=1-u;PS[i]=.13}else{PC[j]=.16;PC[j+1]=.3;PC[j+2]=.1;PC[j+3]=1-u;PS[i]=.16}}
    pts.visible=any;if(any){const g=pts.geometry;g.attributes.position.needsUpdate=g.attributes.aC.needsUpdate=g.attributes.aS.needsUpdate=true;pts.material.uniforms.uPx.value=innerHeight*.5/Math.tan((cam.fov||55)*Math.PI/360)}};
  const W=(c,lx,ly,lz)=>{const fx=Math.sin(c.a),fz=Math.cos(c.a);return[c.x+fz*lx+fx*lz,c.y+ly,c.z-fx*lx+fz*lz]};
  const sparks=(x,y,z,n,vx=0,vz=0)=>{for(let i=0;i<n;i++)emit(2,x,y,z,vx*.3+(Math.random()-.5)*7,2+Math.random()*4,vz*.3+(Math.random()-.5)*7,.25+Math.random()*.35,1)};
  // smoke from under the bonnet as the car gets hurt, fire and black smoke near the end, a burnt shell smoulders
  const smoke=(c,dt)=>{const h=c.hp/1000;if(h>.62&&!c.dead)return;const E=ext(c.M),[x,y,z]=W(c,0,E.top*.75,E.hl*.62),q=c.burn?Math.max(0,1-(c.bT||0)/40):1;
    const r=(c.dead?14*q:h<.15?40:(.62-h)*22)*dt;let n=Math.floor(r)+(Math.random()<r%1?1:0);while(n--)emit(0,x+(Math.random()-.5)*.8,y,z+(Math.random()-.5)*.8,(Math.random()-.5)*.6,1+Math.random(),(Math.random()-.5)*.6,2.2+Math.random()*1.5,h<.3||c.dead?-1.3:1);
    if((h<.15&&!c.burn)||c.dead&&q>.5){let f=Math.floor(40*dt*(c.dead?q:1))+1;while(f--){const[a,b,d]=W(c,(Math.random()-.5)*E.hw*1.4,E.top*(.5+Math.random()*.4),E.hl*(.2+Math.random()*.6)*(c.dead?Math.random()*2-1:1));emit(1,a,b,d,(Math.random()-.5)*.8,1.5+Math.random()*1.5,(Math.random()-.5)*.8,.5+Math.random()*.4,c.dead?1.6:1.1)}}};
  // ---- the ground under each wheel: the road, or a low kerb it rides up onto; nothing over the sea
  const wheelY=(x,z)=>{if(!world.isLand(x,z))return -3;const h=hgt(x,z)+.5,g=world.objTop(x,z,.05);return g>h&&g<h+.36?g:h};
  // ---- carts, tea stalls, scooters and bins get knocked flying by a car going faster than a crawl; benches and walls don't move
  const KD={Cart:[.6,1,1.3],Tea:[.95,.5,1.1],Scooter:[.35,.95,1],Bin:[.32,.32,.95]},KN=[];let KG=null;
  const kgrid=()=>{if(KG)return KG;const I=self.MDIT;if(!I)return null;KG=new Map();const add=(t,k)=>{t.k=t.k||k;if(t.ox==null){t.ox=t.x;t.oz=t.z;t.oy=t.y}const S=new Set();for(const u of[-1.3,1.3])for(const v of[-1.3,1.3])S.add(Math.floor((t.x+u)/10)+','+Math.floor((t.z+v)/10));for(const g of S)(KG.get(g)||KG.set(g,[]).get(g)).push(t)};
    for(const k in KD)(I[k]||[]).forEach(t=>add(t,k));(self.MDCARTS||[]).forEach(t=>add(t,'Cart'));return KG};
  const inProp=(t,x,z,m)=>{const d=KD[t.k],s=Math.sin(t.a),c=Math.cos(t.a),X=x-t.ox,Z=z-t.oz,q=t.s||1;return Math.abs(X*c-Z*s)<d[0]*q+m&&Math.abs(X*s+Z*c)<d[1]*q+m};
  const knock=(c,x,z,y)=>{const G=kgrid();if(!G)return false;const A=G.get(Math.floor(x/10)+','+Math.floor(z/10));if(!A)return false;
    for(const t of A){if(!inProp(t,x,z,.15))continue;if(t.kn)return true;const sp=Math.hypot(c.vx,c.vz);if(sp<4.5)return false;
      // off it goes: thrown the way you were going, spinning, tipping over
      const ux=c.vx/sp,uz=c.vz/sp,X=t.x-c.x,Z=t.z-c.z,sd=Math.sign(X*Math.cos(c.a)-Z*Math.sin(c.a))||1,f=sp*(t.k==='Bin'?1.1:.75);
      t.kn=1;t.vx=ux*f+Math.cos(c.a)*sd*sp*.25;t.vz=uz*f-Math.sin(c.a)*sd*sp*.25;t.vy=2+sp*.18;t.w=(Math.random()-.5)*6;t.tp=(Math.random()<.5?-1:1)*(1.25+Math.random()*.3);t.tx=Math.random()<.5?1:0;t.rx=t.rz=0;KN.push(t);
      c.vx*=t.k==='Bin'?.97:.86;c.vz*=t.k==='Bin'?.97:.86;hurt(c,sp*.45,0,ext(c.M).hl);noise(.22,Math.min(.3,sp*.015),1500);for(let i=0;i<10;i++)emit(3,t.x,t.y+.6,t.z,t.vx*.5+(Math.random()-.5)*4,2+Math.random()*3,t.vz*.5+(Math.random()-.5)*4,.9,2);return true}return false};
  const props=dt=>{if(!KN.length)return;for(let i=KN.length-1;i>=0;i--){const t=KN[i],gy=(world.isLand(t.x,t.z)?hgt(t.x,t.z)+.53:-2);t.x+=t.vx*dt;t.z+=t.vz*dt;t.a+=t.w*dt;t.vy-=18*dt;t.y+=t.vy*dt;
      const tip=Math.min(1,(t.tt=(t.tt||0)+dt*2.4));if(t.tx)t.rx=t.tp*tip;else t.rz=t.tp*tip;const lift=KD[t.k][0]*Math.sin(Math.abs(t.tp)*tip)*.9;
      if(t.y<gy+lift){t.y=gy+lift;t.vy=Math.abs(t.vy)>3?-t.vy*.25:0;const fr=Math.exp(-dt*3.2);t.vx*=fr;t.vz*=fr;t.w*=fr}
      if(Math.hypot(t.vx,t.vz)<.05&&tip>=1&&Math.abs(t.vy)<.1)KN.splice(i,1)}self.MDLODF=1};
  // ---- people: someone the car hits goes down (the fighting code plays the fall and keeps their health), other players too
  const npc=c=>{if(typeof MOVES==='undefined'||!MOVES.strike)return;const sp=Math.hypot(c.vx,c.vz);if(sp<3)return;const E=ext(c.M),fx=Math.sin(c.a),fz=Math.cos(c.a),now=performance.now();
    const inCar=(x,z)=>{const X=x-c.x,Z=z-c.z,lf=X*fx+Z*fz-E.cz,ls=X*fz-Z*fx;return Math.abs(lf)<E.hl+.3&&Math.abs(ls)<E.hw+.3};
    const go=(t,x,z)=>{const o=t.a||t.p;if(o._car&&now-o._car<1400)return;o._car=now;const X=x-c.x,Z=z-c.z,sd=Math.sign(X*fz-Z*fx)||1;let ux=c.vx/sp+fz*sd*.5,uz=c.vz/sp-fx*sd*.5;const ul=Math.hypot(ux,uz);t.d=1;t.dx=ux/ul;t.dz=uz/ul;
      if(t.k===2){const a=t.a;a.hp=Math.min(a.hp==null?100:a.hp,sp>15?1:sp>9?28:50)}
      try{MOVES.strike(t,3)}catch(_){}if(t.k===1&&t.a.ow){t.a.ow.f=Math.min(3.2,.8+sp/6);t.a.ow.dmg=Math.min(100,sp*6);t.a.ow.kind='kick'}
      c.vx*=.95;c.vz*=.95;if(c===me)c.shake=Math.max(c.shake||0,.25)};
    if(typeof mdPeople!=='undefined'&&mdPeople&&mdPeople.G)for(const G of[mdPeople.G,mdPeople.ST])for(const g of G||[]){if(g.gone||!g.A||!g.A[0])continue;const a0=g.A[0];if(Math.abs(a0.x-c.x)>14||Math.abs(a0.z-c.z)>14)continue;
      for(const a of g.A)if(Math.abs(a.y-c.y)<2.2&&inCar(a.x,a.z))go({k:1,a},a.x,a.z)}
    if(typeof crowd!=='undefined'&&crowd&&crowd.Q)for(const a of crowd.Q){if(!(a.w>=0)||a.px==null||a.hu>0&&a.kd)continue;if(Math.abs(a.px-c.x)>8||Math.abs(a.pz-c.z)>8)continue;if(Math.abs(a.py-c.y)<2.2&&inCar(a.px,a.pz))go({k:2,a},a.px,a.pz)}
    if(typeof NET!=='undefined'&&NET&&NET.id&&NET.players)for(const p of NET.players.values()){const q=p.cur;if(!q||!p.av||!p.av.root.visible||q.drv||SOCIAL.blocked(p.id))continue;if(Math.abs(q.y-c.y)<2.2&&inCar(q.x,q.z))go({k:0,p},q.x,q.z)}};
  // the divider's bushes give way; other things taller than a kerb stop the car
  let HG=null;const soft=(x,z,y)=>{const H=self.MDHEDGE;if(!H)return false;if(!HG){HG=new Map();H.forEach(h=>{const S=new Set();for(const u of[-3.5,3.5])for(const v of[-3.5,3.5])S.add(Math.floor((h[0]+u)/20)+','+Math.floor((h[1]+v)/20));for(const k of S)(HG.get(k)||HG.set(k,[]).get(k)).push(h)})}
    const A=HG.get(Math.floor(x/20)+','+Math.floor(z/20));if(!A)return false;for(const[hx,hz,ha,hw]of A){const X=x-hx,Z=z-hz,s=Math.sin(ha),c=Math.cos(ha);if(Math.abs(X*s+Z*c)<3.3&&Math.abs(X*c-Z*s)<hw/2+.45&&world.objTop(x,z,.05)<y+1.8)return true}return false};
  const PTS=[[1,1],[1,-1],[1,0],[-1,1],[-1,-1],[0,1],[0,-1],[.5,1],[.5,-1],[-.5,1],[-.5,-1]],EV=new THREE.Vector3();
  const hit=(c,x,z,a)=>{const E=ext(c.M),fx=Math.sin(a),fz=Math.cos(a),hl=E.hl-.12,hw=E.hw-.08,y=Math.max(hgt(x,z)+.5,c.y-.1);c.brush2=false;
    if(!world.isLand(x,z)){HIT=[1,0];return true}
    for(const[t,s]of PTS){const px=x+fx*(t*hl+E.cz)+fz*s*hw,pz=z+fz*(t*hl+E.cz)-fx*s*hw;if(!world.isLand(px,pz)||world.topAt(px,pz)>y+.55){HIT=[t,s];return true}
      if(world.objTop(px,pz,.05)>y+.38){if(soft(px,pz,y)){c.brush2=true;continue}if(knock(c,px,pz,y)){c.knocked=true;continue}HIT=[t,s];return true}}
    EV.set(0,0,0);const e=edge(x,y,z,EV);if(e[0]!==x||e[2]!==z){HIT=[1,0];return true}return false};
  // ---- other cars as boxes: traffic near you, parked player cars, other players driving
  const others=c=>{const L=[];if(carPts)for(const k of carPts.userData.NR){if(k.dx==null||k.gone)continue;const S=SZ[k.ty],sp=(k.v||0)*(k.g||0);L.push({x:k.x,z:k.z,dx:k.dx,dz:k.dz,hl:S[2]/2,hw:S[0]/2,vx:k.dx*sp,vz:k.dz*sp,k})}
    for(const o of parked)if(o!==c)L.push(box(o));for(const o of remoteLast)L.push(box(o));if(me&&me!==c)L.push(box(me));return L};
  const box=o=>{const E=ext(o.M);return{x:o.x,z:o.z,dx:Math.sin(o.a),dz:Math.cos(o.a),hl:E.hl,hw:E.hw,vx:o.vx||0,vz:o.vz||0,c:o}};
  const inBox=(px,pz,b,m)=>{const X=px-b.x,Z=pz-b.z;return Math.abs(X*b.dx+Z*b.dz)<b.hl+m&&Math.abs(X*b.dz-Z*b.dx)<b.hw+m};
  const overlap=(c,b)=>{const E=ext(c.M),fx=Math.sin(c.a),fz=Math.cos(c.a),hl=E.hl,hw=E.hw;for(const[t,s]of PTS)if(inBox(c.x+fx*t*hl+fz*s*hw,c.z+fz*t*hl-fx*s*hw,b,.05))return true;
    const B={x:c.x,z:c.z,dx:fx,dz:fz,hl,hw};for(const[t,s]of PTS)if(inBox(b.x+b.dx*t*b.hl+b.dz*s*b.hw,b.z+b.dz*t*b.hl-b.dx*s*b.hw,B,.05))return true;return false};
  const local=(c,wx,wz)=>{const fx=Math.sin(c.a),fz=Math.cos(c.a);return[wx*fz-wz*fx,wx*fx+wz*fz]};
  const bumps=c=>{const R=ext(c.M).hl*2;for(const b of others(c)){if((b.x-c.x)**2+(b.z-c.z)**2>(R/2+b.hl+1)**2||!overlap(c,b))continue;
    let nx=c.x-b.x,nz=c.z-b.z;const nl=Math.hypot(nx,nz)||1;nx/=nl;nz/=nl;for(let i=0;i<8&&overlap(c,b);i++){const x=c.x+nx*.12,z=c.z+nz*.12;if(hit(c,x,z,c.a))break;c.x=x;c.z=z}
    const vn=(c.vx-b.vx)*nx+(c.vz-b.vz)*nz;if(vn<0){const mc=c.M.size[0]*c.M.size[2],mb=b.hw*b.hl*4,free=b.c&&b.c!==me&&parked.includes(b.c),kc=free?1.3*mb/(mc+mb):1.3;
      c.vx-=nx*vn*kc;c.vz-=nz*vn*kc;const[lx,lz]=local(c,-nx,-nz);hurt(c,-vn,lx,lz);if(c===me&&vn<-5)crash(-vn);
      if(-vn>4){const E=ext(c.M);sparks(c.x-nx*E.hw,c.y+.5,c.z-nz*E.hw,Math.min(18,-vn*1.2|0),c.vx,c.vz)}
      if(free){const kb=1.3*mc/(mc+mb);b.c.vx=(b.c.vx||0)+nx*vn*kb;b.c.vz=(b.c.vz||0)+nz*vn*kb;const[qx,qz]=local(b.c,nx,nz);hurt(b.c,-vn,qx,qz)}}
    if(b.k){b.k.stop=true;b.k.w=0}}};
  // traffic waits for any player car in its lane (called from the traffic loop)
  const block=(k,x,z,dx,dz,S)=>{if(k.stop)return;const L=parked.concat(remoteLast);if(me)L.push(me);for(const c of L){const X=c.x-x,Z=c.z-z;if(X*X+Z*Z>900)continue;const fx=Math.sin(c.a),fz=Math.cos(c.a),E=ext(c.M);
    for(const t of[-1,0,1]){const px=X+fx*t*E.hl,pz=Z+fz*t*E.hl,lf=px*dx+pz*dz;if(lf>0&&lf<S[2]/2+3.5+(k.v||0)*.55&&Math.abs(px*dz-pz*dx)<S[0]/2+E.hw+.4){k.stop=true;return}}}};
  // ---- damage: a hit's speed takes health; the side it lands on dents in steps
  const hurt=(c,v,lx,lz)=>{if(v<5.5||c.dead)return;const d=(v-5)*(v-5)*.85,E=ext(c.M);c.hp=Math.max(0,c.hp-d);
    const z=Math.abs(lz)/E.hl>=Math.abs(lx)/E.hw*.8?(lz>0?0:1):(lx>0?2:3);c.zd[z]+=d;const L=Math.min(3,Math.floor(c.zd[z]/110));if(L!==c.zl[z])c.zl[z]=L;
    if(c.hp<=0)die(c)};
  const die=c=>{if(c.dead)return;c.dead=1;c.hp=0;c.bT=0;c.boom=1.4};
  const boom=c=>{c.boom=0;c.burn=1;c.zl=c.zl.map(v=>Math.max(v,1));const E=ext(c.M);
    for(let i=0;i<46;i++){const[x,y,z]=W(c,(Math.random()-.5)*E.hw*2,E.top*Math.random(),(Math.random()-.5)*E.hl*2);emit(1,x,y,z,(Math.random()-.5)*9,2+Math.random()*7,(Math.random()-.5)*9,.6+Math.random()*.6,2.6)}
    for(let i=0;i<14;i++){const[x,y,z]=W(c,0,E.top,0);emit(0,x,y,z,(Math.random()-.5)*4,2+Math.random()*3,(Math.random()-.5)*4,4+Math.random()*2,-2.2)}
    sparks(c.x,c.y+1,c.z,30);c.vy=4.5;const d=Math.hypot(c.x-cam.position.x,c.z-cam.position.z);bang(Math.max(0,1-d/150));if(me)me.shake=Math.max(me.shake||0,Math.max(0,1-d/40));
    if(c===me){leave(true);walk.v.set((Math.random()-.5)*6,9,(Math.random()-.5)*6)}};
  // ---- handling: steering eases in and locks less at speed, the back grips hard unless you pull the handbrake; damage costs power and pulls
  const sim=(c,dt,thr,str,hand)=>{const M=c.M,E=ext(M),wb=E.hl*1.25,h=c.dead?0:c.hp/1000,top=M.top*(.45+.55*h),acc=M.acc*(.5+.5*h)*(h<.3&&Math.random()<.04?.2:1);
    let fx=Math.sin(c.a),fz=Math.cos(c.a),vf=c.vx*fx+c.vz*fz;if(c.dead){thr=0;str=0;hand=true}
    str=Math.max(-1,Math.min(1,str+(c.zl[3]-c.zl[2])*.035*Math.min(1,Math.abs(vf)/8)));
    c.st+=(str-c.st)*Math.min(1,dt*(Math.abs(str)>Math.abs(c.st)?4.5:8));const lock=.6/(1+Math.abs(vf)/15);
    c.yr+=(-Math.tan(c.st*lock)*vf/wb*(hand?1.5:1)-c.yr)*Math.min(1,dt*9);c.a+=c.yr*dt;
    fx=Math.sin(c.a);fz=Math.cos(c.a);vf=c.vx*fx+c.vz*fz;let vl=c.vx*fz-c.vz*fx;const v0=vf;
    if(thr>0){if(vf<-.5)vf=Math.min(0,vf+24*thr*dt);else vf+=acc*thr*Math.max(0,1-(Math.max(0,vf)/top)**2)*dt}
    else if(thr<0){if(vf>.5)vf=Math.max(0,vf+24*thr*dt);else vf=Math.max(-top*.3,vf+acc*.55*thr*dt)}
    else{const r=(.9+Math.abs(vf)*.045)*dt;vf=Math.abs(vf)<=r?0:vf-Math.sign(vf)*r}
    if(hand){const r=7*dt;vf=Math.abs(vf)<=r?0:vf-Math.sign(vf)*r}
    if(c.brush){vf*=Math.exp(-dt*1.4);if(Math.abs(vf)>3&&Math.random()<.5){const[x,y,z]=W(c,(Math.random()-.5)*E.hw*2,.8,E.hl*Math.sign(vf));emit(3,x,y,z,(Math.random()-.5)*3,1.5+Math.random()*2,(Math.random()-.5)*3,.9,1)}}
    vl*=Math.exp(-dt*(hand?1.5:Math.abs(vl)>5?3.5:11));c.vx=fx*vf+fz*vl;c.vz=fz*vf-fx*vl;c.vf=vf;c.ac=(vf-v0)/Math.max(dt,1e-3);
    // move, sliding along walls; a car already stuck in something can always drive out
    const ox=c.x,oz=c.z,sp=Math.hypot(c.vx,c.vz);let nx=c.x+c.vx*dt,nz=c.z+c.vz*dt;const stuck=hit(c,ox,oz,c.a);
    if(!stuck&&hit(c,nx,nz,c.a)){const H=HIT,vxa=Math.abs(c.vx),vza=Math.abs(c.vz);let iv=sp;
      if(!hit(c,nx,oz,c.a)){nz=oz;iv=vza;c.vz*=-.2;c.vx*=.85}else if(!hit(c,ox,nz,c.a)){nx=ox;iv=vxa;c.vx*=-.2;c.vz*=.85}else{nx=ox;nz=oz;c.vx*=-.25;c.vz*=-.25}
      const lx=H[1]*E.hw,lz=H[0]*E.hl+E.cz;hurt(c,iv,lx,lz);if(c===me&&iv>6)crash(iv);c.yr*=.5;
      const[x,y,z]=W(c,lx,.45,lz);if(iv>4)sparks(x,y,z,Math.min(20,iv*1.3|0),c.vx,c.vz);else if(sp>5)sparks(x,y,z,1,c.vx,c.vz)}
    c.x=nx;c.z=nz;c.brush=c.brush2;bumps(c);
    // four wheels: ride height on a spring, nose and body lean from the wheels and from braking and cornering, a fall off a ledge
    const hl=E.hl*.72,hw=E.hw*.8;const w=[[1,1],[1,-1],[-1,1],[-1,-1]].map(([t,s])=>wheelY(c.x+fx*(t*hl+E.cz)+fz*s*hw,c.z+fz*(t*hl+E.cz)-fx*s*hw));
    const ty=(w[0]+w[1]+w[2]+w[3])/4+.08;
    if(c.y>ty+.35||c.vy>.5){c.vy=(c.vy||0)-20*dt;c.y+=c.vy*dt;if(c.y<=ty){c.y=ty;if(c.vy<-8){hurt(c,-c.vy*.8,0,0);if(c===me)crash(-c.vy*.6)}c.vy=0;c.yv=0}}
    else{c.vy=0;c.yv=(c.yv||0)+((ty-c.y)*190-(c.yv||0)*24)*dt;c.y+=c.yv*dt;if(c.y<ty-.25){c.y=ty-.25;c.yv=0}}
    const pt=Math.abs(w[0]+w[1]-w[2]-w[3])<1.2?Math.atan2((w[2]+w[3]-w[0]-w[1])/2,hl*2):0,rl=Math.abs(w[0]+w[2]-w[1]-w[3])<1.2?Math.atan2((w[0]+w[2]-w[1]-w[3])/2,hw*2):0;
    c.pitch=(c.pitch||0)+((pt-Math.max(-.045,Math.min(.045,c.ac*.0035)))-(c.pitch||0))*Math.min(1,dt*8);
    c.roll=(c.roll||0)+((-rl+Math.max(-.07,Math.min(.07,c.yr*vf*.005)))-(c.roll||0))*Math.min(1,dt*7);
    // fire eats what's left; a dead car burns, then blows
    if(!c.dead&&c.hp<150){c.hp-=22*dt;if(c.hp<=0)die(c)}if(c.dead){c.bT=(c.bT||0)+dt;if(c.boom>0){c.boom-=dt;if(c.boom<=0)boom(c)}}
    if(c.zk!==c.zl.join()+(c.burn||0)&&(c.zl.some(v=>v)||c.burn))dent(c)};
  // ---- sound: an engine that climbs through gears, a horn, crashes and a blast; all through the game's sound switch
  let AU=null;const audio=()=>{if(AU)return AU;try{const x=new(window.AudioContext||window.webkitAudioContext)(),g=x.createGain(),f=x.createBiquadFilter(),o=x.createOscillator(),o2=x.createOscillator();
      o.type='sawtooth';o2.type='square';f.type='lowpass';f.frequency.value=420;g.gain.value=0;o.connect(f);o2.connect(f);f.connect(g);g.connect(x.destination);o.start();o2.start();AU={x,g,f,o,o2}}catch(_){AU={}}return AU};
  const engine=(sp,thr,on)=>{const A=AU;if(!A||!A.x)return;const t=A.x.currentTime,top=me?me.M.top:30,gr=Math.min(4,Math.floor(sp/(top/5))),r=(sp-gr*top/5)/(top/5),rough=me&&me.hp<300?Math.random()*12:0,hz=38+gr*6+r*58+Math.abs(thr)*8+rough;
    A.o.frequency.setTargetAtTime(hz,t,.08);A.o2.frequency.setTargetAtTime(hz*.5,t,.08);A.f.frequency.setTargetAtTime(300+r*500+Math.abs(thr)*300,t,.1);A.g.gain.setTargetAtTime(on?.035+Math.abs(thr)*.03:0,t,.12)};
  const horn=(v=1)=>{const A=audio();if(!A.x)return;const x=A.x,t=x.currentTime,g=x.createGain(),f=x.createBiquadFilter();f.type='lowpass';f.frequency.value=1600;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.09*v,t+.02);g.gain.setValueAtTime(.09*v,t+.32);g.gain.linearRampToValueAtTime(0,t+.4);f.connect(g);g.connect(x.destination);
    for(const hz of[392,494]){const o=x.createOscillator();o.type='square';o.frequency.value=hz;o.connect(f);o.start(t);o.stop(t+.42)}};
  const noise=(len,vol,lp)=>{const A=audio();if(!A.x)return;const x=A.x,t=x.currentTime,b=x.createBuffer(1,x.sampleRate*len,x.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*(1-i/d.length)**2;
    const s=x.createBufferSource(),g=x.createGain(),f=x.createBiquadFilter();f.type='lowpass';f.frequency.value=lp;g.gain.value=vol;s.buffer=b;s.connect(f);f.connect(g);g.connect(x.destination);s.start(t)};
  const crash=v=>{if(v<6)return;noise(.3,Math.min(.4,v*.02),2400);if(me)me.shake=Math.min(1,v/20)};
  const bang=v=>{if(v>0)noise(1.6,.6*v,500)};
  // ---- the speedo, and holding the right side of a phone screen for the handbrake
  const css=document.createElement('style');css.textContent=`#spd{display:none;position:fixed;z-index:2;right:max(18px,env(safe-area-inset-right));bottom:max(18px,env(safe-area-inset-bottom));min-width:84px;padding:6px 12px 2px;text-align:right;font:600 34px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.03em;color:var(--ink,#111014);background:var(--paper,#fff6e0);border:3px solid var(--ink,#111014);box-shadow:3px 3px 0 var(--ink,#111014);pointer-events:none}#spd small{font-size:16px;margin-left:4px}#spd.hb{background:var(--yel,#ffd21f)}#spd.fire{background:#e8452c;color:#fff6e0}body.driving #spd{display:block}body.driving #ask{left:max(18px,env(safe-area-inset-left));transform:none;bottom:max(18px,env(safe-area-inset-bottom))}body.driving #here{bottom:auto!important;top:max(14px,env(safe-area-inset-top));left:max(18px,env(safe-area-inset-left));right:auto;text-align:left}body.pov #spd{display:none!important}body.pov #mini{visibility:hidden}body.idle #spd,body.paused #spd{opacity:0}@media(pointer:coarse){#spd{font-size:26px;min-width:64px;padding:4px 8px 1px}}`;document.head.appendChild(css);
  const spdEl=document.createElement('div');spdEl.id='spd';document.body.appendChild(spdEl);let spdT='';
  // phones: slide or tap the pad on the left to steer (how far is how hard), hold Go or Brake on the right (Brake backs up once you've
  // stopped), hold Drift to slide. Each finger is tracked on its own; the rest of the screen still turns the camera.
  const TC={x:0,go:0,br:0};{const pad=document.createElement('div');pad.id='dpad';pad.innerHTML='<div id="dst"><i></i><b></b><i></i></div><div id="dpd"><button type="button" id="ddr">Drift</button><button type="button" id="dbr">Brake</button><button type="button" id="dgo">Go</button></div>';document.body.append(pad);
    const s=document.createElement('style');s.textContent=`#dpad{display:none}@media(pointer:coarse){body.driving #dpad{display:block}body.driving #joy,body.driving #jump,body.driving #act{display:none!important}
 #dpad{--g:max(14px,env(safe-area-inset-bottom));touch-action:none;user-select:none;-webkit-user-select:none}#dst{position:fixed;z-index:3;left:max(14px,env(safe-area-inset-left));bottom:var(--g);width:min(42vw,220px);height:104px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;box-sizing:border-box;background:rgba(255,246,224,.72);border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);touch-action:none}
 #dst i{width:0;height:0;border:15px solid transparent;border-right:20px solid var(--ink);border-left:0;pointer-events:none}#dst i:last-child{border-left:20px solid var(--ink);border-right:0}#dst b{position:absolute;left:calc(50% - 25px);top:14px;width:50px;height:70px;background:var(--yel);border:3px solid var(--ink);box-sizing:border-box;pointer-events:none}
 #dpd{position:fixed;z-index:3;right:max(14px,env(safe-area-inset-right));bottom:var(--g);display:grid;grid-template-columns:72px 84px;gap:10px}#dpd button{height:104px;min-height:0;padding:6px 0 0;margin:0;font:600 25px/1 var(--fh);letter-spacing:.04em;text-transform:uppercase;color:var(--ink);background:var(--paper);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);touch-action:none}
 #dpd #dgo{background:var(--yel)}#dpd #ddr{grid-column:1/3;height:46px;font-size:21px}#dpd button.on{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink);background:var(--ink)!important;color:var(--paper)}
 body.driving #ask{left:max(14px,env(safe-area-inset-left));right:auto;transform:none;bottom:calc(var(--g,14px) + 122px)!important;height:46px;padding:0 16px}body.driving #spd{right:auto;left:50%;transform:translateX(-50%);bottom:auto;top:max(12px,env(safe-area-inset-top))}
 body.driving #povb{bottom:calc(max(14px,env(safe-area-inset-bottom)) + 178px)}body.idle #dpad,body.paused #dpad,body.shop #dpad,body.mapopen #dpad{display:none!important}}@media(pointer:coarse) and (max-height:500px){#dst,#dpd button{height:88px}#dst b{height:56px}#dpd #ddr{height:40px}body.driving #ask{bottom:calc(var(--g,14px) + 104px)!important}body.driving #povb{bottom:calc(max(14px,env(safe-area-inset-bottom)) + 152px)}}`;document.head.append(s);
    const st=pad.querySelector('#dst'),kn=st.querySelector('b'),grab=(el,on,off)=>{let id=null;el.addEventListener('pointerdown',e=>{if(id!==null)return;id=e.pointerId;e.preventDefault();e.stopPropagation();try{el.setPointerCapture(id)}catch(_){}on(e)});el.addEventListener('pointermove',e=>{if(e.pointerId===id){e.stopPropagation();if(el===st)on(e)}});
      for(const t of['pointerup','pointercancel','lostpointercapture'])el.addEventListener(t,e=>{if(e.pointerId!==id)return;id=null;e.stopPropagation();off()});el.addEventListener('contextmenu',e=>e.preventDefault());return()=>{id=null;off()}};
    const L=[grab(st,e=>{const r=st.getBoundingClientRect(),h=r.width/2-26,v=Math.max(-1,Math.min(1,(e.clientX-r.left-r.width/2)/h));TC.x=Math.abs(v)<.07?0:Math.sign(v)*Math.pow(Math.abs(v),1.35);kn.style.transform='translateX('+(v*h).toFixed(1)+'px)'},()=>{TC.x=0;kn.style.transform=''})];
    for(const[q,f]of[['#dgo',v=>TC.go=v],['#dbr',v=>TC.br=v],['#ddr',v=>hb=!!v]]){const b=pad.querySelector(q);L.push(grab(b,()=>{b.classList.add('on');f(1)},()=>{b.classList.remove('on');f(0)}))}
    TC.off=()=>L.forEach(f=>f());addEventListener('blur',TC.off)}
  addEventListener('keydown',e=>{if(walk.drive&&e.code==='KeyH'&&!e.repeat&&!/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)){hornT=.45;horn()}});
  // ---- the view from the driver's seat: V (or the View button on a phone) swaps it with the chase camera, and it's remembered.
  // The camera sits at the driver's eyes (the Blender cars say where; others get a guess from their size) and looks down the road;
  // drag to look round, it eases back ahead, and it looks back while you reverse. Your car's glass goes see-through (in its own
  // material, so nobody else's car changes), the gauges light up, and in the showroom cars the steering wheel turns with you.
  // The downloaded traffic cars have no cabin of their own, so they get the Blender cockpit (dash, wheel, seats), sized to fit.
  let pov=false;try{pov=localStorage.getItem('mdPov')==='1'}catch(_){}
//CABIN
  const SEE='uniform float uPov;uniform vec3 uGl;varying vec3 vCb,vF1;',seeIn=m=>{if(!m||!m.isShaderMaterial||m.userData.see)return m;let f=m.fragmentShader;
    if(f.indexOf('nv=max(dot(N,V),0.);')<0||f.indexOf('gl_FragColor=vec4(c,1.);')<0)return m;
    f=SEE+f.replace('nv=max(dot(N,V),0.);','nv=max(dot(N,V),0.);if(uPov>.5&&gs>.5)discard;').replace('gl_FragColor=vec4(c,1.);',CAB.SKIN+'gl_FragColor=vec4(c,1.);');
    m.vertexShader=m.vertexShader.replace('varying vec3 vW,','varying vec3 vCb,vF1;varying vec3 vW,').replace('vH=position.y;','vH=position.y;vCb=position;vF1=normalize(mat3(modelMatrix)*'+(m.vertexShader.indexOf('USE_INSTANCING')>0?'\n#ifdef USE_INSTANCING\nmat3(instanceMatrix)*\n#endif\n':'')+'vec3(0.,0.,1.));');m.uniforms.uGl={value:new THREE.Vector3(-.4,1.,.5)};
    m.fragmentShader=f;m.uniforms.uPov={value:0};m.userData.see=1;m.needsUpdate=true;return m};
  let ST=null,CK=null;const cm4=new THREE.Matrix4(),e4=new THREE.Vector3(),q4=new THREE.Quaternion(),zq=new THREE.Quaternion(),Z1=new THREE.Vector3(0,0,1),s4=new THREE.Vector3(1,1,1);
  const eyeOf=M=>{if(M.eye)return M.eye;const L=LK(M)&&LUX.eye&&LUX.eye(LK(M));if(L)return M.eye=L;const E=ext(M);return new THREE.Vector3(-E.hw*.42,E.top*.80,E.cz+E.hl*.06)};
  const carM=c=>cm4.copy(pose(c));
  const inside=c=>{const lk=LK(c.M);if(typeof LUX!=='undefined'&&LUX.want&&(lk?!LUX.hi(lk):pov&&!LUX.cockpit())){const again=()=>{if(me===c&&pov){outside(c);const p=look.pitch;inside(c);look.pitch=p}};LUX.want(lk||'cockpit',again)}if(!pov)return;const fresh=!c.zl.some(v=>v)&&!c.burn;if(c.own&&c.own.base!==undefined&&LK(c.M)&&LUX.hi&&LUX.hi(LK(c.M))&&c.own.g.attributes.position.count!==LUX.hi(LK(c.M)).attributes.position.count)unown(c);
    const had=!!c.own,O=own(c);if(!had&&!fresh)dent(c);if(!O.base)seeIn(O.mat);if(O.mat.uniforms&&O.mat.uniforms.uPov)O.mat.uniforms.uPov.value=1;
    const sm=LK(c.M)&&LUX.steer&&LUX.steer(LK(c.M));if(sm){ST=new THREE.Mesh(sm.geo,seeIn(LUX.mat(vehMat('Car')).clone()));ST.userData.s=sm;ST.matrixAutoUpdate=false;ST.frustumCulled=false;scene.add(ST)}
    else if(!LK(c.M)&&LUX.cockpit&&LUX.cockpit()){const k=LUX.cockpit(),E=ext(c.M),s=Math.min(1.15,Math.max(.75,(E.hw*2-.1)/k.w));CK=new THREE.Mesh(k.geo,seeIn(LUX.mat(vehMat('Car')).clone()));CK.userData={s,o:eyeOf(c.M).clone().sub(k.eye.clone().multiplyScalar(s))};CK.matrixAutoUpdate=false;CK.frustumCulled=false;scene.add(CK)}
    for(const x of[ST,CK])if(x&&x.material.uniforms.uPov)x.material.uniforms.uPov.value=1;look.pitch=.2;
    // screens, mirrors and hands: from the car's own cabin, or the shared cockpit fitted into it
    {const k=LK(c.M),h=k&&LUX.hi(k);if(h&&sm)CAB.on(k,h,LUX.eye(k),{pos:sm.pos,quat:sm.quat,R:.192});else if(CK){const u=CK.userData,kc=LUX.cockpit();CAB.on('cockpit',kc.geo,kc.eye,{pos:new THREE.Vector3(-.41,.91,.73),quat:new THREE.Quaternion(.19,0,0,.98).normalize(),R:.208},new THREE.Matrix4().makeScale(u.s,u.s,u.s).setPosition(u.o))}
      document.body.classList.add('pov')}};
  const outside=c=>{CAB.off();document.body.classList.remove('pov');if(c&&c.own&&c.own.mat&&c.own.mat.uniforms&&c.own.mat.uniforms.uPov)c.own.mat.uniforms.uPov.value=0;for(const x of[ST,CK])if(x){scene.remove(x);x.material.dispose()}ST=CK=null};
  const HD2={x:0,z:0,t:0,p:0};
  const seat=(c,dt,sp,str)=>{const M=carM(c),e=e4.copy(eyeOf(c.M)).applyMatrix4(M);
    // head: look.yaw behind the car means straight ahead; look.pitch .2 means level
    const hy=Math.atan2(Math.sin(look.yaw-c.a-Math.PI),Math.cos(look.yaw-c.a-Math.PI))-HD2.t,hp=Math.max(-.6,Math.min(.5,(look.pitch-.2)*.8))+.035;
    // the head: thrown a little outwards in a corner, forward under the brakes, eyes into the turn, a hum from the road
    {const f=Math.min(1,dt*5),cl2=(v,m)=>Math.max(-m,Math.min(m,v)),q=Math.min(1,sp/12);HD2.x+=(cl2(-(c.yr||0)*(c.vf||0)*.0042,.055)-HD2.x)*f;HD2.z+=(cl2(-(c.ac||0)*.0035,.05)-HD2.z)*f;HD2.t+=((c.st||0)*.13*q-HD2.t)*f;HD2.p+=dt*(6+sp*1.7);e4.copy(eyeOf(c.M));e4.x+=HD2.x;e4.z+=HD2.z+.03;e4.y+=(LK(c.M)==='Vayu'?.025:.062)+Math.sin(HD2.p)*Math.sin(HD2.p*.37)*Math.min(.0028,sp*.00011);e4.applyMatrix4(M)}
    dv2.set(Math.sin(hy)*Math.cos(hp),-Math.sin(hp),Math.cos(hy)*Math.cos(hp)).transformDirection(M);cam.position.copy(e);aim2.copy(e).add(dv2);
    if(c.shake>0){c.shake=Math.max(0,c.shake-dt*2.5);const s=c.shake*.06;aim2.x+=(Math.random()-.5)*s;aim2.y+=(Math.random()-.5)*s}cam.lookAt(aim2);
    CAB.tick(M,c,dt,sp);cam.fov+=(68+Math.min(9,sp*.2)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();
    if(ST){const s=ST.userData.s;zq.setFromAxisAngle(Z1,-(c.st||0)*2.2);q4.copy(s.quat).multiply(zq);ST.matrix.compose(s.pos,q4,s4).premultiply(M);ST.matrixWorldNeedsUpdate=true}
    if(CK){const u=CK.userData;CK.matrix.makeScale(u.s,u.s,u.s).setPosition(u.o).premultiply(M);CK.matrixWorldNeedsUpdate=true}};
  const povTog=()=>{pov=!pov;try{localStorage.setItem('mdPov',pov?'1':'0')}catch(_){}if(me){outside(me);if(pov)inside(me);else{look.dist=Math.max(6.5,Math.min(20,ext(me.M).hl*2.7+1.6));me.cd=null}}toast(pov?'Driver\'s seat. V for the chase camera.':'Chase camera. V for the driver\'s seat.')};
  addEventListener('keydown',e=>{if(walk.drive&&e.code==='KeyV'&&!e.repeat&&!/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName))povTog()});
  {const b=document.createElement('button');b.id='povb';b.type='button';b.textContent='View';b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();povTog()});document.body.appendChild(b);
   const s=document.createElement('style');s.textContent='#povb{display:none;position:fixed;z-index:3;right:max(18px,env(safe-area-inset-right));bottom:calc(max(18px,env(safe-area-inset-bottom)) + 64px);padding:6px 14px 3px;font:600 22px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.04em;color:var(--ink,#111014);background:var(--paper,#fff6e0);border:3px solid var(--ink,#111014);box-shadow:3px 3px 0 var(--ink,#111014);cursor:pointer}body.driving #povb{display:block}body.idle #povb,body.paused #povb{opacity:0;pointer-events:none}';document.head.appendChild(s)}
  // ---- getting in and out
  const yAt=(x,z)=>world.isLand(x,z)?hgt(x,z)+.58:17;
  const near=()=>{base();const p=hero.position;let best=null,bd=2.1;
    const test=(x,y,z,a,M,src)=>{const E=ext(M),dx=Math.sin(a),dz=Math.cos(a),X=p.x-x,Z=p.z-z,d=Math.hypot(Math.max(0,Math.abs(X*dx+Z*dz)-E.hl),Math.max(0,Math.abs(X*dz-Z*dx)-E.hw));if(d<bd&&Math.abs(p.y-y)<2.2){bd=d;best=src}};
    if(carPts)for(const k of carPts.userData.NR){if(k.dx==null||k.gone||!byId[k.ty])continue;test(k.x,yAt(k.x,k.z),k.z,Math.atan2(k.dx,k.dz),byId[k.ty],{k,M:byId[k.ty]})}
    for(const c of parked)if(!c.dead)test(c.x,c.y,c.z,c.a,c.M,{c,M:c.M});return best};
  const fresh=(M,x,z,a,col)=>({M,x,z,a,col:col==null?0xd8d8d8:col,y:hgt(x,z)+.58,vx:0,vz:0,vy:0,yv:0,st:0,yr:0,roll:0,pitch:0,hp:1000,zd:[0,0,0,0],zl:[0,0,0,0],dead:0,burn:0});
  const keep=c=>{parked.push(c);while(parked.length>6)unown(parked.shift())};
  const enter=n=>{let c;
    if(n.k){const k=n.k,i=k.n,sp=(k.v||0)*(k.g||0);c=fresh(n.M,k.x,k.z,Math.atan2(k.dx,k.dz),k.col);c.vx=k.dx*sp;c.vz=k.dz*sp;c.y=yAt(k.x,k.z);
      // lift it out of the traffic; that slot comes back as another car well away from you
      const q=k.c.q,j=q.indexOf(k);if(j>=0)q.splice(j,1);k.gone=true;k.x=k.dx=null;k.g=0;k.stop=false;
      co.position.set(0,-1e4,0);co.rotation.set(0,0,0);co.scale.set(1e-4,1e-4,1e-4);co.updateMatrix();carBody.setMatrixAt(i,co.matrix);carCab.setMatrixAt(i,co.matrix);const pa=carPts.geometry.attributes.position.array;pa[i*3]=pa[i*3+2]=0;pa[i*3+1]=-1e4;
      const r=carPts.userData.NR.indexOf(k);if(r>=0)carPts.userData.NR.splice(r,1)}
    else{c=n.c;parked.splice(parked.indexOf(c),1)}
    me=c;walk.drive=c;walk.swing=null;audio();inside(c);hero.visible=shadow.visible=rope.visible=false;lastDist=look.dist;look.dist=Math.max(6.5,Math.min(20,ext(c.M).hl*2.7+1.6));look.yaw=c.a+Math.PI;look.pitch=.2;c.cd=null;c.fy=null;
    document.body.classList.add('driving');ask('Get out');if(hintEl)hintEl.classList.add('off');
    if(!tipShown){tipShown=true;const ph=matchMedia('(pointer:coarse)').matches;toast(ph?'Slide the left pad to steer. Hold Go to drive, Brake to stop or back up.':'W drive, S brake, A D steer, Space drift, H horn, G gets you out')}};
  const leave=thrown=>{const c=me;if(!c)return;const E=ext(c.M),fx=Math.sin(c.a),fz=Math.cos(c.a),rx=-fz,rz=fx,w=E.hw+.7;let spot=null;
    // the driver sits on the right (Mumbai drives on the left), so step out that side, else the other, else onto the roof
    for(const s of[1,-1]){for(const t of[.3,-.6,1.1,-1.4]){const x=c.x+rx*w*s+fx*t,z=c.z+rz*w*s+fz*t,g=gAt(x,z);if(world.isLand(x,z)&&world.hitAt(x,z,g)===0&&Math.abs(g-c.y)<1.4){spot=[x,g,z];break}}if(spot)break}
    if(!spot)spot=[c.x,c.y+E.top+.1,c.z];
    hero.position.set(...spot);walk.v.set(c.vx*.25,0,c.vz*.25);walk.onG=false;walk.yaw=c.a;hero.rotation.set(0,c.a,0);hero.visible=shadow.visible=true;
    outside(c);keep(c);me=null;walk.drive=null;TC.off();walk.joy.x=walk.joy.y=0;look.dist=lastDist;document.body.classList.remove('driving');ask('');engine(0,0,false);spdEl.classList.remove('fire')};
  const sold=n=>{const k=LK(n.M);return!!(k&&self.STORE&&!STORE.drives(k))};
  const use=()=>{if(walk.drive){leave();return true}if(!walk.on||walk.fly||walk.ride||walk.boat||walk.swing)return false;const n=near();if(!n)return false;if(sold(n)){STORE.open('cars');return true}enter(n);return true};
  const prompt=()=>{if(!walk.on||walk.fly||walk.ride||walk.boat||!walk.onG)return'';const n=near();return n?sold(n)?'See the '+LUX.D[LK(n.M)].name+' in the store':'Drive the '+n.M.name:''};
  const reset=()=>{if(me){outside(me);keep(me);me=null}walk.drive=null;document.body.classList.remove('driving');engine(0,0,false)};
  // ---- each frame you drive
  const dv2=new THREE.Vector3(),aim2=new THREE.Vector3();
  const step=dt=>{const c=me;if(!c){walk.drive=null;return}base();const k=walk.keys;dt=Math.min(dt,.05);
    const thr=Math.max(-1,Math.min(1,(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)+TC.go-TC.br)),str=Math.max(-1,Math.min(1,(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+TC.x/(1+Math.abs(c.vf||0)*.012))),hand=!!k.Space||hb;
    const ox=c.x,oz=c.z;sim(c,dt,Math.abs(thr)<.12?0:thr,Math.abs(str)<.1?0:str,hand);if(!me)return;npc(c);
    const sp=Math.hypot(c.vx,c.vz),p=hero.position;p.set(c.x,c.y,c.z);bodyY=c.y;hero.rotation.set(0,c.a,0);walk.yaw=c.a;walk.v.set(c.vx,0,c.vz);walk.onG=true;rope.visible=false;shadow.visible=false;hornT=Math.max(0,hornT-dt);
    // chase camera: follows the car's position (not its bounce), swings in behind after you stop turning it, looks a little ahead, pulls back with speed
    const fx=Math.sin(c.a),fz=Math.cos(c.a),E=ext(c.M),H=E.top+.9;c.fy=c.fy==null?c.y:c.fy+(c.y-c.fy)*Math.min(1,dt*5);ctl.target.set(c.x+fx*1.5,c.fy+H,c.z+fz*1.5);
    if(pov)look.yaw+=(c.yr||0)*dt; // in the seat your head is carried round with the car
    if(performance.now()-look.last>900){const back=c.vf<-2?c.a:c.a+Math.PI;look.yaw+=Math.atan2(Math.sin(back-look.yaw),Math.cos(back-look.yaw))*Math.min(1,dt*(sp>2?3:1));look.pitch+=(.2-look.pitch)*Math.min(1,dt*1.5)}
    if(pov)seat(c,dt,sp,str);else{const cp=Math.cos(look.pitch),dist=look.dist*(1+Math.min(.45,sp/60)),tx=ctl.target.x,ty=ctl.target.y,tz=ctl.target.z,ex=Math.sin(look.yaw)*cp,ey=Math.sin(look.pitch),ez=Math.cos(look.yaw)*cp;let dd=dist;
     for(let s=1;s<=14;s++){const f=dist*s/14,x=tx+ex*f,y=ty+ey*f,z=tz+ez*f;if(world.topAt(x,z)>y-.5||y<gAt(x,z)+.3){dd=Math.max(3,f-.8);break}}
     c.cd=c.cd==null||dd<c.cd?dd:c.cd+(dd-c.cd)*Math.min(1,dt*2.5);
     dv2.set(tx+ex*c.cd,ty+ey*c.cd,tz+ez*c.cd);cam.position.x+=c.x-ox;cam.position.z+=c.z-oz;cam.position.lerp(dv2,1-Math.exp(-dt*7));aim2.copy(ctl.target);
     if(c.shake>0){c.shake=Math.max(0,c.shake-dt*2.5);const s=c.shake*.25;aim2.x+=(Math.random()-.5)*s;aim2.y+=(Math.random()-.5)*s;aim2.z+=(Math.random()-.5)*s}cam.lookAt(aim2);
     cam.fov+=(57+Math.min(24,sp*.55)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix()}
    sunL.position.copy(p).addScaledVector(U.uSun.value,60);sunL.target.position.copy(p);wind(0);engine(sp,c.dead?0:thr,!c.dead);ask('Get out');
    const fire=c.hp<150;if(fire&&!fireTip){fireTip=true;toast('It\'s on fire. Get out!')}spdEl.classList.toggle('fire',fire);
    const t=Math.round(sp*3.6)+'';if(t!==spdT){spdT=t;spdEl.textContent=t;const s=document.createElement('small');s.textContent='km/h';spdEl.append(s)}spdEl.classList.toggle('hb',hand&&sp>3&&!fire);
    // the traffic loop drew the cars before you moved this frame; draw again so the car and the camera agree (this was the shake)
    draw(true)};
  // every frame (from the traffic loop): parked player cars roll to a stop, burn and smoke; other players' wrecks; the dots
  const idle=dt=>{dt=Math.min(dt,.05);for(const c of parked){if(Math.hypot(c.vx||0,c.vz||0)>.05||c.vy||c.yv>.01||c.dead&&(c.boom>0||c.bT<60)||c.hp<150||c.zk!==c.zl.join()+(c.burn||0)&&(c.zl.some(v=>v)||c.burn))sim(c,dt,0,0,true);smoke(c,dt)}
    if(me)smoke(me,dt);for(const r of remoteLast){if(r.boom>0){r.boom-=dt;if(r.boom<=0)boom(r)}smoke(r,dt)}
    const now=performance.now();for(const r of RREC)if(now-r.seen>15e3){unown(r);RREC.delete(r)}props(dt);fxStep(dt)};
  // ---- network: your car in the spare bytes; others' cars drawn in place of their hero, with their dents, smoke and fire
  const pack=d=>{const c=me;if(!c)return;d.setUint8(1,d.getUint8(1)&~1|2);d.setUint8(36,c.M.id);cl.set(c.M.tint?c.col:0xffffff);d.setUint8(37,cl.r*255|0);d.setUint8(38,cl.g*255|0);d.setUint8(39,cl.b*255|0);
    d.setInt16(40,Math.round(Math.max(-1,Math.min(1,c.st))*3e4),true);d.setInt16(42,Math.round(Math.max(-320,Math.min(320,c.vf||0))*100),true);d.setUint8(44,(hornT>0?1:0)|(hb||walk.keys.Space?2:0)|(c.dead?4:0)|(c.burn?8:0));
    d.setUint8(45,Math.round(Math.max(0,Math.min(1,c.hp/1000))*255));d.setUint8(46,c.zl[0]|c.zl[1]<<2|c.zl[2]<<4|c.zl[3]<<6);d.setUint8(47,0)};
  const unpack=(d,s)=>{if(!(d.getUint8(1)&2))return;s.rope=0;s.ax=s.ay=s.az=0;const z=d.getUint8(46);s.drv={id:d.getUint8(36),col:(d.getUint8(37)<<16)|(d.getUint8(38)<<8)|d.getUint8(39),fl:d.getUint8(44),hp:d.getUint8(45)/255*1000,zl:[z&3,z>>2&3,z>>4&3,z>>6&3]}};
  const them=(p,c,dt)=>{const D=c.drv,a=p.av;base();const M=D&&byId[D.id];if(!M){p._hn=0;return}a.root.visible=false;a.rope.visible=false;
    let r=p._dc;if(!r||r.M!==M){if(r){unown(r);RREC.delete(r)}r=p._dc={M,zd:[0,0,0,0],zl:[0,0,0,0],hp:1000,dead:0,burn:0,vx:0,vz:0};RREC.add(r)}
    const was=r.dead;Object.assign(r,{x:c.x,y:c.y,z:c.z,a:c.ry,col:D.col,hp:D.hp,zl:D.zl,dead:D.fl&4?1:0,seen:performance.now()});if(D.fl&8)r.burn=1;if(r.dead&&!was&&!r.burn){r.boom=1.4;r.bT=0}if(r.dead)r.bT=(r.bT||0)+dt;
    if(r.zk!==r.zl.join()+(r.burn||0)&&(r.zl.some(v=>v)||r.burn))dent(r);remote.push(r);
    if(D.fl&1&&!p._hn){const d=Math.sqrt(p.d2||0);if(d<90)horn(1-d/100)}p._hn=D.fl&1};
  // ---- on foot: you can't walk through people or through player cars; you stop against them (people step aside on their own)
  const foot=(p,v)=>{if(walk.drive||walk.fly)return;const R=.55;
    const out=(x,z,r)=>{const X=p.x-x,Z=p.z-z,d=Math.hypot(X,Z);if(d>=r||d<1e-3)return;const nx=X/d,nz=Z/d,q=r-d,px=p.x+nx*q,pz=p.z+nz*q;if(world.hitAt(px,pz,p.y)===2)return;p.x=px;p.z=pz;const vn=v.x*nx+v.z*nz;if(vn<0){v.x-=nx*vn;v.z-=nz*vn}};
    if(typeof mdPeople!=='undefined'&&mdPeople&&mdPeople.G)for(const G of[mdPeople.G,mdPeople.ST])for(const g of G||[]){if(g.gone||!g.A||!g.A[0])continue;const a0=g.A[0];if(Math.abs(a0.x-p.x)>8||Math.abs(a0.z-p.z)>8)continue;
      for(const a of g.A)if(Math.abs(a.y-p.y)<1.5&&!(a.ow&&(a.ow.kd||a.ow.down)))out(a.x,a.z,R)}
    if(typeof crowd!=='undefined'&&crowd&&crowd.Q)for(const a of crowd.Q){if(!(a.w>=0)||a.px==null||a.hu>0&&a.kd)continue;if(Math.abs(a.px-p.x)>3||Math.abs(a.pz-p.z)>3)continue;if(Math.abs(a.py-p.y)<1.5)out(a.px,a.pz,R)}
    for(const c of parked.concat(remoteLast)){const E=ext(c.M),X=p.x-c.x,Z=p.z-c.z;if(X*X+Z*Z>(E.hl+2)**2||p.y>c.y+E.top-.2||p.y<c.y-1.5)continue;const fx=Math.sin(c.a),fz=Math.cos(c.a),lf=X*fx+Z*fz-E.cz,ls=X*fz-Z*fx,ex=E.hl+.35-Math.abs(lf),ey=E.hw+.35-Math.abs(ls);
      if(ex>0&&ey>0){let nx,nz,q;if(ex<ey){nx=fx*Math.sign(lf);nz=fz*Math.sign(lf);q=ex}else{nx=fz*Math.sign(ls);nz=-fx*Math.sign(ls);q=ey}const px=p.x+nx*q,pz=p.z+nz*q;if(world.hitAt(px,pz,p.y)!==2){p.x=px;p.z=pz}const vn=v.x*nx+v.z*nz;if(vn<0){v.x-=nx*vn;v.z-=nz*vn}}}};
  // ---- for other code (a car shop, say): add a model, leave a car by the road, or one right beside you
  const park=(key,o={})=>{base();const M=MODELS[key];if(!M)return null;const c=fresh(M,o.x,o.z,o.a||0,o.col);keep(c);return c};
  const spawn=(key,col)=>{const p=hero.position,a=walk.yaw,fx=Math.sin(a),fz=Math.cos(a);base();const M=MODELS[key];if(!M)return null;for(const[t,s]of[[4,0],[0,3.2],[0,-3.2],[-4.5,0],[7,0]]){const x=p.x+fx*t-fz*s,z=p.z+fz*t+fx*s;const c=fresh(M,x,z,a,col);if(!hit(c,x,z,a))return park(key,{x,z,a,col})}return park(key,{x:p.x+fx*4,z:p.z+fz*4,a,col})};
  return{model,park,spawn,board:use,prompt,step,idle,draw,block,reset,foot,pack,unpack,them,enter:c=>{if(parked.includes(c)&&walk.on&&!walk.drive&&!c.dead)enter({c,M:c.M})},get car(){return me},get parked(){return parked},get models(){return MODELS},get pov(){return!!(me&&pov)},view:povTog}})();
self.DRIVE=DRIVE;
