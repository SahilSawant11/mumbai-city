# marine-drive.html: fewer controls, a clean menu, and a cleaner, faster picture. Runs last (blender/md.sh).
# - One key does it all: E gets in, gets out, sits, lands. Space twice flies. Click hits. The older keys (F, G, R, T, X, H, V) still work.
# - The pause menu is one grid of tiles. The control lists, on-screen move buttons and grapple code nobody could reach are gone.
# - Ink lines come from how much 1/depth bends, which is zero on anything flat: no more false lines on the sea, roads and roofs.
#   Leaves mark themselves in the picture's spare channel (alpha 2), so they aren't outlined one by one. Leaves close to the camera melt away.
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_fresh: expected %d, found %d: %r'%(n,c,a[:110]))
    s=s.replace(a,b)
def cut(a,b,new=''):   # from a up to (not including) b
    global s
    if s.count(a)!=1: raise SystemExit('patch_fresh cut: %d of %r'%(s.count(a),a[:110]))
    i=s.index(a); j=s.index(b,i+len(a)); s=s[:i]+new+s[j:]

# ---- markup
cut('<button id="jump">','<button id="ask">')
cut('<div id="pause"','<script src=','''<div id="pause" role="dialog" aria-modal="true" aria-labelledby="pt"><div class="sheet"><header><h2 id="pt">Paused</h2><button id="resume" class="go">Play</button></header>
<footer><div class="tiles"><button id="store" type="button">Store</button><button id="mmp" type="button">Map</button><button id="mpl" type="button" hidden>Players</button><button id="mch" type="button" hidden>Chat</button><button id="mvo" type="button" hidden>Voice</button><button id="snd" type="button" aria-pressed="false">Sound on</button><button id="prof" type="button">Profile</button><button id="howto" type="button">Controls</button><button id="fs2" type="button">Full screen</button><button id="leave" type="button">Exit</button></div>
<label>Time <input id="tod2" type="range" min="0" max="24" step="0.05" value="18" aria-label="Time of day"> <output id="clk2">6:00 pm</output></label><label>Clock <select id="tspd"><option value="f">Fast day (24 min)</option><option value="r">Real Mumbai time</option><option value="s">Stopped</option></select></label><p id="fstip">On iPhone, tap Share, then Add to Home Screen, and open it from there to play full screen.</p></footer></div></div>
''')

# ---- styles: rules for things that are gone
a=s.index('<style>');b=s.index('</style>',a);st=s[a:b]
DEAD=re.compile(r'#(jump|swing|down|mvs|more|hint|kkey|ktouch|mmap|kf|ka|kc|stops)\b|\.(tabs|keys|trip)\b|\.more\b|\.line\b.*#stops')
def rule(m):
    keep=[q for q in m.group(1).split(',') if not DEAD.search(q)]
    return ','.join(keep)+m.group(2) if keep else ''
st=re.sub(r'(?<=[}\n;{/])([^{}@/;]*)(\{[^{}]*\})',lambda m:rule(m) if DEAD.search(m.group(1)) else m.group(0),st)
st+='''
.sheet{width:min(560px,calc(100vw - 28px))}.sheet header{display:flex;align-items:center;justify-content:space-between}
.sheet footer{display:block;padding:14px}.tiles{display:flex;flex-wrap:wrap;gap:12px}
.sheet .tiles button{flex:1 1 30%;min-height:54px;margin:0;padding:4px 6px 0;font:600 23px/1 var(--fh);letter-spacing:.04em;text-transform:uppercase}.sheet .tiles button[hidden]{display:none}
.sheet .tiles #store{background:var(--dots),var(--yel)}#mvo[aria-pressed=true]{background:var(--dots),var(--yel)}#snd[aria-pressed=true]{background:#ddd3bb!important}
.sheet footer label{margin-top:14px}#fstip{margin-top:12px}
@media(max-width:600px){.sheet .tiles button{flex-basis:40%}.sheet header h2{font-size:38px}}
@media(max-height:480px){.sheet .tiles button{flex-basis:22%;min-height:46px;font-size:19px}.sheet header{padding:8px 14px 4px}}
#mini{width:132px!important;height:132px!important}@media(pointer:coarse){#mini{width:96px!important;height:96px!important}#mini kbd{display:none}}
'''
s=s[:a]+st+s[b:]

