// ---- the store (added by blender/patch_style.py): outfits, cars and fireworks, a few of each, every one different.
// "Store" in the pause menu opens it. You (or the car, parked beside you) fill the screen in the real city and the picks run along the
// bottom; drag to look round. Free outfits: tap to wear, kept on this device (localStorage mdLook) and sent to other players with your
// profile. Premium ones: tap to try on while the store is open; signed-in players can buy them (Razorpay, through the room server's
// /pay/ endpoints, server/worker.js, at the server's prices). Bought items stay with the account.
// Card pictures: assets/real/shop, photographed from the game's own models by blender/shop_pics.sh. KEEP is what is on sale; other
// outfits still work for anyone who already wears or owns them. Cars come from blender/real_carshop.js (MD_CARS).
{
// the game's main script is one block, so its parts come through self (set by blender/patch_style.py)
const FIT=self.FIT,{HA,walk,look,cam,cv}=self.MDX;
const D=document,B=D.body,ST=self.STORE={},CATS=[['outfits','Outfits'],['cars','Cars'],['wings','Wings'],['fire','Fireworks']],items=[],subs={},CARS=self.MD_CARS;
const KEEP={'him-tee':'Plain black tee and jeans','him-white':'Plain white tee and jeans','him-shorts':'Olive tee, dark shorts','him-tracks':'Grey tracksuit, white stripe','him-smart':'Grey blazer, open shirt','him-denim':'Easy everyday denim','him-track':'Full kit, boots and all','him-suit':'Black suit, red tie',noirquilt:'Quilted black, gold trim',
  'her-tee':'Plain black tee and jeans','her-white':'Plain white tee and jeans','her-shorts':'Cream hoodie, black shorts','her-tracks':'White tank, dark track pants',her:'Zip hoodie and denim shorts','her-shirt':'Pink shirt and jeans','her-jacket':'Leather jacket and boots','her-dress':'Knit dress and boots','her-sport':'Tank and cargos','her-suit':'Black suit, white shirt'};
// prices to show until the room server answers with its own (server/worker.js PRICES, which is what it charges)
const LIST={'him-white':2900,'him-shorts':2900,'him-tracks':2900,'her-white':2900,'her-shorts':2900,'her-tracks':2900,'wing-dawn':14900,'wing-raven':14900,'wing-ember':14900,her:4900,'her-shirt':4900,'her-jacket':4900,'her-dress':4900,'her-sport':4900,'her-suit':4900,'him-smart':4900,'him-denim':4900,'him-track':4900,'him-suit':4900,noirquilt:9900,vayu:14900,sahyadri:14900,shahi:19900,'fw-rocket':4900,'fw-golden':7900,'fw-newyear':14900};
const ORDER=Object.keys(KEEP),who=id=>id.startsWith('creator-')?'creator':id.startsWith('her')?'her':'him';
let worn={};try{worn=JSON.parse(localStorage.getItem('mdLook')||'{}')||{}}catch(_){}
let open=false,tab='outfits',trying=null,saved=null,raf=0,off=.42,side='him',car=null,col=0;
const keep=()=>{try{localStorage.setItem('mdLook',JSON.stringify(worn))}catch(_){}};
ST.add=it=>{if(!it||!it.id||items.some(q=>q.cat===it.cat&&q.id===it.id))return;items.push(it);if(open&&tab===it.cat)draw()};
ST.on=(cat,f)=>{(subs[cat]=subs[cat]||[]).push(f)};
// ---- payments: the room server makes the order and checks the payment; the page only opens Razorpay's own checkout
const PQ=new URLSearchParams(location.search),API=(PQ.get('net')||'wss://mumbai-dusk-rooms.zrfrw7zkgh.workers.dev').replace(/^ws/,'http').replace(/\/ws\/?$/,'')+'/pay/';
// everything in the store is free for everyone (creator items stay the creator's). Selling again: set FREE false here and PAID true
// in server/worker.js; the Razorpay code below is kept, only switched off.
const FREE=true;
const PAY=ST.pay={on:false,prices:{},own:new Set(),busy:false,msg:''};
const can=it=>it&&own(it)&&(!it.creator||ST.creator);
ST.worn=cat=>{const id=worn[cat],it=items.find(q=>q.cat===cat&&q.id===id);return can(it)?id:cat==='wings'?'none':cat==='outfits'?String(id||'').startsWith('her')?'her-tee':'him-tee':''};
// may this player drive a car of this kind (blender/real_drive.js asks for the store's cars met in the street)
ST.drives=k=>{const it=items.find(i=>i.car&&i.car.k===k);return!it||own(it)};
const fire=(cat,id,trying)=>(subs[cat]||[]).forEach(f=>{try{f(id,trying)}catch(e){console.warn(e)}});
// ---- outfits on your own hero, and to the room
FIT.list.slice().sort((a,b)=>(ORDER.indexOf(a.id)+99)%99-(ORDER.indexOf(b.id)+99)%99).forEach(f=>ST.add({cat:'outfits',id:f.id,name:f.name.replace(/^(Her|Him): /,''),label:f.label,line:KEEP[f.id]||'',off:!KEEP[f.id],premium:f.premium,creator:f.creator}));
CARS.catalog.forEach(c=>ST.add({cat:'cars',id:c.id,name:CARS.name(c),label:'the store',line:c.line,premium:true,car:c}));
[['','No wings','Just you'],['wing-dawn','Dawn','Cream and gold feathers'],['wing-raven','Raven','Black, with a blue sheen'],['wing-ember','Ember','Deep red, burning at the tips']].forEach(([id,name,line])=>ST.add({cat:'wings',id:id||'none',name,line,label:'the store',premium:!!id}));
// the creator's own: wings that come only when you fly and burn away when you land (blender/real_afterglow.js)
ST.add({cat:'wings',id:'creator-wings',name:'Afterglow',line:'Only you can wear it. They come when you fly',label:'Creator',premium:false,creator:true});
[['fw-rocket','Rocket','One big colour burst'],['fw-golden','Golden Rain','Three gold willows'],['fw-newyear','New Year Show','20 seconds over the bay']].forEach(([id,name,line])=>ST.add({cat:'fire',id,name,line,label:'the store',premium:true}));
// the fireworks you light with Q or the button: the last pack you chose, while you own it
const arm=()=>{const it=items.find(i=>i.cat==='fire'&&i.id===worn.fire);self.FW.own(it&&own(it)?it.id:'')};
// ---- the creator: their key lives in this browser only (open the game once with #creator=THE-KEY at the end of the address: after #,
// so it never goes to the web server or its logs; it leaves the address bar at once; #creator= with nothing after it forgets it).
// The room server checks it, or their sign-in, and answers; only then do the creator outfits show here and reach other players.
{const m=/(?:^#|&)creator=([^&]*)/.exec(location.hash);if(m){let k='';try{k=decodeURIComponent(m[1])}catch(_){}try{k?localStorage.setItem('mdCreator',k.slice(0,128)):localStorage.removeItem('mdCreator')}catch(_){}
  const h=location.hash.replace(/(^#|&)creator=[^&]*/,'$1').replace(/^#&/,'#');history.replaceState(null,'',location.pathname+location.search+(h==='#'?'':h))}}
ST.key=()=>{try{return localStorage.getItem('mdCreator')||''}catch(_){return''}};ST.creator=false;
ST.crown=()=>{if(ST.creator)return;ST.creator=true;wear(false);arm();if(open)draw()};
const body=()=>HA.meshes.map(o=>o.material);
let sendT=0;
const tell=()=>{clearTimeout(sendT);sendT=setTimeout(()=>{const h=self.SOCIAL&&SOCIAL.hooks;if(h&&h.changed)h.changed()},2100)}; // the room takes a profile every 2 s
ST.on('outfits',(id,trying)=>{if(HA.G)FIT.wear(HA.G.scene,body(),id);if(!trying)tell()});
ST.on('wings',(id,trying)=>{if(HA.G){HA.G.scene.userData.acts=HA.a;FIT.wing(HA.G.scene,id)}if(!trying)tell()});
const wear=t=>{fire('outfits',ST.worn('outfits'),t);fire('wings',ST.worn('wings'),t)};
FIT.mine=()=>ST.worn('outfits');FIT.wings=()=>{const w=ST.worn('wings');return w==='none'?'':w};
const rupees=p=>'\u20b9'+(p/100).toLocaleString('en-IN',{maximumFractionDigits:2});
const signedIn=()=>!!(self.SOCIAL&&SOCIAL.me&&SOCIAL.me.v);
const api=async(path,body)=>{const t=signedIn()&&SOCIAL.token?await SOCIAL.token():'';
  const r=await fetch(API+path,{method:body?'POST':'GET',headers:{...(t?{Authorization:'Bearer '+t}:{}),...(body?{'Content-Type':'application/json'}:{})},body:body?JSON.stringify(body):undefined});
  let j={};try{j=await r.json()}catch(_){}if(!r.ok)throw Object.assign(new Error(j.err||'Something went wrong. Try again in a moment.'),{status:r.status,j});return j};
// what this signed-in player owns; asked on start and whenever the store opens
const refresh=async()=>{if(!PAY.on||!signedIn())return;try{const j=await api('owned');PAY.own=new Set(j.items||[]);arm();if(open)draw();if([worn.outfits,worn.wings].some(id=>PAY.own.has(id)))wear(false)}catch(_){}};
if(!FREE)fetch(API+'prices').then(r=>r.json()).then(j=>{PAY.on=!!j.on;PAY.prices=j.prices||{};if(open)draw();return self.SOCIAL&&SOCIAL.ready}).then(()=>setTimeout(refresh,1500)).catch(()=>{});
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
    if(!it.car){trying=null;worn[it.cat]=it.id;keep();fire(it.cat,it.id,false);arm()}PAY.msg='Yours now: '+it.name+'. It stays with your account on any device.';
    if(self.NETTX)NETTX({t:'owned'})}
  catch(e){if(e.status===409&&e.j&&e.j.owned)await refresh();PAY.msg=e.quiet?'':e.message}
  finally{PAY.busy=false;if(open)draw()}};
// the hero loads after this script: dress it once it is there
{const t=setInterval(()=>{if(HA.G){clearInterval(t);arm();wear(true)}},300)}
// ---- page parts, in the comic style of the other cards (Teko titles, Nunito text, ink outlines, no tilts)
const css=`
#shop{position:fixed;inset:0;z-index:5;pointer-events:none;color:var(--ink);font:700 15px/1.35 var(--ft);--e:max(18px,env(safe-area-inset-left),env(safe-area-inset-right));--cw:116px;--ch:158px}
#shop[hidden]{display:none}
#shop button{pointer-events:auto;border-radius:0;color:var(--ink);cursor:pointer}
#shop .tb{position:absolute;left:var(--e);right:var(--e);top:max(16px,env(safe-area-inset-top));display:flex;justify-content:space-between}
#shop .seg{display:flex;border:3px solid var(--ink);background:var(--paper);box-shadow:3px 3px 0 var(--ink)}
#shop .seg button{min-height:44px;padding:4px 18px 0;font:600 23px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase;background:none;border:0}
#shop .seg button[aria-pressed=true]{background:var(--ink);color:var(--paper)}
#shop .sx,#shop .do{min-height:50px;padding:5px 22px 0;font:600 25px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase;border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink)}
#shop .sx{background:var(--ink);color:var(--paper)}#shop .do{background:var(--yel)}#shop .do:disabled{background:#ddd3bb;color:#4d483f;box-shadow:none;cursor:default}
#shop .sx:active,#shop .do:not(:disabled):active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
#shop .nm{position:absolute;left:62%;right:var(--e);top:50%;transform:translateY(-62%);display:grid;gap:12px;justify-items:start}
#shop h3{margin:0;font:600 clamp(56px,7.4vw,104px)/.82 var(--fh);letter-spacing:.02em;text-transform:uppercase;color:var(--paper);-webkit-text-stroke:8px var(--ink);paint-order:stroke fill;text-shadow:none}
#shop .ln,#shop .pm{margin:0;padding:6px 12px;font:800 16px/1.3 var(--ft);background:var(--paper);border:3px solid var(--ink)}
#shop .ln em{font-style:normal;padding:1px 7px;margin-left:8px;background:var(--ink);color:var(--yel)}
#shop .pm{background:var(--yel)}#shop .pm:empty{display:none}
#shop .ac{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
#shop .co{display:flex;gap:8px}#shop .co button{width:44px;height:44px;min-height:44px;padding:0;border:3px solid var(--ink);box-shadow:inset 0 0 0 2px var(--paper)}
#shop .co button[aria-pressed=true]{outline:4px solid var(--yel);outline-offset:0;box-shadow:inset 0 0 0 2px var(--paper),0 0 0 7px var(--ink)}
#shop .st{position:absolute;left:0;right:0;bottom:0;display:flex;gap:12px;align-items:flex-end;overflow-x:auto;scrollbar-width:none;padding:12px var(--e) max(20px,env(safe-area-inset-bottom));pointer-events:auto;touch-action:pan-x}
#shop .st::-webkit-scrollbar{display:none}#shop .st:before,#shop .st:after{content:"";margin:auto}
#shop .it{position:relative;flex:none;width:var(--cw);height:var(--ch);padding:0;display:flex;flex-direction:column;background:#f1e4c3;border:3px solid var(--ink);transition:height .12s}
#shop.cars{--cw:220px;--ch:134px}#shop.fw{--cw:150px}#shop.fw .it img{object-fit:cover;padding:0}
#shop .it img{flex:1;min-height:0;width:100%;object-fit:contain;padding:6px 4px 0;pointer-events:none}
#shop .it b{flex:none;padding:7px 4px 3px;font:600 20px/1 var(--fh);letter-spacing:.03em;text-transform:uppercase;text-align:center;background:var(--paper);border-top:3px solid var(--ink);white-space:nowrap}
#shop .it[aria-pressed=true]{height:calc(var(--ch) + 18px);background:var(--yel);box-shadow:4px 4px 0 var(--ink)}#shop .it[aria-pressed=true] b{background:var(--ink);color:var(--paper)}
#shop .it em{position:absolute;left:-3px;top:-3px;padding:4px 7px 1px;font:600 16px/1 var(--fh);font-style:normal;letter-spacing:.04em;text-transform:uppercase;background:var(--ink);color:var(--yel)}
@media(max-width:700px){#shop.fw{--cw:calc((100vw - 40px)/3)}#shop .seg button{padding:4px 10px 0;font-size:20px}#shop .sx{min-height:50px;padding:5px 14px 0;font-size:21px}#shop{--e:12px;--cw:100px;--ch:136px}#shop.cars{--cw:calc((100vw - 40px)/3);--ch:98px}#shop .st{gap:8px;padding-bottom:max(14px,env(safe-area-inset-bottom))}#shop .it b{font-size:16px;letter-spacing:.01em}#shop .it em{font-size:14px;padding:3px 5px 0}#shop .tb .ct button{padding:4px 7px 0;font-size:18px;letter-spacing:.01em;white-space:nowrap}#shop .tb .sx{padding:5px 10px 0;font-size:19px}
 #shop .nm{left:var(--e);top:auto;bottom:calc(var(--ch) + 46px + env(safe-area-inset-bottom));transform:none;gap:8px}#shop h3{font-size:56px;-webkit-text-stroke-width:7px}#shop .ln{font-size:14px;padding:4px 9px}#shop .ac{gap:14px}}
@media(max-height:480px){#shop{--cw:88px;--ch:100px}#shop.cars{--cw:140px;--ch:88px}#shop .st{padding-bottom:max(8px,env(safe-area-inset-bottom));padding-top:4px}#shop .it b{font-size:14.5px;letter-spacing:.01em;padding:5px 2px 2px}#shop .it[aria-pressed=true]{height:calc(var(--ch) + 8px)}#shop h3{font-size:46px;-webkit-text-stroke-width:6px}
 #shop .nm{gap:7px;top:42%;bottom:auto;transform:translateY(-50%)}#shop .ln{font-size:13px;padding:3px 8px}#shop .tb{top:max(8px,env(safe-area-inset-top))}}
body.shop #tut,body.shop #menu,body.shop #mini,body.shop #joy,body.shop #hint,body.shop #ask,body.shop .nt-bar,body.shop .nt-feed,body.shop #here{visibility:hidden}`;
const st=D.createElement('style');st.textContent=css;D.head.append(st);
const mk=(t,c,x)=>{const e=D.createElement(t);if(t==='button')e.type='button';if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const el=mk('div');el.id='shop';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Store');
el.innerHTML='<div class="tb"><div class="seg ct" role="group" aria-label="Store page">'+CATS.map(([k,n])=>'<button type="button" data-c="'+k+'">'+n+'</button>').join('')+'</div><button type="button" class="sx">Done</button></div><div class="nm"><h3></h3><p class="ln"></p><div class="ac"></div><p class="pm" role="status"></p></div><div class="st"></div>';
B.append(el);
['pointerdown','pointerup','touchstart','touchend','wheel'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation(),{passive:true}));
const q=s=>el.querySelector(s),strip=q('.st'),act=q('.ac');
strip.addEventListener('wheel',e=>{if(!e.deltaX)strip.scrollLeft+=e.deltaY},{passive:true});
const hex=c=>c.toString(16).padStart(6,'0'),riding=()=>!!(walk.drive||walk.ride||walk.boat||walk.fly);
const seg=(L,on,label,f)=>{const s=mk('div','seg');s.setAttribute('role','group');s.setAttribute('aria-label',label);for(const[k,n]of L){const b=mk('button','',n);b.setAttribute('aria-pressed',k===on);b.addEventListener('click',()=>f(k));s.append(b)}return s};
const price=it=>PAY.on&&PAY.prices[it.id],tagP=it=>rupees(PAY.prices[it.id]||LIST[it.id]);
// the creator has everything
function own(it){return!it.premium||FREE&&!it.creator||PAY.own.has(it.id)||ST.creator}
// the one button for something premium that isn't yours yet
const sale=it=>{const b=mk('button','do');if(!price(it)){b.textContent=tagP(it)+', on sale soon';b.disabled=true}
  else if(!signedIn()){b.textContent='Sign in to buy, '+tagP(it);b.addEventListener('click',()=>{ST.close();if(SOCIAL.profile)SOCIAL.profile('Sign in to buy premium items. What you buy stays with your account on any device.')})}
  else{b.textContent=PAY.busy?'One moment':'Buy '+rupees(price(it));b.disabled=PAY.busy;b.addEventListener('click',()=>buy(it))}return b};
const draw=()=>{const cars=tab==='cars',fw=tab==='fire';el.classList.toggle('cars',cars);el.classList.toggle('fw',fw);el.querySelectorAll('.ct button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===tab));
  const on=cars?car:fw?fwOn:trying||ST.worn(tab),it=items.find(i=>i.cat===tab&&i.id===on)||items[0];
  q('h3').textContent=it.name;const ln=q('.ln');ln.textContent=it.line||it.label;ln.append(mk('em','',!it.premium||FREE?it.creator?'Yours':'Free':own(it)?'Yours':tagP(it)));
  act.textContent='';q('.pm').textContent=PAY.msg;
  if(cars){const c=mk('div','co');c.setAttribute('role','group');c.setAttribute('aria-label','Colour');it.car.cols.forEach((k,i)=>{const b=mk('button');b.style.background='#'+hex(k);b.setAttribute('aria-label','Colour '+(i+1)+' of '+it.car.cols.length);b.setAttribute('aria-pressed',k===col);b.addEventListener('click',()=>{col=k;showCar();draw()});c.append(b)});act.append(c);
    if(!own(it))act.append(sale(it));else{const b=mk('button','do',riding()?'Get out first':'Drive it');b.disabled=riding();b.addEventListener('click',()=>{const k=it.car,c=col;try{localStorage.setItem('mdCar',JSON.stringify({id:it.id,col:c}))}catch(_){}ST.close(()=>CARS.drive(k,c))});act.append(b)}}
  else if(fw){const w=mk('button','do','Watch');w.addEventListener('click',()=>demo(it.id));act.append(w);
    if(!own(it))act.append(sale(it));else{const b=mk('button','do','Light it');b.addEventListener('click',()=>ST.close(()=>setTimeout(self.FW.light,300)));act.append(b)}}
  else if(tab==='wings'){if(!own(it))act.append(sale(it))}
  else{const L=[['her','Her'],['him','Him']];if(ST.creator&&items.some(i=>i.cat==='outfits'&&i.creator))L.push(['creator','Creator']);act.append(seg(L,side,'Who',k=>{side=k;strip.scrollLeft=0;draw()}));if(!own(it))act.append(sale(it))}
  const sl=strip.scrollLeft;strip.textContent='';
  for(const i of items){if(i.cat!==tab||i.creator&&!ST.creator||i.off&&!(i.premium&&PAY.own.has(i.id))||tab==='outfits'&&who(i.id)!==side)continue;
    const b=mk('button','it'),im=mk('img');im.alt='';im.draggable=false;im.src='assets/real/shop/'+(i.id==='none'?'wing-none':i.id)+(cars?'-'+hex(i.id===car?col:i.car.cols[0]):'')+'.webp';b.setAttribute('aria-pressed',i.id===on);b.append(im,mk('b','',i.name));
    if(i.premium&&!FREE)b.append(mk('em','',own(i)?'✓':tagP(i)));
    b.addEventListener('click',()=>pick(i));strip.append(b)}
  strip.scrollLeft=sl;const p=strip.querySelector('[aria-pressed=true]');if(p){const l=p.offsetLeft-strip.offsetLeft;if(l<strip.scrollLeft||l+p.offsetWidth>strip.scrollLeft+strip.clientWidth)strip.scrollLeft=l-12}};
const pick=it=>{PAY.msg='';if(it.car){if(car!==it.id){car=it.id;col=it.car.cols[0]}showCar()}
  else if(it.cat==='fire'){fwOn=it.id;if(own(it)){worn.fire=it.id;keep();arm()}demo(it.id)}
  else if(!own(it)){trying=it.id;fire(it.cat,it.id,true)}else{trying=null;worn[it.cat]=it.id;keep();fire(it.cat,it.id,false)}draw()};
const page=t=>{if(HA.G)HA.G.scene.userData.wingShow=t==='wings';if(trying){wear(true);trying=null}tab=t;PAY.msg='';strip.scrollLeft=0;self.FW.night('shop',t==='fire');if(t!=='fire')self.FW.clear();
  if(t==='cars'){if(!car){let k={};try{k=JSON.parse(localStorage.getItem('mdCar')||'{}')||{}}catch(_){}const c=CARS.catalog.find(c=>c.id===k.id)||CARS.catalog[0];car=c.id;col=c.cols.includes(k.col)?k.col:c.cols[0]}showCar()}
  else if(t==='fire'){CARS.hide();spot=null;off=0;const o=items.find(i=>i.cat==='fire'&&i.id===worn.fire);if(o)fwOn=o.id;demo(fwOn)}
  else{CARS.hide();spot=null;off=clear(hp.x,hp.y+.95,hp.z,4.6,1)+(t==='wings'?.25:0);to(hp)}draw();frame()};
el.querySelectorAll('.ct button').forEach(b=>b.addEventListener('click',()=>page(b.dataset.c)));
// ---- camera: round to the front of you or the car, from a side with nothing in the way, and the picture shifted clear of the name and the cards
let spot=null,hp=null,fwOn='fw-newyear';const fwA=()=>Math.atan2(140-hp.x,2960-hp.z),base=()=>tab==='fire'?fwA()+Math.PI:spot?spot.a:walk.yaw,to=v=>{if(ST.at.distanceTo(v)>25)ST.at.copy(v)};const portrait=()=>innerWidth<=700,demo=id=>{self.FW.clear();self.FW.play(id,hp,fwA()+(portrait()||id==='fw-newyear'?0:.12))},want=()=>tab==='fire'?(portrait()?8:7):tab==='cars'&&spot?(portrait()?10.5:7.6):tab==='wings'?(portrait()?9.2:7.2):portrait()?5.4:4.6;
const clear=(x,y,z,d,s)=>{const W=self.MDX.world();for(const o of[.45,-.45,.85,-.85,1.3,-1.3,.1]){let ok=true;for(let r=1.6;r<=d&&ok;r+=.5){const a=base()+o*s,X=x+Math.sin(a)*(r+(tab==='cars'?1:0)),Z=z+Math.cos(a)*(r+(tab==='cars'?1:0));ok=!W.blocked(X,Z)&&W.topAt(X,Z)<y}if(ok)return o*s}return .45*s};
const showCar=()=>{if(riding()){spot=null;return}const it=items.find(i=>i.cat==='cars'&&i.id===car),was=spot;spot=CARS.show(it.car,col);if(spot&&!was){off=clear(spot.x,spot.y+.8,spot.z,7.6,spot.r<0?-1:1);to(ST.at.clone().set(spot.x,spot.y+.7,spot.z))}};
const frame=()=>{if(!open)return;const W=innerWidth,H=innerHeight,s=strip.offsetHeight;cam.setViewOffset(W,H,portrait()?0:W*.13,portrait()?s*.5+70:s*.42,W,H);cam.updateProjectionMatrix()};
const turn=()=>{if(!open)return;const A=ST.at,g=spot,k=.14;if(look.drag)off=Math.atan2(Math.sin(look.yaw-base()),Math.cos(look.yaw-base()));else{const t=base()+off;look.yaw+=Math.atan2(Math.sin(t-look.yaw),Math.cos(t-look.yaw))*.12}
  // fireworks: you stand low and to the left, the sky in the middle
  const fw=tab==='fire',sd=fw?portrait()?.7:1.9:0,fa=fw?fwA():0;A.x+=((g?g.x:hp.x-Math.cos(fa)*sd)-A.x)*k;A.y+=((g?g.y+.7:hp.y+(fw?portrait()?2.6:2.2:.95))-A.y)*k;A.z+=((g?g.z:hp.z+Math.sin(fa)*sd)-A.z)*k;
  look.pitch+=((g?.16:tab==='fire'?-.16:.06)-look.pitch)*.12;look.dist+=(want()-look.dist)*.12;{const v=g||hp;self.MDX.hide.set(v.x,v.z,g?13:tab==='fire'?0:9)}raf=requestAnimationFrame(turn)};
// with the sun behind you, or at night, you'd be a dark shape: your skin and clothes take more light while the store is open
let lit=null;const glow=on=>{if(lit){for(const[m,c]of lit)m.color.copy(c);lit=null}if(!on)return;const s=self.MDX.sun(),k=s.y<.03?2:1+1.1*Math.min(1,Math.max(0,.75-(s.x*Math.sin(walk.yaw)+s.z*Math.cos(walk.yaw))));
  const hx=HA.G&&HA.G.scene.userData.fitX||{};lit=[...new Set(body().concat(Object.values(hx).map(h=>h.material)))].map(m=>[m,m.color.clone()]);for(const[m]of lit)m.color.multiplyScalar(k)};
ST.open=cat=>{if(!walk.on)return;const r=D.getElementById('resume');if(B.classList.contains('paused')&&r)r.click();
  if(document.pointerLockElement)try{document.exitPointerLock()}catch(_){}
  hp=self.MDX.hero.position;ST.at=hp.clone();ST.at.y+=1.6;side=who(ST.worn('outfits'));if(side==='creator'&&!ST.creator)side='him';
  saved={pitch:look.pitch,dist:look.dist};open=true;refresh();walk.pause=true;walk.keys={};B.classList.add('shop');el.hidden=false;glow(true);page(cat||tab);
  cancelAnimationFrame(raf);raf=requestAnimationFrame(turn)};
// then: what to do once it is closed (drive off), while the shown car's spot is still known
ST.close=then=>{if(!open)return;open=false;cancelAnimationFrame(raf);if(trying){wear(true);trying=null}PAY.msg='';
  glow(false);self.MDX.hide.set(0,0,0);self.FW.night('shop',false);self.FW.clear();el.hidden=true;B.classList.remove('shop');cam.clearViewOffset();cam.updateProjectionMatrix();ST.at=null;spot=null;if(HA.G)HA.G.scene.userData.wingShow=false;
  look.yaw=walk.yaw+Math.PI;if(saved){look.pitch=saved.pitch;look.dist=saved.dist}walk.pause=false;walk.keys={};if(D.activeElement)D.activeElement.blur();if(typeof then==='function')then();CARS.hide()};
q('.sx').addEventListener('click',()=>ST.close());
addEventListener('resize',()=>requestAnimationFrame(()=>{if(open){draw();frame()}}));
// Escape closes the store (and not the pause menu); a click on the city doesn't grab the mouse while it is open
addEventListener('keydown',e=>{if(open&&e.code==='Escape'){e.preventDefault();e.stopImmediatePropagation();ST.close()}},true);
addEventListener('click',e=>{if(open&&e.target===cv)e.stopImmediatePropagation()},true);
const sb=D.getElementById('store');if(sb)sb.addEventListener('click',()=>ST.open('outfits'));
// leaving to the title screen closes it
new MutationObserver(()=>{if(open&&!B.classList.contains('walking'))ST.close()}).observe(B,{attributes:true,attributeFilter:['class']});
}
