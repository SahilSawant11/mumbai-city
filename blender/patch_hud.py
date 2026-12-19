# marine-drive.html: one cleaner interface so the city is the star. Run last (blender/md.sh does).
# Title screen: no yellow board and no white bar, just a slanted name, a Play button and a short map credit over the live view.
# In game: the place name shows for a few seconds when you reach a new spot, then fades; Menu, Players and Chat are small chips
# top right; phone buttons are dark round buttons with a neon ring in an arc around Jump.
# Look: an original comic-book style: ink outlines, flat print colours, halftone dots and yellow caption boxes. No backdrop filter, no blur on moving things.
# The menu's Comic look switch now changes only the 3D shading; the interface and the tags over players are always comic.
# Fonts: Teko SemiBold (titles, buttons) and Nunito (text), both SIL Open Font License, from Google Fonts. All lettering sits level: nothing is tilted. Marathi stays in Mukta.
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_hud: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)


# drop every body.comic rule from the page style: the comic switch no longer restyles the interface
a=s.index('<style>'); b=s.index('</style>',a)
st=re.sub(r'body\.comic[^{}]*\{[^{}]*\}','',s[a:b])
st=st.replace('@media(pointer:fine){}','')
s=s[:a]+st+s[b:]

# ---- markup
R('<div id="hud"><div class="board"><h1><span lang="mr">मरीन ड्राइव्ह</span> Marine Drive</h1><p>Mumbai\'s sea front, on foot or in the air</p></div>\n<button id="walk" class="go">Start roaming</button></div>',
  '<div id="hud"><h1 class="logo"><span lang="mr">मरीन ड्राइव्ह</span>Marine Drive</h1><p class="tag">Mumbai at dusk</p>\n<div class="row"><button id="walk" class="go">Play</button><button id="fs" type="button" aria-label="Full screen"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="square"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg></button></div></div>\n'
  '<p id="cred"><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a></p>')
R('<div id="here" class="board">','<div id="here">')
R('<button id="menu">Menu</button>','<button id="menu" aria-label="Menu"><i></i></button>')
R('<h2 id="pt">Taking a break</h2>','<h2 id="pt">Paused</h2>')
R('<button id="leave">Back to the title screen</button></footer>','<button id="mpl" type="button" hidden>Players</button><button id="mch" type="button" hidden>Chat</button><button id="mvo" type="button" hidden>Voice</button><button id="snd" type="button" aria-pressed="false">Sound on</button><button id="fs2" type="button">Full screen</button><button id="leave">Back to the title screen</button><p id="fstip">On iPhone, tap Share, then Add to Home Screen, and open it from there to play full screen.</p></footer>')
R('<meta name="viewport" content="width=device-width, initial-scale=1">','<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Marine Drive"><meta name="theme-color" content="#120c24">')
R('<div id="labs"></div>','<div id="labs"></div><div id="cut" aria-hidden="true"></div><div id="idl" aria-hidden="true"><b lang="mr"></b><span></span><small></small></div>')
R('<div id="hint"></div><button id="ask"></button>','<button id="more" type="button" aria-label="More moves" aria-expanded="false"><i></i></button><div id="hint"></div><button id="ask"></button>')
R('<div class="keys"><section><h3>On foot</h3>',
  '<div class="tabs" role="group" aria-label="Show controls for"><button type="button" data-k="key" aria-pressed="true">Keyboard</button><button type="button" data-k="touch" aria-pressed="false">Touch</button></div>\n'
  '<div class="keys" id="kkey"><section><h3>On foot</h3>')
TOUCH=[('Move','Drag on the left'),('Look','Drag on the right, any speed'),('Sprint','Push the stick to the edge'),('Punch','Tap on the right'),
       ('Kick','Double tap'),('Jump','Flick up'),('Fly','Flick up again while in the air'),('Sit','Flick down'),('Hug','Press and hold'),
       ('Up, down','Flick up or down while flying'),('Land','Double tap while flying'),('Menu','Two-finger tap, or the dot top right'),('Board','Tap the prompt')]
R('<div class="trip"><h3>Get off at</h3>',
  '<div class="keys" id="ktouch" hidden><section><h3>Touch</h3><dl>'+''.join('<dt>%s</dt><dd>%s</dd>'%t for t in TOUCH)+'</dl></section></div>\n'
  '<div class="trip"><h3>Get off at</h3>')

# ---- behaviour
# place name: in and out like a game's area title, not a board that stays
R("hereEl.children[0].textContent=b[0];hereEl.children[1].textContent=b[1]}}};",
  "hereEl.children[0].textContent=b[0];hereEl.children[1].textContent=b[1];hereEl.classList.remove('show');void hereEl.offsetWidth;hereEl.classList.add('show');clearTimeout(hereEl._t);hereEl._t=setTimeout(()=>hereEl.classList.remove('show'),4200)}}};")
