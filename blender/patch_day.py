# marine-drive.html: a real day and night. Run after patch_md.py (blender/md.sh does).
# The sun follows Mumbai's late-December path (up about 7:10 am in the east-south-east, high in the south at noon, down about 6 pm over the sea),
# and the old Afternoon..Night look (setT) is driven by the sun's height, with a softer dawn palette in the morning. Lamps, windows and the
# necklace already follow uNight. Clock: Fast (24 real minutes a day, read off the wall clock so everyone in a room shares the sky),
# Real Mumbai time, or Stopped. ?t=18.5 starts stopped at that hour. No new textures or passes: a few uniforms, and a shadow redraw when the
# sun has moved about half a degree (at night it doesn't move at all).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_day: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

R('<label>Afternoon <input id="tod" type="range" min="0" max="1" step="0.01" value="0" aria-label="Time of day"> Night</label>',
  '<label>Time <input id="tod" type="range" min="0" max="24" step="0.05" value="18" aria-label="Time of day"> <output id="clk">6:00 pm</output></label>')
R('<footer><label>Afternoon <input id="tod2" type="range" min="0" max="1" step="0.01" value="0" aria-label="Time of day"> Night</label>',
  '<footer><label>Time <input id="tod2" type="range" min="0" max="24" step="0.05" value="18" aria-label="Time of day"> <output id="clk2">6:00 pm</output></label>'
  '<label>Clock <select id="tspd"><option value="f">Fast day (24 min)</option><option value="r">Real Mumbai time</option><option value="s">Stopped</option></select></label>')
R('</style></head>','#tod,#tod2{width:150px;background:linear-gradient(90deg,#1d1c52 22%,#c2437c 28%,#f2a98c 31%,#9ec4e8 42%,#9ec4e8 66%,#ff9d4a 73%,#c2437c 76%,#1d1c52 82%)}\n'
  '#clk,#clk2{min-width:4.6em;font-variant-numeric:tabular-nums}select{font:inherit;min-height:44px;padding:0 10px;border-radius:9px;border:2px solid var(--ink);background:#fff;color:var(--ink)}\n</style></head>')

R("""['#tod','#tod2'].forEach(q=>$(q).addEventListener('input',e=>{setT(+e.target.value);$('#tod').value=$('#tod2').value=e.target.value}));
setT(0);""","""// ---- A real day: Mumbai's late-December sun, the look picked from the sun's height (setT: 0 day, .5 sunset, 1 night), a softer dawn in the morning
const DAWN={zen:0x5d6f9e,hor:0xf2a98c,fog:0xb3a3b4,sun:0xffb27a,amb:0x7a7f9e,br:0xbdb3b8,rk:0x7d7470,hs:0x9aa2d8,hg:0x6f5a68,sl:0xffbf8a},DUSK0={...K.dusk};
const LA=18.97*Math.PI/180,DE=-23.4*Math.PI/180,NOON=12.58,H0=Math.acos(-Math.tan(LA)*Math.tan(DE))/.2618,EMIN=6*Math.PI/180;
const sunAt=(h,v)=>{const H=(h-NOON)*.2618,u=Math.sin(LA)*Math.sin(DE)+Math.cos(LA)*Math.cos(DE)*Math.cos(H);
  return v.set(-Math.cos(DE)*Math.sin(H),u,-(Math.cos(LA)*Math.sin(DE)-Math.sin(LA)*Math.cos(DE)*Math.cos(H)))};/* +x east, +z south */
const SRv=sunAt(NOON-H0,new THREE.Vector3()).setY(0).normalize(),SSv=sunAt(NOON+H0,new THREE.Vector3()).setY(0).normalize(),sv=new THREE.Vector3(),Lv=new THREE.Vector3(),lastL=new THREE.Vector3();
const TM={m:'f',off:0,h:18};try{Object.assign(TM,JSON.parse(localStorage.getItem('mdTime')||'{}'))}catch(_){}
{const q=location.search.match(/[?&]t=([\\d.]+)/);if(q){TM.m='s';TM.h=(+q[1])%24}}
const tSave=()=>{try{localStorage.setItem('mdTime',JSON.stringify(TM))}catch(_){}};
const hourNow=()=>TM.m==='r'?(Date.now()/36e5+5.5)%24:TM.m==='s'?TM.h:((Date.now()/6e4+TM.off)%24+24)%24;
const fmtH=h=>{const m=Math.floor(h*60)%1440,H=Math.floor(m/60);return((H+11)%12+1)+':'+String(m%60).padStart(2,'0')+(H<12?' am':' pm')};
let dayH=-1,dayM=-1,dayUI=0,dragT=0;
const dayTick=force=>{const h=hourNow();if(!force&&Math.abs(h-dayH)<.01)return;dayH=h;
  sunAt(h,sv);const a=Math.asin(sv.y)*180/Math.PI,ss=x=>x*x*(3-2*x),t=a>=22?0:a>=2?.5*ss((22-a)/20):a>=-10?.5+.5*ss((2-a)/12):1;
  const m=h<NOON?1:0;if(m!==dayM){dayM=m;for(const k in DUSK0)K.dusk[k]=m?tmp.set(DUSK0[k]).lerp(C3().set(DAWN[k]),.85).getHex():DUSK0[k]}
  const e=Math.asin(sv.y);if(e<EMIN){const hz=e>0?sv.setY(0).normalize():(m?SRv:SSv);Lv.set(hz.x*Math.cos(EMIN),Math.sin(EMIN),hz.z*Math.cos(EMIN))}else Lv.copy(sv);
  const mv=sunMoved;setT(t);if(force||Lv.angleTo(lastL)>.01){lastL.copy(Lv);U.uSun.value.copy(Lv);sunMoved=true}else{U.uSun.value.copy(lastL);sunMoved=mv}
  const nt=performance.now();if(force||nt-dayUI>1e3){dayUI=nt;const f=fmtH(h);$('#clk').value=$('#clk2').value=f;if(nt>dragT){$('#tod').value=$('#tod2').value=h.toFixed(2)}}};
['#tod','#tod2'].forEach(q=>$(q).addEventListener('input',e=>{const h=+e.target.value%24;dragT=performance.now()+1500;
  if(TM.m==='s')TM.h=h;else{TM.m='f';TM.off=h-(Date.now()/6e4)%24}$('#tspd').value=TM.m;$('#tod').value=$('#tod2').value=e.target.value;tSave();dayTick(true)}));
$('#tspd').value=TM.m;$('#tspd').addEventListener('change',e=>{const h=hourNow();TM.m=e.target.value;if(TM.m==='f')TM.off=0;if(TM.m==='s')TM.h=h;tSave();dayTick(true)});
dayTick(true);""")
R("U.uT.value+=dt;moveCars(dt);","U.uT.value+=dt;dayTick();moveCars(dt);")
open(P,'w').write(s); print('patch_day ok',len(s))
