// ---- chat, gamer tags, player cards and sign-in for multiplayer (blender/real_social.js, added to marine-drive.html by patch_md.py
// just before real_net.js, which drives it). Guests keep their gamer tag and social handles on this device. With SB_URL and SB_KEY
// set (a Supabase project: README, Multiplayer), players can also sign in with Google or Discord; their gamer tag is then reserved in
// the profiles table and other players see a tick beside it. Whatever other players wrote goes on the page as plain text (textContent
// or canvas), never as HTML, and social links are built from fixed site addresses plus a checked handle.
const SB_URL='https://puxwkxnkrwmzkzwxtoed.supabase.co',SB_KEY='sb_publishable_gMCJ60nQT_9-KJCJ6l5tdQ_p45KeaG5';
const SOCIAL=(()=>{const Q=new URLSearchParams(location.search),coarse=matchMedia('(pointer:coarse)').matches;
  const SITES=[['instagram','Instagram','https://www.instagram.com/',/^[A-Za-z0-9._]{1,30}$/],['x','X','https://x.com/',/^[A-Za-z0-9_]{1,15}$/],
    ['github','GitHub','https://github.com/',/^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$/],['linkedin','LinkedIn','https://www.linkedin.com/in/',/^[A-Za-z0-9-]{3,100}$/],
    ['youtube','YouTube','https://www.youtube.com/@',/^[A-Za-z0-9._-]{3,30}$/],['discord','Discord','',/^[a-z0-9._]{2,32}$/]];
  const store=k=>{try{return localStorage.getItem(k)||''}catch(_){return''}},keep=(k,v)=>{try{localStorage.setItem(k,v)}catch(_){}};
  const guestTag=s=>(s||'').normalize('NFKC').replace(/[^\p{L}\p{M}\p{N} _.-]/gu,'').replace(/\s+/g,' ').trim().slice(0,16),TAG=/^[A-Za-z0-9_]{3,16}$/;
  const checked=o=>{const out={};if(o&&typeof o==='object')SITES.forEach(([k,,,re])=>{const h=typeof o[k]==='string'?o[k].trim().replace(/^@/,''):'';if(h&&re.test(h)&&Object.keys(out).length<3)out[k]=h});return out};
  // a handle from what was typed: name, @name or a pasted profile address
  const handle=(k,v)=>{v=(v||'').trim();if(v.includes('/')){try{const seg=new URL(/^https?:/i.test(v)?v:'https://'+v).pathname.split('/').filter(Boolean);v=k==='linkedin'&&seg[0]==='in'?seg[1]||'':seg[seg.length-1]||''}catch(_){v=''}}return v.replace(/^@/,'')};
  const guest=()=>{let s={};try{s=JSON.parse(store('mdSocials')||'{}')}catch(_){}return{tag:guestTag(Q.get('name')||store('mdName')),s:checked(s),share:store('mdShare')==='1'}};
  // me: tag, s (handles), share, signed (has a Supabase session), v (signed in with a reserved tag), via (google or discord)
  const me={...guest(),signed:false,v:false,uid:'',via:''},hooks={};
  // ---- sign-in through Supabase (loaded only when the project is set)
  let sb=null,asked=false;const auth=!!(SB_URL&&SB_KEY);
  const useSession=async ses=>{if(!ses||!ses.user){if(me.signed)Object.assign(me,guest(),{signed:false,v:false,uid:'',via:''});return}
    if(me.uid===ses.user.id&&me.v)return;me.signed=true;me.uid=ses.user.id;me.via=(ses.user.app_metadata||{}).provider||'';
    const{data}=await sb.from('profiles').select('tag,socials,share').eq('id',me.uid).maybeSingle();
    if(data){me.tag=data.tag;me.s=checked(data.socials);me.share=!!data.share;me.v=true}else{me.v=false;const t=(me.tag||'').replace(/[^A-Za-z0-9_]/g,'').slice(0,16);me.tag=t.length>2?t:''}};
  const ready=auth?import('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm').then(async m=>{sb=m.createClient(SB_URL,SB_KEY);
    const{data}=await sb.auth.getSession();await useSession(data&&data.session);
    sb.auth.onAuthStateChange((ev,ses)=>{if(ev==='SIGNED_IN'||ev==='SIGNED_OUT')setTimeout(()=>useSession(ses).then(()=>hooks.changed&&hooks.changed()),0)})}).catch(()=>{sb=null}):Promise.resolve();
  const token=async()=>{if(!sb||!me.v)return'';try{const{data}=await sb.auth.getSession();return data&&data.session?data.session.access_token:''}catch(_){return''}};
  const save=async(tag,s,share)=>{s=checked(s);if(me.signed){if(!TAG.test(tag))return'Use 3 to 16 letters, numbers or _ in your gamer tag.';
      const{error}=await sb.from('profiles').upsert({id:me.uid,tag,socials:s,share,updated_at:new Date().toISOString()});
      if(error)return error.code==='23505'?'Someone already has that gamer tag.':'Couldn\'t save your profile. Try again in a moment.';me.v=true}
    else{tag=guestTag(tag);keep('mdName',tag);keep('mdSocials',JSON.stringify(s));keep('mdShare',share?'1':'')}
    me.tag=tag;me.s=s;me.share=share;hooks.changed&&hooks.changed();return''};
  // ---- page parts
  const css=document.createElement('style');css.textContent=`
.nt-bar{position:fixed;z-index:3;top:max(10px,env(safe-area-inset-top));left:50%;transform:translateX(-50%);display:none;gap:6px;white-space:nowrap}
.nt-bar button,.nt-feed div{border:0;border-radius:14px;padding:5px 12px;font:600 14px Mukta,system-ui,sans-serif;color:#fff;background:rgba(20,8,40,.55);cursor:pointer}
.nt-new::after{content:'';display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff7a59;margin-left:6px;vertical-align:1px}
.nt-feed{position:fixed;z-index:2;top:calc(max(10px,env(safe-area-inset-top)) + 38px);left:50%;transform:translateX(-50%);width:min(420px,calc(100% - 24px));pointer-events:none;display:flex;flex-direction:column;align-items:center;gap:4px}
.nt-feed div{font-weight:500;max-width:100%;overflow-wrap:anywhere;transition:opacity .6s;cursor:default}
.nt-chat,.nt-card{background:var(--paper);color:var(--ink);font:500 15px Mukta,system-ui,sans-serif;box-shadow:0 14px 44px rgba(20,8,40,.55)}
.nt-chat{position:fixed;z-index:5;left:50%;bottom:20px;transform:translateX(-50%);width:min(440px,calc(100% - 24px));height:min(46vh,380px);display:none;flex-direction:column;border-radius:6px}
@media (pointer:coarse){.nt-chat{left:0;right:0;width:auto;transform:none;bottom:0;height:min(52vh,420px);border-radius:12px 12px 0 0;padding-bottom:env(safe-area-inset-bottom)}}
.nt-chat.open{display:flex}.nt-modal.open{display:grid}
.nt-head{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 12px;border-bottom:3px solid var(--ink);font-weight:800;font-size:17px}
.nt-x{border:0;background:none;font:800 26px/1 Mukta,sans-serif;color:inherit;cursor:pointer;padding:0 4px}
.nt-log{flex:1;overflow:auto;padding:8px 12px;display:flex;flex-direction:column;gap:5px}.nt-log p{margin:0;overflow-wrap:anywhere}.nt-log .sys{opacity:.65;font-style:italic}
.nt-who{font-weight:800;cursor:pointer;margin-right:6px;border:0;background:none;padding:0;font:inherit;font-weight:800;color:inherit}
.nt-form{display:flex;gap:8px;padding:8px 12px 10px;border-top:1px solid rgba(23,19,31,.15)}
.nt-card input[type=text],.nt-form input{min-width:0;font:500 16px Mukta,system-ui,sans-serif;padding:7px 10px;border:2px solid var(--ink);border-radius:5px;background:#fff;color:var(--ink)}.nt-form input{flex:1}
.nt-btn{border:2px solid var(--ink);background:var(--board);color:var(--ink);font:800 15px Mukta,system-ui,sans-serif;border-radius:5px;padding:6px 14px;cursor:pointer}.nt-btn.q{background:none}
.nt-modal{position:fixed;inset:0;z-index:5;display:none;place-items:center;background:rgba(36,14,66,.62);padding:16px;overflow:auto}
.nt-card{width:min(420px,100%);border-radius:6px;overflow:hidden}
.nt-top{background:var(--board);padding:12px 16px 8px;border-bottom:6px solid var(--ink);display:flex;justify-content:space-between;align-items:center;gap:10px}
.nt-top h3{margin:0;font-size:24px;font-weight:800;display:flex;align-items:center;gap:8px;overflow-wrap:anywhere}
.nt-body{padding:14px 16px 16px;display:grid;gap:10px}.nt-body p{margin:0}.nt-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.nt-field{display:grid;grid-template-columns:88px minmax(0,1fr);align-items:center;gap:8px}.nt-sub{font-size:13px;opacity:.7}
.nt-err{color:var(--red);font-weight:700}.nt-err:empty{display:none}
.nt-tick{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:#1d9bf0;color:#fff;font:900 12px/1 system-ui,sans-serif;flex:none}
.nt-dot{display:inline-block;width:12px;height:12px;border-radius:50%;flex:none}
.nt-list{display:grid;gap:6px}.nt-list button{display:flex;align-items:center;gap:8px;width:100%;text-align:left;border:2px solid var(--ink);border-radius:5px;background:#fff;color:var(--ink);font:600 16px Mukta,system-ui,sans-serif;padding:7px 10px;cursor:pointer}
.nt-list button span.r{margin-left:auto;font-size:13px;opacity:.7}.nt-soc{display:grid;grid-template-columns:88px minmax(0,1fr) auto;gap:4px 8px;align-items:center}.nt-soc a{color:var(--ink);font-weight:800;overflow-wrap:anywhere}`;
  document.head.appendChild(css);
  const E=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e};
  const tick=()=>{const t=E('span','nt-tick','✓');t.title='Signed in';return t};
  const dot=c=>{const d=E('span','nt-dot');d.style.background='#'+(c>>>0).toString(16).padStart(6,'0');return d};
  const stop=e=>e.stopPropagation();
  const bar=E('div','nt-bar'),pBtn=E('button'),cBtn=E('button','','Chat'),feed=E('div','nt-feed');bar.append(pBtn,cBtn);
  const chat=E('div','nt-chat'),head=E('div','nt-head'),x=E('button','nt-x','×'),log=E('div','nt-log'),form=E('form','nt-form'),inp=E('input'),send=E('button','nt-btn','Send');
  x.setAttribute('aria-label','Close chat');head.append(E('span','','Chat'),x);inp.maxLength=120;inp.placeholder='Say something';inp.enterKeyHint='send';inp.autocomplete='off';send.type='submit';form.append(inp,send);chat.append(head,log,form);
  const modal=E('div','nt-modal');document.body.append(bar,feed,chat,modal);[bar,chat,modal].forEach(e=>{e.addEventListener('click',stop);e.addEventListener('pointerdown',stop)});
  const unlock=()=>{if(document.pointerLockElement)try{document.exitPointerLock()}catch(_){}};
  const muted=new Set(),blocked=new Set();
  // ---- chat panel and the short feed under the badge while it is closed
  const isOpen=()=>chat.classList.contains('open');
  const openChat=()=>{unlock();closeModal();chat.classList.add('open');cBtn.classList.remove('nt-new');log.scrollTop=log.scrollHeight;inp.focus()};
  const closeChat=()=>{chat.classList.remove('open');inp.blur()};
  cBtn.addEventListener('click',()=>isOpen()?closeChat():openChat());x.addEventListener('click',closeChat);
  form.addEventListener('submit',e=>{e.preventDefault();const t=inp.value.trim();if(!t||!hooks.send)return;hooks.send({t:'chat',text:t.slice(0,120)});inp.value='';if(!coarse)closeChat()});
  inp.addEventListener('keydown',e=>{if(e.code==='Escape'){e.preventDefault();closeChat()}});
  // iPhone keyboard: keep the panel above it
  if(window.visualViewport){const vv=visualViewport,fit=()=>{chat.style.bottom=coarse?Math.max(0,innerHeight-vv.height-vv.offsetTop)+'px':''};vv.addEventListener('resize',fit);vv.addEventListener('scroll',fit)}
  const line=(p,text)=>{const l=E('p');if(p){const w=E('button','nt-who',p.name);w.style.color='#'+new THREE.Color(p.col).offsetHSL(0,0,-.18).getHexString();w.addEventListener('click',()=>p.id===hooks.me()?profile():card(p));l.append(w);if(p.v)l.append(tick(),' ')}else l.className='sys';l.append(text);
    const end=log.scrollHeight-log.scrollTop-log.clientHeight<40;log.append(l);while(log.childElementCount>60)log.firstChild.remove();if(end)log.scrollTop=log.scrollHeight};
  const message=(p,text)=>{if(blocked.has(p.id)||muted.has(p.id))return;line(p,text);if(isOpen())return;cBtn.classList.add('nt-new');
    const f=E('div'),n=E('b','',p.name);n.style.color='#'+new THREE.Color(p.col).offsetHSL(0,0,.12).getHexString();f.append(n,' '+text);feed.append(f);while(feed.childElementCount>6)feed.firstChild.remove();setTimeout(()=>{f.style.opacity=0;setTimeout(()=>f.remove(),700)},10000)};
  const note=t=>line(null,t);
  // ---- sheets: one at a time over the game
  const closeModal=()=>{modal.classList.remove('open');modal.textContent=''};
  modal.addEventListener('click',e=>{if(e.target===modal)closeModal()});
  const sheet=(title,pre)=>{unlock();closeChat();modal.textContent='';const c=E('div','nt-card'),top=E('div','nt-top'),h=E('h3'),b=E('div','nt-body'),cx=E('button','nt-x','×');
    cx.setAttribute('aria-label','Close');cx.addEventListener('click',closeModal);if(pre)h.append(pre);h.append(title);top.append(h,cx);c.append(top,b);modal.append(c);modal.classList.add('open');return{h,b}};
  // a player's card: their handles and what you can do about them
  const card=p=>{const{h,b}=sheet(p.name,dot(p.col));if(p.v)h.append(tick());b.append(E('p','nt-sub',p.v?'Signed in':'Guest'));
    const s=checked(p.s),ks=Object.keys(s);if(!ks.length)b.append(E('p','','No socials shared.'));else{const g=E('div','nt-soc');
      SITES.forEach(([k,label,base])=>{if(!s[k])return;g.append(E('span','nt-sub',label));if(base){const a=E('a','','@'+s[k]);a.href=base+encodeURIComponent(s[k]);a.target='_blank';a.rel='noopener noreferrer nofollow';g.append(a,E('span'))}
        else{const c=E('button','nt-btn q','Copy');g.append(E('strong','',s[k]),c);c.addEventListener('click',()=>{try{navigator.clipboard.writeText(s[k]).then(()=>{c.textContent='Copied'},()=>{})}catch(_){}})}});b.append(g)}
    const row=E('div','nt-row'),mb=E('button','nt-btn q',muted.has(p.id)?'Unmute':'Mute'),bb=E('button','nt-btn q',blocked.has(p.id)?'Unblock':'Block'),rb=E('button','nt-btn q','Report');row.append(mb,bb,rb);b.append(row);
    const info=E('p','nt-sub','Mute hides their messages and voice. Block also hides them and their player and cuts their voice until you leave. Only you see this.');b.append(info);
    mb.addEventListener('click',()=>{muted.has(p.id)?muted.delete(p.id):muted.add(p.id);mb.textContent=muted.has(p.id)?'Unmute':'Mute'});
    bb.addEventListener('click',()=>{blocked.has(p.id)?blocked.delete(p.id):blocked.add(p.id);bb.textContent=blocked.has(p.id)?'Unblock':'Block'});
    let sure=false;rb.addEventListener('click',()=>{if(!sure){sure=true;rb.textContent='Send report';info.textContent='This sends '+p.name+'\'s last few messages to the game\'s owner.';return}
      hooks.send&&hooks.send({t:'report',id:p.id});rb.disabled=true;rb.textContent='Reported';info.textContent='Thanks. You can also block them.'})};
  // who is here
  const players=()=>{const list=hooks.list?hooks.list():[],{b}=sheet(list.length?(list.length+1)+' players here':'Only you here');const l=E('div','nt-list');
    const mine=E('button');mine.append(dot(hooks.col?hooks.col():0xffffff),me.tag||'You');if(me.v)mine.append(tick());mine.append(E('span','r','You · edit profile'));mine.addEventListener('click',profile);l.append(mine);
    list.slice().sort((a,c)=>a.name.localeCompare(c.name)).forEach(p=>{const r=E('button');r.append(dot(p.col),p.name);if(p.v)r.append(tick());const st=blocked.has(p.id)?'Blocked':muted.has(p.id)?'Muted':'';if(st)r.append(E('span','r',st));r.addEventListener('click',()=>card(p));l.append(r)});
    b.append(l);if(hooks.room&&hooks.room())b.append(E('p','nt-sub','Room: '+hooks.room()))};
  // your profile: gamer tag, handles, sign-in
  const profile=why=>{const{b}=sheet('Your profile');
    if(auth&&sb){const r=E('div','nt-row');if(me.signed){r.append(E('span','',me.via?'Signed in with '+me.via[0].toUpperCase()+me.via.slice(1)+'.':'Signed in.'));const o=E('button','nt-btn q','Sign out');o.addEventListener('click',()=>{o.disabled=true;sb.auth.signOut().finally(()=>profile())});r.append(o)}
      else{r.append(E('p','','Sign in to keep your gamer tag to yourself and get a tick.'));[['google','Google'],['discord','Discord']].forEach(([k,n])=>{const g=E('button','nt-btn q','Continue with '+n);
        g.addEventListener('click',()=>{g.disabled=true;sb.auth.signInWithOAuth({provider:k,options:{redirectTo:location.href.split('#')[0]}}).then(({error})=>{if(error){g.disabled=false;err.textContent='Couldn\'t start signing in with '+n+'.'}})});r.append(g)})}b.append(r)}
    const f=E('label','nt-field'),tag=E('input');tag.type='text';tag.maxLength=16;tag.value=me.tag;tag.placeholder=me.signed?'letters, numbers, _':'your name';tag.autocomplete='off';f.append(E('strong','','Gamer tag'),tag);b.append(f);
    b.append(E('p','nt-sub',me.signed?'Only you can use this tag. 3 to 16 letters, numbers or _.':'Shown above your player. As a guest, anyone can pick the same tag.'));
    b.append(E('strong','','Socials (up to 3)'));const ins={};SITES.forEach(([k,label])=>{const q=E('label','nt-field'),i=E('input');i.type='text';i.maxLength=120;i.value=me.s[k]||'';i.placeholder=k==='discord'?'username':'@handle';i.autocomplete='off';i.autocapitalize='off';i.spellcheck=false;ins[k]=i;q.append(E('span','',label),i);b.append(q)});
    const sh=E('label','nt-row'),cb=E('input');cb.type='checkbox';cb.checked=me.share;sh.append(cb,E('span','','Show my socials to other players'));b.append(sh);
    const err=E('p','nt-err',typeof why==='string'?why:''),sv=E('button','nt-btn','Save');b.append(err,sv);
    sv.addEventListener('click',async()=>{const s={};for(const[k,label,,re]of SITES){const h=handle(k,ins[k].value);if(!h)continue;if(!re.test(h)){err.textContent='That '+label+' handle doesn\'t look right.';return}s[k]=h}
      if(Object.keys(s).length>3){err.textContent='Pick up to 3 socials.';return}sv.disabled=true;err.textContent='';const e=await save(tag.value.trim(),s,cb.checked);sv.disabled=false;if(e)err.textContent=e;else closeModal()})};
  pBtn.addEventListener('click',players);
  // Enter opens the chat on a keyboard; Escape closes whatever is open before the game sees it
  addEventListener('keydown',e=>{const busy=isOpen()||modal.classList.contains('open');
    if(e.code==='Escape'&&busy){e.stopImmediatePropagation();e.preventDefault();closeChat();closeModal();return}
    if(busy&&e.target.tagName!=='INPUT'&&/^(Key[A-Z]|Space|Arrow)/.test(e.code)){e.stopImmediatePropagation();return}
    if((e.code==='Enter'||e.code==='NumpadEnter')&&!busy&&bar.style.display!=='none'&&e.target.tagName!=='INPUT'&&!e.repeat){e.preventDefault();e.stopImmediatePropagation();openChat()}},true);
  return{me,hooks,ready,token,message,note,card,profile,
    get auth(){return auth},
    blocked:id=>blocked.has(id),
    muted:id=>muted.has(id),
    // the badge row, where Voice (blender/real_voice.js) puts its button
    barEl:bar,
    left:id=>{muted.delete(id);blocked.delete(id)},
    // the badge: text, and whether multiplayer is showing at all
    bar:(t,on)=>{if(pBtn.textContent!==t)pBtn.textContent=t;const d=on?'flex':'none';if(bar.style.display!==d){bar.style.display=d;if(!on){closeChat();feed.textContent=''}}},
    connected:()=>{ready.then(()=>{if(me.signed&&!me.v&&!asked){asked=true;profile('Pick a gamer tag to finish signing in.')}})}}})();
