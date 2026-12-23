// ---- the controls card (blender/real_tut.js, added by blender/patch_tut.py): everything a new player needs, on one card.
// Shown once per device after the first Play (localStorage mdTut) and from Controls in the pause menu. The game runs on behind it.
{
const TUT=self.TUT={},D=document,B=D.body,T=matchMedia('(pointer:coarse)').matches,K=k=>'<kbd>'+k+'</kbd>';
const ROWS=T?[['Left side','Move'],['Drag','Look'],['Flick up','Jump, twice to fly'],['Double tap','Hit, or land'],['Yellow dot','Menu']]
 :[[K('W')+K('A')+K('S')+K('D'),'Move'],[K('Shift'),'Run'],[K('Space'),'Jump, twice to fly'],[K('E'),'Get in, sit, land'],['Click','Hit'],['Drag','Look'],[K('Esc'),'Menu']];
const st=D.createElement('style');st.textContent=`
#tut{position:fixed;z-index:6;left:max(20px,env(safe-area-inset-left));bottom:max(24px,env(safe-area-inset-bottom));padding:14px 16px;color:var(--ink);background:var(--paper);border:3px solid var(--ink);box-shadow:4px 4px 0 var(--ink);font:800 16px/1 var(--ft)}
#tut[hidden]{display:none}#tut dl{display:grid;grid-template-columns:auto auto;gap:9px 16px;align-items:center;margin:0 0 14px}#tut dt{display:flex;gap:3px}#tut dd{margin:0}
#tut kbd{min-width:26px;padding:6px 6px 3px;font:600 17px/1 var(--fh);text-align:center;color:var(--paper);background:var(--ink);border:0;border-radius:0;box-shadow:none}
#tut button{width:100%;min-height:44px;padding:4px 0 0;font:600 23px/1 var(--fh);letter-spacing:.05em;text-transform:uppercase;color:var(--ink);background:var(--yel);border:3px solid var(--ink);border-radius:0}
@media(pointer:coarse){#tut{left:50%;transform:translateX(-50%);bottom:auto;top:22%;width:max-content}}`;D.head.append(st);
const el=D.createElement('div');el.id='tut';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Controls');
el.innerHTML='<dl>'+ROWS.map(([a,b])=>'<dt>'+a+'</dt><dd>'+b+'</dd>').join('')+'</dl><button type="button">Got it</button>';B.append(el);
['pointerdown','pointerup','touchstart','touchend'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation()));
TUT.end=()=>{if(el.hidden)return;el.hidden=true;B.classList.remove('tut');try{localStorage.setItem('mdTut','1')}catch(_){}};
TUT.start=()=>{el.hidden=false;B.classList.add('tut')};
// the button lets go of focus, so Space and Enter go to the game
el.querySelector('button').addEventListener('click',e=>{e.currentTarget.blur();TUT.end()});
let seen='';try{seen=localStorage.getItem('mdTut')||''}catch(_){}
new MutationObserver(()=>{const on=B.classList.contains('walking');if(!on)TUT.end();else if(!seen&&!/[?&]notut/.test(location.search)){seen='1';setTimeout(()=>{if(B.classList.contains('walking'))TUT.start()},1200)}}).observe(B,{attributes:true,attributeFilter:['class']});
const resume=()=>{const r=D.getElementById('resume');if(r)r.click()};
D.getElementById('howto').addEventListener('click',()=>{resume();TUT.start()});
D.getElementById('prof').addEventListener('click',()=>{resume();if(self.SOCIAL)SOCIAL.profile()});
}
