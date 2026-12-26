# marine-drive.html: automatic graphics quality for every platform. Runs last in md.sh.
# Before: phones got the light build, but every computer got the full one at up to 2x pixels, whatever its GPU. A laptop on
# Intel graphics drew the heaviest version at full size, and when it fell behind it could only shrink the 3D picture to 65%:
# the last screen pass (outlines, wet-road reflections, corner shading, mist, glow, tone) still ran at full size.
# Now:
# 1. A quality tier is picked before anything is built, from the GPU's name: 0 low, 1 medium, 2 high, 3 ultra.
#    Software rendering: low. Intel HD/UHD, Iris Plus, Radeon Vega APUs: medium (the light build phones use).
#    Iris Xe, Arc, Apple M base, Radeon 680M/780M, GeForce MX: high (full build). Discrete GeForce/Radeon, Apple M Pro/Max: ultra.
#    Phones and tablets keep the light build (weak ones low, as before). Computers ask the browser for the fast GPU, so a
#    laptop with two GPUs no longer runs the game on the slow one.
# 2. Resolution is now the whole frame: the canvas itself shrinks, so the last screen pass costs less too.
# 3. One governor for every tier aims at 60 fps: it steps resolution down, then the cheaper corner shading and reflections,
#    then more resolution, then the glow, and steps back up when the frame rate holds (a step that brings the stutter back is
#    undone and tried again later, less often). When the processor is the limit it thins crowd and traffic first.
#    If a computer still can't keep up at the bottom of its tier, the next visit starts one tier lower.
# 4. Pause menu: Graphics (Auto, Low, Medium, High, Ultra), remembered on the device; a change applies on the next start.
# 5. Every shader is compiled while the loading screen is up, so nothing stalls the first time it comes into view
#    (slow on Windows, where each shader is translated for Direct3D).
# 6. Computers below ultra skip frames over ~95 fps (120/144 Hz screens), as phones did: less heat, steadier frames.
# Address flags: ?q=0..3 forces a tier, ?lite medium, ?high ultra, ?low low.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_tiers: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)

# ---- 1: tier, before the build constants
R("const LITE=matchMedia('(pointer:coarse)').matches||/[?&]lite\\b/.test(location.search),SHR=",
r"""// quality tier (blender/patch_tiers.py): 0 low, 1 medium, 2 high, 3 ultra
const TOUCH=matchMedia('(pointer:coarse)').matches,QK=(()=>{try{const k=localStorage.getItem('agQ')||'';return/^[0-3]$/.test(k)?k:''}catch(_){return''}})();self.QLIFE=1;
const GPUN=(()=>{if(TOUCH)return'';try{const c=document.createElement('canvas'),o={powerPreference:'high-performance'},g=c.getContext('webgl2',o)||c.getContext('webgl',o);if(!g)return'';
  const e=g.getExtension('WEBGL_debug_renderer_info'),r=String((e&&g.getParameter(e.UNMASKED_RENDERER_WEBGL))||g.getParameter(g.RENDERER)||''),l=g.getExtension('WEBGL_lose_context');if(l)l.loseContext();return r}catch(_){return''}})();
const QT=(()=>{const q=location.search,m=q.match(/[?&]q=([0-3])\b/);if(m)return+m[1];if(/[?&]low\b/.test(q))return 0;if(/[?&]lite\b/.test(q))return 1;if(/[?&](high|ultra)\b/.test(q))return 3;if(QK)return+QK;if(TOUCH)return 1;
  const g=GPUN;let t=2;
  if(/SwiftShader|llvmpipe|softpipe|Software|Basic Render|GDI Generic/i.test(g))t=0;
  else if(/Intel/i.test(g))t=/Arc.*A\d{3}/i.test(g)?3:/Iris.*Xe|Arc|Intel\(R\) Graphics\b/i.test(g)?2:1;
  else if(/NVIDIA|GeForce|Quadro|RTX|GTX/i.test(g))t=/\bMX ?\d|\bGT ?\d{3,4}\b|[89]\d0MX?\b|[789]\d0M\b/i.test(g)?2:3;
  else if(/AMD|Radeon|ATI/i.test(g))t=/\bRX ?\d{3,4}|Radeon Pro|Vega (56|64)|Radeon VII|\bR9 /i.test(g)?3:/\b[6-9][89]0M\b/i.test(g)?2:1;
  else if(/Apple M\d+ (Pro|Max|Ultra)/i.test(g))t=3;
  else if(/Mali|Adreno|PowerVR/i.test(g))t=1;
  // learnt on an earlier visit: this computer could not keep up even at the bottom of its tier
  try{const a=JSON.parse(localStorage.getItem('agQauto2')||'null');if(a&&a.g===g&&a.q<t)t=a.q}catch(_){}
  return t})();
const LITE=TOUCH||QT<2,SHR=""")
R("powerPreference:'default'}","powerPreference:TOUCH?'default':'high-performance'}")
R("const LOWQ=(()=>{const q=location.search;if(/[?&]high\\b/.test(q))return false;if(/[?&]low\\b/.test(q))return true;if(!LITE)return false;",
  "const LOWQ=(()=>{const q=location.search;if(QT===0)return true;if(QT>1||!TOUCH||QK||/[?&](high|lite|q=)/.test(q))return false;")
