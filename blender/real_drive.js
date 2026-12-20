// ---- driving (blender/real_drive.js): walk up to any car and press G (or F, or tap the prompt) to get in, the same to get out.
// Arcade handling (grip, a little slide, handbrake drifts), a chase camera, engine and horn, and other players see you drive.
// Any car model can be driven: the traffic types are registered here, and other code can add its own with DRIVE.model(key,{geo,mat,size,...})
// and leave one by the road with DRIVE.park(key,{x,z,a,col}) (or DRIVE.spawn(key,col) beside you). Your car goes over the network in the
// spare bytes of the packet (bit 2 of byte 1, bytes 36-47), so the room server needs no change.
const DRIVE=(()=>{
  const NAMES=['car','taxi','bus','sedan','SUV','coupe','car'],
        // top speed (m/s) and pull for each traffic type
        HD=[[31,8.5],[31,8.5],[19,3.6],[37,9.5],[34,8.5],[47,12.5],[45,11.5]];
  const MODELS={},byId={},hash=k=>{let h=7;for(let i=0;i<k.length;i++)h=(h*31+k.charCodeAt(i))%240;return 16+h};
  const model=(key,o)=>{const M={key,geo:o.geo,mat:o.mat,size:o.size||[1.8,.8,4.5],top:o.top||38,acc:o.acc||9,name:o.name||'car',tint:o.tint!==false,y:o.y||0,id:o.id!=null?o.id:hash(key)};MODELS[key]=M;byId[M.id]=M;return M};
  const base=()=>{if(MODELS.Car||!PROPS.Car)return;VK.forEach((n,i)=>{if(PROPS[n])model(n,{geo:PROPS[n],mat:vehMat(n),size:SZ[i],top:HD[i][0],acc:HD[i][1],name:NAMES[i],tint:i!==1&&i!==2,id:i})})};
  let me=null,lastDist=7,tipShown=false,hornT=0,hb=false;const parked=[],remote=[];let remoteLast=[];
  // ---- drawing: one small instanced mesh per model, shared by your car, parked player cars and other players' cars
  const pool=new Map(),o3=new THREE.Object3D(),cl=new THREE.Color(),CAP=12;
  const inst=M=>{let q=pool.get(M.key);if(!q){const m=new THREE.InstancedMesh(M.geo,M.mat,CAP);for(let j=0;j<CAP;j++)m.setColorAt(j,cl.set(0xffffff));m.count=0;m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(m);contact(m,M.size[0]*1.42,M.size[2]*1.14,.8,.05);q={m,n:0};pool.set(M.key,q)}return q};
  const put=c=>{if((c.x-cam.position.x)**2+(c.z-cam.position.z)**2>700*700)return;const q=inst(c.M);if(q.n>=CAP)return;o3.position.set(c.x,c.y+c.M.y,c.z);o3.rotation.set(c.pitch||0,c.a,c.roll||0,'YXZ');o3.scale.set(1,1,1);o3.updateMatrix();q.m.setMatrixAt(q.n,o3.matrix);q.m.setColorAt(q.n,cl.set(c.M.tint?c.col:0xffffff));q.n++};
  const draw=()=>{for(const q of pool.values())q.n=0;for(const c of parked)put(c);if(me)put(me);for(const c of remote)put(c);remoteLast=remote.slice();remote.length=0;
    for(const q of pool.values()){q.m.count=q.n;q.m.instanceMatrix.needsUpdate=true;if(q.m.instanceColor)q.m.instanceColor.needsUpdate=true}};
  // ---- the ground under a car: the road, or a kerb or ramp it can climb; nothing over the sea
  const ground=(x,z)=>{if(!world.isLand(x,z))return -3;const h=hgt(x,z)+.5,g=Math.max(world.topAt(x,z),world.objTop(x,z,.05));return g>h&&g<h+.5?g:h};
  const PTS=[[1,1],[1,-1],[1,0],[-1,1],[-1,-1],[0,1],[0,-1],[.5,1],[.5,-1],[-.5,1],[-.5,-1]],EV=new THREE.Vector3();
  const hit=(c,x,z,a)=>{const M=c.M,fx=Math.sin(a),fz=Math.cos(a),hl=M.size[2]/2-.15,hw=M.size[0]/2-.1,y=Math.max(ground(x,z),c.y-.1);if(y<-1)return true;
    for(const[t,s]of PTS){const px=x+fx*t*hl+fz*s*hw,pz=z+fz*t*hl-fx*s*hw;if(!world.isLand(px,pz)||world.topAt(px,pz)>y+.55||world.objTop(px,pz,.05)>y+.55)return true}
    EV.set(0,0,0);const e=edge(x,y,z,EV);return e[0]!==x||e[2]!==z};
  // ---- other cars as boxes: traffic near you, parked player cars, other players driving
  const others=c=>{const L=[];if(carPts)for(const k of carPts.userData.NR){if(k.dx==null||k.gone)continue;const S=SZ[k.ty],sp=(k.v||0)*(k.g||0);L.push({x:k.x,z:k.z,dx:k.dx,dz:k.dz,hl:S[2]/2,hw:S[0]/2,vx:k.dx*sp,vz:k.dz*sp,k})}
    for(const o of parked)if(o!==c)L.push(box(o));for(const o of remoteLast)L.push(box(o));if(me&&me!==c)L.push(box(me));return L};
  const box=o=>({x:o.x,z:o.z,dx:Math.sin(o.a),dz:Math.cos(o.a),hl:o.M.size[2]/2,hw:o.M.size[0]/2,vx:o.vx||0,vz:o.vz||0,c:o});
  const inBox=(px,pz,b,m)=>{const X=px-b.x,Z=pz-b.z;return Math.abs(X*b.dx+Z*b.dz)<b.hl+m&&Math.abs(X*b.dz-Z*b.dx)<b.hw+m};
  const overlap=(c,b)=>{const fx=Math.sin(c.a),fz=Math.cos(c.a),hl=c.M.size[2]/2,hw=c.M.size[0]/2;for(const[t,s]of PTS)if(inBox(c.x+fx*t*hl+fz*s*hw,c.z+fz*t*hl-fx*s*hw,b,.05))return true;
    const B={x:c.x,z:c.z,dx:fx,dz:fz,hl,hw};for(const[t,s]of PTS)if(inBox(b.x+b.dx*t*b.hl+b.dz*s*b.hw,b.z+b.dz*t*b.hl-b.dx*s*b.hw,B,.05))return true;return false};
  const bumps=c=>{const R=c.M.size[2];for(const b of others(c)){if((b.x-c.x)**2+(b.z-c.z)**2>(R/2+b.hl+1)**2||!overlap(c,b))continue;
    let nx=c.x-b.x,nz=c.z-b.z;const nl=Math.hypot(nx,nz)||1;nx/=nl;nz/=nl;for(let i=0;i<8&&overlap(c,b);i++){const x=c.x+nx*.12,z=c.z+nz*.12;if(hit(c,x,z,c.a))break;c.x=x;c.z=z}
    const vn=(c.vx-b.vx)*nx+(c.vz-b.vz)*nz;if(vn<0){const mc=c.M.size[0]*c.M.size[2],mb=b.hw*b.hl*4,free=b.c&&b.c!==me&&parked.includes(b.c),kc=free?1.3*mb/(mc+mb):1.3;
      c.vx-=nx*vn*kc;c.vz-=nz*vn*kc;if(c===me&&vn<-5)crash(-vn);if(free){const kb=1.3*mc/(mc+mb);b.c.vx=(b.c.vx||0)+nx*vn*kb;b.c.vz=(b.c.vz||0)+nz*vn*kb}}
    if(b.k){b.k.stop=true;b.k.w=0}}};
  // traffic waits for any player car in its lane (called from the traffic loop)
  const block=(k,x,z,dx,dz,S)=>{if(k.stop)return;const L=parked.concat(remoteLast);if(me)L.push(me);for(const c of L){const X=c.x-x,Z=c.z-z;if(X*X+Z*Z>900)continue;const fx=Math.sin(c.a),fz=Math.cos(c.a),hl=c.M.size[2]/2,hw=c.M.size[0]/2;
    for(const t of[-1,0,1]){const px=X+fx*t*hl,pz=Z+fz*t*hl,lf=px*dx+pz*dz;if(lf>0&&lf<S[2]/2+3.5+(k.v||0)*.55&&Math.abs(px*dz-pz*dx)<S[0]/2+hw+.4){k.stop=true;return}}}};
  // ---- handling: steering eases in and locks less at speed, the back grips hard unless you pull the handbrake
  const sim=(c,dt,thr,str,hand)=>{const M=c.M,wb=M.size[2]*.62;let fx=Math.sin(c.a),fz=Math.cos(c.a),vf=c.vx*fx+c.vz*fz;
    c.st+=(str-c.st)*Math.min(1,dt*(Math.abs(str)>Math.abs(c.st)?4.5:8));const lock=.6/(1+Math.abs(vf)/15);
    c.yr+=(-Math.tan(c.st*lock)*vf/wb*(hand?1.5:1)-c.yr)*Math.min(1,dt*9);c.a+=c.yr*dt;
    fx=Math.sin(c.a);fz=Math.cos(c.a);vf=c.vx*fx+c.vz*fz;let vl=c.vx*fz-c.vz*fx;const v0=vf;
    if(thr>0){if(vf<-.5)vf=Math.min(0,vf+24*thr*dt);else vf+=M.acc*thr*Math.max(0,1-(Math.max(0,vf)/M.top)**2)*dt}
    else if(thr<0){if(vf>.5)vf=Math.max(0,vf+24*thr*dt);else vf=Math.max(-M.top*.3,vf+M.acc*.55*thr*dt)}
    else{const r=(.9+Math.abs(vf)*.045)*dt;vf=Math.abs(vf)<=r?0:vf-Math.sign(vf)*r}
    if(hand){const r=7*dt;vf=Math.abs(vf)<=r?0:vf-Math.sign(vf)*r}
    vl*=Math.exp(-dt*(hand?1.5:Math.abs(vl)>5?3.5:11));c.vx=fx*vf+fz*vl;c.vz=fz*vf-fx*vl;c.vf=vf;c.ac=(vf-v0)/Math.max(dt,1e-3);c.slip=Math.abs(vl);
    // move, sliding along walls
    const ox=c.x,oz=c.z,sp=Math.hypot(c.vx,c.vz);let nx=c.x+c.vx*dt,nz=c.z+c.vz*dt;
    // a car already stuck in something (a kerb it was parked over) can always drive out
    if(!hit(c,ox,oz,c.a)&&hit(c,nx,nz,c.a)){if(!hit(c,nx,oz,c.a)){nz=oz;c.vz*=-.2;c.vx*=.8}else if(!hit(c,ox,nz,c.a)){nx=ox;c.vx*=-.2;c.vz*=.8}else{nx=ox;nz=oz;c.vx*=-.25;c.vz*=-.25}if(c===me&&sp>7)crash(sp*.6);c.yr*=.5}
    c.x=nx;c.z=nz;bumps(c);
    // ride height, a fall off a ledge, nose and body lean
    const gy=ground(c.x,c.z)+.08;if(c.y>gy+.08||c.vy>0){c.vy=(c.vy||0)-20*dt;c.y+=c.vy*dt;if(c.y<=gy){c.y=gy;if(c===me&&c.vy<-7)crash(-c.vy*.5);c.vy=0}}else{c.y+=(gy-c.y)*Math.min(1,dt*14);c.vy=0}
    const hl=M.size[2]*.45,gf=ground(c.x+fx*hl,c.z+fz*hl),gb=ground(c.x-fx*hl,c.z-fz*hl),sl=Math.abs(gf-gb)<.6?Math.atan2(gb-gf,hl*2):0;
    c.pitch=(c.pitch||0)+((sl-Math.max(-.05,Math.min(.05,c.ac*.004)))-(c.pitch||0))*Math.min(1,dt*6);
    c.roll=(c.roll||0)+(Math.max(-.08,Math.min(.08,c.yr*vf*.006))-(c.roll||0))*Math.min(1,dt*5)};
  // ---- sound: an engine that climbs through gears, a horn; both go through the game's sound switch
  let AU=null;const audio=()=>{if(AU)return AU;try{const x=new(window.AudioContext||window.webkitAudioContext)(),g=x.createGain(),f=x.createBiquadFilter(),o=x.createOscillator(),o2=x.createOscillator();
      o.type='sawtooth';o2.type='square';f.type='lowpass';f.frequency.value=420;g.gain.value=0;o.connect(f);o2.connect(f);f.connect(g);g.connect(x.destination);o.start();o2.start();AU={x,g,f,o,o2}}catch(_){AU={}}return AU};
  const engine=(sp,thr,on)=>{const A=AU;if(!A||!A.x)return;const t=A.x.currentTime,top=me?me.M.top:30,gr=Math.min(4,Math.floor(sp/(top/5))),r=(sp-gr*top/5)/(top/5),hz=38+gr*6+r*58+Math.abs(thr)*8;
    A.o.frequency.setTargetAtTime(hz,t,.08);A.o2.frequency.setTargetAtTime(hz*.5,t,.08);A.f.frequency.setTargetAtTime(300+r*500+Math.abs(thr)*300,t,.1);A.g.gain.setTargetAtTime(on?.035+Math.abs(thr)*.03:0,t,.12)};
  const horn=(v=1)=>{const A=audio();if(!A.x)return;const x=A.x,t=x.currentTime,g=x.createGain(),f=x.createBiquadFilter();f.type='lowpass';f.frequency.value=1600;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.09*v,t+.02);g.gain.setValueAtTime(.09*v,t+.32);g.gain.linearRampToValueAtTime(0,t+.4);f.connect(g);g.connect(x.destination);
    for(const hz of[392,494]){const o=x.createOscillator();o.type='square';o.frequency.value=hz;o.connect(f);o.start(t);o.stop(t+.42)}};
  const crash=v=>{if(v<6)return;const A=audio();if(A.x){const x=A.x,t=x.currentTime,b=x.createBuffer(1,x.sampleRate*.25,x.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*(1-i/d.length)**2;const s=x.createBufferSource(),g=x.createGain();g.gain.value=Math.min(.35,v*.02);s.buffer=b;s.connect(g);g.connect(x.destination);s.start(t)}
    if(me){me.shake=Math.min(1,v/20)}};
  // ---- the speedo, and holding the right side of a phone screen for the handbrake
  const css=document.createElement('style');css.textContent=`#spd{display:none;position:fixed;z-index:2;right:max(18px,env(safe-area-inset-right));bottom:max(18px,env(safe-area-inset-bottom));min-width:84px;padding:6px 12px 2px;text-align:right;font:600 34px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.03em;color:var(--ink,#111014);background:var(--paper,#fff6e0);border:3px solid var(--ink,#111014);box-shadow:3px 3px 0 var(--ink,#111014);pointer-events:none}#spd small{font-size:16px;margin-left:4px}#spd.hb{background:var(--yel,#ffd21f)}body.driving #spd{display:block}body.idle #spd,body.paused #spd{opacity:0}@media(pointer:coarse){#spd{font-size:26px;min-width:64px;padding:4px 8px 1px}}`;document.head.appendChild(css);
  const spdEl=document.createElement('div');spdEl.id='spd';document.body.appendChild(spdEl);let spdT='';
  {let id=null,x0=0,y0=0,tm=0;addEventListener('pointerdown',e=>{if(!walk.drive||e.pointerType!=='touch'||id!==null||e.clientX<innerWidth*.45||e.target!==cv)return;id=e.pointerId;x0=e.clientX;y0=e.clientY;tm=setTimeout(()=>{if(id!==null)hb=true},180)},true);
   addEventListener('pointermove',e=>{if(e.pointerId===id&&Math.hypot(e.clientX-x0,e.clientY-y0)>16&&!hb){clearTimeout(tm);id=null}},true);
   const up=e=>{if(e.pointerId!==id)return;clearTimeout(tm);id=null;hb=false};addEventListener('pointerup',up,true);addEventListener('pointercancel',up,true)}
  addEventListener('keydown',e=>{if(walk.drive&&e.code==='KeyH'&&!e.repeat&&!/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)){hornT=.45;horn()}});
  // ---- getting in and out
  const yAt=(x,z)=>world.isLand(x,z)?hgt(x,z)+.58:17;
  const near=()=>{base();const p=hero.position;let best=null,bd=2.1;
    const test=(x,y,z,a,M,src)=>{const dx=Math.sin(a),dz=Math.cos(a),X=p.x-x,Z=p.z-z,d=Math.hypot(Math.max(0,Math.abs(X*dx+Z*dz)-M.size[2]/2),Math.max(0,Math.abs(X*dz-Z*dx)-M.size[0]/2));if(d<bd&&Math.abs(p.y-y)<2.2){bd=d;best=src}};
    if(carPts)for(const k of carPts.userData.NR){if(k.dx==null||k.gone||!byId[k.ty])continue;test(k.x,yAt(k.x,k.z),k.z,Math.atan2(k.dx,k.dz),byId[k.ty],{k,M:byId[k.ty]})}
    for(const c of parked)test(c.x,c.y,c.z,c.a,c.M,{c,M:c.M});return best};
  const fresh=(M,x,z,a,col)=>({M,x,z,a,col:col==null?0xd8d8d8:col,y:ground(x,z)+.08,vx:0,vz:0,vy:0,st:0,yr:0,roll:0,pitch:0});
  const enter=n=>{let c;
    if(n.k){const k=n.k,i=k.n,sp=(k.v||0)*(k.g||0);c=fresh(n.M,k.x,k.z,Math.atan2(k.dx,k.dz),k.col);c.vx=k.dx*sp;c.vz=k.dz*sp;c.y=Math.max(c.y,yAt(k.x,k.z)-.5);
      // lift it out of the traffic; that slot comes back as another car well away from you
      const q=k.c.q,j=q.indexOf(k);if(j>=0)q.splice(j,1);k.gone=true;k.x=k.dx=null;k.g=0;k.stop=false;
      co.position.set(0,-1e4,0);co.rotation.set(0,0,0);co.scale.set(1e-4,1e-4,1e-4);co.updateMatrix();carBody.setMatrixAt(i,co.matrix);carCab.setMatrixAt(i,co.matrix);const pa=carPts.geometry.attributes.position.array;pa[i*3]=pa[i*3+2]=0;pa[i*3+1]=-1e4;
      const r=carPts.userData.NR.indexOf(k);if(r>=0)carPts.userData.NR.splice(r,1)}
    else{c=n.c;parked.splice(parked.indexOf(c),1)}
    me=c;walk.drive=c;walk.swing=null;audio();hero.visible=shadow.visible=rope.visible=false;lastDist=look.dist;look.dist=Math.max(6.5,Math.min(20,c.M.size[2]*1.35+1.6));look.yaw=c.a+Math.PI;look.pitch=.2;
    document.body.classList.add('driving');ask('Get out');if(hintEl)hintEl.classList.add('off');
    if(!tipShown){tipShown=true;const ph=matchMedia('(pointer:coarse)').matches;toast(ph?'Joystick to drive. Hold the right side to drift. Tap Get out to leave.':'W drive, S brake, A D steer, Space drift, H horn, G gets you out')}};
  const leave=()=>{const c=me;if(!c)return;const fx=Math.sin(c.a),fz=Math.cos(c.a),rx=-fz,rz=fx,w=c.M.size[0]/2+.7;let spot=null;
    // the driver sits on the right (Mumbai drives on the left), so step out that side, else the other, else onto the roof
    for(const s of[1,-1]){for(const t of[.3,-.6,1.1,-1.4]){const x=c.x+rx*w*s+fx*t,z=c.z+rz*w*s+fz*t,g=gAt(x,z);if(world.isLand(x,z)&&world.hitAt(x,z,g)===0&&Math.abs(g-c.y)<1.4){spot=[x,g,z];break}}if(spot)break}
    if(!spot)spot=[c.x,c.y+c.M.size[1]+(c.M.size[4]||.6)+.1,c.z];
    hero.position.set(...spot);walk.v.set(c.vx*.25,0,c.vz*.25);walk.onG=false;walk.yaw=c.a;hero.rotation.set(0,c.a,0);hero.visible=shadow.visible=true;
    parked.push(c);if(parked.length>6)parked.shift();me=null;walk.drive=null;look.dist=lastDist;document.body.classList.remove('driving');ask('');engine(0,0,false)};
  const use=()=>{if(walk.drive){leave();return true}if(!walk.on||walk.fly||walk.ride||walk.boat||walk.swing)return false;const n=near();if(!n)return false;enter(n);return true};
  const prompt=()=>{if(!walk.on||walk.fly||walk.ride||walk.boat||!walk.onG)return'';const n=near();return n?'Drive the '+n.M.name:''};
  const reset=()=>{if(me){parked.push(me);me=null}walk.drive=null;document.body.classList.remove('driving');engine(0,0,false)};
  // ---- each frame you drive
  const dv2=new THREE.Vector3(),aim2=new THREE.Vector3();
  const step=dt=>{const c=me;if(!c){walk.drive=null;return}base();const k=walk.keys,j=walk.joy;dt=Math.min(dt,.05);
    const thr=Math.max(-1,Math.min(1,(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)-j.y)),str=Math.max(-1,Math.min(1,(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+j.x)),hand=!!k.Space||hb;
    const ox=c.x,oy=c.y,oz=c.z;sim(c,dt,Math.abs(thr)<.12?0:thr,Math.abs(str)<.1?0:str,hand);
    const sp=Math.hypot(c.vx,c.vz),p=hero.position;p.set(c.x,c.y,c.z);bodyY=c.y;hero.rotation.set(0,c.a,0);walk.yaw=c.a;walk.v.set(c.vx,0,c.vz);walk.onG=true;rope.visible=false;shadow.visible=false;hornT=Math.max(0,hornT-dt);
    // chase camera: swings in behind after you stop turning it, looks a little ahead, pulls back with speed
    const fx=Math.sin(c.a),fz=Math.cos(c.a),H=c.M.size[1]+(c.M.size[4]||.7)+.9;ctl.target.set(c.x+fx*1.5,c.y+H,c.z+fz*1.5);
    if(performance.now()-look.last>900){const back=c.vf<-2?c.a:c.a+Math.PI;look.yaw+=Math.atan2(Math.sin(back-look.yaw),Math.cos(back-look.yaw))*Math.min(1,dt*(sp>2?3:1));look.pitch+=(.2-look.pitch)*Math.min(1,dt*1.5)}
    {const cp=Math.cos(look.pitch),dist=look.dist*(1+Math.min(.45,sp/60)),tx=ctl.target.x,ty=ctl.target.y,tz=ctl.target.z,ex=Math.sin(look.yaw)*cp,ey=Math.sin(look.pitch),ez=Math.cos(look.yaw)*cp;let dd=dist;
     for(let s=1;s<=14;s++){const f=dist*s/14,x=tx+ex*f,y=ty+ey*f,z=tz+ez*f;if(world.topAt(x,z)>y-.5||y<gAt(x,z)+.3){dd=Math.max(3,f-.8);break}}
     dv2.set(tx+ex*dd,ty+ey*dd,tz+ez*dd);cam.position.x+=c.x-ox;cam.position.y+=c.y-oy;cam.position.z+=c.z-oz;cam.position.lerp(dv2,1-Math.exp(-dt*7));aim2.copy(ctl.target);
     if(c.shake>0){c.shake=Math.max(0,c.shake-dt*2.5);const s=c.shake*.25;aim2.x+=(Math.random()-.5)*s;aim2.y+=(Math.random()-.5)*s;aim2.z+=(Math.random()-.5)*s}cam.lookAt(aim2)}
    cam.fov+=(57+Math.min(24,sp*.55)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();
    sunL.position.copy(p).addScaledVector(U.uSun.value,60);sunL.target.position.copy(p);wind(0);engine(sp,thr,true);ask('Get out');
    const t=Math.round(sp*3.6)+'';if(t!==spdT){spdT=t;spdEl.textContent=t;const s=document.createElement('small');s.textContent='km/h';spdEl.append(s)}spdEl.classList.toggle('hb',hand&&sp>3)};
  // parked player cars roll to a stop after a knock or when you jump out moving
  const idle=dt=>{for(const c of parked)if(Math.hypot(c.vx||0,c.vz||0)>.05||c.vy){c.st=c.st||0;c.yr=c.yr||0;sim(c,Math.min(dt,.05),0,0,true)}};
  // ---- network: your car in the spare bytes; others' cars drawn in place of their hero
  const pack=d=>{const c=me;if(!c)return;d.setUint8(1,d.getUint8(1)&~1|2);d.setUint8(36,c.M.id);cl.set(c.M.tint?c.col:0xffffff);d.setUint8(37,cl.r*255|0);d.setUint8(38,cl.g*255|0);d.setUint8(39,cl.b*255|0);
    d.setInt16(40,Math.round(Math.max(-1,Math.min(1,c.st))*3e4),true);d.setInt16(42,Math.round(Math.max(-320,Math.min(320,c.vf||0))*100),true);d.setUint8(44,(hornT>0?1:0)|(hb||walk.keys.Space?2:0));d.setUint8(45,0);d.setUint8(46,0);d.setUint8(47,0)};
  const unpack=(d,s)=>{if(!(d.getUint8(1)&2))return;s.rope=0;s.ax=s.ay=s.az=0;s.drv={id:d.getUint8(36),col:(d.getUint8(37)<<16)|(d.getUint8(38)<<8)|d.getUint8(39),fl:d.getUint8(44)}};
  const them=(p,c,dt)=>{const D=c.drv,a=p.av;base();const M=D&&byId[D.id];if(!M){p._hn=0;return}a.root.visible=false;a.rope.visible=false;
    remote.push({M,x:c.x,y:c.y,z:c.z,a:c.ry,col:D.col,vx:0,vz:0});if(D.fl&1&&!p._hn){const d=Math.sqrt(p.d2||0);if(d<90)horn(1-d/100)}p._hn=D.fl&1};
  // ---- for other code (a car shop, say): add a model, leave a car by the road, or one right beside you
  const park=(key,o={})=>{base();const M=MODELS[key];if(!M)return null;const c=fresh(M,o.x,o.z,o.a||0,o.col);parked.push(c);if(parked.length>6)parked.shift();return c};
  const spawn=(key,col)=>{const p=hero.position,a=walk.yaw,fx=Math.sin(a),fz=Math.cos(a);for(const[t,s]of[[4,0],[0,3.2],[0,-3.2],[-4.5,0],[7,0]]){const x=p.x+fx*t-fz*s,z=p.z+fz*t+fx*s;base();const M=MODELS[key];if(!M)return null;const c=fresh(M,x,z,a,col);if(!hit(c,x,z,a))return park(key,{x,z,a,col})}return park(key,{x:p.x+fx*4,z:p.z+fz*4,a,col})};
  return{model,park,spawn,board:use,prompt,step,idle,draw,block,reset,pack,unpack,them,enter:c=>{if(parked.includes(c)&&walk.on&&!walk.drive)enter({c,M:c.M})},get car(){return me},get parked(){return parked},get models(){return MODELS}}})();
self.DRIVE=DRIVE;
