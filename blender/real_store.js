// ---- the store (blender/real_store.js, added by blender/patch_style.py): outfits now, cars next, free and premium side by side.
// "Store" in the pause menu opens it. The camera swings round to your front so you see what you have on, and stays where you can
// drag it. Free items: tap to wear, kept on this device (localStorage mdLook) and sent to other players with your profile.
// Premium items (made-up labels, no real brands): tap to try on while the store is open. Signed-in players can buy them (Razorpay,
// through the room server's /pay/ endpoints, server/worker.js); prices come from the server. Bought items stay with the account.
// Other parts of the game add their own items and react to what is picked:
//   STORE.add({cat:'cars',id,name,label,premium,colors:['#hex',...]})   one card (colors draw its swatch; draw(ctx,w,h) draws its own)
//   STORE.on('cars',(id,trying)=>{...})                                   called on wear and on try-on (trying true), and with the worn id on close
//   STORE.worn('cars')                                                     what is worn now
{
// the game's main script is one block, so its parts come through self (set by blender/patch_style.py)
const FIT=self.FIT,{HA,walk,look,cam,cv}=self.MDX;
const D=document,B=D.body,ST=self.STORE={},CATS=[['outfits','Outfits'],['cars','Cars']],items=[],subs={};
let worn={};try{worn=JSON.parse(localStorage.getItem('mdLook')||'{}')||{}}catch(_){}
let open=false,tab='outfits',trying=null,saved=null,raf=0,off=.42;
const keep=()=>{try{localStorage.setItem('mdLook',JSON.stringify(worn))}catch(_){}};
ST.add=it=>{if(!it||!it.id||items.some(q=>q.cat===it.cat&&q.id===it.id))return;items.push(it);if(open&&tab===it.cat)draw()};
ST.on=(cat,f)=>{(subs[cat]=subs[cat]||[]).push(f)};
// ---- payments: the room server makes the order and checks the payment; the page only opens Razorpay's own checkout
const PQ=new URLSearchParams(location.search),API=(PQ.get('net')||'wss://mumbai-dusk-rooms.zrfrw7zkgh.workers.dev').replace(/^ws/,'http').replace(/\/ws\/?$/,'')+'/pay/';
const PAY=ST.pay={on:false,prices:{},own:new Set(),busy:false,msg:''};
const can=it=>it&&(!it.premium||PAY.own.has(it.id))&&(!it.creator||ST.creator);
ST.worn=cat=>{const id=worn[cat],it=items.find(q=>q.cat===cat&&q.id===id);return can(it)?id:(items.find(q=>q.cat===cat&&!q.premium&&!q.creator)||{}).id||''};
const fire=(cat,id,trying)=>(subs[cat]||[]).forEach(f=>{try{f(id,trying)}catch(e){console.warn(e)}});
// ---- outfits on your own hero, and to the room
FIT.list.forEach(f=>ST.add({cat:'outfits',id:f.id,name:f.name,label:f.label,premium:f.premium,creator:f.creator,colors:f.sw||f.c||['#1f55c8','#d9d9d4','#121214','#2b3a45','#f1f1ee'],pt:f.pt,suit:f.suit,visor:f.visor,cape:f.cape,hero:f.hero}));
// ---- the creator: their key lives in this browser only (open the game once with #creator=THE-KEY at the end of the address: after #,
// so it never goes to the web server or its logs; it leaves the address bar at once; #creator= with nothing after it forgets it).
// The room server checks it, or their sign-in, and answers; only then do the creator outfits show here and reach other players.
{const m=/(?:^#|&)creator=([^&]*)/.exec(location.hash);if(m){let k='';try{k=decodeURIComponent(m[1])}catch(_){}try{k?localStorage.setItem('mdCreator',k.slice(0,128)):localStorage.removeItem('mdCreator')}catch(_){}
  const h=location.hash.replace(/(^#|&)creator=[^&]*/,'$1').replace(/^#&/,'#');history.replaceState(null,'',location.pathname+location.search+(h==='#'?'':h))}}
ST.key=()=>{try{return localStorage.getItem('mdCreator')||''}catch(_){return''}};ST.creator=false;
ST.crown=()=>{if(ST.creator)return;ST.creator=true;const id=worn.outfits;if(id&&id.startsWith('creator-'))fire('outfits',id,false);if(open)draw()};
const body=()=>HA.meshes.map(o=>o.material);
let sendT=0;
const tell=()=>{clearTimeout(sendT);sendT=setTimeout(()=>{const h=self.SOCIAL&&SOCIAL.hooks;if(h&&h.changed)h.changed()},2100)}; // the room takes a profile every 2 s
ST.on('outfits',(id,trying)=>{if(HA.G)FIT.wear(HA.G.scene,body(),id,null);if(!trying)tell()});
FIT.mine=()=>ST.worn('outfits');
const rupees=p=>'\u20b9'+(p/100).toLocaleString('en-IN',{maximumFractionDigits:2});
const signedIn=()=>!!(self.SOCIAL&&SOCIAL.me&&SOCIAL.me.v);
const api=async(path,body)=>{const t=signedIn()&&SOCIAL.token?await SOCIAL.token():'';
  const r=await fetch(API+path,{method:body?'POST':'GET',headers:{...(t?{Authorization:'Bearer '+t}:{}),...(body?{'Content-Type':'application/json'}:{})},body:body?JSON.stringify(body):undefined});
  let j={};try{j=await r.json()}catch(_){}if(!r.ok)throw Object.assign(new Error(j.err||'Something went wrong. Try again in a moment.'),{status:r.status,j});return j};
// what this signed-in player owns; asked on start and whenever the store opens
const refresh=async()=>{if(!PAY.on||!signedIn())return;try{const j=await api('owned');PAY.own=new Set(j.items||[]);if(open)draw();const id=worn.outfits;if(id&&PAY.own.has(id))fire('outfits',id,false)}catch(_){}};
fetch(API+'prices').then(r=>r.json()).then(j=>{PAY.on=!!j.on;PAY.prices=j.prices||{};if(open)draw();return self.SOCIAL&&SOCIAL.ready}).then(()=>setTimeout(refresh,1500)).catch(()=>{});
let rzpJs=null;const rzpLoad=()=>rzpJs||(rzpJs=new Promise((ok,no)=>{const e=D.createElement('script');e.src='https://checkout.razorpay.com/v1/checkout.js';e.onload=ok;
  e.onerror=()=>{rzpJs=null;no(new Error('Could not open the payment page. Check your connection.'))};D.head.append(e)}));
const buy=async it=>{if(PAY.busy)return;PAY.busy=true;PAY.msg='';draw();
  try{const[o]=await Promise.all([api('order',{item:it.id}),rzpLoad()]);
    await new Promise((done,fail)=>{const r=new Razorpay({key:o.key,order_id:o.order,amount:o.amount,currency:o.currency,name:'Mumbai at dusk',description:it.name+' by '+it.label,theme:{color:'#ffd21f'},
      handler:res=>api('verify',{order:res.razorpay_order_id,payment:res.razorpay_payment_id,signature:res.razorpay_signature}).then(v=>{PAY.own=new Set(v.items||[it.id]);done()},fail),
      modal:{ondismiss:()=>fail(Object.assign(new Error(''),{quiet:1}))}});
      r.on('payment.failed',e=>{PAY.msg='That payment didn\'t go through'+(e&&e.error&&e.error.description?': '+e.error.description:'.')+' You can try again.';draw()});
      r.open()});
    // bought: wear it now, and tell the room so other players see it
    trying=null;worn[it.cat]=it.id;keep();fire(it.cat,it.id,false);PAY.msg='Yours now: '+it.name+'. It stays with your account on any device.';
    if(self.NETTX)NETTX({t:'owned'})}
  catch(e){if(e.status===409&&e.j&&e.j.owned)await refresh();PAY.msg=e.quiet?'':e.message}
  finally{PAY.busy=false;if(open)draw()}};
// the hero loads after this script: dress it once it is there
{const t=setInterval(()=>{if(HA.G){clearInterval(t);fire('outfits',ST.worn('outfits'),true)}},300)}
// ---- page parts, in the comic style of the other cards (Teko titles, Nunito text, ink outlines, no tilts)
const css=`
#shop{position:fixed;z-index:5;top:max(14px,env(safe-area-inset-top));right:max(14px,env(safe-area-inset-right));bottom:max(14px,env(safe-area-inset-bottom));width:min(400px,calc(100% - 28px));
 display:flex;flex-direction:column;color:var(--ink);background:var(--dots),var(--paper);border:3px solid var(--ink);box-shadow:5px 5px 0 var(--ink);font:700 15px/1.35 var(--ft)}
#shop[hidden]{display:none}
#shop header{display:flex;align-items:center;justify-content:space-between;padding:12px 14px 8px;border-bottom:3px solid var(--ink);background:var(--dots),var(--yel)}
#shop h3{margin:0;font:600 34px/1 var(--fh);letter-spacing:.04em;text-transform:uppercase}
#shop .sx{min-height:40px;padding:3px 16px 0;font:600 22px/1 var(--fh);letter-spacing:.05em;color:var(--paper);background:var(--ink);border:3px solid var(--ink);border-radius:0}
#shop nav{display:flex;gap:8px;padding:10px 14px 0}
#shop nav button{flex:1;min-height:38px;padding:3px 0 0;font:600 21px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase;color:var(--ink);background:var(--paper);border:3px solid var(--ink);border-radius:0}
#shop nav button[aria-selected=true]{background:var(--ink);color:var(--paper)}
#shop .sg{flex:1;overflow:auto;padding:12px 14px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:max-content;gap:10px;align-content:start} /* max-content: every card as tall as what is in it, the list scrolls */
#shop .sg h4{grid-column:1/-1;margin:4px 0 -2px;font:600 20px/1 var(--fh);letter-spacing:.06em;text-transform:uppercase}
#shop .sg h4 small{font:700 12px/1 var(--ft);letter-spacing:0;text-transform:none;opacity:.7;margin-left:6px}
#shop .it{position:relative;display:grid;grid-template-columns:44px minmax(0,1fr);gap:8px;align-items:center;text-align:left;padding:8px;color:var(--ink);background:var(--paper);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);cursor:pointer}
#shop .it:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
#shop .it.on{background:var(--dots),var(--yel)}
#shop .it canvas{position:static;inset:auto;display:block;width:44px;height:58px;touch-action:auto} /* the page styles every canvas as full screen */
#shop .it b{display:block;font:600 20px/1 var(--fh);letter-spacing:.04em;text-transform:uppercase;overflow-wrap:anywhere}
#shop .it i{display:block;margin-top:5px;font:700 12px/1.25 var(--ft);font-style:normal;opacity:.75}
#shop .it em{position:absolute;right:-3px;top:-11px;padding:3px 6px 1px;font:600 14px/1 var(--fh);font-style:normal;letter-spacing:.06em;text-transform:uppercase;background:var(--ink);color:var(--paper)}
#shop .it em.p{background:var(--yel);color:var(--ink);border:2px solid var(--ink)}
#shop .sn{grid-column:1/-1;margin:6px 0;font:700 14px/1.4 var(--ft);opacity:.8}
#shop footer{padding:10px 14px 12px;border-top:3px solid var(--ink);font:700 13px/1.35 var(--ft);min-height:44px}
#shop footer b{font-weight:900}
#shop footer .buy{display:block;width:100%;margin-top:8px;min-height:44px;padding:4px 0 0;font:600 24px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase;color:var(--ink);background:var(--dots),var(--yel);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink);cursor:pointer}
#shop footer .buy:disabled{opacity:.6}
#shop footer .pm{margin:6px 0 0;font-weight:800}
@media(pointer:coarse),(max-width:700px){#shop{top:auto;left:0;right:0;bottom:0;width:auto;height:min(46vh,400px);border-width:3px 0 0;box-shadow:none;padding-bottom:env(safe-area-inset-bottom)}
 #shop h3{font-size:28px}#shop header{padding:8px 12px 6px}#shop .sg{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding:10px 12px}#shop .it{grid-template-columns:1fr;justify-items:center;text-align:center;gap:4px;padding:6px 4px}#shop .it i{display:none}#shop footer{min-height:0;padding:6px 12px 8px}}
body.shop #tut,body.shop #menu,body.shop #joy,body.shop #hint,body.shop #ask,body.shop .nt-bar,body.shop .nt-feed,body.shop #here{visibility:hidden}`;
const st=D.createElement('style');st.textContent=css;D.head.append(st);
const el=D.createElement('div');el.id='shop';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Store');
el.innerHTML='<header><h3>Store</h3><button type="button" class="sx">Done</button></header><nav role="tablist">'+CATS.map(([k,n])=>'<button type="button" role="tab" data-c="'+k+'">'+n+'</button>').join('')+'</nav><div class="sg"></div><footer></footer>';
B.append(el);
['pointerdown','pointerup','touchstart','touchend','wheel'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation(),{passive:true}));
const q=s=>el.querySelector(s),grid=q('.sg'),foot=q('footer');
// the little picture on a card: a hoodie with its panel and trim over the trousers, or the item's own drawing
const sw=it=>{const c=D.createElement('canvas'),w=88,h=116;c.width=w;c.height=h;const g=c.getContext('2d');
  if(it.draw){it.draw(g,w,h);return c}const k=it.colors||[];g.lineWidth=5;g.strokeStyle='#111014';g.lineJoin='round';
  if(it.cat==='outfits'&&it.hero){// the hero suit: cape behind, armoured chest with the kite emblem, belt, gloves and boots, the visor's glow
    const gl=it.visor||'#ff2418',cp=it.cape||['#111','#5c0b10','#999'];
    g.fillStyle=cp[1];g.beginPath();g.moveTo(14,14);g.lineTo(74,14);g.lineTo(86,114);g.lineTo(2,114);g.closePath();g.fill();g.stroke();g.fillStyle=cp[2];g.fillRect(4,106,80,4);
    g.fillStyle='#1b1e26';g.beginPath();g.moveTo(22,14);g.lineTo(66,14);g.lineTo(74,40);g.lineTo(64,44);g.lineTo(62,64);g.lineTo(26,64);g.lineTo(24,44);g.lineTo(14,40);g.closePath();g.fill();g.stroke();
    g.fillRect(28,64,14,44);g.fillRect(46,64,14,44);g.strokeRect(28,64,14,44);g.strokeRect(46,64,14,44);
    g.fillStyle='#0b0c10';g.fillRect(28,96,14,12);g.fillRect(46,96,14,12);g.fillRect(26,60,36,6);
    g.lineWidth=1.5;g.strokeStyle=gl;g.beginPath();g.moveTo(26,22);g.quadraticCurveTo(44,44,62,22);g.stroke();
    g.beginPath();g.moveTo(44,26);g.lineTo(50,35);g.lineTo(44,48);g.lineTo(38,35);g.closePath();g.fillStyle=cp[2];g.fill();g.fillStyle=gl;g.beginPath();g.moveTo(44,31);g.lineTo(46.5,35);g.lineTo(44,41);g.lineTo(41.5,35);g.closePath();g.fill();
    g.fillStyle=gl;g.fillRect(40,61,8,3);g.fillStyle='#111014';g.fillRect(30,0,28,10);g.fillStyle=gl;g.fillRect(31,4,26,2.5)}
  else if(it.cat==='outfits'){const sh=()=>{g.beginPath();g.moveTo(16,10);g.lineTo(72,10);g.lineTo(84,62);g.lineTo(70,62);g.lineTo(68,58);g.lineTo(20,58);g.lineTo(18,62);g.lineTo(4,62);g.closePath()};
    g.fillStyle=k[3]||'#333';g.fillRect(22,56,20,56);g.fillRect(46,56,20,56);g.strokeRect(22,56,20,56);g.strokeRect(46,56,20,56);
    g.fillStyle=k[0];sh();g.fill();g.save();sh();g.clip();g.fillStyle=k[2];g.fillRect(0,24,w,8);g.fillStyle=k[1];g.fillRect(20,32,48,26);
    if(it.pt===2){g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=1.5;for(let i=-120;i<120;i+=10){g.beginPath();g.moveTo(i,0);g.lineTo(i+70,70);g.stroke();g.beginPath();g.moveTo(i+70,0);g.lineTo(i,70);g.stroke()}}
    if(it.pt===1){g.strokeStyle=k[2];g.lineWidth=1;for(let x=6;x<w;x+=6){g.beginPath();g.moveTo(x,0);g.lineTo(x,70);g.stroke()}}g.restore();g.lineWidth=5;g.strokeStyle='#111014';sh();g.stroke();
    g.fillStyle=k[4];g.fillRect(20,106,24,8);g.fillRect(44,106,24,8)}
  else{g.fillStyle=k[0]||'#888';g.fillRect(4,40,80,36);g.strokeRect(4,40,80,36);g.fillStyle='#111014';g.beginPath();g.arc(24,80,10,0,7);g.arc(64,80,10,0,7);g.fill()}
  return c};
const say=()=>{const it=trying&&items.find(q=>q.cat===tab&&q.id===trying);foot.textContent='';
  if(it&&it.premium){const b=D.createElement('b');b.textContent='Trying on '+it.name+' by '+it.label+'. ';foot.append(b);const pr=PAY.prices[it.id];
    if(!PAY.on||!pr)foot.append('Premium items go on sale soon. Close the store and you go back to what you wear.');
    else{const bt=D.createElement('button');bt.type='button';bt.className='buy';
      if(!signedIn()){bt.textContent='Sign in to buy';bt.addEventListener('click',()=>{ST.close();if(SOCIAL.profile)SOCIAL.profile('Sign in to buy premium outfits. What you buy stays with your account on any device.')})}
      else{bt.textContent=PAY.busy?'Opening\u2026':'Buy for '+rupees(pr);bt.disabled=PAY.busy;bt.addEventListener('click',()=>buy(it))}
      foot.append(bt)}}
  else foot.append(tab==='outfits'?'Free outfits are yours to wear. Other players see what you have on.':PAY.on?'Free items are yours. Premium ones are yours to keep once bought.':'Free items are yours. Premium ones go on sale soon.');
  if(PAY.msg){const m=D.createElement('p');m.className='pm';m.textContent=PAY.msg;foot.append(m)}};
const draw=()=>{grid.textContent='';el.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-selected',b.dataset.c===tab));
  const mine=items.filter(it=>it.cat===tab),on=trying||ST.worn(tab);
  if(!mine.length){const p=D.createElement('p');p.className='sn';p.textContent=tab==='cars'?'Cars are on the way: free rides and premium ones, right here.':'Nothing here yet.';grid.append(p);say();return}
  for(const pr of[2,0,1]){const set=mine.filter(it=>pr===2?it.creator&&ST.creator:!it.creator&&!!it.premium===!!pr);if(!set.length)continue;const h=D.createElement('h4');h.textContent=['Free','Premium','Creator'][pr];
    const sm=D.createElement('small');sm.textContent=['Tap to wear',PAY.on?'Try on, then buy':'Try on now, buy soon','Only you can wear these'][pr];h.append(sm);grid.append(h);
    for(const it of set){const b=D.createElement('button');b.type='button';b.className='it'+(it.id===on?' on':'');const t=D.createElement('span'),n=D.createElement('b'),l=D.createElement('i');
      n.textContent=it.name;l.textContent=it.label||'';t.append(n);if(it.label&&!it.name.startsWith(it.label+':'))t.append(l);b.append(sw(it),t);
      const tag=it.id===ST.worn(tab)?'Wearing':it.premium?(PAY.own.has(it.id)?'Owned':PAY.on&&PAY.prices[it.id]?rupees(PAY.prices[it.id]):'Soon'):'';if(tag){const e=D.createElement('em');e.textContent=tag;if(it.premium)e.className='p';b.append(e)}
      b.addEventListener('click',()=>{b.blur();pick(it)});grid.append(b)}}
  say()};
const pick=it=>{PAY.msg='';if(it.premium&&!PAY.own.has(it.id)){trying=it.id;fire(it.cat,it.id,true)}else{trying=null;worn[it.cat]=it.id;keep();fire(it.cat,it.id,false)}draw()};
el.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>{if(trying){fire(tab,ST.worn(tab),true);trying=null}tab=b.dataset.c;b.blur();draw()}));
// ---- camera: round to your front, and the picture shifted so you stand beside the panel, not under it
const frame=()=>{if(!open)return;const W=innerWidth,H=innerHeight,r=el.getBoundingClientRect();
  if(r.top>H*.3)cam.setViewOffset(W,H,0,(H-r.top)/2,W,H);else cam.setViewOffset(W,H,(W-r.left)/2,0,W,H);cam.updateProjectionMatrix()};
const turn=()=>{if(!open)return;if(look.drag)off=Math.atan2(Math.sin(look.yaw-walk.yaw),Math.cos(look.yaw-walk.yaw));else{const t=walk.yaw+off;look.yaw+=Math.atan2(Math.sin(t-look.yaw),Math.cos(t-look.yaw))*.12}
  look.pitch+=(.06-look.pitch)*.12;look.dist+=(4.3-look.dist)*.12;raf=requestAnimationFrame(turn)};
ST.open=(cat)=>{if(!walk.on)return;const r=D.getElementById('resume');if(B.classList.contains('paused')&&r)r.click();
  if(cat)tab=cat;if(document.pointerLockElement)try{document.exitPointerLock()}catch(_){}
  saved={pitch:look.pitch,dist:look.dist};off=.42;open=true;refresh();walk.pause=true;walk.keys={};B.classList.add('shop');el.hidden=false;draw();
  requestAnimationFrame(frame);cancelAnimationFrame(raf);raf=requestAnimationFrame(turn)};
ST.close=()=>{if(!open)return;open=false;cancelAnimationFrame(raf);if(trying){fire(tab,ST.worn(tab),true);trying=null}
  el.hidden=true;B.classList.remove('shop');cam.clearViewOffset();cam.updateProjectionMatrix();
  look.yaw=walk.yaw+Math.PI;if(saved){look.pitch=saved.pitch;look.dist=saved.dist}walk.pause=false;walk.keys={};if(D.activeElement)D.activeElement.blur()};
q('.sx').addEventListener('click',ST.close);
addEventListener('resize',()=>requestAnimationFrame(frame));
// Escape closes the store (and not the pause menu); a click on the city doesn't grab the mouse while it is open
addEventListener('keydown',e=>{if(open&&e.code==='Escape'){e.preventDefault();e.stopImmediatePropagation();ST.close()}},true);
addEventListener('click',e=>{if(open&&e.target===cv)e.stopImmediatePropagation()},true);
const sb=D.getElementById('store');if(sb)sb.addEventListener('click',()=>ST.open('outfits'));
// leaving to the title screen closes it
new MutationObserver(()=>{if(open&&!B.classList.contains('walking'))ST.close()}).observe(B,{attributes:true,attributeFilter:['class']});
}
