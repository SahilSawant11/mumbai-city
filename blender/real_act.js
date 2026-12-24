// ---- one action key (blender/real_act.js, added to marine-drive.html by blender/patch_act.py)
// E on a computer, the round button on a phone. On foot: tap to punch (keep tapping for jab, cross, hook), hold to kick.
// (a release that comes late, when the page is busy, still counts as a hold.)
// Next to a car, train or ferry the same press gets you in, inside one it gets you out, and while flying it lands.
// In the middle of a fight (a hit in the last 2.5 s and someone within reach) it keeps fighting even beside a car; F still gets in.
// Phones: the floating stick on the left moves you and also drives (up to go, down to brake and reverse, sideways to steer);
// the round button bottom right is the action, with what it will do written on it, and while driving a smaller Drift button
// sits beside it. Gestures on the rest of the screen stay: drag to look, flick up to jump, flick down to sit, hold to hug.
const ACT=(()=>{
  const HOLD=220,PH=matchMedia('(pointer:coarse)').matches;let down=0,mode='',src='',tm=0,lab='',cap='',inF=false;
  // what a press would do now: 'land', 'board' (get in or out, or board), 'fight', or nothing
  const what=()=>{if(!walk.on||walk.pause)return'';if(walk.fly)return'land';if(walk.drive||walk.ride||walk.boat)return'board';
    if(askT&&!MOVES.fighting())return'board';return MOVES.can()?'fight':askT?'board':''};
  const press=s=>{if(down)return;mode=what();if(!mode)return;src=s;
    if(mode==='land'){setFly(false);return}if(mode==='board'){board();return}
    down=performance.now();clearTimeout(tm);tm=setTimeout(()=>{if(down&&mode==='fight'){down=0;MOVES.act.kick();if(el)el.classList.add('kick')}},HOLD)};
  const release=s=>{if(s!==src)return;if(el)el.classList.remove('kick');if(!down)return;clearTimeout(tm);const t=performance.now()-down;down=0;if(mode==='fight')MOVES.act[t<HOLD?'punch':'kick']()};
  const cancel=()=>{clearTimeout(tm);down=0;if(el)el.classList.remove('kick','on')};
  addEventListener('blur',cancel);
  // the stick while driving: up to go (full a little before the top), down to brake and then reverse, sideways to steer
  const thr=()=>{if(!PH||!walk.drive)return 0;const y=-walk.joy.y;return Math.abs(y)<.15?0:Math.max(-1,Math.min(1,(y-Math.sign(y)*.15)*1.7))};
  const str=()=>{if(!PH||!walk.drive)return 0;const x=walk.joy.x;return Math.abs(x)<.08?0:Math.sign(x)*Math.pow(Math.abs(x),1.3)};
  // ---- the phone buttons
  let el=null,dr=null,ce=null;
  if(PH){const s=document.createElement('style');s.textContent=`
#act,#drft{display:none;position:fixed;z-index:3;align-items:center;justify-content:center;padding:5px 0 0;margin:0;border-radius:50%;
 font:600 25px/1 var(--fh,Teko,Mukta,system-ui,sans-serif);letter-spacing:.05em;text-transform:uppercase;color:var(--ink);
 background:var(--dots),var(--yel);border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);touch-action:none;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
#act{right:max(18px,env(safe-area-inset-right));bottom:max(22px,env(safe-area-inset-bottom));width:88px;height:88px}
#act.on,#drft.on{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}#act.kick{background:var(--ink);color:var(--paper)}#act.off{opacity:.45}
#drft{right:calc(max(18px,env(safe-area-inset-right)) + 102px);bottom:calc(max(22px,env(safe-area-inset-bottom)) + 8px);width:62px;height:62px;font-size:19px;background:var(--paper)}
#drft.on{background:var(--ink);color:var(--paper)}
#actc{display:none;position:fixed;z-index:3;right:max(18px,env(safe-area-inset-right));bottom:calc(max(22px,env(safe-area-inset-bottom)) + 102px);max-width:52vw;padding:5px 10px 4px;
 font:800 13px/1.15 var(--ft,Nunito,Mukta,system-ui,sans-serif);color:var(--ink);background:var(--paper);border:2px solid var(--ink);box-shadow:2px 2px 0 var(--ink);pointer-events:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
body.walking #act{display:flex}body.walking.driving #drft{display:flex}body.walking #actc.on{display:block}
body.walking #ask,body.driving #dpad{display:none!important}
body.driving #povb{right:max(18px,env(safe-area-inset-right));bottom:calc(max(22px,env(safe-area-inset-bottom)) + 104px)!important}
body.idle #act,body.paused #act,body.shop #act,body.mapopen #act,body.tut #act,body.idle #drft,body.paused #drft,body.shop #drft,body.mapopen #drft,body.idle #actc,body.paused #actc,body.shop #actc,body.mapopen #actc{display:none!important}
@media(max-height:500px){#act{width:76px;height:76px;font-size:21px}#drft{width:56px;height:56px;font-size:16px;right:calc(max(18px,env(safe-area-inset-right)) + 88px)}#actc{bottom:calc(max(22px,env(safe-area-inset-bottom)) + 88px)}body.driving #povb{bottom:calc(max(22px,env(safe-area-inset-bottom)) + 90px)!important}}`;document.head.append(s);
    el=document.createElement('button');el.id='act';el.type='button';el.textContent='Hit';
    dr=document.createElement('button');dr.id='drft';dr.type='button';dr.textContent='Drift';
    ce=document.createElement('div');ce.id='actc';document.body.append(ce,dr,el);
    const grab=(b,on,off)=>{let id=null;b.addEventListener('pointerdown',e=>{if(id!==null)return;id=e.pointerId;e.preventDefault();e.stopPropagation();try{b.setPointerCapture(id)}catch(_){}b.classList.add('on');on()});
      for(const t of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(t,e=>{if(e.pointerId!==id)return;id=null;e.stopPropagation();b.classList.remove('on');off()});
      b.addEventListener('contextmenu',e=>e.preventDefault())};
    grab(el,()=>press('b'),()=>release('b'));
    grab(dr,()=>{walk.keys.Space=true},()=>{walk.keys.Space=false})}
  // the word on the button: what a press does now
  const word=m=>{if(m==='land')return'Land';if(m==='fight'||!m)return'Hit';if(walk.drive||/^Get out/.test(askT))return'Out';
    const t=askT||'';return/^See /.test(t)?'Store':/^(Get|Step) off/.test(t)?'Off':/^Drive /.test(t)?'Drive':/^Board /.test(t)?'Board':t.split(' ')[0]||'Go'};
  const tick=()=>{requestAnimationFrame(tick);if(!walk.on)return;const m=what(),f=m==='fight'&&!!askT;
    if(f!==inF){inF=f;document.body.classList.toggle('infight',f)}if(!el)return;
    const w=word(m);if(w!==lab){lab=w;el.textContent=w}el.classList.toggle('off',!m);
    const c=m==='board'&&!walk.drive&&askT&&!/^Get out/.test(askT)?askT:'';if(c!==cap){cap=c;ce.textContent=c;ce.classList.toggle('on',!!c)}};
  requestAnimationFrame(tick);
  {const s=document.createElement('style');s.textContent='body.infight #ask{display:none!important}';document.head.append(s)}
  return{down:press,up:release,cancel,what,thr,str}})();
self.ACT=ACT;