# ---- behaviour
cut("const hintEl=$('#hint'),","const pause=on=>","const altEl=$('#alt'),hereEl=$('#here'),flying=()=>document.body.classList.toggle('flying',walk.fly);\n")
R("hero.rotation.y=walk.yaw;showKeys();","hero.rotation.y=walk.yaw;")
R("{pause(false);showKeys()});$('#menu')","pause(false));$('#menu')")
cut("{const tb=[...document.querySelectorAll('.tabs button')]","// no buttons over the game")
cut("// MENU_DOT=false","{const B=document.body;B.classList.toggle('nodot'"); R("B.classList.toggle('nodot',!MENU_DOT);\n","")
R("$('#mvo').addEventListener('click',","$('#mmp').addEventListener('click',()=>{pause(false);$('#mini').click()});\n $('#mvo').addEventListener('click',")
R("mv=m=>{const b=document.querySelector('#mvs [data-mv='+m+']');if(b)b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))},\n  fly=()=>$('#swing').click();","mv=m=>MOVES.act[m](),fly=()=>{if(!walk.ride&&!walk.boat)setFly(!walk.fly)};")
cut("  const ui=()=>{const box=document.getElementById('mvs')","  // ---- effects")
R("$('#swing').textContent=on?'Land':'Fly';$('#jump').textContent=on?'Up':'Jump';showKeys()","flying()")
R("walk.boat=null;showKeys();ask('')","walk.boat=null;ask('')"); R("if(hintEl)hintEl.classList.add('off');",""); s=s.replace("hintEl.classList.add('off');","")
s=s.replace("showKeys();","").replace(";showKeys()","").replace("showKeys()","0")
cut("const hold=(el,on,off)=>","\n// ---- Place labels")
cut("$('#stops').innerHTML=","\n"); cut("document.querySelectorAll('[data-s]')","\n")
R("k.textContent='G';askEl","k.textContent='E';askEl")
# grapple: nothing could start it any more
R("wantS=false,jp=","jp="); cut("  // grapple\n","  const up=(k.Space"); R("const up=(k.Space||walk.fly&&k.KeyE?1:0)-(k.KeyC||k.KeyQ?1:0);","const up=(k.Space?1:0)-(k.KeyC?1:0);")
R("cv.addEventListener('click',()=>{if(false&&walk.on&&look.pt==='mouse'&&look.moved<4&&document.pointerLockElement!==cv&&cv.requestPointerLock){try{const r=cv.requestPointerLock();if(r&&r.catch)r.catch(()=>{})}catch(_){}}});",
  "// a click that wasn't a drag hits\ncv.addEventListener('click',()=>{if(walk.on&&!walk.pause&&look.pt==='mouse'&&look.moved<4&&!walk.fly&&!walk.drive&&!walk.ride&&!walk.boat)MOVES.act.punch()});")
R("  if(e.code==='KeyG'&&!e.repeat)board();","""  if(e.code==='KeyE'&&!e.repeat){if(walk.fly)setFly(false);else if(askT||walk.ride||walk.boat||walk.drive)board();else MOVES.act.sit();return}
  // Space again in the air: fly (a wall you can run on or climb comes first)
  if(e.code==='Space'&&!e.repeat&&!walk.fly&&!walk.onG&&!walk.ride&&!walk.boat&&!walk.drive&&!PK.wall()&&!PK.on()){e.preventDefault();walk.spPrev=true;setFly(true);return}
  if(e.code==='KeyG'&&!e.repeat)board();""")
R("'W drive, S brake, A D steer, Space drift, H horn, G gets you out'","'W A S D to drive, Space to drift, E to get out'")
R("'Slide the left pad to steer. Hold Go to drive, Brake to stop or back up.'","'Slide the left pad to steer. Hold Go or Brake.'")

