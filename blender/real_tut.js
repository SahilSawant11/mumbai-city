// ---- first-launch tutorial (blender/real_tut.js, added by blender/patch_tut.py)
// Four short comic panels the first time someone presses Play: moving, jump and fly, fight moves, chat and voice.
// Phone and keyboard get their own wording. Each panel moves on by itself after a few seconds; Next goes faster, Skip ends it.
// The game keeps running behind it. Shown once per device (localStorage mdTut); "How to play" in the pause menu shows it again.
// Plain DOM and CSS: one small card, one transform animation for the timer, nothing drawn per frame.
{
const TUT=self.TUT={},D=document,B=D.body,MS=5200;
const K=k=>'<kbd>'+k+'</kbd>';
// [title, keyboard line, touch line, icon, what to point at on a phone]
// Phone lines follow the gestures in blender/patch_hud.py (no buttons on the right, menu behind the corner dot or a two-finger tap).
const P=[
 ['Walk the Necklace',K('W')+K('A')+K('S')+K('D')+' to walk, '+K('Shift')+' to run. Drag the mouse to look.',
  'Drag the stick to walk, push it to the edge to run. Drag anywhere else to look.','walk','#joy'],
 ['Jump and fly',K('Space')+' to jump. '+K('F')+' to fly over the city, again to land.',
  'Flick up to jump. Flick up again in the air to fly, double tap to land.','fly',''],
 ['Throw down',K('R')+' punch, '+K('T')+' kick, '+K('X')+' sit, '+K('H')+' hug. Hits find the nearest person.',
  'Tap to punch, double tap to kick. Flick down to sit, press and hold to hug.','pow',''],
 ['Say hi',K('Enter')+' to chat. '+K('V')+' turns on voice for players near you.',
  'Chat, voice and players are in the menu. Tap the yellow dot, or tap with two fingers.','talk','#menu']];
const IC={
 walk:'<circle cx="24" cy="24" r="15"/><circle cx="28" cy="20" r="5"/><path d="M24 3v4M24 41v4M3 24h4M41 24h4"/>',
 fly:'<path d="M24 42V8"/><path d="M14 18l10-10 10 10"/><path d="M14 30l10-10 10 10"/>',
 pow:'<path d="M24 5l4 9 9-5-2 10 10 3-9 6 6 8-10-1-1 10-6-8-7 7-1-10-10 1 6-8-9-5 10-3-3-10 9 5z"/>',
 talk:'<path d="M7 10h34v22H22l-9 8v-8H7z"/><path d="M14 18h20M14 24h12"/>'};
const css=`
#tut,#tutme{position:fixed;z-index:6;left:50%;top:calc(max(14px,env(safe-area-inset-top)) + 64px);width:min(380px,calc(100% - 28px));transform:translateX(-50%);
 color:var(--ink);background:var(--dots),var(--paper);border:3px solid var(--ink);box-shadow:5px 5px 0 var(--ink);padding:26px 16px 14px;font:800 16px/1.35 var(--ft)}
#tut[hidden],#tutme[hidden]{display:none}
#tut h3,#tutme h3{position:absolute;left:-3px;top:-19px;margin:0;padding:6px 12px 2px;font:600 30px/1 var(--fh);letter-spacing:.04em;text-transform:uppercase;
 background:var(--dots),var(--yel);border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);white-space:nowrap}
#tut .tn{position:absolute;right:52px;top:-13px;padding:3px 7px 0;font:600 17px/1 var(--fh);letter-spacing:.06em;background:var(--ink);color:var(--paper)}
#tut .tx,#tutme .tx{position:absolute;right:6px;top:4px;min-height:32px;padding:0 6px;font:600 16px/1 var(--fh);letter-spacing:.06em;color:var(--ink);opacity:.7;background:none;border:0;box-shadow:none}
#tut .tc{display:flex;gap:12px;align-items:center;margin-top:6px}
#tut svg{flex:none;width:54px;height:54px;background:var(--yel);border:3px solid var(--ink);fill:none;stroke:var(--ink);stroke-width:3;stroke-linejoin:round;stroke-linecap:round}
#tut p{margin:0;line-height:1.75}
#tut kbd{display:inline-block;font-size:14px;line-height:1;padding:4px 5px 2px;min-width:22px;margin:0 1px;vertical-align:1px}
#tut .tf{display:flex;align-items:center;gap:12px;margin-top:12px}
#tut .tb{flex:1;display:flex;gap:4px}
#tut .tb i{flex:1;height:6px;border:2px solid var(--ink);background:var(--paper);overflow:hidden}
#tut .tb i.d{background:var(--ink)}
#tut .tb i b{display:block;height:100%;background:var(--ink);transform:scaleX(0);transform-origin:left}
#tut .tb i.on b{animation:tutt var(--tt) linear forwards}
#tut .tg,#tutme .tg{min-height:40px;padding:3px 18px 0;font:600 22px/1 var(--fh);letter-spacing:.05em;color:var(--ink);background:var(--dots),var(--yel);border:3px solid var(--ink);border-radius:0;box-shadow:3px 3px 0 var(--ink)}
#tut .tg:active,#tutme .tg:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
#tut.in,#tutme.in{animation:tutin .18s ease-out}
#tut.touch .tg{display:none}#tut.touch p{line-height:1.4}#tut .tt{display:none;font:600 15px/1 var(--fh);letter-spacing:.06em;opacity:.7;white-space:nowrap}#tut.touch .tt{display:block}
.tut-hl{outline:3px solid var(--yel)!important;outline-offset:4px;animation:tuth .9s steps(2) infinite}
#tutme form{margin:4px 0 0;display:grid;gap:8px}
#tutme label{display:grid;grid-template-columns:78px minmax(0,1fr);align-items:center;gap:8px;font:600 18px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase}
#tutme input{min-width:0;height:40px;padding:4px 10px;font:800 16px/1 var(--ft);color:var(--ink);background:#fff;border:3px solid var(--ink);border-radius:0;box-shadow:inset 2px 2px 0 rgba(17,16,20,.12)}
#tutme small{display:block;font:700 13px/1.3 var(--ft);opacity:.75}
#tutme .te{min-height:1em;margin:0;font:800 14px/1.3 var(--ft);color:var(--red)}
#tutme .tf{display:flex;align-items:center;justify-content:space-between;gap:12px}
@keyframes tutt{to{transform:scaleX(1)}}
@keyframes tutin{from{transform:translate(-50%,10px);opacity:0}}
@keyframes tuth{50%{outline-color:var(--ink)}}
@media(pointer:coarse){#tutme{top:calc(max(12px,env(safe-area-inset-top)) + 56px)}#tutme input{font-size:16px}#tut{top:auto;bottom:calc(max(16px,env(safe-area-inset-bottom)) + 205px);font-size:15px}#tut h3{font-size:27px}}
@media(prefers-reduced-motion:reduce){#tutme.in,#tut.in,.tut-hl{animation:none}#tut .tb i.on b{animation:none;transform:scaleX(1)}}`;
const st=D.createElement('style');st.textContent=css;D.head.append(st);
const el=D.createElement('div');el.id='tut';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','How to play');
el.innerHTML='<h3></h3><span class="tn"></span><button type="button" class="tx">Skip</button><div class="tc"><svg viewBox="0 0 48 48" aria-hidden="true"></svg><p></p></div>'+
 '<div class="tf"><span class="tb">'+P.map(()=>'<i><b></b></i>').join('')+'</span><button type="button" class="tg">Next</button><span class="tt">Tap for next</span></div>';
el.style.setProperty('--tt',MS+'ms');B.append(el);
const q=s=>el.querySelector(s),bars=[...el.querySelectorAll('.tb i')];
let i=-1,tm=0,hl=[];
TUT.touch=null; // null: ask the device; true/false: force phone or keyboard wording (the shots page uses it)
const touch=()=>TUT.touch!=null?TUT.touch:matchMedia('(pointer:coarse)').matches;
const unhl=()=>{hl.forEach(e=>e.classList.remove('tut-hl'));hl=[]};
const show=n=>{clearTimeout(tm);unhl();i=n;const p=P[n],t=touch();
 q('h3').textContent=p[0];q('.tn').textContent=(n+1)+' / '+P.length;q('p').innerHTML=t?p[2]:p[1];q('svg').innerHTML=IC[p[3]];
 q('.tg').textContent=n===P.length-1?'Play':'Next';el.classList.toggle('touch',t);q('.tt').textContent=n===P.length-1?'Tap to play':'Tap for next';
 bars.forEach((b,k)=>{b.classList.toggle('d',k<n);b.classList.remove('on')});void el.offsetWidth;bars[n].classList.add('on');
 el.classList.remove('in');void el.offsetWidth;el.classList.add('in');
 if(t&&p[4]){hl=[...D.querySelectorAll(p[4])].filter(e=>e.getClientRects().length);hl.forEach(e=>e.classList.add('tut-hl'))}
 if(!TUT.freeze)tm=setTimeout(next,MS)};
const end=()=>{clearTimeout(tm);unhl();el.hidden=true;i=-1;B.classList.remove('tut');try{localStorage.setItem('mdTut','1')}catch(_){}};
const next=()=>{if(i<P.length-1)show(i+1);else{const first=!TUT.again;end();if(first)TUT.me()}};
// after a click the button lets go of focus, so Space and Enter go to the game (jump, chat) and not to the card
const bl=f=>e=>{e.currentTarget.blur();f()};q('.tg').addEventListener('click',bl(next));q('.tx').addEventListener('click',bl(()=>{const first=!TUT.again;end();if(first)TUT.me()}));
// phones: no Next button, a tap anywhere on the card goes on. The card keeps its touches so they don't punch or flick in the game
['pointerdown','pointerup','touchstart','touchend'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation()));
el.addEventListener('click',e=>{if(el.classList.contains('touch')&&!e.target.closest('.tx'))next()});
TUT.start=(n=0,again)=>{TUT.again=!!again;el.hidden=false;B.classList.add('tut');show(n)};TUT.end=end;
// ---- right after the first tutorial: your name and, if you like, Instagram and X. Uses the same profile as the menu's Profile
// (SOCIAL in blender/real_social.js: the same name rules, handle checks and storage). Skip keeps the name you have.
const me=D.createElement('div');me.id='tutme';me.hidden=true;me.setAttribute('role','dialog');me.setAttribute('aria-label','Your name');
me.innerHTML='<h3>Who are you?</h3><button type="button" class="tx">Skip</button><form autocomplete="off"><label>Name<input name="n" maxlength="16" placeholder="your name" autocapitalize="off" spellcheck="false"></label>'+
 '<small>Shown above your player. You can change it any time in the menu, under Profile.</small>'+
 '<label>Instagram<input name="instagram" maxlength="120" placeholder="@handle (optional)" autocapitalize="off" spellcheck="false"></label>'+
 '<label>X<input name="x" maxlength="120" placeholder="@handle (optional)" autocapitalize="off" spellcheck="false"></label>'+
 '<p class="te"></p><div class="tf"><small>Socials you add show on your player card.</small><button class="tg">Done</button></div></form>';