R("console.log('Quality:',LOWQ?'weak-phone mode':LITE?'phone':'full');",
  "console.log('Quality: tier',QT,['low','medium','high','ultra'][QT],LOWQ?'(weak mode)':'',LITE?'light build':'full build','|',GPUN||'phone');")
# pixel ratio cap per tier; the governor scales below it
R("ren.setPixelRatio(LOWQ?1:LITE?Math.min(devicePixelRatio,1.5):Math.min(devicePixelRatio,2));",
  "const PRC=LOWQ?1:TOUCH?(QT>2?2:1.5):[1,1,1.5,2][QT],PR0f=()=>Math.min(devicePixelRatio||1,PRC);ren.setPixelRatio(PR0f());")
R("if(LOWQ){LIFE.p*=.6;LIFE.w*=.6;LIFE.c*=.6;LIFE.jog*=.6}",
  "{const k=(LOWQ?.6:1)*(self.QLIFE||1);LIFE.p*=k;LIFE.w*=k;LIFE.c*=k;LIFE.jog*=k}")
R("const fSkip=()=>LITE&&performance.now()-lastT<","const fSkip=()=>(LITE||QT<3)&&performance.now()-lastT<")

# ---- 2: the whole frame follows the resolution scale
R("const fit=()=>{ren.setSize(innerWidth,innerHeight,false);",
  "const fit=()=>{const er=Math.max(.3,PR0f()*rs);if(Math.abs(ren.getPixelRatio()-er)>1e-3)ren.setPixelRatio(er);U.uPR.value=er;ren.setSize(innerWidth,innerHeight,false);")
R("const pr=ren.getPixelRatio(),w=Math.floor(innerWidth*pr*rs),h=Math.floor(innerHeight*pr*rs);",
  "const pr=ren.getPixelRatio(),w=Math.floor(innerWidth*pr),h=Math.floor(innerHeight*pr);")
R("Math.round(innerWidth*ren.getPixelRatio()*rs)+'x'+Math.round(innerHeight*ren.getPixelRatio()*rs)",
  "Math.round(innerWidth*ren.getPixelRatio())+'x'+Math.round(innerHeight*ren.getPixelRatio())")
R("(LOWQ?'weak-phone':LITE?'phone':'full')","('tier '+QT+(LOWQ?' weak':'')+' step '+QG.lv+(QLIFE<1?' crowd '+QLIFE.toFixed(2):''))")

# ---- 3: the governor (replaces the old phone-only steps)
R("if(nowT-lastAdj>2500&&nowT>(LITE?3500:6000)){lastAdj=nowT;if(adj.t&&ftA>adj.t*.93){rs=adj.r;adj.hold=nowT+9e4;adj.t=0;fit()}else if(LITE&&!noGlow&&ftA>(adj.cap||24)){noGlow=1;for(const r of[rtA,rtC]){ren.setRenderTarget(r);ren.clear(true,false,false)}ren.setRenderTarget(null)}else if(LITE&&!LQ.on&&ftA>(adj.cap||24)&&(rs<=1/ren.getPixelRatio()+.01||nowT<adj.hold)){LQ.set(1)}else if(ftA>(adj.cap||24)&&rs>(LITE?(LQ.on?.7:1)/ren.getPixelRatio()+.01:.66)&&nowT>adj.hold){adj.t=ftA;adj.r=rs;rs=Math.max(LITE?(LQ.on?.7:1)/ren.getPixelRatio():.65,rs-.12);fit()}else adj.t=0}",
  "QG.tick(nowT);")
