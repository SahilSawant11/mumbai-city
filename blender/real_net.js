// ---- multiplayer (blender/real_net.js, added to marine-drive.html by patch_md.py): other players roaming Marine Drive with you.
// Players meet through the room server in server/ (a Cloudflare Worker). NET_URL is its address; ?net=wss://... in the page
// address overrides it, ?room=name puts friends in one room, ?name=... sets your gamer tag, ?solo turns it off.
// Each player sends where they are and how the hero is posed 10 times a second (48 bytes); the others are drawn about 0.12 s
// behind, smoothed between packets. Crowd, cars, footballs and the black hole stay local to each player.
// Above each player: their gamer tag (a tick when signed in) and, for a few seconds, what they said. Tap a player for their card.
// The badge, chat panel, cards and profile are in blender/real_social.js (SOCIAL). Punch, kick, sit and hug are in blender/real_moves.js (MOVES).
const NET_URL='wss://mumbai-dusk-rooms.zrfrw7zkgh.workers.dev';
const NET=(()=>{const Q=new URLSearchParams(location.search),base=Q.get('net')||NET_URL;
  if(!base||Q.has('solo')||!THREE.SkeletonUtils||!window.WebSocket)return null;
  const lite=typeof LITE!=='undefined'&&LITE,MAXA=lite?6:12,SHA=lite?2:4,FAR=lite?160:260,DELAY=.12,SIZE=48,SAY=6,
    CLIPS=['Idle','Walk','Run','Jump','Swing','Hover','Fly'],COL=[0xff7a59,0x4fc3f7,0x9ccc65,0xffd54f,0xba68c8,0x4db6ac,0xf06292,0xff9e40];
  let ws=null,me=0,wait=1,retryAt=0,sendT=0;
  // phones (LITE): join the room a few seconds after you start roaming, and build other players' avatars one at a time,
  // so the city's own start-up and the room's arrivals don't land at once (iPhone Safari ran out of memory and reloaded)
  let t0=0,lastAv=0;
  const room=(Q.get('room')||'').slice(0,24),P=new Map(),G=new THREE.Group(),buf=new ArrayBuffer(SIZE),dv=new DataView(buf),v1=new THREE.Vector3(),v2=new THREE.Vector3(),UPv=new THREE.Vector3(0,1,0);
  G.userData.noCast=true;scene.add(G);
  const tx=o=>{if(ws&&ws.readyState===1)ws.send(JSON.stringify(o))};self.NETTX=tx;
  const url=()=>{const u=new URL(base,location.href);if(!/\/ws$/.test(u.pathname))u.pathname=u.pathname.replace(/\/$/,'')+'/ws';if(room)u.searchParams.set('room',room);if(SOCIAL.me.tag)u.searchParams.set('name',SOCIAL.me.tag);return u.href};
  // tell the room who you are: your tag (checked with Supabase when signed in) and, if you chose to, your socials
  const intro=async()=>{tx({t:'profile',s:SOCIAL.me.share?SOCIAL.me.s:{}});if(SOCIAL.me.v){const t=await SOCIAL.token();if(t)tx({t:'auth',token:t})}else tx({t:'name',name:SOCIAL.me.tag})};
  // ---- canvas sprites: the gamer tag, and a speech bubble
  // with the comic look on (body.comic) the tag is a yellow caption box and the bubble an inked speech balloon (blender/patch_comicui.py)
  const CO=()=>document.body.classList.contains('comic'),INK='#17131f';
  const rrp=(g,x,y,w,h,r)=>{g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()},rr=(g,x,y,w,h,r)=>{rrp(g,x,y,w,h,r);g.fill()};
  const paint=(s,c)=>{if(s.material.map)s.material.map.dispose();s.material.map=new THREE.CanvasTexture(c);s.material.needsUpdate=true};
  const tag=p=>{const co=CO(),c=document.createElement('canvas'),g=c.getContext('2d');c.width=512;c.height=128;g.scale(2,2);g.font=co?'32px Bangers,Mukta,system-ui,sans-serif':'600 30px Mukta,system-ui,sans-serif';const tw=Math.min(p.v?150:176,g.measureText(p.name).width),w=tw+(p.v?82:56);
    if(co){const x=128-w/2-2,y=7;g.fillStyle=INK;g.fillRect(x+5,y+5,w,44);g.fillStyle='#ffc91f';g.fillRect(x,y,w,44);g.lineWidth=4;g.strokeStyle=INK;g.strokeRect(x+2,y+2,w-4,40)}
    else{g.fillStyle='rgba(14,8,26,.86)';rr(g,128-w/2,8,w,48,24);g.lineWidth=2.5;g.strokeStyle='rgba(255,255,255,.85)';rrp(g,128-w/2+1.25,9.25,w-2.5,45.5,22.75);g.stroke()}
    g.fillStyle='#'+new THREE.Color(p.col).getHexString();g.beginPath();g.arc(128-w/2+22,32,7,0,7);g.fill();if(co){g.lineWidth=3;g.strokeStyle=INK;g.stroke()}g.fillStyle=co?INK:'#fff';g.textBaseline='middle';g.fillText(p.name,128-w/2+36,co?31:33,tw);
    if(p.v){const x=128-w/2+36+tw+16;g.fillStyle='#1d9bf0';g.beginPath();g.arc(x,32,11,0,7);g.fill();g.strokeStyle='#fff';g.lineWidth=3.5;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(x-5,32);g.lineTo(x-1.5,36);g.lineTo(x+5.5,27.5);g.stroke()}
    paint(p.av.tag,c)};
  const bubble=(s,text)=>{const co=CO(),c=document.createElement('canvas'),g=c.getContext('2d'),F=co?'700 28px "Comic Neue",Mukta,system-ui,sans-serif':'500 28px Mukta,system-ui,sans-serif',W=440;c.width=1024;g.scale(2,2);g.font=F;
    const lines=[];let cur='';for(const w of text.split(' ')){const t=cur?cur+' '+w:w;if(g.measureText(t).width<=W||!cur)cur=t;else{lines.push(cur);cur=w}if(lines.length===3)break}if(cur&&lines.length<3)lines.push(cur);
    if(lines.length===3&&lines.join(' ').length<text.length)lines[2]=lines[2].replace(/.{0,2}$/,'…');
    const lw=Math.min(W,Math.max(...lines.map(l=>g.measureText(l).width))),h=lines.length*36+24;c.height=(h+16)*2;g.setTransform(2,0,0,2,0,0);g.font=F;
    if(co){const tail=(a,b,t)=>{g.beginPath();g.moveTo(a,h-b);g.lineTo(252,h+t);g.lineTo(512-a-8,h-b)};g.fillStyle='#fff';g.strokeStyle=INK;g.lineWidth=4;g.lineJoin='round';
      tail(240,3,13);g.fill();g.stroke();rrp(g,256-lw/2-18,3,lw+36,h-5,22);g.fill();g.stroke();tail(244,6,9);g.fill()}
    else{g.fillStyle='rgba(255,255,255,.94)';rr(g,256-lw/2-16,0,lw+32,h,18);g.beginPath();g.moveTo(244,h-1);g.lineTo(256,h+14);g.lineTo(268,h-1);g.fill()}
    g.fillStyle='#17131f';g.textBaseline='middle';g.textAlign='center';lines.forEach((l,i)=>g.fillText(l,256,12+18+i*36,W));
    paint(s,c);s.userData.h=c.height/512;s.visible=true};
  // tags and bubbles live in their own small scene, drawn over the finished frame (NET.over, after the colour grading, glow and comic
  // ink that made them faint), at a fixed size on screen so they stay sharp near and far
  const OV=new THREE.Scene(),TAGPX=matchMedia('(pointer:coarse)').matches?26:30,BUBPX=TAGPX*8.4,px=h=>h/innerHeight*2*Math.tan(cam.fov*Math.PI/360);
  const sprite=()=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({transparent:true,depthWrite:false,depthTest:false,fog:false,toneMapped:false,sizeAttenuation:false}));s.center.set(.5,0);s.visible=false;OV.add(s);return s};
  const mine={b:sprite(),until:0};
  // a comic burst word where a punch or kick lands (comic look only): a different word and colour each time, popping out tilted
  const POWS=[sprite(),sprite(),sprite()],powC={},PW=['POW!','WHAM!','SMACK!','KAPOW!'],KW=['BAM!','THWACK!','WHUMP!','KRAK!'],
    PC=[['#ffc91f','#ff3b30'],['#29e3ff','#ff2bd6'],['#ff2bd6','#ffe600'],['#b6ff3b','#2b6bff']];let powI=0;
  const powTex=(k,ci)=>{const id=k+ci;if(powC[id])return powC[id];const[c1,c2]=PC[ci];const c=document.createElement('canvas'),g=c.getContext('2d'),w=c.width=c.height=128;g.translate(w/2,w/2);g.scale(.5,.5);
    const star=(r1,r2)=>{g.beginPath();for(let i=0;i<24;i++){const r=i%2?r2:r1*(.86+.14*Math.sin(i*7.3)),a=i/24*Math.PI*2;g.lineTo(Math.cos(a)*r,Math.sin(a)*r)}g.closePath()};
    g.lineJoin='round';star(122,78);g.fillStyle=INK;g.fill();star(112,70);g.fillStyle=c1;g.fill();star(84,56);g.fillStyle=c2;g.fill();
    g.rotate(-.12);g.font=(k.length>5?'50px':'64px')+' Bangers,Mukta,system-ui,sans-serif';g.textAlign='center';g.textBaseline='middle';g.lineWidth=10;g.strokeStyle=INK;g.strokeText(k,0,4);g.fillStyle='#fff';g.fillText(k,0,4);
    return powC[id]=new THREE.CanvasTexture(c)};
  const pow=(x,y,z,kick)=>{if(!CO())return;const s=POWS[powI++%POWS.length],W=kick?KW:PW;const wi=Math.random()*W.length|0;s.material.map=powTex(W[wi],(wi+(kick?2:0))%PC.length);s.material.rotation=(Math.random()-.5)*.6;s.material.needsUpdate=true;s.position.set(x,y,z);s.center.set(.5,.5);s.userData.t=0;s.visible=true};
  const powStep=dt=>{for(const s of POWS){if(!s.visible)continue;const t=s.userData.t+=dt;if(t>.6){s.visible=false;continue}const k=px(TAGPX)*(t<.06?2+t*80:t<.14?6.8-(t-.06)*22:5)*(t>.45?1-(t-.45)/.15*.4:1);s.scale.set(k,k,1);s.material.opacity=t>.45?1-(t-.45)/.15:1}};
  // ---- players and their avatars: the hero model, visor and a touch of the suit in the player's colour
  const mkAv=p=>{if(!HA.G)return null;const root=new THREE.Group(),pv=new THREE.Group(),sc=THREE.SkeletonUtils.clone(HA.G.scene),col=new THREE.Color(p.col),mats=[],meshes=[];let hand=null;
    pv.rotation.order='ZXY';pv.position.y=1;sc.position.y=-1;pv.add(sc);root.add(pv);
    sc.traverse(o=>{if(o.name==='handR')hand=o;if(!o.isSkinnedMesh)return;o.frustumCulled=false;const m0=o.material,m=m0.clone();m.onBeforeCompile=m0.onBeforeCompile;
      if(m.isMeshBasicMaterial)m.color.copy(col);else if(m.roughness>.7)m.color.lerp(col,.35);o.material=m;mats.push(m);meshes.push(o)});
    const mixer=new THREE.AnimationMixer(sc),acts={};HA.G.animations.forEach(c=>{const a=mixer.clipAction(c);a.play();a.setEffectiveWeight(c.name==='Idle'?1:0);acts[c.name]=a});
    const t=sprite(),bb=sprite();
    const r=new THREE.Mesh(rope.geometry,rope.material);r.visible=false;G.add(root,r);
    const av={root,pv,sc,mixer,acts,mats,meshes,hand,tag:t,bub:bb,rope:r};p.av=av;tag(p);if(p.said&&performance.now()/1000<p.said.until)bubble(bb,p.said.text);return av};
  const drop=id=>{const p=P.get(id);if(!p)return;if(p.av){const a=p.av;G.remove(a.root,a.rope);OV.remove(a.tag,a.bub);a.mats.forEach(m=>m.dispose());[a.tag,a.bub].forEach(s=>{s.material.map&&s.material.map.dispose();s.material.dispose()});a.mixer.stopAllAction()}P.delete(id)};
  const add=(id,nm,v,s)=>{let p=P.get(id);if(!p){p={id,name:nm||'Player '+id,v:!!v,s:s&&typeof s==='object'?s:{},col:COL[id%COL.length],snaps:[],last:0,av:null,cur:null,d2:0,said:null};P.set(id,p)}
    else if(nm&&(nm!==p.name||!!v!==p.v)){p.name=nm;p.v=!!v;if(p.av)tag(p)}return p};
  // the comic switch changed: redraw tags and any bubble on screen, once the comic fonts are in
  const reink=()=>{const now=performance.now()/1000;for(const p of P.values())if(p.av){tag(p);if(p.said&&now<p.said.until)bubble(p.av.bub,p.said.text)}if(mine.t&&now<mine.until)bubble(mine.b,mine.t)};
  addEventListener('mdcomic',()=>{const f=document.fonts;(CO()&&f&&f.load?Promise.all([f.load('32px Bangers'),f.load('700 28px "Comic Neue"')]):Promise.resolve()).then(reink,reink)});
  const clear=()=>{for(const id of[...P.keys()])drop(id)};
  const say=(id,text)=>{const now=performance.now()/1000;if(id===me){bubble(mine.b,text);mine.t=text;mine.until=now+SAY;SOCIAL.message({id,name:SOCIAL.me.tag||'You',v:SOCIAL.me.v,col:COL[id%COL.length]},text);return}
    const p=P.get(id);if(!p||SOCIAL.blocked(id))return;p.said={text,until:now+SAY};if(p.av)bubble(p.av.bub,text);SOCIAL.message(p,text)};
  // ---- packets: 0 id (the server writes it), 1 flags (1 rope), 2 move, 3 move time x 100, 4..15 position, 16..23 angles x 10000, 24..30 clip weights x 255,
  // 31..32 walk and run speed x 50, 33 move weight x 255, 34 who the move is for (hug or hit), 35 hits landed (counts up), 36..47 rope anchor
  const ang=x=>Math.max(-32767,Math.min(32767,Math.round(Math.atan2(Math.sin(x),Math.cos(x))*1e4)));
  const pack=()=>{const h=hero.position,A=HA.a,sw=walk.swing&&rope.visible;dv.setUint8(0,0);dv.setUint8(1,sw?1:0);dv.setFloat32(4,h.x,true);dv.setFloat32(8,h.y,true);dv.setFloat32(12,h.z,true);
    dv.setInt16(16,ang(hero.rotation.y),true);dv.setInt16(18,ang(hero.rotation.x),true);dv.setInt16(20,ang(HA.pv.rotation.x),true);dv.setInt16(22,ang(HA.pv.rotation.z),true);
    CLIPS.forEach((k,i)=>dv.setUint8(24+i,A[k]?Math.round(Math.max(0,Math.min(1,A[k].getEffectiveWeight()))*255):0));
    dv.setUint8(31,Math.min(255,Math.round((A.Walk?A.Walk.timeScale:1)*50)));dv.setUint8(32,Math.min(255,Math.round((A.Run?A.Run.timeScale:1)*50)));
    const M=MOVES.out();dv.setUint8(2,M.m);dv.setUint8(3,Math.round(Math.max(0,Math.min(2.55,M.t))*100));dv.setUint8(33,Math.round(Math.max(0,Math.min(1,M.w))*255));dv.setUint8(34,M.tg&255);dv.setUint8(35,M.hs&255);
    const a=sw?walk.swing.A:h;dv.setFloat32(36,a.x,true);dv.setFloat32(40,a.y,true);dv.setFloat32(44,a.z,true)};
  const recv=b=>{if(b.byteLength!==SIZE)return;const d=new DataView(b),id=d.getUint8(0);if(!id||id===me)return;
    const s={t:performance.now()/1000,x:d.getFloat32(4,true),y:d.getFloat32(8,true),z:d.getFloat32(12,true),ry:d.getInt16(16,true)/1e4,rx:d.getInt16(18,true)/1e4,px:d.getInt16(20,true)/1e4,pz:d.getInt16(22,true)/1e4,
      w:CLIPS.map((_,i)=>d.getUint8(24+i)/255),ws:d.getUint8(31)/50,rs:d.getUint8(32)/50,rope:d.getUint8(1)&1,ax:d.getFloat32(36,true),ay:d.getFloat32(40,true),az:d.getFloat32(44,true),
      mv:d.getUint8(2),mt:d.getUint8(3)/100,mw:d.getUint8(33)/255,tg:d.getUint8(34),hs:d.getUint8(35)};
    if(!Number.isFinite(s.x+s.y+s.z+s.ax+s.ay+s.az)||Math.abs(s.x)+Math.abs(s.z)>1e5||Math.abs(s.y)>1e4)return;const p=add(id,'');p.snaps.push(s);if(p.snaps.length>10)p.snaps.shift();p.last=s.t;MOVES.got(p,s)};
  // ---- connection: opens once you start roaming, closes while the page is hidden, comes back with growing waits
  const str=(x,n)=>typeof x==='string'?x.slice(0,n):'';
  const connect=()=>{let w;try{w=new WebSocket(url())}catch(_){retryAt=performance.now()+3e4;return}ws=w;w.binaryType='arraybuffer';
    w.onopen=()=>{wait=1};
    w.onmessage=e=>{if(ws!==w)return;if(typeof e.data!=='string'){recv(e.data);return}let m;try{m=JSON.parse(e.data)}catch(_){return}if(!m||typeof m!=='object')return;
      if(m.t==='hi'){me=m.id;clear();(Array.isArray(m.peers)?m.peers:[]).forEach(q=>add(q.id,str(q.name,16),q.v,q.s));intro();SOCIAL.connected()}
      else if(m.t==='join')add(m.id,str(m.name,16),m.v,m.s);
      else if(m.t==='leave'){drop(m.id);SOCIAL.left(m.id)}
      else if(m.t==='name')add(m.id,str(m.name,16),m.v);
      else if(m.t==='profile'){const p=P.get(m.id);if(p)p.s=m.s&&typeof m.s==='object'?m.s:{}}
      else if(m.t==='chat'&&typeof m.text==='string')say(m.id,m.text.slice(0,120));
      else if(m.t==='authed'&&!m.ok)SOCIAL.note('Couldn\'t confirm your sign-in, so others see you as a guest.');
      else if(m.t==='err'&&m.why==='slow')SOCIAL.note('Slow down a little, then try again.')};
    w.onclose=()=>{if(ws!==w)return;ws=null;me=0;clear();retryAt=performance.now()+wait*1000;wait=Math.min(30,wait*2)};w.onerror=()=>{}};
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&ws){const w=ws;ws=null;me=0;clear();wait=1;retryAt=0;try{w.close()}catch(_){}}});
  Object.assign(SOCIAL.hooks,{send:tx,me:()=>me,col:()=>COL[me%COL.length],room:()=>room,list:()=>[...P.values()].filter(p=>p.snaps.length),changed:intro});
  // tap a player (or their tag) to open their card; on a computer this comes before the click that locks the mouse
  const near=[],pv3=new THREE.Vector3();
  cv.addEventListener('click',e=>{if(!walk.on||!me||look.moved>=4||document.pointerLockElement===cv)return;const r=cv.getBoundingClientRect();let best=null,bd=40*40;
    for(const p of near){const a=p.av;if(!a||!a.root.visible)continue;for(const[y,up]of[[1,0],[2.35,TAGPX/2]]){pv3.copy(a.root.position);pv3.y+=y;pv3.project(cam);if(pv3.z>1)continue;
      const dx=(pv3.x+1)/2*r.width+r.left-e.clientX,dy=(1-pv3.y)/2*r.height+r.top-up-e.clientY,d=dx*dx+dy*dy;if(d<bd){bd=d;best=p}}}
    if(best){e.stopImmediatePropagation();SOCIAL.card(best)}},true);
  // ---- each frame
  const lerpA=(a,b,t)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*t;
  const sample=(p,rt)=>{const S=p.snaps;let i=S.length-1;while(i>0&&S[i-1].t>rt)i--;const b=S[i],a=S[Math.max(0,i-1)];
    let t=a===b||b.t<=a.t?1:Math.max(0,Math.min(1,(rt-a.t)/(b.t-a.t)));if((a.x-b.x)**2+(a.y-b.y)**2+(a.z-b.z)**2>2500)t=1;
    const c=p.cur||(p.cur={w:[0,0,0,0,0,0,0]}),L=(k)=>a[k]+(b[k]-a[k])*t;
    c.x=L('x');c.y=L('y');c.z=L('z');c.ry=lerpA(a.ry,b.ry,t);c.rx=lerpA(a.rx,b.rx,t);c.px=lerpA(a.px,b.px,t);c.pz=lerpA(a.pz,b.pz,t);for(let k=0;k<7;k++)c.w[k]=a.w[k]+(b.w[k]-a.w[k])*t;
    c.ws=L('ws');c.rs=L('rs');c.rope=b.rope;c.ax=b.ax;c.ay=b.ay;c.az=b.az;
    // the move goes with the older packet, its clock running on from there
    c.mv=a.mv;c.mt=a.mv===b.mv?a.mt+Math.max(0,rt-a.t):a.mt;c.mw=a.mv===b.mv?L('mw'):a.mw;c.tg=b.tg;return c};
  // the tag stands on a point above the head; a bubble sits on top of the tag (or of that point), sized to its text
  const label=(t,b,x,y,z,said,o)=>{const T=px(TAGPX),B=px(BUBPX);if(t){t.position.set(x,y,z);t.scale.set(T*4,T,1);t.material.opacity=o;t.visible=true}
    if(said){const h=b.userData.h||.2;b.position.set(x,y,z);b.scale.set(B,B*h,1);b.center.set(.5,t?-T*1.12/(B*h):0);b.material.opacity=o;b.visible=true}else b.visible=false};
  const pose=(p,dt,now)=>{const a=p.av,c=p.cur;a.root.visible=true;a.root.position.set(c.x,c.y,c.z);a.root.rotation.set(c.rx,c.ry,0);a.pv.rotation.x=c.px;a.pv.rotation.z=c.pz;{const hv=c.w[5]||0;a.pv.position.y=1+(hv>.02?Math.sin(now*2.3+(a.ph||(a.ph=1+Math.random()*6)))*.07*hv:0)}
    CLIPS.forEach((k,i)=>{if(a.acts[k])a.acts[k].setEffectiveWeight(c.w[i])});if(a.acts.Walk)a.acts.Walk.timeScale=c.ws||1;if(a.acts.Run)a.acts.Run.timeScale=c.rs||1;a.mixer.update(dt);MOVES.them(a,c,dt);
    const d=Math.sqrt(p.d2);label(a.tag,a.bub,c.x,c.y+2.35,c.z,p.said&&now<p.said.until,d<120?1:Math.max(.55,1-(d-120)/(FAR-120)*.45));
    if(c.rope){a.root.updateMatrixWorld(true);a.hand?a.hand.getWorldPosition(v1):v1.set(c.x,c.y+2.1,c.z);v2.set(c.ax,c.ay,c.az).sub(v1);const l=v2.length();a.rope.visible=l>.1;a.rope.position.copy(v1);a.rope.quaternion.setFromUnitVectors(UPv,v2.normalize());a.rope.scale.set(1,l,1)}else a.rope.visible=false};
  const hide=p=>{if(p.av){p.av.root.visible=false;p.av.rope.visible=false;p.av.tag.visible=p.av.bub.visible=false}};
  const step=dt=>{const now=performance.now(),rt=now/1000-DELAY,c=cam.position;if(!walk.started)return;
    if(!t0)t0=now;if(!ws&&!document.hidden&&now>=retryAt&&(!lite||now-t0>6000))connect();
    if(ws&&ws.readyState===1&&walk.on&&HA.m&&now-sendT>=100){sendT=now;pack();ws.send(buf)}
    near.length=0;for(const p of P.values()){if(!p.snaps.length||now/1000-p.last>3||SOCIAL.blocked(p.id)){hide(p);continue}sample(p,rt);p.d2=(p.cur.x-c.x)**2+(p.cur.z-c.z)**2;if(p.d2<FAR*FAR)near.push(p);else hide(p)}
    near.sort((a,b)=>a.d2-b.d2);near.forEach((p,i)=>{if(i>=MAXA||(!p.av&&(lite&&now-lastAv<1500||!(lastAv=now,mkAv(p))))){hide(p);return}pose(p,Math.min(dt,.1),now/1000)});
    // your own bubble, above your hero
    const h=hero.position;label(null,mine.b,h.x,h.y+2.45,h.z,walk.on&&now/1000<mine.until,1);powStep(Math.min(dt,.1));
    const n=ws&&me?P.size+1:0;SOCIAL.bar(n?(n===1?'Only you here':n+' players here')+(room?' · '+room:''):'',!!(walk.on&&n))};
  // nearby players cast shadows like the hero (called from the close shadow map); their tag and bubble don't
  const shadow=cm=>{let k=0;const ac=ren.autoClear;ren.autoClear=false;for(const p of near){if(k>=SHA||p.d2>40*40)break;const a=p.av;if(!a||!a.root.visible)continue;k++;
    const ms=a.meshes.map(m=>m.material);a.meshes.forEach(m=>{m.material=dMatS});ren.render(a.root,cm);a.meshes.forEach((m,i)=>{m.material=ms[i]})}ren.autoClear=ac};
  // tags and bubbles, drawn over the finished frame (called right after the last pass in post())
  const over=()=>{if(!walk.on)return;const ac=ren.autoClear;ren.autoClear=false;ren.render(OV,cam);ren.autoClear=ac};
  return{step,shadow,over,pow,get players(){return P},get id(){return me}}})();