B.append(me);const fe=(f,k)=>f.elements.namedItem(k);
['pointerdown','pointerup','touchstart','touchend'].forEach(t=>me.addEventListener(t,e=>e.stopPropagation()));
const meEnd=()=>{me.hidden=true;B.classList.remove('tut');if(D.activeElement)D.activeElement.blur()};
me.querySelector('.tx').addEventListener('click',meEnd);
me.querySelector('form').addEventListener('submit',async e=>{e.preventDefault();const S=self.SOCIAL,f=e.target,er=me.querySelector('.te'),bt=me.querySelector('.tg');if(!S||!S.save)return meEnd();
 const s={...S.me.s};for(const k of['instagram','x']){const h=S.handle(k,fe(f,k).value);if(!h){delete s[k];continue}if(!S.ok(k,h)){er.textContent='That '+(k==='x'?'X':'Instagram')+' handle doesn\'t look right.';return}s[k]=h}
 if(Object.keys(s).length>3){er.textContent='Up to 3 socials. Change the others under Profile in the menu.';return}
 const n=fe(f,'n').value.trim()||S.me.tag,added=['instagram','x'].some(k=>fe(f,k).value.trim());bt.disabled=true;er.textContent='';
 const x=await S.save(n,s,S.me.share||added);bt.disabled=false;if(x)er.textContent=x;else meEnd()});