R("ftA=ftA*.95+(nowT-lastT)*.05;","ftA=ftA*.95+Math.min(nowT-lastT,100)*.05;QG.f(nowT-lastT);")
R("sky.position.copy(cam.position);post();drawLabels()});","sky.position.copy(cam.position);post();drawLabels();QG.cpu(performance.now()-nowT)});")
R("const clk=new THREE.Clock();\nren.setAnimationLoop(",r"""// ---- automatic quality: one governor for every tier, aiming at 60 fps (blender/patch_tiers.py)
const QG=(()=>{const FL=TOUCH?.75:[.5,.6,.7,.8][QT],S={lv:0,t0:0,last:0,hold:0,wait:15e3,probe:null,bad:0,cpu:4,learnt:false,n:0,sum:0,slow:0};
  // best first: resolution steps, cheaper corner shading and reflections, more resolution steps, then no glow
  const ladder=()=>{const fl=Math.min(1,FL/PR0f()),mid=Math.max(fl,.75),A=[];let r=1;while(r>mid+.005){A.push({r,lq:0,g:1});r=Math.max(mid,r*.88)}A.push({r:mid,lq:0,g:1},{r:mid,lq:1,g:1});
    while(r>fl+.005){r=Math.max(fl,r*.88);A.push({r,lq:1,g:1})}A.push({r:fl,lq:1,g:0});return A};
  const apply=A=>{const q=A[Math.min(S.lv,A.length-1)];if(Math.abs(rs-q.r)>.004){rs=q.r;fit()}LQ.set(LOWQ||q.lq?1:0);const ng=LOWQ||!q.g?1:0;
    if(ng&&!noGlow){for(const r of[rtA,rtC]){ren.setRenderTarget(r);ren.clear(true,false,false)}ren.setRenderTarget(null)}noGlow=ng};
  // the bottom of this tier was not enough: start one tier lower on the next visit (Auto only)
  const learn=()=>{if(S.learnt||QK||TOUCH||QT===0)return;S.learnt=true;try{localStorage.setItem('agQauto2',JSON.stringify({g:GPUN,q:QT-1}))}catch(_){}console.log('Quality: next start one tier lower')};
  const K={get lv(){return S.lv},cpu(ms){S.cpu=S.cpu*.95+Math.min(ms,60)*.05},f(dt){if(dt>250)return;S.n++;S.sum+=dt;if(dt>21)S.slow++},
    tick(now){if(!CELLS.go||document.hidden||self.IDLE&&self.IDLE.on/* standing still runs at 30 fps on purpose */){S.t0=0;S.n=S.sum=S.slow=0;return}if(!S.t0){S.t0=now;S.last=now;S.n=S.sum=S.slow=0;return}if(now-S.t0<2500||now-S.last<1500||S.n<20)return;S.last=now;
      // this window of frames: mean time and share of frames that missed 60 fps (one hitch alone moves nothing)
      const A=ladder(),n=A.length-1,f=S.sum/S.n,sl=S.slow/S.n,cpuB=S.cpu>Math.max(10,f*.75);S.n=S.sum=S.slow=0;if(S.lv>n)S.lv=n;
      // a step up is on trial for a few seconds: undone if the stutter comes back, and the next try waits twice as long
      if(S.probe){if(f>17.9&&sl>.08||f>19){if(S.probe.life)self.QLIFE=S.probe.life;else{S.lv=S.probe.lv;apply(A)}S.wait=Math.min(S.wait*2,3e5);S.hold=now+S.wait;S.probe=null;return}if(now-S.probe.t<4500)return;S.probe=null;S.wait=15e3}
      if(f>18.3&&sl>.12||f>21){if(cpuB&&self.QLIFE>.55){self.QLIFE=Math.max(.5,self.QLIFE-.15);S.hold=now+S.wait;return}
        if(S.lv<n){S.lv=Math.min(n,S.lv+(f>30?2:1));apply(A);S.hold=now+S.wait}else if(f>25&&++S.bad>=5)learn();return}
      S.bad=0;if(!(f<15.2||f<17.4&&sl<.05&&now>S.hold))return;
      if(S.lv>0){S.probe={lv:S.lv,t:now};S.lv--;apply(A)}else if(self.QLIFE<1){S.probe={life:self.QLIFE,t:now};self.QLIFE=Math.min(1,self.QLIFE+.15)}S.hold=now+S.wait}};
  apply(ladder());
  // pause menu: Graphics, remembered on this device, used from the next start
  {const b=document.getElementById('gfx'),N=['Low','Medium','High','Ultra'];if(b){const get=()=>{try{return localStorage.getItem('agQ')||''}catch(_){return''}},
    lab=()=>{const k=get();b.textContent='Graphics: '+(k?N[+k]:'Auto')+(k!==QK?' (next start)':'')};lab();
    b.addEventListener('click',()=>{const k=get(),n=k===''?'0':k==='3'?'':String(+k+1);try{n?localStorage.setItem('agQ',n):localStorage.removeItem('agQ')}catch(_){}lab()})}}
  return K})();
const clk=new THREE.Clock();
ren.setAnimationLoop(""")
R('<button id="snd" type="button" aria-pressed="false">Sound on</button>',
  '<button id="snd" type="button" aria-pressed="false">Sound on</button><button id="gfx" type="button">Graphics: Auto</button>')

# ---- 5: compile every shader under the loading screen
R("slim();perfCull();CELLS.go=true;msg.remove();",
  "slim();perfCull();CELLS.go=true;try{ren.compile(scene,cam)}catch(e){console.warn('shader warm-up',e)}msg.remove();")

open(P,'w').write(s);print('patch_tiers ok',len(s))