# controls tabs in the pause menu, Touch first on touch screens
R("$('#menu').addEventListener('click',()=>pause(true));",
  """$('#menu').addEventListener('click',()=>pause(true));
{const tb=[...document.querySelectorAll('.tabs button')],pick=k=>{tb.forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===k));$('#kkey').hidden=k!=='key';$('#ktouch').hidden=k!=='touch'};
 tb.forEach(b=>b.addEventListener('click',()=>pick(b.dataset.k)));pick(matchMedia('(pointer:coarse)').matches?'touch':'key')}
{const mb=$('#more'),set=o=>{document.body.classList.toggle('more',o);mb.setAttribute('aria-expanded',o)};mb.addEventListener('click',()=>set(!document.body.classList.contains('more')));
 document.querySelectorAll('#mvs [data-mv]:not([data-mv=punch]),#swing').forEach(b=>b.addEventListener('pointerup',()=>setTimeout(()=>set(false),120))) }
// no buttons over the game: Players, Chat and Voice (when online) live in the pause menu; the corner dot or a two-finger tap opens it.
// MENU_DOT=false keeps only the two-finger tap on phones.
const MENU_DOT=true;
{const B=document.body;B.classList.toggle('nodot',!MENU_DOT);
 const bar=()=>document.querySelector('.nt-bar'),pick=f=>{const b=bar();return b?[...b.querySelectorAll('button')].find(f):null},
  pl=()=>pick((b,i)=>i===0),ch=()=>pick(b=>/^chat/i.test(b.textContent)),vo=()=>pick(b=>/^voice/i.test(b.textContent)),
  M={mpl:pl,mch:ch,mvo:vo};
 const sync=()=>{const b=bar(),on=!!b&&b.style.display==='flex';for(const id in M){const e=$('#'+id),t=on&&M[id]();e.hidden=!t;
   if(t&&id==='mpl')e.textContent=t.textContent;if(t&&id==='mvo')e.setAttribute('aria-pressed',t.getAttribute('aria-pressed')||'false')}};
 setInterval(()=>{if(walk.pause)sync()},400);
 $('#mpl').addEventListener('click',()=>{const t=pl();pause(false);if(t)t.click()});
 $('#mch').addEventListener('click',()=>{const t=ch();pause(false);if(t)t.click()});
 $('#mvo').addEventListener('click',()=>{const t=vo();if(t)t.click();setTimeout(sync,50)})}
// phones: no buttons on the right. Dragging always turns the camera, straight away. On top of that: tap punches, double tap kicks,
// a fast short flick up jumps (again in the air to fly), a fast flick down sits, press and hold hugs; while flying a flick up or down
// climbs or drops and a double tap lands; a two-finger tap opens the menu. Only a fast, short, mostly vertical flick counts as a flick,
// so turning the camera (sideways or slow) is never taken for one; a flick only puts back the camera's up-down tilt it caused.
if(matchMedia('(pointer:coarse)').matches){const P=new Map();let multi=0,multiT=0,tapT=0,tapTimer=0;
 const press=(k,ms)=>{walk.keys[k]=true;setTimeout(()=>{walk.keys[k]=false},ms)},
  mv=m=>{const b=document.querySelector('#mvs [data-mv='+m+']');if(b)b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))},
  fly=()=>$('#swing').click();
 addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!walk.on||walk.pause||e.target!==cv)return;
  const p={x:e.clientX,y:e.clientY,t:performance.now(),pitch:look.pitch,max:0};P.set(e.pointerId,p);
  if(P.size>=2){multi=1;multiT=performance.now();P.forEach(q=>clearTimeout(q.hold))}
  else p.hold=setTimeout(()=>{if(P.get(e.pointerId)===p&&p.max<12&&!multi){p.done=1;if(!walk.fly)mv('hug')}},550)},{passive:true});
 addEventListener('pointermove',e=>{const p=P.get(e.pointerId);if(p)p.max=Math.max(p.max,Math.hypot(e.clientX-p.x,e.clientY-p.y))},{passive:true});
 addEventListener('pointerup',e=>{const p=P.get(e.pointerId);if(!p)return;P.delete(e.pointerId);clearTimeout(p.hold);
  if(multi){if(!P.size){if(performance.now()-multiT<400&&p.max<24)pause(true);multi=0}return}
  if(p.done)return;const dx=e.clientX-p.x,dy=e.clientY-p.y,dt=performance.now()-p.t,d=Math.hypot(dx,dy);
  if(p.max<12&&dt<300){const n=performance.now();
   if(n-tapT<300){clearTimeout(tapTimer);tapT=0;if(walk.fly)fly();else mv('kick')}
   else{tapT=n;tapTimer=setTimeout(()=>{tapT=0;if(!walk.fly)mv('punch')},260)}return}
  if(dt<250&&Math.abs(dy)>70&&Math.abs(dy)>2*Math.abs(dx)){look.pitch=p.pitch;
   if(dy<0){if(walk.fly)press('Space',650);else if(walk.onG)press('Space',160);else fly()}else{if(walk.fly)press('KeyC',650);else mv('sit')}}},{passive:true});
 addEventListener('pointercancel',e=>{const p=P.get(e.pointerId);if(p){clearTimeout(p.hold);P.delete(e.pointerId)}if(!P.size)multi=0},{passive:true})}
// sound: every Web Audio context the game makes plays through one gain, so the pause menu's Sound button mutes them all; remembered on this device
{const W=window,AC0=W.AudioContext||W.webkitAudioContext,G=[];let off=false;try{off=localStorage.getItem('mdMute')==='1'}catch(_){}
 if(AC0){const AC1=function(...a){const c=new AC0(...a),d=c.destination,g=c.createGain();g.gain.value=off?0:1;g.connect(d);Object.defineProperty(c,'destination',{get:()=>g});G.push(g);return c};AC1.prototype=AC0.prototype;W.AudioContext=AC1;if(W.webkitAudioContext)W.webkitAudioContext=AC1}
 const b=$('#snd'),set=o=>{off=o;G.forEach(g=>{g.gain.value=o?0:1});b.textContent=o?'Sound off':'Sound on';b.setAttribute('aria-pressed',o);try{localStorage.setItem('mdMute',o?'1':'')}catch(_){}};
 set(off);b.addEventListener('click',()=>set(!off))}
// admin: the pause menu's "Get off at" stops and its settings (time, clock speed, comic look) show only on a device that opened the game with ?admin once (?admin=0 turns it off). It only hides menus; it is not security
{let a='';try{const q=location.search.match(/[?&]admin(?:=([^&]*))?(?:&|$)/);if(q){a=q[1]==='0'?'':'1';localStorage.setItem('mdAdmin',a)}else a=localStorage.getItem('mdAdmin')||''}catch(_){}
 document.body.classList.toggle('admin',a==='1')}
// standby city snippets: after a few seconds of turning round you, the camera cuts between live shots of the city (each stop on
// Marine Drive, a high wide shot over the bay, a low one along the sea wall), each about 8 s with a slow orbit and push-in and a
// short fade between shots. It is only a camera: traffic, crowds, trains and the sea carry on as they are. Any input brings the
// camera straight back to you, because the real camera is kept and put back before every frame.
// ?promo in the link: the fast trailer-style shots (orbit round the player, then 8 s shots that swing and push in), standby after 2 s, for screen recording
self.PROMO=/[?&]promo(=|&|$)/.test(location.search);if(self.PROMO)document.body.classList.add('promo');
self.IDLECAM=(()=>{const real=new THREE.Vector3(),rq=new THREE.Quaternion(),hg=new THREE.Vector3();let was=false,t=0,i=-1,shot=null,sh=null;const P=self.PROMO,D=P?8:18,F=P?.4:1.2,cut=$('#cut');
 // shots: mostly the city (Wankhede, a rooftop view, streets picked from the road map), with two of the sea
 const build=()=>{sh=[];const P2=(a,b,c,d,e,f)=>sh.push({c:L(a,b,c),g:L(d,e,f)});
  if(VW.length>3){sh.push({c:VW[1][2].clone(),g:VW[1][3].clone()});sh.push({c:VW[3][2].clone().setY(140),g:VW[0][3].clone()})}
  P2(18.9361,72.8236,55,18.9389,72.8258,10);P2(18.9393,72.8237,30,18.9388,72.8258,12);P2(18.9346,72.8228,85,18.9338,72.8286,12);
  try{const gy=(x,z)=>{const y=gAt(x,z);return y>-2&&y<60?y:0},seg=[];
   (world.roads||[]).forEach(l=>{if(l.w!=null&&l.w<9)return;for(let k=0;k+3<l.length;k+=2){const x=l[k],z=l[k+1],dx=l[k+2]-x,dz=l[k+3]-z,n=Math.hypot(dx,dz);if(n>45&&x>390&&x<1000&&z>2950&&z<4450)seg.push([x,z,dx/n,dz/n])}});
   seg.sort((p,q)=>p[1]-q[1]);const m=Math.min(6,seg.length);
   for(let j=0;j<m;j++){const[x,z,ux,uz]=seg[Math.floor((j+.5)*seg.length/m)],y=gy(x,z);sh.push({c:new THREE.Vector3(x-uz*3,y+6,z+ux*3),g:new THREE.Vector3(x+ux*70,gy(x+ux*70,z+uz*70)+3,z+uz*70)})}}catch(e){}},
  pick=()=>{let n;do n=Math.floor(Math.random()*sh.length);while(n===i&&sh.length>1);i=n;shot=sh[n];t=0};
 return{pre(){if(was){cam.position.copy(real);cam.quaternion.copy(rq)}},
  post(dt){const I=self.IDLE,on=I&&I.on;
   if(!on){if(was){was=false;shot=null;i=-1;cut.classList.remove('on')}return}
   real.copy(cam.position);rq.copy(cam.quaternion);was=true;I.t=(I.t||0)+dt;
   if(P?I.t<6:I.t<F){if(!P)cut.classList.add('on');return}
   if(!sh)build();if(!shot)pick();t+=dt;if(t>D)pick();
   if(P){const k=t/D,a=(k-.5)*.3,c=shot.c,g=shot.g,dx=c.x-g.x,dz=c.z-g.z,ca=Math.cos(a),sa=Math.sin(a),pu=1-.12*k;
    cam.position.set(g.x+(dx*ca-dz*sa)*pu,c.y+(g.y-c.y)*.1*k,g.z+(dx*sa+dz*ca)*pu);cam.lookAt(g);cut.classList.toggle('on',t>D-F||t<.25);return}
   const k=t/D,c=shot.c,g=shot.g,pu=1-.02*k,d=Math.hypot(c.x-g.x,c.y-g.y,c.z-g.z),h=Math.min(.6,d*.004),w=(f,p)=>Math.sin(t*f+p)+.5*Math.sin(t*f*2.3+p*1.7);
   cam.position.set(g.x+(c.x-g.x)*pu+h*w(.31,0),c.y+h*.6*w(.43,2),g.z+(c.z-g.z)*pu+h*w(.27,4));
   hg.set(g.x+h*1.5*w(.22,1),g.y+h*w(.35,3),g.z+h*1.5*w(.19,5));cam.lookAt(hg);
   cut.classList.toggle('on',t>D-F||t<.15)}}})();
// full screen: the Fullscreen API where there is one; iPhone Safari has none for pages, so there the tip says to add it to the home screen
{const d=document,el=d.documentElement,B=d.body,can=!!(el.requestFullscreen||el.webkitRequestFullscreen),app=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true,
  on=()=>!!(d.fullscreenElement||d.webkitFullscreenElement),
  lab=()=>{const f=on();$('#fs').setAttribute('aria-label',f?'Exit full screen':'Full screen');$('#fs2').textContent=f?'Exit full screen':'Full screen'},
  tog=()=>{try{if(on()){(d.exitFullscreen||d.webkitExitFullscreen).call(d)}else{const r=(el.requestFullscreen||el.webkitRequestFullscreen).call(el,{navigationUI:'hide'});if(r&&r.catch)r.catch(()=>{})}}catch(_){}};
 B.classList.toggle('nofs',!can||app);B.classList.toggle('app',app);
 if(can){$('#fs').addEventListener('click',tog);$('#fs2').addEventListener('click',tog);d.addEventListener('fullscreenchange',lab);d.addEventListener('webkitfullscreenchange',lab);lab()}}
// standby: after 8 s with no input everything fades, text included (no names, tags or captions), and the camera drifts slowly round you like a wallpaper; any touch, key, click or mouse move brings it all back
{const I=self.IDLE={on:false},B=document.body,T=self.PROMO?2000:8000,W=$('#idl');let last=performance.now();
 const wake=()=>{last=performance.now();if(I.on){I.on=false;B.classList.remove('idle')}};
 ['pointerdown','keydown','wheel','touchstart'].forEach(t=>addEventListener(t,wake,{capture:true,passive:true}));
 addEventListener('mousemove',e=>{if(Math.abs(e.movementX)+Math.abs(e.movementY)>3)wake()},{capture:true,passive:true});
 const fill=()=>{const h=$('#here').children;W.children[0].textContent=h[0].textContent;W.children[1].textContent=h[1].textContent;W.children[2].textContent=$('#clk').textContent||$('#clk').value||''};
 setInterval(()=>{const a=document.activeElement,busy=!B.classList.contains('walking')||B.classList.contains('paused')||document.querySelector('.nt-chat.open,.nt-modal.open')||a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)||Object.values(walk.keys).some(Boolean)||
   walk.fly||!walk.onG||walk.swing||Math.hypot(walk.v.x,walk.v.z)>.5||Math.abs(walk.v.y)>.5||Math.hypot(walk.joy.x,walk.joy.y)>.05; // only when standing still on the ground: flying, falling, jumping or moving keeps it off and restarts the count
  if(busy){wake();return}
  if(I.on)fill();else if(performance.now()-last>T){fill();I.on=true;I.t=0;B.classList.add('idle')}},500)}""")