# the comic look is always on: no switch
cut("let COMIC=false;{const cb=","let bw=1,bh=1,","const COMIC=true;mFinal.uniforms.uCo.value=1;document.body.classList.add('comic');dispatchEvent(new Event('mdcomic'));\n")

# ---- the picture
cut("float ink(vec2 p,float w){","vec3 LIN(vec3 c)","""float il(vec2 p){return(uF+uN-(texture2D(tD,p).x*2.-1.)*(uF-uN))/(2.*uN*uF);}
float ink(vec2 p,float w){float i=il(p),d=1./i,x=(il(p+vec2(w,0.)*uPx)+il(p-vec2(w,0.)*uPx)-2.*i)*d,y=(il(p+vec2(0.,w)*uPx)+il(p-vec2(0.,w)*uPx)-2.*i)*d,k=min(x,y);
 return max(smoothstep(.03,.10,-k),smoothstep(.02,.06,max(x,y))*.55)*(1.-smoothstep(400.,1500.,d))*(1.-.92*step(1.5,texture2D(tS,p).a));}
""")
R("if(uLt<.5){float m=ink(uw+vec2(2.,1.)*uPx,w),y=ink(uw-vec2(2.,1.)*uPx,w);c=mix(c,vec3(.98,.22,.58),m*.3);c=mix(c,vec3(.10,.78,.92),y*.3);}","")
R("c*=1.-dt*.24*smoothstep(.55,.15,l);","c*=1.-dt*.12*smoothstep(.55,.15,l);")
R("for(int i=0;i<10;i++){float aa=an+float(i)*.31416,","for(int i=0;i<6;i++){float aa=an*1.67+float(i)*.5236,"); R("ao/=10.;","ao/=6.;")
R("for(int k=0;k<14;k++)","for(int k=0;k<8;k++)"); R("(float(k)+.5)/14.","(float(k)+.5)/8."); R("sc/(uLq>.5?3.:14.)","sc/(uLq>.5?3.:8.)")
# puddle reflections: 16 longer steps reach as far as 24 did, and the hit is still narrowed down
R("for(int i=0;i<24;i++)","for(int i=0;i<16;i++)"); R("t/1.27","t/1.42"); R("t*=1.27","t*=1.42",2)
R("float t=.35;for(int i=0;i<16","float t=.35*(1.+.42*fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584)))));for(int i=0;i<16")
# lamp reflections belong to the sea: at high tide they rose above the pavement and lay across it
LND=re.search(r'float lnd\(vec2 p\)\{.*?\n',s).group(0).strip()   # the sea's own test for land
R("uniform float uDay,uNight,uT;varying vec2 vQ;varying vec3 vW;varying float vF;${NOISE}void main(){","uniform sampler2D uTex,uTex2;uniform vec4 uB,uB2;uniform float uDay,uNight,uT;varying vec2 vQ;varying vec3 vW;varying float vF;${NOISE}"+LND+"void main(){if(lnd(vW.xz)>.6)discard;")
# leaves: marked for the ink pass, and melting away right in front of the camera
R("c=mix(vec3(dot(c,vec3(.25,.65,.10))),c,.84);}\n gl_FragColor=vec4(c,1.);}`}));","c=mix(vec3(dot(c,vec3(.25,.65,.10))),c,.94);}\n gl_FragColor=vec4(c,1.+lf);}`}));")
R("float lf=step(.5,vK.a),ao=mix(1.,clamp((vK.a-.55)/.45,0.,1.),lf);\n","float lf=step(.5,vK.a),ao=mix(1.,clamp((vK.a-.55)/.45,0.,1.),lf);\n #if SHAPE==1||SHAPE==2\n {float cd=distance(cameraPosition,vW);if(cd<4.5&&lf>.5&&fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))))>smoothstep(1.6,4.5,cd))discard;}\n #endif\n")
open(P,'w').write(s)
print('patch_fresh ok',len(s))
