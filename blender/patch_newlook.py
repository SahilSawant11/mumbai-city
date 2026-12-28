# marine-drive.html: the new look (Dec 2026). Run last (blender/md.sh does).
# 1. Sodium: night navy (#0f1626), the orange of Marine Drive's street lamps (#ff8c2b), cream (#f3ece0) and slate (#3a4458),
#    in place of yellow, red and purple.
# 2. Title screen in the style of Forza Horizon: the live city fills the screen, the name sits small top left, the clock top right,
#    and the menu is a row of big tiles along the bottom (Free roam, Store, Map, Full screen; two by two on phones).
# 3. Loading in the style of GTA's cover art: a wall of panels of still shots from the game (assets/look/), a real tip about the
#    city, and the loading step with a small spinner. Nothing to press until the city is built; then it fades into the title.
# 4. Pause menu in the style of Ghost of Tsushima: words only over the live city, no boxes. On a computer it sits on the right,
#    on phones on the left. The one under the pointer or in focus turns orange and gets a short line.
# 5. The game is called Afterglow: title, page title, home-screen name and the loading wall.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_newlook: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- 1. colours
R(":root{color-scheme:dark;--ink:#17131f;--board:#ffc91f;--red:#d92b23;--paper:#fff}",":root{color-scheme:dark;--ink:#0f1626;--board:#ff8c2b;--red:#ff8c2b;--paper:#f3ece0}")
R("--ink:#111014;--paper:#fff6e0;--yel:#ffd21f;--red:#e8262a;","--ink:#0f1626;--paper:#f3ece0;--yel:#ff8c2b;--red:#ff8c2b;")
R("--board:#ffd21f;","--board:#ff8c2b;")
R("const C_={ink:'#111014',paper:'#fff6e0',yel:'#ffd21f',red:'#e8262a',","const C_={ink:'#0f1626',paper:'#f3ece0',yel:'#ff8c2b',red:'#ff8c2b',")
R("<meta name=\"theme-color\" content=\"#120c24\">","<meta name=\"theme-color\" content=\"#0f1626\">")
R("html,body{margin:0;height:100%;background:#2a1c48;","html,body{margin:0;height:100%;background:#0f1626;")

# ---- 5. the name: Afterglow
R('<meta name="apple-mobile-web-app-title" content="Marine Drive">','<meta name="apple-mobile-web-app-title" content="Afterglow">')
R('<title>Marine Drive, Mumbai</title>','<title>Afterglow</title>')
R('<meta name="claude:search" content="Walk and fly around a realistic Marine Drive, Mumbai, in the browser.">','<meta name="claude:search" content="Afterglow: walk, drive and fly around a realistic Marine Drive, Mumbai, at dusk, in the browser.">')
R('<h1 class="logo"><span lang="mr">मरीन ड्राइव्ह</span>Marine Drive</h1><p class="tag">Mumbai at dusk</p>','<h1 class="logo">Afterglow</h1><p class="tag">Marine Drive, Mumbai</p>')
R('cannot run Mumbai at dusk.','cannot run Afterglow.')
R("name:'Mumbai at dusk',description:","name:'Afterglow',description:")