R("if(hs>1.5&&performance.now()-look.last>1200){const w=walk.yaw+Math.PI;",
  "if(self.IDLE&&self.IDLE.on){if(self.PROMO)look.yaw+=dt*.06;look.pitch+=(.16-look.pitch)*Math.min(1,dt*.4)}else if(hs>1.5&&performance.now()-look.last>1200){const w=walk.yaw+Math.PI;")
R("const CO=()=>document.body.classList.contains('comic'),","const CO=()=>true,")
R('family=Bangers&family=Comic+Neue:wght@700','family=Teko:wght@600&family=Nunito:wght@700;800')
R("'32px Bangers,Mukta,system-ui,sans-serif'","'600 34px Teko,Mukta,system-ui,sans-serif'")
R("f.load('32px Bangers')","f.load('600 34px Teko')")
R("'700 28px \"Comic Neue\",Mukta,system-ui,sans-serif'","'800 26px Nunito,Mukta,system-ui,sans-serif'")
R("f.load('700 28px \"Comic Neue\"')","f.load('800 26px Nunito')")
R("' Bangers,Mukta,system-ui,sans-serif'","' Teko,Mukta,system-ui,sans-serif'")
R("g.rotate(-.12);g.font=","g.font=")
# standby shows no text at all: the name tags and speech bubbles over players hide too
R("t.material.opacity=o;t.visible=true}","t.material.opacity=o;t.visible=!(self.IDLE&&self.IDLE.on)}")
R("b.material.opacity=o;b.visible=true}","b.material.opacity=o;b.visible=!(self.IDLE&&self.IDLE.on)}")
# standby camera: before the frame's camera code put the real camera back; after it, take over with the city shot
R("ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);\n  if(self.IDLE&&self.IDLE.on){","if(self.IDLECAM)self.IDLECAM.pre();ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);\n  if(self.IDLE&&self.IDLE.on){")
R("cam.lookAt(aim)}}\n  MOVES.shakeCam(cam,dt);","cam.lookAt(aim)}}\n  MOVES.shakeCam(cam,dt);if(self.IDLECAM)self.IDLECAM.post(dt);")
# player names in chat were darkened for a white panel; the panel is dark now
R(".offsetHSL(0,0,-.18).getHexString()",".offsetHSL(0,0,.12).getHexString()")

