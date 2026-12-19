# marine-drive.html: one cleaner interface so the city is the star. Run last (blender/md.sh does).
# Title screen: no yellow board and no white bar, just a slanted name, a Play button and a short map credit over the live view.
# In game: the place name shows for a few seconds when you reach a new spot, then fades; Menu, Players and Chat are small chips
# top right; phone buttons are dark round buttons with a neon ring in an arc around Jump.
# Look: dark panels with cut corners, neon yellow / cyan / pink, misprinted titles (two coloured offsets and a hard shadow),
# halftone dots only on the still pause backdrop. No backdrop filter, no blur on moving things.
# The menu's Comic look switch now changes only the 3D shading (and the canvas tags); the old comic menu styles are removed.
# Fonts: Anton (titles, buttons) and Rajdhani (text, numbers), both SIL Open Font License, from Google Fonts. Marathi stays in Mukta.
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_hud: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

R('family=Bangers&','family=Anton&family=Rajdhani:wght@600;700&family=Bangers&')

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
R('<button id="leave">Back to the title screen</button></footer>','<button id="fs2" type="button">Full screen</button><button id="leave">Back to the title screen</button><p id="fstip">On iPhone, tap Share, then Add to Home Screen, and open it from there to play full screen.</p></footer>')
R('<meta name="viewport" content="width=device-width, initial-scale=1">','<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Marine Drive"><meta name="theme-color" content="#120c24">')
R('<div id="labs"></div>','<div id="labs"></div><div id="idl" aria-hidden="true"><b lang="mr"></b><span></span><small></small></div>')
R('<div id="hint"></div><button id="ask"></button>','<button id="more" type="button" aria-label="More moves" aria-expanded="false"><i></i></button><div id="hint"></div><button id="ask"></button>')
R('<div class="keys"><section><h3>On foot</h3>',
  '<div class="tabs" role="group" aria-label="Show controls for"><button type="button" data-k="key" aria-pressed="true">Keyboard</button><button type="button" data-k="touch" aria-pressed="false">Touch</button></div>\n'
  '<div class="keys" id="kkey"><section><h3>On foot</h3>')
TOUCH=[('Move','Drag the left side'),('Look','Drag the right side'),('Sprint','Push the stick to the edge'),('Jump','Tap Jump (Up in the air)'),
       ('Fly / Land','Tap ··· then Fly'),('Go down','Hold Down while flying'),('Punch','Tap, aims at the nearest person'),('Kick, Hug, Sit','Tap ··· then the move'),
       ('Board','Tap the prompt'),('Pause','Pause button, top right')]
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
// admin: the pause menu's "Get off at" stops and its settings (time, clock speed, comic look) show only on a device that opened the game with ?admin once (?admin=0 turns it off). It only hides menus; it is not security
{let a='';try{const q=location.search.match(/[?&]admin(?:=([^&]*))?(?:&|$)/);if(q){a=q[1]==='0'?'':'1';localStorage.setItem('mdAdmin',a)}else a=localStorage.getItem('mdAdmin')||''}catch(_){}
 document.body.classList.toggle('admin',a==='1')}
// full screen: the Fullscreen API where there is one; iPhone Safari has none for pages, so there the tip says to add it to the home screen
{const d=document,el=d.documentElement,B=d.body,can=!!(el.requestFullscreen||el.webkitRequestFullscreen),app=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true,
  on=()=>!!(d.fullscreenElement||d.webkitFullscreenElement),
  lab=()=>{const f=on();$('#fs').setAttribute('aria-label',f?'Exit full screen':'Full screen');$('#fs2').textContent=f?'Exit full screen':'Full screen'},
  tog=()=>{try{if(on()){(d.exitFullscreen||d.webkitExitFullscreen).call(d)}else{const r=(el.requestFullscreen||el.webkitRequestFullscreen).call(el,{navigationUI:'hide'});if(r&&r.catch)r.catch(()=>{})}}catch(_){}};
 B.classList.toggle('nofs',!can||app);B.classList.toggle('app',app);
 if(can){$('#fs').addEventListener('click',tog);$('#fs2').addEventListener('click',tog);d.addEventListener('fullscreenchange',lab);d.addEventListener('webkitfullscreenchange',lab);lab()}}