TUT.me=()=>{const S=self.SOCIAL;if(!S||!S.save||!B.classList.contains('walking'))return;const f=me.querySelector('form');
 fe(f,'n').value=S.me.tag||'';fe(f,'instagram').value=S.me.s.instagram||'';fe(f,'x').value=S.me.s.x||'';me.querySelector('.te').textContent='';
 me.hidden=false;B.classList.add('tut');me.classList.remove('in');void me.offsetWidth;me.classList.add('in')};
let seen='';try{seen=localStorage.getItem('mdTut')||''}catch(_){}
// first time the player is in the city: wait a moment so the place name lands first
if(!seen&&!/[?&]notut/.test(location.search)){const mo=new MutationObserver(()=>{if(B.classList.contains('walking')){mo.disconnect();setTimeout(()=>{if(B.classList.contains('walking')&&i<0)TUT.start()},1400)}});mo.observe(B,{attributes:true,attributeFilter:['class']})}
// pause menu: How to play shows it again
const hp=D.getElementById('howto');if(hp)hp.addEventListener('click',()=>{const r=D.getElementById('resume');if(r)r.click();TUT.start(0,true)});
// pause menu: Profile edits your name and socials any time (the full profile sheet: all six sites, show or hide them, sign-in)
const pf=D.getElementById('prof');if(pf)pf.addEventListener('click',()=>{const r=D.getElementById('resume');if(r)r.click();if(self.SOCIAL)SOCIAL.profile()});
// leaving to the title screen closes it
new MutationObserver(()=>{if(!B.classList.contains('walking')){if(i>=0)end();if(!me.hidden)meEnd()}}).observe(B,{attributes:true,attributeFilter:['class']});
}