CSS=r"""<style>
/* ---- new look (blender/patch_newlook.py) */
body #msg{display:none!important}
body.lk-loading #hud,body.lk-loading #cred{visibility:hidden}
/* loading: a wall of panels */
#lk-load{position:fixed;inset:0;z-index:6;background:#0f1626;transition:opacity .6s}
#lk-load.out{opacity:0;pointer-events:none}
#lk-load .nm{position:absolute;z-index:1;left:max(48px,env(safe-area-inset-left));top:max(36px,env(safe-area-inset-top));margin:0;font:600 72px/1 var(--fh,Teko,sans-serif);letter-spacing:.04em;color:#f3ece0;text-shadow:0 2px 24px rgba(15,22,38,.7)}
@media (max-width:700px){#lk-load .nm{left:24px;font-size:54px}}
#lk-load .wall{position:absolute;inset:0;display:grid;grid-template-columns:1.3fr 1fr 1fr 1fr;grid-template-rows:1fr 1fr;gap:10px;padding:10px}
#lk-load .wall img{display:block;width:100%;height:100%;min-height:0;min-width:0;object-fit:cover;background:#3a4458;transition:opacity .5s}
#lk-load .wall img.sw{opacity:0}
#lk-load .wall img:first-child{grid-row:span 2}
#lk-load .band{position:absolute;left:0;right:0;bottom:0;padding:90px max(48px,env(safe-area-inset-right)) max(40px,env(safe-area-inset-bottom)) max(48px,env(safe-area-inset-left));display:flex;align-items:flex-end;justify-content:space-between;gap:32px;background:linear-gradient(0deg,rgba(15,22,38,.95) 40%,rgba(15,22,38,0))}
#lk-load .tip{max-width:720px;color:#f3ece0;font:800 21px/1.4 var(--ft,Nunito,sans-serif)}
#lk-load .tip b{display:block;margin-bottom:8px;color:#ff8c2b;font:600 24px/1 var(--fh,Teko,sans-serif);letter-spacing:.08em}
#lk-load .st{display:flex;align-items:center;gap:14px;flex:none;color:#f3ece0;font:600 24px/1 var(--fh,Teko,sans-serif);letter-spacing:.06em;text-transform:uppercase;text-align:right}
#lk-load .st i{width:30px;height:30px;flex:none;border-radius:50%;border:4px solid rgba(243,236,224,.25);border-top-color:#ff8c2b;animation:lkspin 1s linear infinite}
#lk-load.err .st i{display:none}#lk-load.err .st{max-width:520px;text-transform:none;font:800 17px/1.4 var(--ft,Nunito,sans-serif)}
@keyframes lkspin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){#lk-load .st i{animation:none}#lk-load{transition:none}}
@media (max-width:700px){#lk-load .wall{grid-template-columns:1fr 1fr;grid-template-rows:1.3fr 1fr 1fr}#lk-load .wall img:first-child{grid-row:auto;grid-column:span 2}#lk-load .wall img:nth-child(n+6){display:none}
 #lk-load .band{flex-direction:column;align-items:flex-start;gap:18px;padding:70px 24px max(28px,env(safe-area-inset-bottom))}#lk-load .tip{font-size:18px}#lk-load .st{text-align:left}}
/* title: live city, small name, tiles */
#lk-shade,#lk-info,#lk-tiles{display:none}
body:not(.walking):not(.lk-loading) #lk-shade,body:not(.walking):not(.lk-loading) #lk-info{display:block}
body:not(.walking):not(.lk-loading) #lk-tiles{display:grid}
#lk-shade{position:fixed;inset:0;z-index:1;pointer-events:none;background:linear-gradient(0deg,rgba(15,22,38,.85) 0,rgba(15,22,38,0) 42%),linear-gradient(180deg,rgba(15,22,38,.55) 0,rgba(15,22,38,0) 24%)}
body #hud{left:max(48px,env(safe-area-inset-left))!important;top:max(40px,env(safe-area-inset-top))!important;bottom:auto!important;max-width:60%}
body #hud .logo{font-size:72px!important;margin:0!important;color:#f3ece0!important;text-shadow:none!important;-webkit-text-stroke:0!important}
body #hud .logo span{font-size:22px!important;color:#ff8c2b!important;background:none!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0 0 4px!important}
body #hud .tag{margin:6px 0 0!important;padding:0!important;background:none!important;border:0!important;box-shadow:none!important;color:#ff8c2b!important;font:600 22px/1 var(--fh,Teko,sans-serif)!important;letter-spacing:.3em!important;text-transform:uppercase}
body #hud .row{display:none!important}
#lk-info{position:fixed;z-index:2;right:max(48px,env(safe-area-inset-right));top:max(44px,env(safe-area-inset-top));text-align:right;color:#f3ece0;pointer-events:none}
#lk-info b{display:block;font:600 36px/1 var(--fh,Teko,sans-serif);letter-spacing:.04em}
#lk-info small{display:block;margin-top:2px;font:800 14px/1.3 var(--ft,Nunito,sans-serif);color:rgba(243,236,224,.8)}
#lk-tiles{position:fixed;z-index:2;left:max(48px,env(safe-area-inset-left));right:max(48px,env(safe-area-inset-right));bottom:max(44px,env(safe-area-inset-bottom));height:160px;grid-template-columns:2fr 1fr 1fr 1fr;gap:12px}
#lk-tiles button{position:relative;display:flex;flex-direction:column;justify-content:flex-end;align-items:flex-start;gap:6px;min-height:0;padding:18px 20px;text-align:left;color:#f3ece0;background:rgba(58,68,88,.92);border:0;border-radius:0;box-shadow:none;cursor:pointer;transition:transform .12s}
#lk-tiles button b{font:600 34px/.9 var(--fh,Teko,sans-serif);letter-spacing:.04em}
#lk-tiles button small{font:800 14px/1.3 var(--ft,Nunito,sans-serif);opacity:.8;text-transform:none;letter-spacing:0}
#lk-tiles button::before,#lk-tiles button::after{display:none!important}
#lk-tiles button{text-transform:uppercase}
#lk-tiles button.lk-go{background:#ff8c2b;color:#0f1626}#lk-tiles button.lk-go b{font-size:56px}
#lk-tiles button:hover,#lk-tiles button:focus-visible{transform:translateY(-4px);outline:3px solid #f3ece0;outline-offset:3px}
body.nofs #lk-tiles .fs{display:none}body.nofs #lk-tiles{grid-template-columns:2fr 1fr 1fr}
@media (prefers-reduced-motion:reduce){#lk-tiles button{transition:none}}
#cred{z-index:2}
@media (max-width:700px){body #hud{left:24px!important;top:max(28px,env(safe-area-inset-top))!important;max-width:calc(100% - 48px)}body #hud .logo{font-size:54px!important}body #hud .tag{font-size:18px!important}
 #lk-info{display:none!important}
 #lk-tiles .fs{grid-column:span 2}
 #lk-tiles{left:20px;right:20px;bottom:calc(max(20px,env(safe-area-inset-bottom)) + 44px);height:auto;grid-template-columns:1fr 1fr;gap:10px}#lk-tiles button{min-height:74px;padding:12px 14px}#lk-tiles button b{font-size:28px}#lk-tiles button small{display:none}
 #lk-tiles button.lk-go{grid-column:span 2;min-height:96px}#lk-tiles button.lk-go b{font-size:46px}#lk-tiles button.lk-go small{display:block}
 body.nofs #lk-tiles{grid-template-columns:1fr 1fr}body.nofs #lk-tiles button.lk-go{grid-column:span 2}}
@media (max-height:520px){#lk-tiles{height:96px}#lk-tiles button small{display:none}#lk-tiles button.lk-go b{font-size:40px}body #hud .logo{font-size:44px!important}}
/* pause menu: words only */
html body #pause{background:linear-gradient(270deg,rgba(15,22,38,.86) 0,rgba(15,22,38,.5) 30%,rgba(15,22,38,0) 62%)!important;padding:0!important}
html body.paused #pause{display:flex!important;justify-content:flex-end;align-items:center}
html body #pause .sheet{width:auto!important;max-width:none!important;margin:0 max(80px,env(safe-area-inset-right)) 0 0!important;padding:0!important;background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;display:flex!important;flex-direction:column;align-items:flex-end;gap:10px!important;overflow:visible!important;color:#f3ece0!important}
html body #pause .sheet header,html body #pause .sheet footer{display:flex!important;flex-direction:column;align-items:flex-end;gap:2px;padding:0!important;margin:0!important;background:none!important;border:0!important;box-shadow:none!important}
html body #pause .sheet h2{margin:0 0 10px!important;padding:0!important;background:none!important;border:0!important;box-shadow:none!important;color:rgba(243,236,224,.6)!important;font:600 22px/1 var(--fh,Teko,sans-serif)!important;letter-spacing:.3em!important;text-shadow:none!important;-webkit-text-stroke:0!important}
html body #pause .tiles{display:flex!important;flex-direction:column;align-items:flex-end;gap:2px!important;margin:0!important;padding:0!important}
html body #pause .sheet button:not([hidden]){display:flex!important;align-items:center;justify-content:flex-end;gap:16px;width:auto!important;min-height:54px!important;margin:0!important;padding:4px 0 0!important;background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;color:rgba(243,236,224,.75)!important;font:400 42px/1 var(--fh,Teko,sans-serif)!important;letter-spacing:.12em!important;text-transform:uppercase!important;text-shadow:none!important;transform:none!important;cursor:pointer}
html body #pause .sheet button:not([hidden])::before,html body #pause .sheet button:not([hidden])::after{display:none!important}
html body #pause .sheet button:not([hidden])::after{content:'';display:block!important;order:2;width:28px;height:3px;background:transparent;position:static!important;border:0!important;box-shadow:none!important}
html body #pause .sheet button:not([hidden]):hover,html body #pause .sheet button:not([hidden]):focus-visible{color:#ff8c2b!important;outline:none!important}
html body #pause .sheet button:not([hidden]):hover::after,html body #pause .sheet button:not([hidden]):focus-visible::after{background:#ff8c2b}
html body #pause .sheet #resume{color:#f3ece0!important}
html body #pause .sheet label,html body #pause .sheet #fstip{color:rgba(243,236,224,.75)!important;font:800 14px/1.4 var(--ft,Nunito,sans-serif)!important;text-align:right;max-width:340px;margin:6px 0 0!important;background:none!important;border:0!important}
html body #pause .sheet button[aria-pressed=true]{color:#ff8c2b!important}
@media (pointer:coarse),(max-width:700px){html body #pause{background:linear-gradient(90deg,rgba(15,22,38,.88) 0,rgba(15,22,38,.55) 45%,rgba(15,22,38,.2) 100%)!important}
 html body.paused #pause{justify-content:flex-start}
 html body #pause .sheet{margin:0 0 0 max(32px,env(safe-area-inset-left))!important;align-items:flex-start}
 html body #pause .sheet header,html body #pause .sheet footer,html body #pause .tiles{align-items:flex-start!important}
 html body #pause .sheet button:not([hidden]){justify-content:flex-start;font-size:34px!important;min-height:48px!important}
 html body #pause .sheet button:not([hidden])::after{order:-1}
 html body #pause .sheet label,html body #pause .sheet #fstip{text-align:left}}
@media (max-height:520px){html body #pause .sheet button:not([hidden]){font-size:28px!important;min-height:38px!important}}
</style>
"""
R("</head>",CSS+"</head>")

