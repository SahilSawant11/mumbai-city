// ---- multiplayer (blender/real_net.js, added to marine-drive.html by patch_md.py): other players roaming Marine Drive with you.
// Players meet through the room server in server/ (a Cloudflare Worker). NET_URL is its address; ?net=wss://... in the page
// address overrides it, ?room=name puts friends in one room, ?name=... sets your name (or tap the players badge), ?solo turns it off.
// Each player sends where they are and how the hero is posed 10 times a second (48 bytes); the others are drawn about 0.12 s
// behind, smoothed between packets. Crowd, cars, footballs and the black hole stay local to each player.
const NET_URL='';
const NET=(()=>{const Q=new URLSearchParams(location.search),base=Q.get('net')||NET_URL;
  if(!base||Q.has('solo')||!THREE.SkeletonUtils||!window.WebSocket)return null;
  const lite=typeof LITE!=='undefined'&&LITE,MAXA=lite?6:12,SHA=lite?2:4,FAR=lite?160:260,DELAY=.12,SIZE=48,
    CLIPS=['Idle','Walk','Run','Jump','Swing','Hover','Fly'],COL=[0xff7a59,0x4fc3f7,0x9ccc65,0xffd54f,0xba68c8,0x4db6ac,0xf06292,0xff9e40];
  const store=k=>{try{return localStorage.getItem(k)||''}catch(_){return''}},keep=(k,v)=>{try{localStorage.setItem(k,v)}catch(_){}};
  let name=(Q.get('name')||store('mdName')).slice(0,16),ws=null,me=0,wait=1,retryAt=0,sendT=0;
  const room=(Q.get('room')||'').slice(0,24),P=new Map(),G=new THREE.Group(),buf=new ArrayBuffer(SIZE),dv=new DataView(buf),v1=new THREE.Vector3(),v2=new THREE.Vector3(),UPv=new THREE.Vector3(0,1,0);
  G.userData.noCast=true;scene.add(G);
  // badge: how many are here; tap it to set your name
  const el=document.createElement('button');el.style.cssText='position:fixed;z-index:3;top:12px;left:50%;transform:translateX(-50%);display:none;border:0;border-radius:14px;padding:5px 12px;font:600 14px system-ui,sans-serif;color:#fff;background:rgba(20,8,40,.55);cursor:pointer';
  document.body.appendChild(el);let badge='';
  el.addEventListener('click',e=>{e.stopPropagation();const n=prompt('Your name for other players',name);if(n===null)return;name=n.trim().slice(0,16);keep('mdName',name);if(ws&&ws.readyState===1)ws.send(JSON.stringify({t:'name',name}))});
  const url=()=>{const u=new URL(base,location.href);if(!/\/ws$/.test(u.pathname))u.pathname=u.pathname.replace(/\/$/,'')+'/ws';if(room)u.searchParams.set('room',room);if(name)u.searchParams.set('name',name);return u.href};
  // ---- players and their avatars: the hero model, visor and a touch of the suit in the player's colour, a name tag above
  const tag=p=>{const c=document.createElement('canvas'),g=c.getContext('2d');c.width=256;c.height=64;g.font='600 30px system-ui,sans-serif';const w=Math.min(236,g.measureText(p.name).width+48);
    g.fillStyle='rgba(20,8,40,.6)';g.beginPath();g.moveTo(128-w/2+16,8);g.arcTo(128+w/2,8,128+w/2,56,24);g.arcTo(128+w/2,56,128-w/2,56,24);g.arcTo(128-w/2,56,128-w/2,8,24);g.arcTo(128-w/2,8,128+w/2,8,24);g.fill();
    g.fillStyle='#'+new THREE.Color(p.col).getHexString();g.beginPath();g.arc(128-w/2+22,32,7,0,7);g.fill();g.fillStyle='#fff';g.textBaseline='middle';g.fillText(p.name,128-w/2+36,33,w-46);
    const s=p.av.tag;if(s.material.map)s.material.map.dispose();s.material.map=new THREE.CanvasTexture(c);s.material.needsUpdate=true};
  const mkAv=p=>{if(!HA.G)return null;const root=new THREE.Group(),pv=new THREE.Group(),sc=THREE.SkeletonUtils.clone(HA.G.scene),col=new THREE.Color(p.col),mats=[],meshes=[];let hand=null;
    pv.rotation.order='ZXY';pv.position.y=1;sc.position.y=-1;pv.add(sc);root.add(pv);
    sc.traverse(o=>{if(o.name==='handR')hand=o;if(!o.isSkinnedMesh)return;o.frustumCulled=false;const m0=o.material,m=m0.clone();m.onBeforeCompile=m0.onBeforeCompile;
      if(m.isMeshBasicMaterial)m.color.copy(col);else if(m.roughness>.7)m.color.lerp(col,.35);o.material=m;mats.push(m);meshes.push(o)});
    const mixer=new THREE.AnimationMixer(sc),acts={};HA.G.animations.forEach(c=>{const a=mixer.clipAction(c);a.play();a.setEffectiveWeight(c.name==='Idle'?1:0);acts[c.name]=a});
    const t=new THREE.Sprite(new THREE.SpriteMaterial({transparent:true,depthWrite:false}));t.position.y=2.35;t.scale.set(1.6,.4,1);root.add(t);
    const r=new THREE.Mesh(rope.geometry,rope.material);r.visible=false;G.add(root,r);
    const av={root,pv,mixer,acts,mats,meshes,hand,tag:t,rope:r};p.av=av;tag(p);return av};
  const drop=id=>{const p=P.get(id);if(!p)return;if(p.av){const a=p.av;G.remove(a.root,a.rope);a.mats.forEach(m=>m.dispose());a.tag.material.map&&a.tag.material.map.dispose();a.tag.material.dispose();a.mixer.stopAllAction()}P.delete(id)};
  const add=(id,nm)=>{let p=P.get(id);if(!p){p={id,name:nm||'Player '+id,col:COL[id%COL.length],snaps:[],last:0,av:null,cur:null,d2:0};P.set(id,p)}else if(nm&&nm!==p.name){p.name=nm;if(p.av)tag(p)}return p};
  const clear=()=>{for(const id of[...P.keys()])drop(id)};
  // ---- packets: 0 id (the server writes it), 1 flags (1 rope), 4..15 position, 16..23 angles x 10000, 24..30 clip weights x 255, 31..32 walk and run speed x 50, 36..47 rope anchor
  const ang=x=>Math.max(-32767,Math.min(32767,Math.round(Math.atan2(Math.sin(x),Math.cos(x))*1e4)));
  const pack=()=>{const h=hero.position,A=HA.a,sw=walk.swing&&rope.visible;dv.setUint8(0,0);dv.setUint8(1,sw?1:0);dv.setFloat32(4,h.x,true);dv.setFloat32(8,h.y,true);dv.setFloat32(12,h.z,true);
    dv.setInt16(16,ang(hero.rotation.y),true);dv.setInt16(18,ang(hero.rotation.x),true);dv.setInt16(20,ang(HA.pv.rotation.x),true);dv.setInt16(22,ang(HA.pv.rotation.z),true);
    CLIPS.forEach((k,i)=>dv.setUint8(24+i,A[k]?Math.round(Math.max(0,Math.min(1,A[k].getEffectiveWeight()))*255):0));
    dv.setUint8(31,Math.min(255,Math.round((A.Walk?A.Walk.timeScale:1)*50)));dv.setUint8(32,Math.min(255,Math.round((A.Run?A.Run.timeScale:1)*50)));
    const a=sw?walk.swing.A:h;dv.setFloat32(36,a.x,true);dv.setFloat32(40,a.y,true);dv.setFloat32(44,a.z,true)};
  const recv=b=>{if(b.byteLength!==SIZE)return;const d=new DataView(b),id=d.getUint8(0);if(!id||id===me)return;
    const s={t:performance.now()/1000,x:d.getFloat32(4,true),y:d.getFloat32(8,true),z:d.getFloat32(12,true),ry:d.getInt16(16,true)/1e4,rx:d.getInt16(18,true)/1e4,px:d.getInt16(20,true)/1e4,pz:d.getInt16(22,true)/1e4,
      w:CLIPS.map((_,i)=>d.getUint8(24+i)/255),ws:d.getUint8(31)/50,rs:d.getUint8(32)/50,rope:d.getUint8(1)&1,ax:d.getFloat32(36,true),ay:d.getFloat32(40,true),az:d.getFloat32(44,true)};
    if(!Number.isFinite(s.x+s.y+s.z+s.ax+s.ay+s.az)||Math.abs(s.x)+Math.abs(s.z)>1e5||Math.abs(s.y)>1e4)return;const p=add(id,'');p.snaps.push(s);if(p.snaps.length>10)p.snaps.shift();p.last=s.t};
  // ---- connection: opens once you start roaming, closes while the page is hidden, comes back with growing waits
  const connect=()=>{let w;try{w=new WebSocket(url())}catch(_){retryAt=performance.now()+3e4;return}ws=w;w.binaryType='arraybuffer';
    w.onopen=()=>{wait=1};
    w.onmessage=e=>{if(ws!==w)return;if(typeof e.data!=='string'){recv(e.data);return}let m;try{m=JSON.parse(e.data)}catch(_){return}
      if(m.t==='hi'){me=m.id;clear();(m.peers||[]).forEach(q=>add(q.id,q.name))}else if(m.t==='join')add(m.id,m.name);else if(m.t==='leave')drop(m.id);else if(m.t==='name')add(m.id,m.name)};
    w.onclose=()=>{if(ws!==w)return;ws=null;me=0;clear();retryAt=performance.now()+wait*1000;wait=Math.min(30,wait*2)};w.onerror=()=>{}};
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&ws){const w=ws;ws=null;me=0;clear();wait=1;retryAt=0;try{w.close()}catch(_){}}});
  // ---- each frame
  const lerpA=(a,b,t)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*t;
  const sample=(p,rt)=>{const S=p.snaps;let i=S.length-1;while(i>0&&S[i-1].t>rt)i--;const b=S[i],a=S[Math.max(0,i-1)];
    let t=a===b||b.t<=a.t?1:Math.max(0,Math.min(1,(rt-a.t)/(b.t-a.t)));if((a.x-b.x)**2+(a.y-b.y)**2+(a.z-b.z)**2>2500)t=1;
    const c=p.cur||(p.cur={w:[0,0,0,0,0,0,0]}),L=(k)=>a[k]+(b[k]-a[k])*t;
    c.x=L('x');c.y=L('y');c.z=L('z');c.ry=lerpA(a.ry,b.ry,t);c.rx=lerpA(a.rx,b.rx,t);c.px=lerpA(a.px,b.px,t);c.pz=lerpA(a.pz,b.pz,t);for(let k=0;k<7;k++)c.w[k]=a.w[k]+(b.w[k]-a.w[k])*t;
    c.ws=L('ws');c.rs=L('rs');c.rope=b.rope;c.ax=b.ax;c.ay=b.ay;c.az=b.az;return c};
  const pose=(p,dt)=>{const a=p.av,c=p.cur;a.root.visible=true;a.root.position.set(c.x,c.y,c.z);a.root.rotation.set(c.rx,c.ry,0);a.pv.rotation.x=c.px;a.pv.rotation.z=c.pz;
    CLIPS.forEach((k,i)=>{if(a.acts[k])a.acts[k].setEffectiveWeight(c.w[i])});if(a.acts.Walk)a.acts.Walk.timeScale=c.ws||1;if(a.acts.Run)a.acts.Run.timeScale=c.rs||1;a.mixer.update(dt);
    const d=Math.sqrt(p.d2),k=Math.max(1,Math.min(4,d/14));a.tag.scale.set(1.6*k,.4*k,1);a.tag.position.y=2.35+(k-1)*.25;
    if(c.rope){a.root.updateMatrixWorld(true);a.hand?a.hand.getWorldPosition(v1):v1.set(c.x,c.y+2.1,c.z);v2.set(c.ax,c.ay,c.az).sub(v1);const l=v2.length();a.rope.visible=l>.1;a.rope.position.copy(v1);a.rope.quaternion.setFromUnitVectors(UPv,v2.normalize());a.rope.scale.set(1,l,1)}else a.rope.visible=false};
  const hide=p=>{if(p.av){p.av.root.visible=false;p.av.rope.visible=false}};
  const near=[];
  const step=dt=>{const now=performance.now(),rt=now/1000-DELAY,c=cam.position;if(!walk.started)return;
    if(!ws&&!document.hidden&&now>=retryAt)connect();
    if(ws&&ws.readyState===1&&walk.on&&HA.m&&now-sendT>=100){sendT=now;pack();ws.send(buf)}
    near.length=0;for(const p of P.values()){if(!p.snaps.length||now/1000-p.last>3){hide(p);continue}sample(p,rt);p.d2=(p.cur.x-c.x)**2+(p.cur.z-c.z)**2;if(p.d2<FAR*FAR)near.push(p);else hide(p)}
    near.sort((a,b)=>a.d2-b.d2);near.forEach((p,i)=>{if(i>=MAXA||(!p.av&&!mkAv(p))){hide(p);return}pose(p,Math.min(dt,.1))});
    const n=ws&&me?P.size+1:0,t=n?(n===1?'Only you here':n+' players here')+(room?' · '+room:''):'';if(t!==badge){badge=t;el.textContent=t}const sh=walk.on&&n?'block':'none';if(el.style.display!==sh)el.style.display=sh};
  // nearby players cast shadows like the hero (called from the close shadow map)
  const shadow=cm=>{let k=0;const ac=ren.autoClear;ren.autoClear=false;for(const p of near){if(k>=SHA||p.d2>40*40)break;const a=p.av;if(!a||!a.root.visible)continue;k++;
    const ms=a.meshes.map(m=>m.material);a.meshes.forEach(m=>{m.material=dMatS});ren.render(a.root,cm);a.meshes.forEach((m,i)=>{m.material=ms[i]})}ren.autoClear=ac};
  return{step,shadow,get players(){return P},get id(){return me}}})();