// standby: after 8 s with no input everything fades, the camera drifts slowly round you and the place name and game time sit in a corner like a wallpaper; any touch, key, click or mouse move brings it all back
{const I=self.IDLE={on:false},B=document.body,T=8000,W=$('#idl');let last=performance.now();
 const wake=()=>{last=performance.now();if(I.on){I.on=false;B.classList.remove('idle')}};
 ['pointerdown','keydown','wheel','touchstart'].forEach(t=>addEventListener(t,wake,{capture:true,passive:true}));
 addEventListener('mousemove',e=>{if(Math.abs(e.movementX)+Math.abs(e.movementY)>3)wake()},{capture:true,passive:true});
 const fill=()=>{const h=$('#here').children;W.children[0].textContent=h[0].textContent;W.children[1].textContent=h[1].textContent;W.children[2].textContent=$('#clk').textContent||$('#clk').value||''};
 setInterval(()=>{const a=document.activeElement,busy=!B.classList.contains('walking')||B.classList.contains('paused')||document.querySelector('.nt-chat.open,.nt-modal.open')||a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)||Object.values(walk.keys).some(Boolean);
  if(busy){wake();return}
  if(I.on)fill();else if(performance.now()-last>T){fill();I.on=true;B.classList.add('idle')}},500)}""")
R("if(hs>1.5&&performance.now()-look.last>1200){const w=walk.yaw+Math.PI;",
  "if(self.IDLE&&self.IDLE.on){look.yaw+=dt*.06;look.pitch+=(.16-look.pitch)*Math.min(1,dt*.4)}else if(hs>1.5&&performance.now()-look.last>1200){const w=walk.yaw+Math.PI;")
# player names in chat were darkened for a white panel; the panel is dark now
R(".offsetHSL(0,0,-.18).getHexString()",".offsetHSL(0,0,.12).getHexString()")

CSS=r"""
/* ---- hud style (blender/patch_hud.py) */
:root{--ink:#0c0818;--neon:#ffe14d;--cy:#2de2e6;--pk:#ff3d81;--cream:#fff4dc;--red:#ff3d81;--board:#ffe14d;--paper:#fff4dc;
 --glass:linear-gradient(180deg,rgba(26,18,50,.92),rgba(11,7,24,.92));--line:rgba(45,226,230,.38);
 --cut:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px);
 --mis:-3px 0 0 var(--cy),3px 2px 0 var(--pk),0 6px 0 var(--ink);--fh:Anton,Impact,'Arial Narrow',sans-serif;--ft:Rajdhani,Mukta,system-ui,sans-serif}