EARLY=r"""<script>
// ---- new look (blender/patch_newlook.py): the loading wall, made first thing so its pictures load before the city data
{const D=document,B=D.body,ph=matchMedia('(max-width:700px)').matches;
 const TIPS=['High tide comes at 9 am and 9 pm. Sit on the sea wall then and the spray reaches you.',
  'Stand still for a few seconds and the camera drifts off to show you the city.',
  'Jump twice to fly. Fly high enough and you can zoom out to the whole Earth.',
  'The crowd fights back. Pick your fights.',
  'Stray dogs nap on the promenade, and thump their tails if you stop beside them.',
  'The crows fly inland to roost at sunset.',
  'Add ?room= and a name to the link to play in your own room with friends.'];
 const L=D.createElement('div');L.id='lk-load';L.setAttribute('role','status');
 // NPIC frames in assets/look (s0.jpg ...), all from the game. The wall shows 7 (5 on phones) and swaps one every few seconds.
 const NPIC=PICS_N,all=[...Array(NPIC).keys()].sort(()=>Math.random()-.5),pics=all.slice(0,ph?5:7),rest=all.slice(ph?5:7);
 L.innerHTML='<p class="nm">AFTERGLOW</p><div class="wall">'+pics.map(i=>'<img alt="" decoding="async" fetchpriority="high" data-i="'+i+'" src="assets/look/s'+i+'.jpg">').join('')+'</div>'+
  '<div class="band"><p class="tip"><b>DID YOU KNOW</b></p><p class="st"><span>Loading the city</span><i aria-hidden="true"></i></p></div>';
 L.querySelector('.tip').append(TIPS[Math.floor(Math.random()*TIPS.length)]);
 B.append(L);B.classList.add('lk-loading');
 if(rest.length){let n=0;const sw=setInterval(()=>{if(!L.isConnected){clearInterval(sw);return}const im=L.querySelectorAll('.wall img'),k=(n++*3+1)%im.length,el=im[k],nx=rest.shift(),pre=new Image();
  pre.onload=()=>{el.classList.add('sw');setTimeout(()=>{rest.push(+el.dataset.i);el.dataset.i=nx;el.src=pre.src;el.classList.remove('sw')},500)};pre.src='assets/look/s'+nx+'.jpg'},3200)}
 const st=L.querySelector('.st span'),done=()=>{B.classList.remove('lk-loading');L.classList.add('out');setTimeout(()=>L.remove(),700)};
 addEventListener('DOMContentLoaded',()=>{const iv=setInterval(()=>{const m=D.getElementById('msg');if(!m){clearInterval(iv);done();return}
  const t=(m.textContent||'').trim();
  if(/^(Could not|This browser)/.test(t)||/rror/.test(t)){L.classList.add('err');st.textContent=t;return}
  st.textContent=/Building/.test(t)?'Building the city':'Loading the city'},250)})}
</script>
"""
import glob
EARLY=EARLY.replace("PICS_N",str(len(glob.glob(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/assets/look/s*.jpg"))))
R("</head><body>","</head><body>\n"+EARLY)

JS=r"""<script>
// ---- new look (blender/patch_newlook.py): title screen shade, clock and tiles
{const D=document,B=D.body,$=q=>D.querySelector(q);
 const sh=D.createElement('div');sh.id='lk-shade';B.append(sh);
 const inf=D.createElement('div');inf.id='lk-info';inf.innerHTML='<b></b><small>Marine Drive, live</small>';B.append(inf);
 const clk=()=>{const c=$('#clk');inf.firstChild.textContent=c?(c.textContent||c.value||'').toUpperCase():''};clk();setInterval(clk,1000);
 const T=D.createElement('nav');T.id='lk-tiles';T.setAttribute('aria-label','Start');
 const go=()=>{const w=$('#walk');if(w)w.click()},then=id=>()=>{go();setTimeout(()=>{const b=$(id);if(b)b.click()},350)};
 [['lk-go','Free roam','Drop in on the roof and start walking',go],['','Store','Outfits, cars, wings',then('#store')],['','Map','See the whole stretch',then('#mmp')],['fs','Full screen','Hide the browser',()=>{const f=$('#fs');if(f)f.click()}]]
  .forEach(([c,t,sub,f])=>{const b=D.createElement('button');b.type='button';if(c)b.className=c;b.innerHTML='<b></b><small></small>';b.firstChild.textContent=t;b.lastChild.textContent=sub;b.addEventListener('click',f);T.append(b)});
 B.append(T)}
</script>
"""
R("</body>",JS+"</body>")
open(P,'w').write(s); print('patch_newlook ok',len(s))
