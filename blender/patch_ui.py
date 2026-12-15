p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---------- styles
cut("<link href=\"https://fonts.googleapis.com/css2","\n<style>",'<link href="https://fonts.googleapis.com/css2?family=Mukta:wght@500;700;800&display=swap" rel="stylesheet">')
cut(":root{color-scheme:dark}","</style></head>",""":root{color-scheme:dark;--ink:#17131f;--board:#ffc91f;--red:#d92b23;--paper:#fff}
*{box-sizing:border-box;min-width:0}
html,body{margin:0;height:100%;background:#2a1c48;color:#fff;font:500 16px/1.45 Mukta,system-ui,sans-serif;overflow:hidden}
canvas{position:fixed;inset:0;display:block;width:100%;height:100%;touch-action:none}
a{color:inherit}
button{font:700 17px/1.1 Mukta,sans-serif;min-height:44px;border:0;cursor:pointer;color:inherit;background:none}
button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid var(--red);outline-offset:3px}
.board{background:var(--board);color:var(--ink);border-radius:5px;box-shadow:inset 0 0 0 5px var(--board),inset 0 0 0 8px var(--ink),0 10px 30px rgba(20,8,40,.45)}
#hud{position:fixed;z-index:2;left:max(24px,env(safe-area-inset-left));top:max(24px,env(safe-area-inset-top));width:min(380px,calc(100% - 48px))}
#hud .board{padding:20px 28px 18px;text-align:center}
h1{margin:0;font-weight:800;font-size:46px;line-height:1}h1 span{display:block;font-size:68px;line-height:1.08}
#hud .board p{margin:8px 0 0;font-weight:700;font-size:17px;line-height:1.25}
.go{background:var(--red);color:#fff;border-radius:5px;padding:0 26px;min-height:58px;font-size:21px;box-shadow:0 8px 22px rgba(20,8,40,.4)}.go:hover{background:#b81f18}
#hud .go{width:100%;margin-top:12px}
#bar{position:fixed;z-index:2;left:0;right:0;bottom:0;background:var(--paper);color:var(--ink);display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 36px;align-items:center;padding:14px max(24px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(24px,env(safe-area-inset-left))}
.line{display:flex;overflow-x:auto;scrollbar-width:none}.line::-webkit-scrollbar{display:none}
.line button{flex:1 0 92px;position:relative;padding:0 4px;text-align:center;font-size:15px;line-height:1.15;min-height:70px;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:1px}
.line button::before{content:'';position:absolute;left:0;right:0;top:8px;height:7px;background:var(--red)}.line button:first-child::before{left:50%}.line button:last-child::before{right:50%}
.line button::after{content:'';order:-1;position:relative;width:23px;height:23px;margin-bottom:5px;border-radius:50%;background:#fff;border:5px solid var(--ink);flex:none}
.line button:hover::after{background:var(--board)}.line button[aria-pressed=true]::after{background:var(--board);border-color:var(--red)}
.line small{font-size:13px;font-weight:500}
label{display:flex;align-items:center;gap:12px;font-weight:700;min-height:44px}
input[type=range]{appearance:none;-webkit-appearance:none;width:150px;height:12px;border-radius:9px;background:linear-gradient(90deg,#ff9d4a,#c2437c 45%,#1d1c52)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:26px;height:26px;border-radius:50%;background:#fff;border:5px solid var(--ink)}input[type=range]::-moz-range-thumb{width:16px;height:16px;border-radius:50%;background:#fff;border:5px solid var(--ink)}
.credit{grid-column:1/-1;margin:0;font-size:13px;line-height:1.35}
#msg{position:fixed;inset:0;z-index:3;display:grid;place-items:center;pointer-events:none;font-size:19px;font-weight:700}
#labs{position:fixed;inset:0;z-index:1;pointer-events:none;overflow:hidden}
.lab{position:absolute;left:0;top:0;font-size:15px;font-weight:700;line-height:1;white-space:nowrap;padding-bottom:15px;text-shadow:0 0 4px rgba(30,12,55,.95),0 1px 10px rgba(30,12,55,.8)}.lab::after{content:'';position:absolute;left:50%;bottom:0;width:2px;height:12px;margin-left:-1px;background:#fff}
#here{display:none;position:fixed;z-index:2;left:max(20px,env(safe-area-inset-left));top:max(20px,env(safe-area-inset-top));padding:13px 22px 11px;text-align:center;min-width:170px}
#here b{display:block;font-size:25px;line-height:1.1;font-weight:800}#here span{font-weight:700;font-size:16px;line-height:1.15}
#alt{display:none;position:fixed;z-index:2;left:50%;bottom:26px;transform:translateX(-50%);font-size:17px;font-weight:700;text-align:center;font-variant-numeric:tabular-nums;text-shadow:0 1px 8px rgba(30,12,55,.9)}#alt b{font-size:42px;font-weight:800;line-height:1}
#hint{display:none;position:fixed;z-index:2;left:max(20px,env(safe-area-inset-left));bottom:22px;transition:opacity .6s;text-shadow:0 1px 6px rgba(30,12,55,.95)}#hint.off{opacity:0}
dl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:7px 12px;margin:0;align-items:center}dt{display:flex;gap:4px;justify-content:flex-end}dd{margin:0;font-weight:700}
kbd{font:800 15px/1 Mukta,sans-serif;background:#fff;color:var(--ink);border-radius:4px;min-width:27px;padding:6px 7px 5px;text-align:center;text-shadow:none;box-shadow:0 3px 0 var(--ink)}
#menu{display:none;position:fixed;z-index:2;right:max(20px,env(safe-area-inset-right));top:max(20px,env(safe-area-inset-top));background:var(--paper);color:var(--ink);border-radius:5px;padding:0 18px;box-shadow:0 8px 22px rgba(20,8,40,.4)}
#pause{position:fixed;inset:0;z-index:4;display:none;background:rgba(36,14,66,.62);overflow:auto;padding:20px}
.paused #pause{display:grid}
.sheet{margin:auto;width:min(860px,100%);background:var(--paper);color:var(--ink);border-radius:6px;overflow:hidden;box-shadow:0 24px 70px rgba(20,8,40,.6)}
.sheet header{background:var(--board);padding:20px 30px 16px;border-bottom:8px solid var(--ink);display:flex;flex-wrap:wrap;gap:10px 20px;align-items:center;justify-content:space-between}
h2{margin:0;font-size:38px;font-weight:800;line-height:1.05}h3{margin:0 0 12px;font-size:20px;font-weight:800}
.keys{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 40px;padding:24px 30px}
.keys dt{min-width:112px;justify-content:flex-start}.trip{padding:20px 30px 22px;background:#f0eef4}.sheet footer{display:flex;flex-wrap:wrap;gap:12px 28px;justify-content:space-between;align-items:center;padding:14px 30px 18px}.sheet footer button{text-decoration:underline;text-underline-offset:4px}
#joy{display:none;position:fixed;left:24px;bottom:34px;width:124px;height:124px;border-radius:50%;z-index:2;touch-action:none;background:rgba(255,255,255,.22);border:4px solid #fff}
#knob{position:absolute;left:36px;top:36px;width:44px;height:44px;border-radius:50%;background:var(--board);border:4px solid var(--ink);pointer-events:none}
#jump,#swing{display:none;position:fixed;right:24px;bottom:34px;z-index:2;touch-action:none;width:84px;height:84px;border-radius:50%;background:var(--paper);color:var(--ink);border:4px solid var(--ink)}#swing{bottom:130px;background:var(--board)}
.walking #hud,.walking #bar{display:none}.walking #here,.walking #hint,.walking #menu{display:block}.walking.flying #alt{display:block}
@media(pointer:coarse){.walking #joy,.walking #jump,.walking #swing{display:block}.walking #hint{display:none}.walking.flying #alt{bottom:auto;top:96px}}
@media(max-width:820px){#bar{grid-template-columns:minmax(0,1fr)}.line button{flex-basis:86px}}
@media(max-width:600px){#hud{left:16px;top:16px;width:calc(100% - 32px)}h1{font-size:32px}h1 span{font-size:46px}#bar{padding-inline:16px}.keys{grid-template-columns:minmax(0,1fr)}.keys,.trip,.sheet header,.sheet footer{padding-inline:20px}#here b{font-size:20px}#here{min-width:0}}
@media(prefers-reduced-motion:reduce){#hint{transition:none}}
""")
cut('<div id="hud" class="glass">','<script src="https://cdnjs',"""<div id="hud"><div class="board"><h1><span lang="mr">मुंबई</span> Mumbai at dusk</h1><p>Roam the real streets, on foot or in the air</p></div>
<button id="walk" class="go">Start roaming</button></div>
<div id="msg">Loading Mumbai map data…</div>
<div id="bar"><div id="views" class="line"></div>
<label>Dusk <input id="tod" type="range" min="0" max="1" step="0.01" value="0.08" aria-label="Time of day"> Night</label>
<p class="credit">Streets and about 7,000 buildings from map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>. Gaps are filled with invented buildings; shops and some heights are made up.</p></div>
<div id="here" class="board"><b lang="mr"></b><span></span></div><div id="alt"></div>
<button id="menu">Menu</button>
<div id="joy" aria-hidden="true"><div id="knob"></div></div>
<button id="jump">Jump</button><button id="swing">Fly</button>
<div id="hint"></div>
<div id="pause" role="dialog" aria-modal="true" aria-labelledby="pt"><div class="sheet"><header><h2 id="pt">Taking a break</h2><button id="resume" class="go">Keep roaming</button></header>
<div class="keys"><section><h3>On foot</h3><dl id="kf"></dl></section><section><h3>In the air</h3><dl id="ka"></dl></section></div>
<div class="trip"><h3>Get off at</h3><div id="stops" class="line"></div></div>
<footer><label>Dusk <input id="tod2" type="range" min="0" max="1" step="0.01" value="0.08" aria-label="Time of day"> Night</label><button id="leave">Back to the title screen</button></footer></div></div>
""")
s=s.replace("a masked hero you can run, jump and fly over the city with","a hero in black you can run, jump and fly over the city with, local trains, landmarks such as CSMT, Wankhede and the Sea Link")
R("$('#tod').addEventListener('input',e=>setT(+e.target.value));","['#tod','#tod2'].forEach(q=>$(q).addEventListener('input',e=>{setT(+e.target.value);$('#tod').value=$('#tod2').value=e.target.value}));")
# ---------- logic
R("walkBtn.setAttribute('aria-pressed','true');walkBtn.textContent='Exit';\n","\n")
cut("const hintEl=$('#hint');let altEl=null;","const exitWalk=","""const hintEl=$('#hint'),altEl=$('#alt'),hereEl=$('#here');let hintT=0;
const KF=[['W A S D','Walk'],['Shift','Run'],['Space','Jump, twice to take off'],['F','Fly'],['E','Swing'],['Esc','Menu']],KA=[['W','Forward, where you look'],['A D','Turn'],['Space','Higher'],['C','Lower'],['Shift','Faster'],['F','Land']];
const keyList=(el,K)=>{el.textContent='';K.forEach(([a,b])=>{const t=document.createElement('dt'),e=document.createElement('dd');a.split(' ').forEach(k=>{const q=document.createElement('kbd');q.textContent=k;t.append(q)});e.textContent=b;el.append(t,e)})};
keyList($('#kf'),KF);keyList($('#ka'),KA);
const showKeys=()=>{const d=document.createElement('dl');keyList(d,walk.fly?KA:KF);hintEl.textContent='';hintEl.append(d);hintEl.classList.remove('off');clearTimeout(hintT);hintT=setTimeout(()=>hintEl.classList.add('off'),14000);document.body.classList.toggle('flying',walk.fly)};
const pause=on=>{if(on&&!walk.on)return;walk.pause=on;walk.keys={};document.body.classList.toggle('paused',on);if(on){if(document.pointerLockElement)document.exitPointerLock();$('#resume').focus()}else if(document.activeElement)document.activeElement.blur()};
document.addEventListener('pointerlockchange',()=>{if(!document.pointerLockElement&&walk.on&&!walk.pause)pause(true)});
$('#resume').addEventListener('click',()=>{pause(false);showKeys()});$('#menu').addEventListener('click',()=>pause(true));$('#leave').addEventListener('click',()=>go(START));
""")
R("const exitWalk=()=>{walk.on=false;","const exitWalk=()=>{pause(false);walk.on=false;")
R("  walkBtn.setAttribute('aria-pressed','false');walkBtn.textContent='Play as the hero';document.body.classList.remove('walking')};","  document.body.classList.remove('walking','flying')};")
R("walkBtn.addEventListener('click',()=>walk.on?go(0):enterWalk());","walkBtn.addEventListener('click',enterWalk);")
cut("if(altEl&&walk.fly){const t=","\n  sunL.position","if(walk.fly){const a=Math.max(0,Math.round(p.y)),t=a+'|'+Math.round(v.length()*3.6);if(walk.altT!==t){walk.altT=t;const q=document.createElement('b');q.textContent=a+' m';altEl.textContent='';altEl.append(q,document.createElement('br'),Math.round(v.length()*3.6)+' km/h')}}")
R("if(e.code==='Escape'){exitWalk();return}","if(e.code==='Escape'){pause(!walk.pause);return}if(walk.pause)return;")
R("document.querySelectorAll('[data-v]').forEach(b=>b.setAttribute('aria-pressed','false'));\n","\n") if s.count("document.querySelectorAll('[data-v]').forEach(b=>b.setAttribute('aria-pressed','false'));\n")==1 else None
# labels: plain lettering, nearest first, never on top of each other
cut("const drawLabels=()=>","\n\n// ---- Camera views","""const lq=[];
const HERE=[['मरीन ड्राइव्ह','Marine Drive',18.9410,72.8232],['नरीमन पॉइंट','Nariman Point',18.9262,72.8225],['चर्चगेट','Churchgate',18.9345,72.8268],['वानखेडे','Wankhede Stadium',18.9389,72.8258],['छत्रपती शिवाजी महाराज टर्मिनस','CSMT',18.9400,72.8350],['फोर्ट','Fort',18.9335,72.8350],['काळा घोडा','Kala Ghoda',18.9280,72.8325],['गेटवे ऑफ इंडिया','Gateway of India',18.9220,72.8343],['कुलाबा','Colaba',18.9100,72.8180],['गिरगाव चौपाटी','Girgaon Chowpatty',18.9545,72.8135],['गिरगाव','Girgaon',18.9530,72.8200],['मलबार हिल','Malabar Hill',18.9550,72.8035],['ग्रँट रोड','Grant Road',18.9640,72.8165],['मुंबई सेंट्रल','Mumbai Central',18.9700,72.8195],['हाजी अली','Haji Ali',18.9810,72.8100],['महालक्ष्मी','Mahalaxmi',18.9825,72.8235],['लोअर परळ','Lower Parel',18.9950,72.8290],['वरळी','Worli',19.0030,72.8165],['सी लिंक','Sea Link',19.0280,72.8150],['दादर','Dadar',19.0180,72.8430],['माहीम','Mahim',19.0400,72.8400],['वांद्रे','Bandra',19.0540,72.8300],['भायखळा','Byculla',18.9760,72.8330],['मशीद बंदर','Masjid Bunder',18.9520,72.8380]].map(h=>[h[0],h[1],L(h[2],h[3])]);let hN=0,hW='';
const drawLabels=()=>{lq.length=0;labs.forEach(o=>{const{d,p}=o;pv.copy(p).project(cam);o.z=cam.position.distanceTo(p);o.x=(pv.x+1)/2*innerWidth;o.y=(1-pv.y)/2*innerHeight;o.v=pv.z<1&&Math.abs(pv.x)<1.05&&Math.abs(pv.y)<1.05&&o.z<9000&&o.z>(walk.on?260:0)});
  labs.slice().sort((a,b)=>a.z-b.z).forEach(o=>{if(o.v)for(const q of lq)if(Math.abs(q.x-o.x)<130&&Math.abs(q.y-o.y)<32){o.v=false;break}if(o.v)lq.push(o);o.d.style.display=o.v?'':'none';if(o.v)o.d.style.transform=`translate(${o.x}px,${o.y}px) translate(-50%,-100%)`});
  if(walk.on&&!(hN++%20)){const p=hero.position;let b=null,e=1e18;HERE.forEach(h=>{const q=(h[2].x-p.x)**2+(h[2].z-p.z)**2;if(q<e){e=q;b=h}});if(b&&b[1]!==hW){hW=b[1];hereEl.children[0].textContent=b[0];hereEl.children[1].textContent=b[1]}}};""")