html,body{background:#120c24;font:600 16px/1.4 var(--ft)}
[lang=mr]{font-family:Mukta,system-ui,sans-serif}
button{font:700 16px/1.1 var(--ft);text-transform:uppercase;letter-spacing:.06em}
button:focus-visible,input:focus-visible,a:focus-visible,select:focus-visible{outline:2px solid var(--cy);outline-offset:3px}
kbd,.keys kbd{font:700 14px/1 var(--ft);background:rgba(255,255,255,.04);color:var(--cream);border:1px solid var(--line);border-radius:3px;box-shadow:0 2px 0 var(--cy);min-width:26px;padding:5px 7px 4px}
/* title */
#bar{display:none!important}
#hud{left:max(32px,env(safe-area-inset-left));top:auto;bottom:max(40px,env(safe-area-inset-bottom));width:auto;max-width:calc(100% - 48px)}
.logo{margin:0;font:400 72px/.92 var(--fh);text-transform:uppercase;letter-spacing:.01em;color:var(--cream);transform:skew(-8deg);text-shadow:var(--mis)}
.logo span{display:block;margin:0 0 6px 4px;font:800 30px/1.1 Mukta,system-ui,sans-serif;letter-spacing:0;color:var(--neon);text-shadow:2px 2px 0 var(--ink)}
.tag{margin:12px 0 22px 6px;font:700 15px/1 var(--ft);text-transform:uppercase;letter-spacing:.42em;color:var(--cy);text-shadow:0 1px 6px rgba(0,0,0,.7)}
.go{position:relative;background:var(--neon);color:var(--ink);border:3px solid var(--ink);border-radius:0;min-height:60px;padding:0 34px 0 58px;font:400 30px/1 var(--fh);letter-spacing:.04em;
 transform:skew(-8deg);box-shadow:6px 6px 0 var(--pk);transition:transform .08s,box-shadow .08s}
.go::before{content:'';position:absolute;left:24px;top:50%;margin-top:-11px;border:11px solid transparent;border-left:17px solid var(--ink);border-right:0}
.go:hover{background:var(--neon);transform:skew(-8deg) translate(-2px,-2px);box-shadow:8px 8px 0 var(--pk)}
.go:active{transform:skew(-8deg) translate(4px,4px);box-shadow:2px 2px 0 var(--pk)}
#hud .go{width:auto;margin:0}
#hud .row{display:flex;align-items:center;gap:16px}
#fs{width:52px;height:52px;min-height:52px;padding:0;display:grid;place-items:center;background:rgba(12,8,24,.45);color:var(--cream);border:1.5px solid rgba(255,244,220,.45);transform:skew(-8deg)}
#fs:hover{border-color:var(--cream)}#fs:active{background:var(--neon);color:var(--ink)}
body.nofs #fs,body.nofs #fs2{display:none}
#fstip{display:none;flex-basis:100%;margin:0;font:600 13px/1.35 var(--ft);color:rgba(255,244,220,.7)}
body.nofs:not(.app) #fstip{display:block}
@media(pointer:fine){#fstip{display:none!important}}
#cred{position:fixed;z-index:2;right:max(12px,env(safe-area-inset-right));bottom:max(8px,env(safe-area-inset-bottom));margin:0;font:600 10px/1.2 var(--ft);letter-spacing:.04em}#cred a{color:rgba(255,244,220,.32);text-decoration:none}#cred a:hover{color:rgba(255,244,220,.7)}
.walking #cred{display:none}
#msg{font:700 17px/1.2 var(--ft);text-transform:uppercase;letter-spacing:.25em;color:var(--cream);text-shadow:0 2px 0 var(--ink),0 0 12px rgba(0,0,0,.6)}
/* in game: place name, height, hints, prompts */
#here{display:block!important;left:auto;right:max(28px,env(safe-area-inset-right));top:auto;bottom:max(34px,env(safe-area-inset-bottom));min-width:0;padding:0;text-align:right;background:none;box-shadow:none;
 pointer-events:none;opacity:0;transform:translateX(24px);transition:opacity .5s,transform .5s}
body:not(.walking) #here{visibility:hidden}
#here.show{opacity:1;transform:none}
#here b{font:800 22px/1.1 Mukta,system-ui,sans-serif;color:var(--neon);text-shadow:2px 2px 0 var(--ink)}
#here span{display:block;font:400 40px/1 var(--fh);text-transform:uppercase;color:var(--cream);transform:skew(-8deg);text-shadow:var(--mis)}
#alt{font:700 13px/1.2 var(--ft);text-transform:uppercase;letter-spacing:.18em;color:var(--cy);text-shadow:0 1px 4px rgba(0,0,0,.9)}
#alt b{display:block;font:400 40px/1 var(--fh);letter-spacing:.02em;color:var(--cream);text-shadow:-2px 0 0 var(--cy),2px 1px 0 var(--pk),0 3px 0 var(--ink)}
#hint,#ask,.sheet,body .nt-chat,body .nt-card{background:var(--glass);color:var(--cream);border:1px solid var(--line);border-radius:0;clip-path:var(--cut);box-shadow:none}
#hint{padding:12px 16px;text-shadow:none;font-size:15px}#hint dd{font-weight:600}
#ask{font:700 17px/1 var(--ft);min-height:48px;padding:0 20px 0 10px}#ask kbd{background:var(--neon);color:var(--ink);border-color:var(--ink);box-shadow:none}
#edge{background:var(--glass)!important;color:var(--cream);border:1px solid var(--line);clip-path:var(--cut);padding:9px 16px;font:700 17px/1.2 var(--ft)!important;text-transform:uppercase;letter-spacing:.08em;text-shadow:none!important}
#toast{background:var(--glass)!important;border:1px solid var(--line);border-radius:0!important;clip-path:var(--cut);font:700 16px/1.2 var(--ft)!important;text-transform:uppercase;letter-spacing:.08em}
.lab{font:700 14px/1 var(--ft);text-transform:uppercase;letter-spacing:.1em;text-shadow:0 1px 3px #000,0 0 10px rgba(12,8,24,.9)}.lab::after{background:var(--cy)}
/* top right chips: players, chat, menu. The chat styles in real_social.js are added after this sheet, so these rules start with body to win */
#menu{right:max(16px,env(safe-area-inset-right));top:max(14px,env(safe-area-inset-top));width:46px;height:46px;min-height:46px;padding:0;background:var(--glass);border:1px solid var(--line);border-radius:0;clip-path:var(--cut);box-shadow:none}
#menu i{position:absolute;left:16px;top:14px;width:5px;height:16px;background:var(--cream);box-shadow:9px 0 0 var(--cream)}
#menu:active{background:var(--neon)}#menu:active i{background:var(--ink);box-shadow:9px 0 0 var(--ink)}
body .nt-bar{left:auto;right:calc(max(16px,env(safe-area-inset-right)) + 54px);top:max(14px,env(safe-area-inset-top));transform:none;gap:8px}
body .nt-bar button{height:46px;min-height:46px;padding:0 14px;border:1px solid var(--line);border-radius:0;clip-path:var(--cut);background:var(--glass);color:var(--cream);font:700 14px/1 var(--ft);text-transform:uppercase;letter-spacing:.08em}
body .nt-bar button:active{background:var(--neon);color:var(--ink)}
body .nt-new::after{background:var(--pk);box-shadow:0 0 8px var(--pk)}
body .nt-feed{top:auto;bottom:max(150px,env(safe-area-inset-bottom));left:max(24px,env(safe-area-inset-left));transform:none;width:min(340px,calc(100% - 48px));align-items:flex-start;justify-content:flex-end;gap:3px}
body .nt-feed div{padding:2px 0;border:0;border-radius:0;background:none;color:var(--cream);font:600 14px/1.35 var(--ft);text-shadow:0 1px 2px #000,0 0 8px rgba(12,8,24,.9);max-width:100%}
body .nt-feed b{font-weight:700;margin-right:2px}
@media(min-width:701px) and (pointer:fine){body .nt-chat{left:max(24px,env(safe-area-inset-left));transform:none;bottom:24px;width:min(360px,calc(100% - 48px));height:min(46vh,380px)}}
@media(pointer:coarse){body .nt-feed{bottom:auto;top:max(132px,env(safe-area-inset-top));left:max(16px,env(safe-area-inset-left));width:min(260px,62vw)}.nt-feed div{font-size:13px}.nt-feed div:nth-last-child(n+5){display:none}}
@media(pointer:coarse) and (max-height:500px){body .nt-feed{top:56px;width:min(240px,40vw)}.nt-feed div:nth-last-child(n+4){display:none}}
/* phone controls: as few as possible. Jump and Punch only; Fly, Kick, Hug and Sit sit behind a small dots button */
#joy{width:112px;height:112px;background:rgba(12,8,24,.18);border:1.5px solid rgba(255,244,220,.35);box-shadow:none;opacity:.75}
#knob{left:34px;top:34px;width:40px;height:40px;background:rgba(255,244,220,.9);border:0;box-shadow:0 1px 4px rgba(0,0,0,.4)}
#jump,#swing,#down,#mvs button,#more{background:rgba(12,8,24,.42);color:var(--cream);border:1.5px solid rgba(255,244,220,.45);border-radius:50%;box-shadow:none;
 font:700 12px/1 var(--ft);letter-spacing:.12em;text-transform:uppercase;transition:transform .06s,background .06s}
#jump:active,#swing:active,#down:active,#mvs button:active,#more:active{background:var(--neon);color:var(--ink);border-color:var(--neon);transform:scale(.94)}
#jump{right:24px;bottom:30px;width:68px;height:68px;font-size:13px}
#mvs [data-mv=punch]{right:104px;bottom:36px;width:54px;height:54px;font-size:11px;border-width:1.5px}
#down{right:104px;bottom:36px;width:54px;height:54px;font-size:11px}
#more{display:none;position:fixed;z-index:2;right:40px;bottom:112px;width:36px;height:36px;min-height:36px;padding:0;touch-action:none}
#more i,#more i::before,#more i::after{position:absolute;top:16px;width:4px;height:4px;border-radius:50%;background:var(--cream)}
#more i{left:16px}#more i::before,#more i::after{content:'';top:0}#more i::before{left:-8px}#more i::after{left:8px}
body.more #more{background:var(--cream)}body.more #more i,body.more #more i::before,body.more #more i::after{background:var(--ink)}
/* the tray: small pills stacked above the dots, shown only while open */
#swing,#mvs [data-mv=kick],#mvs [data-mv=hug],#mvs [data-mv=sit]{right:24px;width:auto;min-width:68px;height:34px;min-height:34px;padding:0 14px;border-radius:17px;font-size:11px}
#swing{bottom:160px}#mvs [data-mv=kick]{bottom:202px}#mvs [data-mv=hug]{bottom:244px}#mvs [data-mv=sit]{bottom:286px}
@media(pointer:coarse){.walking:not(.flying) #more{display:block}
 body:not(.more) #mvs [data-mv=kick],body:not(.more) #mvs [data-mv=hug],body:not(.more) #mvs [data-mv=sit],.walking:not(.flying):not(.more) #swing{display:none}
 .walking.flying #swing{bottom:112px}
 #here{right:auto;left:max(18px,env(safe-area-inset-left));top:max(64px,env(safe-area-inset-top));bottom:auto;text-align:left;transform:translateX(-24px)}#here span{font-size:28px}#here b{font-size:16px}
 #ask{bottom:120px;min-height:40px;font-size:14px}.walking.flying #alt{top:64px}
 #menu{width:40px;height:40px;min-height:40px}#menu i{left:13px;top:12px;width:4px;height:14px;box-shadow:8px 0 0 var(--cream)}
 body .nt-bar{right:calc(max(16px,env(safe-area-inset-right)) + 48px);gap:6px}.nt-bar button{height:40px;min-height:40px;padding:0 11px;font-size:12px}}
@media(pointer:coarse) and (max-height:500px){#ask{bottom:20px}#here{top:12px;left:auto;right:calc(max(16px,env(safe-area-inset-right)) + 56px)}#here span{font-size:22px}#here b{font-size:14px}.walking.flying #alt{top:56px}
 #swing{bottom:150px}#mvs [data-mv=kick]{bottom:190px}#mvs [data-mv=hug]{right:104px;bottom:150px}#mvs [data-mv=sit]{right:104px;bottom:190px}}
/* standby */
body.idle #here,body.idle #menu,body.idle #joy,body.idle #jump,body.idle #swing,body.idle #down,body.idle #mvs,body.idle #more,body.idle #ask,body.idle #hint,body.idle #alt,body.idle body .nt-bar,body.idle body .nt-feed,body.idle #edge,body.idle #labs{opacity:0!important;pointer-events:none;transition:opacity 1.2s}
#idl{position:fixed;z-index:2;left:max(32px,env(safe-area-inset-left));bottom:max(36px,env(safe-area-inset-bottom));pointer-events:none;opacity:0;transition:opacity .3s}
body.idle #idl{opacity:1;transition:opacity 1.8s .6s}
#idl b{display:block;font:800 20px/1.1 Mukta,system-ui,sans-serif;color:var(--neon);text-shadow:2px 2px 0 var(--ink)}
#idl span{display:block;font:400 54px/1 var(--fh);text-transform:uppercase;color:var(--cream);transform:skew(-8deg);text-shadow:var(--mis)}
#idl small{display:block;margin:10px 0 0 4px;font:700 14px/1 var(--ft);text-transform:uppercase;letter-spacing:.35em;color:var(--cy);text-shadow:0 1px 4px rgba(0,0,0,.8)}
@media(max-width:600px){#idl{left:20px;bottom:30px}#idl span{font-size:38px}#idl b{font-size:16px}}
@media(prefers-reduced-motion:reduce){body.idle #idl{transition:none}}
/* pause menu */
body:not(.admin) .trip,body:not(.admin) .sheet footer label{display:none}
body.admin .sheet header h2::after{content:'Admin';display:inline-block;margin-left:14px;padding:4px 8px 3px;vertical-align:middle;font:700 12px/1 var(--ft);letter-spacing:.2em;color:var(--ink);background:var(--neon);text-shadow:none;transform:skew(8deg)}
#pause{background:rgba(8,5,18,.74)}
@media(pointer:fine){#pause{background:radial-gradient(circle,rgba(255,61,129,.16) 1.4px,transparent 1.9px) 0 0/9px 9px,rgba(8,5,18,.74)}}
.sheet{clip-path:polygon(22px 0,100% 0,100% calc(100% - 22px),calc(100% - 22px) 100%,0 100%,0 22px);overflow:visible}
.sheet header{background:none;border-bottom:1px solid var(--line);padding:22px 30px 18px}
h2{font:400 52px/1 var(--fh);text-transform:uppercase;color:var(--cream);transform:skew(-8deg);text-shadow:var(--mis)}
h3{font:700 13px/1 var(--ft);text-transform:uppercase;letter-spacing:.28em;color:var(--cy);margin-bottom:14px}
#resume{font-size:24px;min-height:52px;padding-left:50px}#resume::before{left:20px;margin-top:-9px;border-width:9px;border-left-width:14px}
.tabs{display:flex;gap:0;margin:20px 30px 0;width:max-content;max-width:calc(100% - 40px);border:1px solid var(--line)}
.tabs button{min-height:40px;padding:0 18px;font-size:14px;color:rgba(255,244,220,.65)}
.tabs button[aria-pressed=true]{background:var(--neon);color:var(--ink)}
.keys{padding:18px 30px 24px}.keys[hidden]{display:none}
.keys dt{min-width:112px}.keys dd{font-weight:600}#ktouch dl{grid-template-columns:150px minmax(0,1fr)}#ktouch dt{font:700 14px/1.2 var(--ft);text-transform:uppercase;letter-spacing:.08em;color:var(--neon)}
.trip{background:rgba(255,255,255,.03);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.line button{font:600 13px/1.15 var(--ft);text-transform:none;letter-spacing:0}
.line button::before{top:12px;height:3px;background:var(--cy)}
.line button::after{width:18px;height:18px;margin:3px 0 7px;border:3px solid var(--cy);background:var(--ink)}
.line button:hover::after{background:var(--cy)}.line button[aria-pressed=true]::after{background:var(--neon);border-color:var(--neon)}
.sheet footer label{font:700 13px/1 var(--ft);text-transform:uppercase;letter-spacing:.12em}
.sheet footer button{text-decoration:none;border:1px solid var(--line);padding:0 16px;font-size:14px}
.sheet footer button:hover{border-color:var(--pk);color:var(--pk)}
select{background:#160f2c;color:var(--cream);border:1px solid var(--line);border-radius:0;font:700 14px var(--ft)}
input[type=range]{height:6px;border-radius:0}#tod,#tod2{width:150px}
input[type=range]::-webkit-slider-thumb{width:18px;height:18px;border-radius:0;background:var(--neon);border:3px solid var(--ink);transform:rotate(45deg)}
input[type=range]::-moz-range-thumb{width:12px;height:12px;border-radius:0;background:var(--neon);border:3px solid var(--ink)}
#comic{accent-color:var(--neon);width:20px;height:20px}
/* chat and player cards */
body .nt-chat,body .nt-card{font:600 15px/1.35 var(--ft)}
body .nt-head{border-bottom:1px solid var(--line);font:400 22px/1 var(--fh);text-transform:uppercase;letter-spacing:.03em}
body .nt-x{font:400 24px/1 var(--fh);color:var(--cream)}
body .nt-form{border-top:1px solid var(--line)}
body .nt-card input[type=text],body .nt-form input{background:#160f2c;color:var(--cream);border:1px solid var(--line);border-radius:0;font:600 16px var(--ft)}
body .nt-btn{background:var(--neon);color:var(--ink);border:2px solid var(--ink);border-radius:0;font:700 14px var(--ft);text-transform:uppercase;letter-spacing:.08em}
body .nt-btn.q{background:none;color:var(--cream);border:1px solid var(--line)}
body .nt-modal{background:rgba(8,5,18,.74)}
body .nt-top{background:none;border-bottom:1px solid var(--line)}.nt-top h3{font:400 30px/1 var(--fh);letter-spacing:.02em;text-transform:uppercase;color:var(--cream)}
body .nt-list button{background:rgba(255,255,255,.03);color:var(--cream);border:1px solid var(--line);border-radius:0;font:600 16px var(--ft);text-transform:none;letter-spacing:0}
body .nt-soc a{color:var(--neon)}.nt-err{color:var(--pk)}
/* small screens */
@media(max-width:600px){.logo{font-size:52px}.logo span{font-size:24px}.tag{letter-spacing:.3em}#hud{left:20px;bottom:44px}h2{font-size:40px}.tabs{margin-inline:20px}.keys{padding-inline:20px}#ktouch dl{grid-template-columns:110px minmax(0,1fr)}}
@media(max-height:520px){.logo{font-size:44px}.logo span{font-size:20px;margin-bottom:2px}.tag{display:none}#hud{bottom:36px}.logo{margin-bottom:14px}.go{min-height:50px;font-size:24px}}
@media(prefers-reduced-motion:reduce){#here,.go{transition:none}}
"""
R('</style></head>',CSS+'</style></head>')
open(P,'w').write(s)