# the social layer is a top-level const, so `self.SOCIAL` is undefined in other code; expose it (the pause menu's Profile button checks self.SOCIAL)
R("asked=true;profile('Pick a gamer tag to finish signing in.')}})}}})();","asked=true;profile('Pick a gamer tag to finish signing in.')}})}}})();self.SOCIAL=SOCIAL;")
# Android: a tap on the game asked for pointer lock (meant for a mouse); Chrome on Android grants it, and then the camera read
# movementX, which touches don't give, so dragging stopped turning it. Pointer lock is now for a mouse only, and touches always use the drag.
R("look.drag={x:e.clientX,y:e.clientY,id:e.pointerId};","look.drag={x:e.clientX,y:e.clientY,id:e.pointerId};look.pt=e.pointerType;")
R("if(document.pointerLockElement===cv){dx=e.movementX","if(document.pointerLockElement===cv&&e.pointerType==='mouse'){dx=e.movementX")
R("cv.addEventListener('click',()=>{if(walk.on&&look.moved<4&&","cv.addEventListener('click',()=>{if(walk.on&&look.pt==='mouse'&&look.moved<4&&")
R("// sound: every Web Audio context",r"""// phones: a touch anywhere in the lower left of the screen grabs the stick there (it jumps under your thumb and goes back on release);
// every other touch is the camera and the gestures. Each finger is tracked on its own, so you can move and look at once.
if(matchMedia('(pointer:coarse)').matches){const J=$('#joy');let jid=null;
 const home=()=>{jid=null;J.style.left=J.style.top=J.style.bottom=''};
 addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!walk.on||e.target!==cv||jid!==null)return;
  if(e.clientX>innerWidth*.45||e.clientY<innerHeight*.35)return;
  e.stopPropagation();jid=e.pointerId;const w=J.offsetWidth||112;J.style.left=(e.clientX-w/2)+'px';J.style.top=(e.clientY-w/2)+'px';J.style.bottom='auto';
  try{J.setPointerCapture(e.pointerId)}catch(_){}},{capture:true});
 ['pointerup','pointercancel','lostpointercapture'].forEach(t=>J.addEventListener(t,e=>{if(e.pointerId===jid){home();walk.joy.x=walk.joy.y=0;$('#knob').style.transform=''}}))}
// minimap: a small round north-up map in the top right with you in the middle and an arrow for where the camera faces; hidden in standby
{const mm=document.createElement('canvas'),g=mm.getContext('2d'),X0=-100,Z0=2600,S=4;mm.id='mmap';mm.width=mm.height=192;mm.setAttribute('aria-hidden','true');document.body.append(mm);let base=null,bc=null,row=0;
 // the map is drawn once, a strip at a time so the game never stalls: land, then roads
 const build=()=>{let W;try{W=world}catch(_){return}if(!W||!W.roads)return;if(!bc){bc=document.createElement('canvas');bc.width=325;bc.height=550;const c=bc.getContext('2d');c.fillStyle='#7fb7c9';c.fillRect(0,0,325,550)}
  const c=bc.getContext('2d');c.fillStyle='#efe2c4';const e=Math.min(550,row+60);
  for(let z=row;z<e;z+=2)for(let x=0;x<325;x+=2){try{if(W.isLand(X0+x*S+4,Z0+z*S+4))c.fillRect(x,z,2,2)}catch(_){}}row=e;if(row<550)return;
  c.strokeStyle='#4a4450';c.lineCap='round';W.roads.forEach(l=>{c.lineWidth=Math.max(1,(l.w||7)/S*.9);c.beginPath();for(let k=0;k<l.length;k+=2){const x=(l[k]-X0)/S,z=(l[k+1]-Z0)/S;k?c.lineTo(x,z):c.moveTo(x,z)}c.stroke()});base=bc};
 setInterval(()=>{const B=document.body;if(!B.classList.contains('walking')||B.classList.contains('idle')||B.classList.contains('paused'))return;
  if(!base){build();if(!base)return}const t=ctl.target,cx=(t.x-X0)/S,cz=(t.z-Z0)/S,R=45;
  g.clearRect(0,0,192,192);g.save();g.beginPath();g.arc(96,96,96,0,7);g.clip();g.fillStyle='#7fb7c9';g.fillRect(0,0,192,192);g.drawImage(base,cx-R,cz-R,R*2,R*2,0,0,192,192);g.restore();
  let dx=t.x-cam.position.x,dz=t.z-cam.position.z;const n=Math.hypot(dx,dz)||1;dx/=n;dz/=n;
  g.save();g.translate(96,96);g.rotate(Math.atan2(dz,dx));g.beginPath();g.moveTo(17,0);g.lineTo(-9,-11);g.lineTo(-4,0);g.lineTo(-9,11);g.closePath();g.fillStyle='#ffd21f';g.strokeStyle='#111014';g.lineWidth=4;g.lineJoin='round';g.stroke();g.fill();g.restore()},250)}
// sound: every Web Audio context""")
CSS=r"""
/* ---- hud style (blender/patch_hud.py): an original comic-book look. Ink outlines, flat print colours, halftone dots,
   yellow caption boxes. Lettering: Teko SemiBold and Nunito (both SIL OFL). */
:root{--ink:#111014;--paper:#fff6e0;--yel:#ffd21f;--red:#e8262a;--cy:#1fb2e8;--mg:#e83a8c;--board:#ffd21f;
 --fh:Teko,Mukta,system-ui,sans-serif;--ft:Nunito,Mukta,system-ui,sans-serif;
 --dots:radial-gradient(circle,rgba(17,16,20,.16) 1.1px,transparent 1.6px) 0 0/7px 7px;
 --out:2px 2px 0 var(--ink),-1px -1px 0 var(--ink),1px -1px 0 var(--ink),-1px 1px 0 var(--ink);
 --hard:4px 4px 0 var(--ink)}
html,body{background:#2a1c48;font:700 16px/1.4 var(--ft)}
[lang=mr]{font-family:Mukta,system-ui,sans-serif;font-weight:800;letter-spacing:0}
button{font:600 21px/1 var(--fh);letter-spacing:.04em;text-transform:uppercase}
button:focus-visible,input:focus-visible,a:focus-visible,select:focus-visible{outline:3px solid var(--yel);outline-offset:3px}
kbd,.keys kbd{font:400 15px/1 var(--fh);letter-spacing:.04em;background:var(--paper);color:var(--ink);border:2px solid var(--ink);border-radius:2px;box-shadow:2px 2px 0 var(--ink);min-width:26px;padding:5px 6px 3px}
/* title */
#bar{display:none!important}
#hud{left:max(32px,env(safe-area-inset-left));top:auto;bottom:max(40px,env(safe-area-inset-bottom));width:auto;max-width:calc(100% - 48px)}
.logo{margin:0;font:600 88px/.85 var(--fh);letter-spacing:.01em;text-transform:uppercase;color:var(--yel);-webkit-text-stroke:3px var(--ink);paint-order:stroke fill;
 text-shadow:5px 6px 0 var(--ink);transform:none;transform-origin:left bottom}
.logo span{display:inline-block;margin:0 0 10px 2px;padding:4px 12px 2px;font:800 24px/1.1 Mukta,system-ui,sans-serif;color:var(--ink);background:var(--dots),var(--paper);border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink);-webkit-text-stroke:0;text-shadow:none;transform:none}
.logo{display:flex;flex-direction:column;align-items:flex-start}
.tag{display:inline-block;margin:16px 0 22px 2px;padding:5px 12px 4px;font:700 15px/1 var(--ft);letter-spacing:.06em;color:var(--ink);background:var(--yel);border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink);transform:none}
.go{position:relative;background:var(--dots),var(--yel);color:var(--ink);border:3px solid var(--ink);border-radius:0;min-height:60px;padding:4px 28px 0 56px;font:400 30px/1 var(--fh);letter-spacing:.04em;
 box-shadow:5px 5px 0 var(--ink),9px 9px 0 var(--red);transform:none;transition:transform .08s,box-shadow .08s}
.go::before{content:'';position:absolute;left:22px;top:50%;margin-top:-11px;border:11px solid transparent;border-left:17px solid var(--ink);border-right:0}
.go:hover{background:var(--dots),var(--yel);transform: translate(-2px,-2px);box-shadow:7px 7px 0 var(--ink),11px 11px 0 var(--red)}
.go:active{transform: translate(4px,4px);box-shadow:1px 1px 0 var(--ink),3px 3px 0 var(--red)}
#hud .go{width:auto;margin:0}
#hud .row{display:flex;align-items:center;gap:18px}
#fs{width:60px;height:60px;min-height:60px;padding:0;display:grid;place-items:center;background:var(--paper);color:var(--ink);border:3px solid var(--ink);box-shadow:var(--hard);transform:none}
#fs:active{transform: translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
body.nofs #fs,body.nofs #fs2{display:none}
#fstip{display:none;flex-basis:100%;margin:0;font:700 13px/1.35 var(--ft);color:var(--ink);opacity:.75}
body.nofs:not(.app) #fstip{display:block}
@media(pointer:fine){#fstip{display:none!important}}
#cred{position:fixed;z-index:2;right:max(12px,env(safe-area-inset-right));bottom:max(8px,env(safe-area-inset-bottom));margin:0;font:700 10px/1.2 var(--ft)}#cred a{color:rgba(255,246,224,.32);text-decoration:none}#cred a:hover{color:rgba(255,246,224,.7)}
.walking #cred{display:none}
#msg{inset:auto;left:50%;top:50%;transform:translate(-50%,-50%);max-width:calc(100% - 32px);padding:10px 20px 7px;text-align:center;background:var(--dots),var(--yel);color:var(--ink);border:3px solid var(--ink);box-shadow:var(--hard);font:400 24px/1.15 var(--fh);letter-spacing:.05em}
/* in game: place name, height, hints, prompts */
#here{display:block!important;left:auto;right:max(28px,env(safe-area-inset-right));top:auto;bottom:max(34px,env(safe-area-inset-bottom));min-width:0;padding:0;text-align:right;background:none;box-shadow:none;
 pointer-events:none;opacity:0;transform:translateY(10px);transition:opacity .4s,transform .4s}
body:not(.walking) #here{visibility:hidden}
#here.show{opacity:1;transform:none}
#here b{display:inline-block;margin-bottom:6px;padding:2px 10px 0;font:800 18px/1.2 Mukta,system-ui,sans-serif;color:var(--ink);background:var(--paper);border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink)}
#here span{display:block;padding:6px 14px 3px;font:400 34px/1 var(--fh);letter-spacing:.04em;color:var(--ink);background:var(--dots),var(--yel);border:3px solid var(--ink);box-shadow:var(--hard)}
#alt{font:400 16px/1.1 var(--fh);letter-spacing:.06em;color:var(--paper);text-shadow:var(--out)}
#alt b{display:block;font:400 40px/1 var(--fh);color:var(--yel);-webkit-text-stroke:2px var(--ink);paint-order:stroke fill;text-shadow:3px 3px 0 var(--ink)}
#hint,#ask,.sheet,body .nt-chat,body .nt-card{background:var(--paper);color:var(--ink);border:3px solid var(--ink);border-radius:0;box-shadow:var(--hard)}
#hint{padding:10px 14px;text-shadow:none;font-size:15px}
#ask{font:400 20px/1 var(--fh);letter-spacing:.05em;min-height:46px;padding:0 18px 0 10px;background:var(--dots),var(--yel)}#ask kbd{background:var(--ink);color:var(--paper);box-shadow:none}
#edge{background:var(--paper)!important;color:var(--ink);border:3px solid var(--ink);box-shadow:var(--hard);padding:8px 14px 5px;font:400 22px/1.15 var(--fh)!important;letter-spacing:.05em;text-shadow:none!important}
#toast{background:var(--dots),var(--yel)!important;color:var(--ink)!important;border:3px solid var(--ink);border-radius:0!important;box-shadow:var(--hard);font:400 20px/1.15 var(--fh)!important;letter-spacing:.05em}
.lab{font:400 17px/1 var(--fh);letter-spacing:.05em;text-shadow:var(--out)}.lab::after{background:var(--ink);box-shadow:0 0 0 1px var(--paper)}
/* top right chips: players, chat, menu. The chat styles in real_social.js are added after this sheet, so these rules start with body to win */
#menu{right:max(16px,env(safe-area-inset-right));top:max(14px,env(safe-area-inset-top));width:46px;height:46px;min-height:46px;padding:0;background:var(--paper);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink)}
#menu i{position:absolute;left:13px;top:11px;width:6px;height:18px;background:var(--ink);box-shadow:10px 0 0 var(--ink)}
#menu:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink);background:var(--yel)}
body .nt-bar{left:auto;right:calc(max(16px,env(safe-area-inset-right)) + 56px);top:max(14px,env(safe-area-inset-top));transform:none;gap:8px}
body .nt-bar button{height:46px;min-height:46px;padding:0 14px;border:3px solid var(--ink);border-radius:0;background:var(--paper);color:var(--ink);box-shadow:3px 3px 0 var(--ink);font:400 17px/1 var(--fh);letter-spacing:.05em}
body .nt-bar button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink);background:var(--yel)}
body .nt-new::after{background:var(--red);box-shadow:0 0 0 2px var(--ink)}
body .nt-feed{top:auto;bottom:max(150px,env(safe-area-inset-bottom));left:max(24px,env(safe-area-inset-left));transform:none;width:min(340px,calc(100% - 48px));align-items:flex-start;justify-content:flex-end;gap:3px}
body .nt-feed div{padding:2px 0;border:0;border-radius:0;background:none;color:var(--paper);font:700 15px/1.35 var(--ft);text-shadow:var(--out);max-width:100%}
body .nt-feed b{font:400 17px/1 var(--fh);letter-spacing:.04em;margin-right:4px}
@media(min-width:701px) and (pointer:fine){body .nt-chat{left:max(24px,env(safe-area-inset-left));transform:none;bottom:24px;width:min(360px,calc(100% - 48px));height:min(46vh,380px)}}
@media(pointer:coarse){body .nt-feed{bottom:auto;top:max(146px,env(safe-area-inset-top));left:max(16px,env(safe-area-inset-left));width:min(260px,62vw)}.nt-feed div{font-size:14px}.nt-feed div:nth-last-child(n+5){display:none}}
@media(pointer:coarse) and (max-height:500px){body .nt-feed{top:56px;width:min(240px,40vw)}.nt-feed div:nth-last-child(n+4){display:none}}
/* phone controls: as few as possible. Jump and Punch only; Fly, Kick, Hug and Sit sit behind a small dots button */
#joy{width:112px;height:112px;background:radial-gradient(circle,rgba(255,246,224,.45) 1.3px,transparent 1.8px) 0 0/8px 8px,rgba(17,16,20,.14);border:3px solid var(--ink);box-shadow:inset 0 0 0 2px rgba(255,246,224,.6);opacity:.8}
#knob{left:33px;top:33px;width:40px;height:40px;background:var(--paper);border:3px solid var(--ink);box-shadow:2px 2px 0 var(--ink)}
#jump,#swing,#down,#mvs button,#more{background:rgba(255,246,224,.92);color:var(--ink);border:3px solid var(--ink);border-radius:50%;box-shadow:3px 3px 0 var(--ink);
 font:400 16px/1 var(--fh);letter-spacing:.05em;transition:transform .06s,box-shadow .06s}
#jump:active,#swing:active,#down:active,#mvs button:active,#more:active{background:var(--yel);transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
#jump{right:24px;bottom:30px;width:68px;height:68px;font-size:20px;background:var(--dots),var(--yel)}
#mvs [data-mv=punch]{right:104px;bottom:36px;width:56px;height:56px;font-size:16px;border-width:3px}
#down{right:104px;bottom:36px;width:56px;height:56px;font-size:16px}
#more{display:none;position:fixed;z-index:2;right:40px;bottom:112px;width:36px;height:36px;min-height:36px;padding:0;touch-action:none}
#more i,#more i::before,#more i::after{position:absolute;top:13px;width:5px;height:5px;border-radius:50%;background:var(--ink)}
#more i{left:13px}#more i::before,#more i::after{content:'';top:0}#more i::before{left:-8px}#more i::after{left:8px}
body.more #more{background:var(--yel)}
/* the tray: small caption boxes stacked above the dots, shown only while open */
#swing,#mvs [data-mv=kick],#mvs [data-mv=hug],#mvs [data-mv=sit]{right:24px;width:auto;min-width:68px;height:36px;min-height:36px;padding:0 14px;border-radius:0;font-size:16px}
#swing{bottom:160px}#mvs [data-mv=kick]{bottom:204px}#mvs [data-mv=hug]{bottom:248px}#mvs [data-mv=sit]{bottom:292px}
@media(pointer:coarse){.walking:not(.flying) #more{display:block}
 body:not(.more) #mvs [data-mv=kick],body:not(.more) #mvs [data-mv=hug],body:not(.more) #mvs [data-mv=sit],.walking:not(.flying):not(.more) #swing{display:none}
 .walking.flying #swing{bottom:112px}
 #here{right:auto;left:max(18px,env(safe-area-inset-left));top:max(64px,env(safe-area-inset-top));bottom:auto;text-align:left}#here span{font-size:26px;padding:5px 12px 2px}#here b{font-size:15px}
 #ask{bottom:120px;min-height:40px;font-size:17px}.walking.flying #alt{top:64px}
 #menu{width:40px;height:40px;min-height:40px}#menu i{left:11px;top:9px;width:5px;height:16px;box-shadow:9px 0 0 var(--ink)}
 body .nt-bar{right:calc(max(16px,env(safe-area-inset-right)) + 50px);gap:6px}.nt-bar button{height:40px;min-height:40px;padding:0 11px;font-size:15px}}
@media(pointer:coarse) and (max-height:500px){#ask{bottom:20px}#here{top:12px;left:auto;right:calc(max(16px,env(safe-area-inset-right)) + 56px)}#here span{font-size:20px}#here b{font-size:13px}.walking.flying #alt{top:56px}
 #swing{bottom:150px}#mvs [data-mv=kick]{bottom:192px}#mvs [data-mv=hug]{right:104px;bottom:150px}#mvs [data-mv=sit]{right:104px;bottom:192px}}
/* no buttons over the game: right-hand buttons gone on phones (gestures instead), Players / Chat / Voice moved into the pause menu */
body .nt-bar{display:none!important}
@media(pointer:coarse){#jump,#swing,#down,#mvs,#more{display:none!important}#ask{bottom:40px}}
#menu{width:44px!important;height:44px!important;min-height:44px!important;background:none!important;border:0!important;box-shadow:none!important}
#menu i{left:12px!important;top:12px!important;width:20px!important;height:20px!important;border-radius:50%;background:var(--yel)!important;border:3px solid var(--ink);box-shadow:2px 2px 0 var(--ink)!important}
#menu:active i{background:var(--paper)!important}
@media(pointer:coarse){body.nodot #menu{display:none!important}}
#mvo[aria-pressed=true]{background:var(--dots),var(--yel)}
/* standby */
body.idle #here,body.idle #menu,body.idle #joy,body.idle #jump,body.idle #swing,body.idle #down,body.idle #mvs,body.idle #more,body.idle #ask,body.idle #hint,body.idle #alt,body.idle .nt-bar,body.idle .nt-feed,body.idle #edge,body.idle #labs,body.idle #toast,body.idle #cred,body.idle .nt-chat{opacity:0!important;pointer-events:none;transition:opacity 1.2s}
#idl{display:none!important}
#cut{position:fixed;inset:0;z-index:1;background:#0b0812;opacity:0;pointer-events:none;transition:opacity 1.2s ease-in-out}#cut.on{opacity:1}body.promo #cut{transition:opacity .35s}
#idl{position:fixed;z-index:2;left:max(32px,env(safe-area-inset-left));bottom:max(36px,env(safe-area-inset-bottom));pointer-events:none;opacity:0;transition:opacity .3s;transform:none;transform-origin:left bottom}
body.idle #idl{opacity:1;transition:opacity 1.8s .6s}
#idl b{display:inline-block;margin-bottom:6px;padding:2px 10px 0;font:800 18px/1.2 Mukta,system-ui,sans-serif;color:var(--ink);background:var(--paper);border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink)}
#idl span{display:block;font:400 56px/1 var(--fh);letter-spacing:.02em;color:var(--yel);-webkit-text-stroke:3px var(--ink);paint-order:stroke fill;text-shadow:5px 5px 0 var(--ink)}
#idl small{display:inline-block;margin:12px 0 0 4px;padding:3px 10px 2px;font:400 18px/1 var(--fh);letter-spacing:.08em;color:var(--ink);background:var(--paper);border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink)}
@media(max-width:600px){#idl{left:20px;bottom:30px}#idl span{font-size:44px}#idl b{font-size:15px}}
@media(prefers-reduced-motion:reduce){body.idle #idl{transition:none}}
/* pause menu */
.trip{display:none!important}body:not(.admin) .sheet footer label{display:none}
body.admin .sheet header h2::after{content:'Admin';display:inline-block;margin-left:14px;padding:4px 8px 2px;vertical-align:middle;font:400 16px/1 var(--fh);letter-spacing:.08em;color:var(--paper);background:var(--red);border:2px solid var(--ink);-webkit-text-stroke:0;text-shadow:none;transform:none}
#pause{background:rgba(26,14,46,.6)}
@media(pointer:fine){#pause{background:radial-gradient(circle,rgba(10,4,20,.42) 1.5px,transparent 2px) 0 0/9px 9px,rgba(26,14,46,.55)}}
.sheet{padding:10px;display:grid;gap:10px;box-shadow:7px 7px 0 var(--ink)}
.sheet header{background:var(--dots),var(--yel);border:3px solid var(--ink);padding:16px 22px 12px}
h2{font:400 44px/1 var(--fh);letter-spacing:.03em;color:var(--paper);-webkit-text-stroke:2px var(--ink);paint-order:stroke fill;text-shadow:4px 4px 0 var(--ink);transform:none}
h3{font:600 24px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase;color:var(--ink);margin-bottom:12px}
h2{text-transform:uppercase}body .nt-head,.nt-top h3{text-transform:uppercase}
#resume{font-size:24px;min-height:52px;padding-left:48px;background:var(--paper);transform:none}#resume::before{left:18px;margin-top:-9px;border-width:9px;border-left-width:14px}
#resume:hover{background:var(--paper);transform: translate(-2px,-2px)}
.tabs{display:flex;gap:8px;margin:4px 0 0;width:max-content;max-width:100%}
.tabs button{min-height:40px;padding:0 16px;font-size:18px;border:3px solid var(--ink);background:var(--paper);color:var(--ink);box-shadow:3px 3px 0 var(--ink)}
.tabs button[aria-pressed=true]{background:var(--dots),var(--yel)}
.keys{gap:10px;padding:0;grid-template-columns:repeat(2,minmax(0,1fr))}.keys[hidden]{display:none}.keys section{border:3px solid var(--ink);padding:14px 16px}
#ktouch{grid-template-columns:minmax(0,1fr)}
.keys dt{min-width:112px}#ktouch dl{grid-template-columns:150px minmax(0,1fr)}#ktouch dt{font:400 18px/1.2 var(--fh);letter-spacing:.04em}
.trip{background:var(--paper);border:3px solid var(--ink);padding:14px 16px}
.line button{font:700 13px/1.15 var(--ft);letter-spacing:0}
.line button::before{top:10px;height:5px;background:var(--red)}
.line button::after{width:20px;height:20px;margin:1px 0 6px;border:4px solid var(--ink);background:var(--paper)}
.line button:hover::after{background:var(--yel)}.line button[aria-pressed=true]::after{background:var(--yel);border-color:var(--red)}
.sheet footer{border:3px solid var(--ink);padding:12px 16px;gap:12px 16px}
#snd[aria-pressed=true]{background:var(--dots),var(--yel)}
.sheet footer label{font:400 18px/1 var(--fh);letter-spacing:.05em}
.sheet footer button{text-decoration:none;border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);padding:0 14px;background:var(--paper);font-size:18px}
.sheet footer button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
select{background:#fff;color:var(--ink);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);font:700 15px var(--ft)}
input[type=range]{height:12px;border:2px solid var(--ink);border-radius:0}#tod,#tod2{width:150px}
input[type=range]::-webkit-slider-thumb{width:22px;height:22px;border-radius:50%;background:var(--yel);border:3px solid var(--ink)}
input[type=range]::-moz-range-thumb{width:14px;height:14px;border-radius:50%;background:var(--yel);border:3px solid var(--ink)}
#comic{accent-color:var(--red);width:20px;height:20px}
/* chat and player cards */
body .nt-chat,body .nt-card{font:700 15px/1.35 var(--ft)}
body .nt-head{background:var(--dots),var(--yel);border-bottom:3px solid var(--ink);font:400 24px/1 var(--fh);letter-spacing:.05em}
body .nt-x{font:400 26px/1 var(--fh);color:var(--ink)}
body .nt-form{border-top:3px solid var(--ink)}
body .nt-card input[type=text],body .nt-form input{background:#fff;color:var(--ink);border:3px solid var(--ink);border-radius:0;font:700 16px var(--ft)}
body .nt-btn{background:var(--yel);color:var(--ink);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);font:400 17px var(--fh);letter-spacing:.05em}
body .nt-btn.q{background:var(--paper)}
body .nt-modal{background:rgba(26,14,46,.6)}
body .nt-top{background:var(--dots),var(--yel);border-bottom:3px solid var(--ink)}.nt-top h3{font:400 28px/1 var(--fh);letter-spacing:.04em;margin:0}
body .nt-list button{background:#fff;color:var(--ink);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);font:700 16px var(--ft)}
body .nt-soc a{color:var(--ink)}.nt-err{color:var(--red)}
/* small screens */
@media(max-width:600px){.logo{font-size:58px}.logo span{font-size:20px}#hud{left:20px;bottom:44px}h2{font-size:40px}.keys{grid-template-columns:minmax(0,1fr)}#ktouch dl{grid-template-columns:110px minmax(0,1fr)}}
@media(max-height:520px){.logo{font-size:48px}.logo span{font-size:17px;margin-bottom:4px}.tag{display:none}#hud{bottom:30px}.logo{margin-bottom:16px}.go{min-height:50px;font-size:26px}}
@media(prefers-reduced-motion:reduce){#here,.go{transition:none}}

/* no controls card: the pause menu's Keyboard/Touch list and the in-game hint are hidden everywhere; the first-launch tutorial teaches the controls */
.tabs,#kkey,#ktouch,#hint{display:none!important}

/* minimap */
#mmap{display:none;position:fixed;z-index:2;top:max(76px,calc(env(safe-area-inset-top) + 64px));right:max(18px,env(safe-area-inset-right));width:96px;height:96px;border-radius:50%;border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);pointer-events:none;transition:opacity .6s}
.walking #mmap{display:block}body.idle #mmap,body.paused #mmap{opacity:0}
@media(pointer:coarse){#mmap{width:84px;height:84px}}
/* chat: small, few lines, each message two lines at most */
body .nt-feed{width:min(280px,calc(100% - 48px))}
body .nt-feed div{font-size:13px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
body .nt-feed b{font-size:15px}
body .nt-feed div:nth-last-child(n+5){display:none}
@media(pointer:coarse){body .nt-feed{width:min(200px,52vw)}body .nt-feed div{font-size:11px}body .nt-feed b{font-size:13px}body .nt-feed div:nth-last-child(n+4){display:none}}
"""
R('</style></head>',CSS+'</style></head>')
open(P,'w').write(s)