cut("const VW=[[","const reduce=","""// name, Marathi name, camera, camera target, where the hero gets off, what the hero faces, start flying
const VW=[['Gateway','गेटवे',L(18.9190,72.8378,38),L(18.9222,72.8342,12),[18.9228,72.8335],[18.9220,72.8347]],
  ['Nariman Point','नरीमन पॉइंट',L(18.9318,72.8165,46),L(18.9270,72.8212,52),[18.9300,72.8226],[18.9272,72.8210]],
  ['CSMT','सीएसएमटी',L(18.9404,72.8334,30),L(18.9400,72.8360,27),[18.9402,72.8344],[18.9400,72.8360]],
  ['Wankhede','वानखेडे',L(18.9362,72.8222,95),L(18.9390,72.8260,8),[18.9372,72.8242],[18.9389,72.8258]],
  ['Marine Drive','मरीन ड्राइव्ह',L(18.9380,72.8185,40),L(18.9470,72.8235,10),[18.9410,72.8238],[18.9300,72.8225]],
  ['Chowpatty','चौपाटी',L(18.9565,72.8055,140),L(18.9330,72.8225,0),[18.9535,72.8155],[18.9470,72.8160]],
  ['Worli','वरळी',L(18.9950,72.7950,160),L(18.9990,72.8230,120),[19.0035,72.8160],[19.0150,72.8140]],
  ['Sea Link','सी लिंक',L(19.0312,72.8120,42),L(19.0362,72.8166,56),[19.0322,72.8135],[19.0359,72.8167],60],
  ['Whole city','संपूर्ण शहर',L(18.8650,72.7750,3200),L(18.9650,72.8250,0)]],START=5;
""")
R("$('#views').innerHTML=VW.map((w,i)=>`<button class=\"glass\" data-v=\"${i}\">${w[0]}</button>`).join('');","""$('#views').innerHTML=VW.map((w,i)=>`<button data-v="${i}">${w[0]}<small lang="mr">${w[1]}</small></button>`).join('');
$('#stops').innerHTML=VW.map((w,i)=>w[4]?`<button data-s="${i}">${w[0]}<small lang="mr">${w[1]}</small></button>`:'').join('');
const dropAt=i=>{const[,,,,[la,lo],[fa,fo],alt]=VW[i],t=L(la,lo),f=L(fa,fo);let b=null,d=1e18;if(!alt)world.roads.forEach(l=>{for(let k=0;k<l.length-2;k+=2){const dx=l[k+2]-l[k],dz=l[k+3]-l[k+1],n=Math.hypot(dx,dz)||1,u=Math.max(0,Math.min(1,((t.x-l[k])*dx+(t.z-l[k+1])*dz)/(n*n)));for(const s of[-9,-6,6,9]){const x=l[k]+dx*u-dz/n*s,z=l[k+1]+dz*u+dx/n*s,y=gAt(x,z),e=(x-t.x)**2+(z-t.z)**2;if(e<d&&world.isLand(x,z)&&y<hgt(x,z)+1.2){d=e;b=[x,y,z]}}}});
  if(!b)b=[t.x,alt||gAt(t.x,t.z),t.z];if(walk.fly)setFly(false);hero.position.set(b[0],b[1]+.1,b[2]);walk.v.set(0,0,0);walk.swing=null;walk.safe=null;if(alt){setFly(true);walk.v.set(0,0,0)}
  walk.yaw=Math.atan2(f.x-b[0],f.z-b[2]);hero.rotation.y=walk.yaw;look.yaw=walk.yaw+Math.PI;look.pitch=alt?.05:.12;cam.position.set(b[0]-Math.sin(walk.yaw)*7,b[1]+3.4,b[2]-Math.cos(walk.yaw)*7);ctl.target.set(b[0],b[1]+1.4,b[2])};
document.querySelectorAll('[data-s]').forEach(b=>b.addEventListener('click',()=>{dropAt(+b.dataset.s);pause(false);showKeys()}));""")
R("const[,p,t]=VW[i];","const[,,p,t]=VW[i];")
R("go(0,true);","go(START,true);")
# ---------- sky: strokes filtered by pixel size, so no combing
R("float m=fbm(q),b=vn(q*vec2(2.2,26.))*.6+vn(q*vec2(5.,61.)+9.)*.4,e=m+(b-.5)*.19;","float fy=length(vec2(length(dFdx(q)),length(dFdy(q))));float f1=1.-smoothstep(.25,.8,fy*26.),f2=1.-smoothstep(.25,.8,fy*61.);float m=fbm(q),b=.5+(vn(q*vec2(2.2,26.))-.5)*.6*f1+(vn(q*vec2(5.,61.)+9.)-.5)*.4*f2,e=m+(b-.5)*.19;{float pd=clamp(fwidth(e)*.9,0.,.12);lo-=pd;hi+=pd;}")
R("new THREE.ShaderMaterial({uniforms:U,side:THREE.BackSide,depthWrite:false,\n","new THREE.ShaderMaterial({uniforms:U,side:THREE.BackSide,depthWrite:false,extensions:{derivatives:true},\n")
# ---------- finish: softer wet road, cleaner darks
R("rc=mix(texture2D(tS,uv).rgb,rc,smoothstep(.85,1.,uv.y));break;}","{vec3 sc=vec3(0.);float br=clamp(uFoc/d*.016*(1.+t*.35),1.,9.);for(int k=0;k<7;k++){float o=float(k)-3.;sc+=min(texture2D(tS,uv+uPx*br*vec2(mod(float(k),2.)*.8-.4,o)).rgb,3.);}rc=mix(sc/7.,rc,smoothstep(.85,1.,uv.y));}break;}")
R("clamp(wet*fr*(1.-smoothstep(150.,260.,d)),0.,.9)","clamp(wet*fr*(1.-smoothstep(150.,260.,d))*.74,0.,.72)")
R("vec3(.90,.84,1.22),vec3(.86,.92,1.18),uNight)+vec3(.010,.004,.030)","vec3(.95,.88,1.12),vec3(.88,.93,1.15),uNight)+vec3(.008,.004,.020)")
# ---------- hero: true black
R("uZen*.35+rm*(uZen*.55+directionalLights[0].color*.16*s)","uZen*.12+rm*(uZen*.28+directionalLights[0].color*.20*s)")
R("c*=mix(vec3(1.),vec3(.95,.98,1.10),legs2);","c=mix(c,vec3(dot(c,vec3(.33)))*mix(1.,.72,legs2)*vec3(1.04,1.,.98),1.-skin);")
# ---------- trains do not go through the shadow scaler
R("m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.count=0;scene.add(m);return m}),q=new THREE.Object3D();let T0=0;","m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.count=0;m.userData.noCast=true;scene.add(m);return m}),q=new THREE.Object3D();let T0=0;")
# ---------- Sea Link stays: ribbons that never get thinner than a pixel
R("  {const A=C.seaLink[0],B=C.seaLink[1],at2=","""  const stayM=new THREE.ShaderMaterial({uniforms:Object.assign({uH:{value:700}},U),transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:`uniform float uH;attribute vec3 aO;attribute vec2 aQ;varying vec3 vW;varying float vA;void main(){vec4 w=modelMatrix*vec4(position,1.),a=viewMatrix*w,b=viewMatrix*modelMatrix*vec4(aO,1.);vW=w.xyz;vec4 p=projectionMatrix*a;vec2 s=normalize(cross(normalize(b.xyz-a.xyz),normalize(a.xyz)).xy+1e-6);float px=max(-a.z,.1)*2./(projectionMatrix[1][1]*uH),w0=.13,hw=max(w0,px*.95);vA=mix(.42,1.,clamp(w0/hw,0.,1.));a.xy+=s*aQ.x*hw;gl_Position=projectionMatrix*a;}`,
    fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,uFog;uniform float uNight,uFogD;varying vec3 vW;varying float vA;${FOG}void main(){vec3 c=vec3(.95,.90,.84)*(uAmb*1.2+uSunCol*.55)+vec3(1.,.8,.5)*uNight*.25;gl_FragColor=vec4(mix(c,uFog,fogF(vW)),vA);}`});
  stayM.uniforms.uH={get value(){return innerHeight}};
  const stays=(m,S)=>{const P=[],O=[],Q=[],I=[];S.forEach(([a,b],i)=>{for(const[u,v,f]of[[a,b,1],[b,a,-1]])for(const s of[-1,1]){P.push(...u);O.push(...v);Q.push(s*f,0)}const k=i*4;I.push(k,k+1,k+2,k+1,k+3,k+2)});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aO',new THREE.Float32BufferAttribute(O,3));g.setAttribute('aQ',new THREE.Float32BufferAttribute(Q,2));g.setIndex(I);const q=new THREE.Mesh(g,stayM);q.frustumCulled=false;q.userData.noCast=true;q.position.copy(m.position);q.rotation.copy(m.rotation);scene.add(q)};
  const fan=(H,half,kz,yo,reach,ns)=>{const S=[];for(const sx of[1,-1])for(const e of[half-2.2,2])for(const sy of[1,-1])for(let k=0;k<ns;k++){const f=(k+1)/ns;S.push([[sx*1.2,H*(kz+.02+(.95-kz)*f),-(yo+sy*.9)],[sx*e,18,-(yo+sy*reach*(.1+.9*f))]])}return S};
  {const A=C.seaLink[0],B=C.seaLink[1],at2=""")
