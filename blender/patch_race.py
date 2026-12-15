p='index.html';s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
R("@media(max-width:600px){h1","""#rhud{display:none;position:fixed;z-index:2;top:16px;left:50%;transform:translateX(-50%);padding:8px 20px 10px;border-radius:14px;text-align:center;font-variant-numeric:tabular-nums}
#rhud b{display:block;font:400 34px/1.1 'Rozha One',Georgia,serif}#rhud span{font-size:14px}
.racing #rhud{display:block}#gate{display:none;position:fixed;left:0;top:0;z-index:2;pointer-events:none;text-align:center;font-weight:600;font-size:14px;text-shadow:0 1px 4px #140e28,0 0 2px #140e28;font-variant-numeric:tabular-nums}
#gate i{display:block;width:0;height:0;margin:0 auto 4px;border:9px solid transparent;border-bottom:16px solid #ffb347;border-top:0}
#cnt{position:fixed;inset:0;z-index:2;display:grid;place-items:center;pointer-events:none;font:400 120px/1 'Rozha One',Georgia,serif;text-shadow:0 4px 24px #140e28;opacity:0;transition:opacity .25s}#cnt.on{opacity:1;transition:none}#cnt.sm{font-size:40px;align-items:start;padding-top:24vh}
#card{position:fixed;z-index:4;left:50%;top:50%;transform:translate(-50%,-50%);width:min(460px,calc(100% - 32px));max-height:calc(100% - 32px);overflow:auto;padding:22px 24px;border-radius:18px;background:rgba(20,14,40,.88)}
#card[hidden]{display:none}#card h2{font:400 30px/1.1 'Rozha One',Georgia,serif;margin:0 0 6px}#card p{margin:0 0 14px}#card .big{font:400 54px/1.1 'Rozha One',Georgia,serif;margin:0 0 4px;font-variant-numeric:tabular-nums}
#card button{background:rgba(255,255,255,.14)}#card button.go{background:#ff9a4d;color:#221430}#card .row{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
#card .crs{display:block;width:100%;text-align:left;border-radius:14px;padding:12px 16px;margin-bottom:10px;font-weight:400}#card .crs b{display:block;font-size:18px}
.racing .lab,.racing #raceb{display:none!important}@media(pointer:coarse){#card .kb{display:none}}
@media(max-width:600px){.racing #hint{top:100px}h1""")
R('<button class="glass" id="walk" aria-pressed="false">Play as the hero</button>','<button class="glass" id="walk" aria-pressed="false">Play as the hero</button><button class="glass" id="raceb">Kite race</button>')
R('<div id="hint" class="glass"></div>','<div id="hint" class="glass"></div>\n<div id="rhud" class="glass"><b>0:00.0</b><span></span></div><div id="gate"><i></i><span></span></div><div id="cnt" aria-live="polite"></div>\n<div id="card" class="glass" role="dialog" aria-label="Kite race" hidden></div>')
R("const S=run?78:32,a=look.pitch","const S=(run||race.on?78:32)*(1+.32*Math.min(1,race.boost)),a=look.pitch")
R("const walk={dj:true","const race={on:false,st:'',boost:0};\nconst walk={dj:true")
R("if(e.code==='Escape'){exitWalk();return}","if(e.code==='Escape'){if(!card.hidden)closeCard();else if(race.on)stopRace();else exitWalk();return}\n  if(e.code==='KeyR'&&!e.repeat){race.on?startRace(race.c):card.hidden?pickRace():closeCard();return}\n  if(e.code==='Enter'&&!card.hidden&&document.activeElement.tagName!=='BUTTON'){const g=card.querySelector('.go');if(g)g.click();return}")
R("const exitWalk=()=>{walk.on=false;","const exitWalk=()=>{if(race.on)stopRace();walk.on=false;")
R("['E','Swing'],['Esc','Exit']]","['E','Swing'],['R','Kite race'],['Esc','Exit']]")
R("['F','Stop flying']]:","...(race.on?[['R','Restart race'],['Esc','Quit race']]:[['F','Stop flying'],['R','Kite race']])]:")
R("if(walk.on)stepWalk(dt);\n","if(walk.on){if(race.on&&race.st==='count'){const k=walk.keys,j=walk.joy;walk.keys={};walk.joy={x:0,y:0};stepWalk(dt);walk.keys=k;walk.joy=j;hero.position.copy(race.p0);walk.v.set(0,0,0);walk.yaw=race.yaw}else stepWalk(dt);raceStep(dt)}\n")
R("mkPts(tops,()=>red,ptsMat(8,0,2));","mkPts(tops,()=>red,ptsMat(8,0,2));race.tops=tops;")
R("const clk=new THREE.Clock();",r"""// ---- Kite race: fly the rings, chased by a paper kite (your own best run once you have one)
const CRS=[
  {id:'necklace',n:"Queen's Necklace",d:'Gateway, Fort, CST, Wankhede, then low along Marine Drive',P:[[18.9222,72.8349,44],[18.9247,72.8325,36],[18.9285,72.8318,36],[18.9323,72.8316,34],[18.9372,72.8336,44],[18.9400,72.8353,70],[18.9428,72.8315,46],[18.9389,72.8258,78],[18.9385,72.8226,20],[18.9440,72.8224,15],[18.9495,72.8196,15],[18.9533,72.8150,17],[18.9560,72.8062,78]],m:[90,105,130]},
  {id:'sealink',n:'The Grand Run',d:'Gateway to the Bandra tower of the Sea Link, the whole coast in one go',P:[[18.9222,72.8349,44],[18.9247,72.8325,36],[18.9323,72.8316,34],[18.9400,72.8353,70],[18.9428,72.8315,46],[18.9389,72.8258,78],[18.9385,72.8226,20],[18.9470,72.8210,15],[18.9533,72.8150,17],[18.9560,72.8062,78],[18.9640,72.8035,30],[18.9745,72.8040,18],[18.9822,72.8075,40],[18.9925,72.8095,18],[19.0020,72.8120,18],[19.0120,72.8095,24],[19.0200,72.8118,34],'tower'],m:[200,230,285]}];
const RR0=15,card=$('#card'),rh=$('#rhud'),gateEl=$('#gate'),cntEl=$('#cnt'),MED=['Gold kite','Silver kite','Bronze kite'];
const fT=t=>{const m=Math.floor(t/60),q=t-m*60;return m+':'+(q<9.95?'0':'')+q.toFixed(1)},medal=(c,t)=>{const i=c.m.findIndex(x=>t<=x);return i<0?'':MED[i]};
// best times: kept privately for each player when the page can, else on this device
const best={};let rdb=null;
const gotBest=(id,b)=>{if(b&&b.t>0&&Array.isArray(b.g)&&(!best[id]||b.t<best[id].t)){best[id]={t:+b.t,g:b.g};if(!card.hidden&&card.dataset.k==='pick')pickRace()}};
CRS.forEach(c=>{try{gotBest(c.id,JSON.parse(localStorage.getItem('kite-'+c.id)))}catch(_){}});
(async()=>{try{if(!window.claude||!claude.use)return;const[db,user]=await Promise.all([claude.use('db'),claude.use('user')]);if(!db||!user)return;const id=await user.id();if(!id)return;
  for(const c of CRS){const r=db.doc('data/users/'+id+'/'+c.id),q=await r.get();if(q.exists)gotBest(c.id,q.data())}rdb=c=>db.doc('data/users/'+id+'/'+c.id)}catch(_){}})();
const saveBest=async c=>{const b=best[c.id];try{localStorage.setItem('kite-'+c.id,JSON.stringify(b))}catch(_){}if(rdb)try{await rdb(c).set(b)}catch(_){}};
// rings, hung with little paper kites
const kiteG=(s,A,B)=>{const g=new THREE.BufferGeometry(),q=[[0,1.15],[.85,.1],[0,-1.15],[-.85,.1]],P=[],K=[],a=new THREE.Color(A),b=new THREE.Color(B);for(let i=0;i<4;i++){const u=q[i],v=q[(i+1)%4],c=i%2?b:a;[[0,.1,.16],[u[0],u[1],0],[v[0],v[1],0]].forEach(t=>{P.push(t[0]*s,t[1]*s,t[2]*s);K.push(c.r,c.g,c.b)})}
  g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(K,3));g.computeVertexNormals();return g};
const basic=o=>new THREE.MeshBasicMaterial(Object.assign({side:THREE.DoubleSide,fog:false},o)),KP=[[0xff8a2b,0xfff0d0],[0x12b5a6,0xfff0d0],[0xe83a5f,0xffd24a],[0x4b5be8,0xffd24a]];
const rings=[0,1,2].map(n=>{const g=new THREE.Group(),t=new THREE.Mesh(new THREE.TorusGeometry(RR0,.55,8,72),basic({color:0xffffff})),h=new THREE.Mesh(new THREE.RingGeometry(RR0*.80,RR0,72),basic({color:0xffa040,transparent:true,opacity:.16,depthWrite:false,blending:THREE.AdditiveBlending}));g.add(t,h);
  for(let i=0;i<12;i++){const k=new THREE.Mesh(kiteG(1.5,...KP[i%4]),basic({vertexColors:true})),a=i*Math.PI/6;k.position.set(Math.cos(a)*(RR0+2.1),Math.sin(a)*(RR0+2.1),0);k.rotation.z=a-Math.PI/2;g.add(k)}
  g.visible=false;g.userData.noCast=true;g.userData.t=t;g.userData.h=h;scene.add(g);return g});
const burst=new THREE.Mesh(new THREE.TorusGeometry(RR0,.35,6,64),basic({color:0xffd9a0,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));burst.visible=false;burst.userData.noCast=true;scene.add(burst);
const kite=new THREE.Group(),kBody=new THREE.Mesh(kiteG(2.6,0xff5a2b,0x19c2b0),basic({vertexColors:true}));kite.add(kBody);const bows=[];for(let i=0;i<9;i++){const b=new THREE.Mesh(kiteG(.5,...KP[i%4]),basic({vertexColors:true}));bows.push(b);kite.add(b)}kite.visible=false;kite.userData.noCast=true;scene.add(kite);const kH=[];
const roofAt=(x,z)=>Math.max(gAt(x,z),0);
const layCourse=c=>{if(c.G)return;const pts=c.P.map(q=>{if(q==='tower'){const T=race.tops||[];const a=L(19.0200,72.8118),x=T[3]!=null?T[3]:a.x,z=T[5]!=null?T[5]:a.z,d=Math.hypot(x-a.x,z-a.z)||1;return new THREE.Vector3(x-(x-a.x)/d*45,42,z-(z-a.z)/d*45)}return L(q[0],q[1],q[2])});
  c.G=pts.map((p,i)=>{const A=pts[Math.max(0,i-1)],B=pts[Math.min(pts.length-1,i+1)],d=new THREE.Vector3(B.x-A.x,0,B.z-A.z).normalize();let t=0;for(let u=-RR0-3;u<=RR0+3;u+=3)for(let w=-18;w<=18;w+=6)t=Math.max(t,roofAt(p.x+d.z*u+d.x*w,p.z-d.x*u+d.z*w));p.y=Math.max(p.y,t+RR0+2.5);return{p,d}});
  const s0=c.G[0];c.p0=new THREE.Vector3(s0.p.x+420,38,s0.p.z+560);c.yaw=Math.atan2(s0.p.x-c.p0.x,s0.p.z-c.p0.z);s0.d.set(Math.sin(c.yaw),0,Math.cos(c.yaw));
  const cv2=new THREE.CatmullRomCurve3([c.p0,...c.G.map(g=>g.p)],false,'centripetal');c.len=cv2.getLength();const N=Math.round(c.len/14),Q=[];for(let i=0;i<=N;i++){const q=cv2.getPointAt(i/N);q.y=Math.max(q.y,roofAt(q.x,q.z)+7);Q.push(q)}
  for(let k=0;k<3;k++)for(let i=1;i<N;i++)Q[i].y=Math.max(Q[i].y,(Q[i-1].y+Q[i+1].y)/2);c.Q=Q};
const note=(f,t=0,d=.5,v=.12)=>{if(!wnd)return;const c=wnd.c,o=c.createOscillator(),g=c.createGain(),s=c.currentTime+t;o.type='triangle';o.frequency.value=f;g.gain.setValueAtTime(0,s);g.gain.linearRampToValueAtTime(v,s+.012);g.gain.exponentialRampToValueAtTime(.0005,s+d);o.connect(g);g.connect(c.destination);o.start(s);o.stop(s+d+.02)};
const SC=[0,2,4,7,9],say=(t,ms,sm)=>{cntEl.textContent=t;cntEl.className='on'+(sm?' sm':'');clearTimeout(say.h);say.h=setTimeout(()=>{cntEl.classList.remove('on')},ms)};
const closeCard=()=>{card.hidden=true};
const btn=(t,f,cl)=>{const b=document.createElement('button');b.textContent=t;if(cl)b.className=cl;b.addEventListener('click',f);return b},el=(t,x,cl)=>{const e=document.createElement(t);e.textContent=x;if(cl)e.className=cl;return e};
const showCard=k=>{card.dataset.k=k;card.textContent='';card.hidden=false;if(document.pointerLockElement)document.exitPointerLock()};
const pickRace=()=>{if(!world)return;showCard('pick');card.append(el('h2','Kite race'),el('p','Fly through the rings. Each one gives you a burst of speed, and a missed ring costs 3 seconds.'));
  CRS.forEach(c=>{const b=btn('',()=>startRace(c),'crs'),q=best[c.id];b.append(el('b',c.n),el('span',c.d+'. '+(q?'Your best: '+fT(q.t)+(medal(c,q.t)?', '+medal(c,q.t).toLowerCase():''):'Gold: '+fT(c.m[0]))));card.append(b)});
  const r=el('div','','row');r.append(btn('Close',closeCard));card.append(r)};
const startRace=c=>{if(!world)return;closeCard();if(!walk.on)enterWalk();layCourse(c);Object.assign(race,{on:true,st:'count',c,i:0,t:0,pen:0,boost:0,cd:3.6,last:9,rec:[],p0:c.p0,yaw:c.yaw,miss:0,gst:best[c.id]?best[c.id].g:null});
  hero.position.copy(c.p0);walk.v.set(0,0,0);walk.swing=null;walk.fly=false;setFly(true);walk.onG=false;walk.yaw=c.yaw;look.yaw=c.yaw+Math.PI;look.pitch=.16;look.dist=8;look.last=-1e9;cam.position.set(c.p0.x-Math.sin(c.yaw)*8,c.p0.y+4,c.p0.z-Math.cos(c.yaw)*8);race.pp=c.p0.clone();kH.length=0;
  document.body.classList.add('racing');showKeys();setRings();if(document.activeElement)document.activeElement.blur()};
const stopRace=()=>{race.on=false;race.st='';race.boost=0;rings.forEach(r=>{r.visible=false});burst.visible=kite.visible=false;gateEl.style.display='none';document.body.classList.remove('racing');cntEl.classList.remove('on');if(walk.on)showKeys()};
const setRings=()=>rings.forEach((r,n)=>{const g=race.c.G[race.i+n];r.visible=!!g;if(!g)return;r.position.copy(g.p);r.rotation.set(0,Math.atan2(g.d.x,g.d.z),0);const fin=race.i+n===race.c.G.length-1;r.userData.t.material.color.set(n?(fin?0xff6a8a:0x2f9d94):(fin?0xff5a7a:0xffb347));r.userData.h.visible=!n});
const ghostAt=(t,o)=>{const c=race.c;if(race.gst){const G=race.gst,n=G.length/3,f=Math.min(n-1.001,Math.max(0,t*5)),i=Math.floor(f)*3,k=f%1;o.set(G[i]+(G[i+3]-G[i])*k,G[i+1]+(G[i+4]-G[i+1])*k,G[i+2]+(G[i+5]-G[i+2])*k)}
  else{const Q=c.Q,T=c.m[1],u=Math.min(1,Math.max(0,t/T)),f=Math.min(Q.length-1.001,u*(Q.length-1)),i=Math.floor(f);o.lerpVectors(Q[i],Q[i+1],f%1)}return o};
const finish=()=>{const c=race.c,t=race.t+race.pen,old=best[c.id],nb=!old||t<old.t;if(nb){best[c.id]={t:Math.round(t*100)/100,g:race.rec};saveBest(c)}const m=medal(c,t),miss=race.miss;stopRace();[0,4,7,12].forEach((q,i)=>note(523*2**(q/12),i*.11,.9,.13));
  showCard('end');card.append(el('h2',m||'Finished'),el('p',fT(t),'big'),el('p',(nb?(old?'New best, '+(old.t-t).toFixed(1)+' seconds faster.':'First time on the board.'):(t-old.t).toFixed(1)+' seconds off your best of '+fT(old.t)+'.')+(miss?' '+miss+(miss>1?' missed rings':' missed ring')+' added '+miss*3+' seconds.':'')));
  const nx=c.m.filter(x=>x<t).pop();if(nx)card.append(el('p','Next: '+MED[c.m.indexOf(nx)].toLowerCase()+' at '+fT(nx)+'.'));
  const r=el('div','','row');r.append(btn('Race again',()=>startRace(c),'go'),btn('Other course',pickRace),btn('Keep flying',closeCard));card.append(r)};
const rv=new THREE.Vector3(),rq=new THREE.Vector3();
const raceStep=dt=>{race.boost=Math.max(0,race.boost-dt*.75);if(burst.visible){burst.scale.addScalar(dt*1.6);burst.material.opacity-=dt*1.8;if(burst.material.opacity<=0)burst.visible=false}
  if(!race.on)return;const c=race.c,p=hero.position;
  if(race.st==='count'){race.cd-=dt;const n=Math.ceil(race.cd);if(n!==race.last&&n<=3){race.last=n;if(n>0){say(n,700);note(440,0,.25)}}if(race.cd<=0){race.st='go';say('Go!',700);note(880,0,.6,.16);race.pp.copy(p)}}
  else{race.t+=dt;while(race.rec.length/3<=race.t*5)race.rec.push(Math.round(p.x*10)/10,Math.round(p.y*10)/10,Math.round(p.z*10)/10);
    const g=c.G[race.i],a=(race.pp.x-g.p.x)*g.d.x+(race.pp.z-g.p.z)*g.d.z,b=(p.x-g.p.x)*g.d.x+(p.z-g.p.z)*g.d.z;let hit=p.distanceTo(g.p)<RR0*.6,mis=false;
    if(a*b<=0&&a!==b){rv.lerpVectors(race.pp,p,a/(a-b));const e=rv.distanceTo(g.p);if(e<RR0+2.5)hit=true;else if(a<0&&e<220)mis=true}
    if(hit||mis){if(hit){race.boost=1.5;burst.position.copy(g.p);burst.rotation.set(0,Math.atan2(g.d.x,g.d.z),0);burst.scale.setScalar(1);burst.material.opacity=.9;burst.visible=true;const q=SC[race.i%5]+12*Math.floor(race.i/5);note(392*2**(q/12),0,.7);note(588*2**(q/12),.05,.6,.07)}
      else{race.pen+=3;race.miss++;say('Missed ring, +3 s',1100,true);note(160,0,.4,.14)}
      if(++race.i>=c.G.length){finish();return}setRings()}
    race.pp.copy(p)}
  // paper kite
  const T=race.st==='go'?race.t:0;ghostAt(T,rv);ghostAt(T+.25,rq);const u=U.uT.value;rv.y+=3.2+Math.sin(u*2.1)*.5;kite.visible=true;kBody.position.copy(rv);const hd=Math.atan2(rq.x-rv.x,rq.z-rv.z)||0;kBody.rotation.set(-.5+Math.sin(u*3)*.08,hd+Math.PI,Math.sin(u*1.7)*.22,'YXZ');
  kH.unshift(rv.clone());if(kH.length>60)kH.pop();let px=rv.x-Math.sin(hd)*1,py=rv.y-2.6,pz=rv.z-Math.cos(hd)*1;bows.forEach((b,i)=>{const w=Math.sin(u*5-i*.8)*.12*(i+1);b.position.set(px-Math.sin(hd)*i*1.15+Math.cos(hd)*w,py-i*.42+w*.4,pz-Math.cos(hd)*i*1.15-Math.sin(hd)*w);b.rotation.set(0,hd,i*1.1+w)});
  const gd=p.distanceTo(rv);kite.visible=gd>5;
  // clock
  const tt=fT(race.t+race.pen);if(rh.firstChild.textContent!==tt)rh.firstChild.textContent=tt;const g2=c.G[race.i];
  if((race.f=(race.f||0)+1)%8===0){let k=0,bd=1e18;if(race.st==='go'){const dt0=[];for(let q=-12;q<=12;q+=.5){ghostAt(race.t+q,rq);const e=rq.distanceToSquared(p);if(e<bd){bd=e;k=q}}}
    const tx='Ring '+(race.i+1)+' of '+c.G.length+(race.st==='go'&&bd<250*250?(Math.abs(k)<.5?', level with the kite':', '+Math.abs(k).toFixed(1)+' s '+(k>0?'ahead of':'behind')+(race.gst?' your best':' the kite')):'');if(rh.lastChild.textContent!==tx)rh.lastChild.textContent=tx}
  // pointer to the next ring
  const d=p.distanceTo(g2.p);cam.updateMatrixWorld();rv.copy(g2.p).applyMatrix4(cam.matrixWorldInverse);const bh2=rv.z>0;rq.copy(g2.p).project(cam);let x=rq.x,y=rq.y;if(bh2){x=-x;y=-y}const off=bh2||Math.abs(x)>.88||Math.abs(y)>.8;let an=0;
  if(off){const m=Math.max(Math.abs(x)/.88,Math.abs(y)/.8)||1;an=Math.atan2(x*innerWidth,y*innerHeight);x/=m;y/=m}else{y=Math.min(.8,y+RR0*1.5*cam.projectionMatrix.elements[5]/Math.max(1,-rv.z));an=Math.PI}
  gateEl.style.display=d<50?'none':'block';gateEl.style.transform=`translate(${(x+1)/2*innerWidth}px,${(1-y)/2*innerHeight}px) translate(-50%,-50%)`;gateEl.firstChild.style.transform=`rotate(${an}rad)`;const dtx=Math.round(d/10)*10+' m';if(gateEl.lastChild.textContent!==dtx)gateEl.lastChild.textContent=dtx;
  rings[0].userData.h.material.opacity=.14+.08*Math.sin(u*5)};
$('#raceb').addEventListener('click',()=>card.hidden?pickRace():closeCard());
const clk=new THREE.Clock();""")
R("const go=(i,now)=>{if(walk.on)exitWalk();","const go=(i,now)=>{if(walk.on)exitWalk();if(!card.hidden)closeCard();")
R("or press Play as the hero to run, jump and fly over the city.</p>","or press Play as the hero to run, jump and fly over the city. Kite race takes you through the landmarks against the clock.</p>")
open(p,'w').write(s)