R("lmPut(k,x,0,z,a+Math.PI);","{const m=lmPut(k,x,0,z,a+Math.PI);stays(m,h>100?fan(128,24,.70,0,236,22):[...fan(58,23,.72,-75,70,10),...fan(58,23,.72,75,70,10)])}")
R("?v=5'","?v=6'",s.count("?v=5'"))
open(p,'w').write(s)
p='blender/landmarks.py';s=open(p).read()
i=s.index("    for sx in (1,-1):\n        for edge in (half-2.2,2.0):");j=s.index("tower(128,24",i);s=s[:i]+s[j:]
open(p,'w').write(s)
p='blender/hero.py';s=open(p).read()
R("Ve((0,.010,-.032))","Ve((0,.010,-.046))")
i=s.index("loft('Neck',")
s=s[:i]+"""# one shirt: body and sleeves fused, then relaxed, so the shoulder runs into the sleeve
T3=[o for o in parts if o.name.startswith(('TeeBody','TeeArm'))]; parts=[o for o in parts if o not in T3]
bpy.ops.object.select_all(action='DESELECT')
for o in T3: o.select_set(True)
bpy.context.view_layer.objects.active=T3[0]; bpy.ops.object.join(); o=bpy.context.object
k=o.modifiers.new('r','REMESH'); k.mode='VOXEL'; k.voxel_size=.0075; bpy.ops.object.modifier_apply(modifier='r')
g=o.vertex_groups.new(name='shz')
for v in o.data.vertices: g.add([v.index],G(v.co.z-1.40,.075)*G(abs(v.co.x)-.175,.07),'REPLACE')
k=o.modifiers.new('q','SMOOTH'); k.factor=.6; k.iterations=26; k.vertex_group='shz'; bpy.ops.object.modifier_apply(modifier='q')
k=o.modifiers.new('q2','SMOOTH'); k.factor=.5; k.iterations=3; bpy.ops.object.modifier_apply(modifier='q2')
V=[tuple(v.co) for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
finish('Shirt',V,F,TEE,['hips','spine','chest','armL','armR'],sub=0,power=5)
"""+s[i:]
s=s.replace("(L(A,E,.67),.060,.065)],TEE,['chest','arm'+s],n=24,capb=False,","(L(A,E,.67),.060,.065)],TEE,['chest','arm'+s],n=24,")
open(p,'w').write(s)
