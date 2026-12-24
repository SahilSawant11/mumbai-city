// ---- city sound (blender/real_amb.js, added by blender/patch_amb.py, run last by md.sh). Everything is made on the spot with Web Audio,
// so there are no sound files to download and nothing to license. Each layer follows where you are and the game clock:
//  - the sea: a wash that grows as you walk up to the wall and with the evening breeze, rising and falling with the swell, and every
//    spray burst on the tetrapods (blender/patch_waves.py) is heard where it happens; a rough evening slaps the wall
//  - traffic: a low city rumble that follows the hour's traffic share (LIFE.c), tyre noise from the cars actually near you, panned to them,
//    and horns from those cars (rickshaw beeps, car double toots, the odd bus), thinning out late at night
//  - the local train: when one of the game's trains runs on the line inland you hear its rumble and the wheels clacking over the rail
//    joints at its real speed, and a horn when it pulls out of a station
//  - crows: caws in the morning and a racket around sunset before they roost, quiet at night
//  - the crowd: soft chatter along the promenade, as busy as the hour's crowd
// It starts on the first tap, click or key (browsers allow no sound before that), plays through the pause menu's Sound switch (which mutes
// every game sound), has its own City sound slider in the pause menu (remembered on this device), drops well under proximity voice while
// anyone near you is talking, is softer in the pause menu, fades out as you fly high or zoom out, and stops while the tab is hidden.
const AMB=(()=>{const LT=typeof LITE!=='undefined'&&LITE,R=Math.random,cl=(v,a,b)=>v<a?a:v>b?b:v;
  const N={horn:0,caw:0,clack:0,splash:0,train:0};let x=null,bus=null,vol=.28,fade=0,ok=true,muted=false,chk=0,acc=0,NW=null,NP=null,NB=null,sea=null,surf=null,hum=null,roar=null,rail=null,voices=[],chat=null,lastSp=0,ph=0;
  try{const v=localStorage.getItem('mdAmb2');if(v!==null&&v!=='')vol=cl(+v||0,0,1)}catch(_){}
  const crv=(A,h)=>{let i=1;while(i<A.length-1&&A[i][0]<h)i++;const[a0,v0]=A[i-1],[a1,v1]=A[i];return v0+(v1-v0)*cl((h-a0)/(a1-a0||1),0,1)};
  // how much the crows call at each hour: up at dawn, quieter at midday, loudest just before they roost at sunset, silent at night
  const CROW=[[0,0],[5.8,0],[6.4,.35],[7.5,.55],[9.5,.22],[16,.22],[17.3,.6],[18.2,1],[18.8,.45],[19.4,0],[24,0]];
  const hour=()=>{try{return hourNow()}catch(_){return 18}};
  // ---- building blocks
  const buf=(sec,f)=>{const b=x.createBuffer(1,x.sampleRate*sec|0,x.sampleRate);f(b.getChannelData(0));return b};
  const pan=()=>x.createStereoPanner?x.createStereoPanner():null;
  const out=(node,p)=>{if(p){node.connect(p);p.connect(bus)}else node.connect(bus)};
  const loop=(b,type,fq,q)=>{const s=x.createBufferSource(),f=x.createBiquadFilter(),g=x.createGain(),p=pan();s.buffer=b;s.loop=true;f.type=type;f.frequency.value=fq;if(q)f.Q.value=q;
    g.gain.value=0;s.connect(f);f.connect(g);out(g,p);s.start(0,R()*b.duration*.9);return{s,f,g,p}};
  const to=(a,v,k=.3)=>{try{a.setTargetAtTime(v,x.currentTime,k)}catch(_){}};
  // where you hear from: the hero on foot, the camera otherwise (driving, the title screen's live view)
  const ear=()=>walk.on?hero.position:cam.position;
  // -1 left .. 1 right, from the camera's right-hand direction; never fully to one side
  const side=(dx,dz)=>{const e=cam.matrixWorld.elements,d=Math.hypot(dx,dz)||1;return cl((dx*e[0]+dz*e[2])/d,-1,1)*.8};
  const dull=d=>500+9000*Math.exp(-d/180);
  // a one-off noise burst (splash, wheel clack), lowpassed by distance
  const hit=(b,t,o)=>{const s=x.createBufferSource(),f=x.createBiquadFilter(),l=x.createBiquadFilter(),g=x.createGain(),p=pan();s.buffer=b;f.type=o.type||'bandpass';
    f.frequency.setValueAtTime(o.f0,t);if(o.f1)f.frequency.exponentialRampToValueAtTime(o.f1,t+o.len);f.Q.value=o.q||.8;l.type='lowpass';l.frequency.value=o.lp||20000;
    g.gain.setValueAtTime(1e-4,t);g.gain.linearRampToValueAtTime(o.v,t+(o.at||.01));g.gain.exponentialRampToValueAtTime(1e-4,t+o.len);
    s.connect(f);f.connect(l);l.connect(g);if(p)p.pan.value=o.pan||0;out(g,p);s.start(t,R()*(b.duration-o.len-.1));s.stop(t+o.len+.05)};
  // ---- start: on the first gesture make the context, the noise and the steady layers
  const start=()=>{if(x||!ok)return;try{
      x=new(window.AudioContext||window.webkitAudioContext)();bus=x.createGain();bus.gain.value=0;
      const cmp=x.createDynamicsCompressor();cmp.threshold.value=-18;cmp.ratio.value=3;bus.connect(cmp);cmp.connect(x.destination);
      const sec=LT?2.5:4;
      NW=buf(sec,d=>{for(let i=0;i<d.length;i++)d[i]=R()*2-1});
      NP=buf(sec,d=>{let b0=0,b1=0,b2=0,b3=0,b4=0,b5=0,b6=0;for(let i=0;i<d.length;i++){const w=R()*2-1;b0=.99886*b0+w*.0555179;b1=.99332*b1+w*.0750759;b2=.969*b2+w*.153852;
        b3=.8665*b3+w*.3104856;b4=.55*b4+w*.5329522;b5=-.7616*b5-w*.016898;d[i]=(b0+b1+b2+b3+b4+b5+b6+w*.5362)*.11;b6=w*.115926}});
      NB=buf(sec,d=>{let l=0;for(let i=0;i<d.length;i++){l=(l+.02*(R()*2-1))/1.02;d[i]=l*3.5}});
      sea=loop(NB,'lowpass',500,.4);surf=loop(NW,'highpass',1800,.3);hum=loop(NB,'lowpass',160,.5);roar=loop(NP,'bandpass',700,.6);rail=loop(NB,'lowpass',220,.7);
      chat=x.createGain();chat.gain.value=0;const cl2=x.createBiquadFilter();cl2.type='lowpass';cl2.frequency.value=1900;chat.connect(cl2);cl2.connect(bus);
      // each voice is noise through fixed vowel filters (two formants each); a syllable fades one vowel up and the rest down. Nothing
      // moves a filter's frequency, which keeps the filters steady
      const VW=[[750,1250],[450,1900],[500,900],[320,2300]];
      for(let i=0;i<(LT?2:4);i++){const s=x.createBufferSource(),k=.88+R()*.32,P=[];s.buffer=NP;s.loop=true;
        for(const j of[0,1,2,3].sort(()=>R()-.5).slice(0,3)){const g=x.createGain();g.gain.value=0;for(const[n,fq]of VW[j].entries()){const f=x.createBiquadFilter();f.type='bandpass';f.frequency.value=fq*k;f.Q.value=n?4:3;s.connect(f);f.connect(g)}g.connect(chat);P.push(g)}
        s.start(0,R()*NP.duration*.9);voices.push({P,n:0})}
    }catch(_){ok=false;x=null;return}
    if(x.state==='suspended')x.resume()};
  ['pointerdown','keydown','touchend'].forEach(e=>addEventListener(e,()=>{start();if(x&&x.state==='suspended'&&!muted&&!document.hidden)x.resume()},{capture:true,passive:true}));
  document.addEventListener('visibilitychange',()=>{if(!x)return;if(document.hidden)x.suspend();else if(!muted)x.resume()});
  // ---- one-off sounds
  const splash=(sx,sz,pw,kind)=>{if(!x||muted||x.state!=='running')return;const t=x.currentTime;if(t-lastSp<.09)return;const c=ear(),dx=sx-c.x,dz=sz-c.z,d=Math.hypot(dx,dz);if(d>90)return;lastSp=t;N.splash++;
    const v=cl(pw,.2,1.3)*.2/(1+d*d/220),pn=side(dx,dz);
    hit(NW,t,{f0:kind?1800:2600,f1:kind?420:700,q:.7,v,at:.03,len:kind?1.1:.8+R()*.4,pan:pn,lp:dull(d)});
    if(kind||pw>1)hit(NB,t,{type:'lowpass',f0:200,q:.5,v:v*1.6,at:.015,len:.45,pan:pn})};
  const horn=(d,pn)=>{N.horn++;const t=x.currentTime+.02,g=x.createGain(),f=x.createBiquadFilter(),p=pan(),v=.11*cl(14/(14+d),0,1);f.type='lowpass';f.frequency.value=Math.min(1400,dull(d)*.3+450);
    const k=R();let hz,w='square';if(k<.4)hz=[700+R()*260];else if(k<.85){const a=360+R()*150;hz=[a,a*1.26]}else{const a=210+R()*60;hz=[a,a*1.19];w='sawtooth'}
    const q=R(),B=q<.45?[[0,.16+R()*.28]]:q<.75?[[0,.12],[.2,.14]]:q<.9?[[0,.55+R()*.5]]:[[0,.09],[.15,.09],[.3,.2]];g.gain.setValueAtTime(0,t);
    for(const[s,l]of B){g.gain.setValueAtTime(0,t+s);g.gain.linearRampToValueAtTime(v,t+s+.03);g.gain.setValueAtTime(v,t+s+l);g.gain.linearRampToValueAtTime(0,t+s+l+.06)}
    const end=t+B[B.length-1][0]+B[B.length-1][1]+.08,dt=1+(R()-.5)*.02;for(const h of hz){const o=x.createOscillator();o.type=w;o.frequency.value=h*dt;o.connect(f);o.start(t);o.stop(end)}
    f.connect(g);if(p)p.pan.value=pn;out(g,p)};
  const trainHorn=(d,pn)=>{N.train++;const t=x.currentTime+.02,g=x.createGain(),f=x.createBiquadFilter(),p=pan(),v=.09*cl(60/(60+d),0,1),len=1.1+R()*.5;f.type='lowpass';f.frequency.value=Math.min(1100,dull(d)*.25+380);
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.12);g.gain.setValueAtTime(v,t+len);g.gain.linearRampToValueAtTime(0,t+len+.25);
    for(const h of[311,370]){const o=x.createOscillator();o.type='sawtooth';o.frequency.value=h;o.connect(f);o.start(t);o.stop(t+len+.3)}f.connect(g);if(p)p.pan.value=pn;out(g,p)};
  const caw=(d,pn)=>{N.caw++;const n=1+(R()*3|0),v=.08*cl(10/(10+d),0,1),base=560+R()*170,lp=dull(d);
    for(let i=0;i<n;i++){const t=x.currentTime+.02+i*(.3+R()*.14),len=.17+R()*.12,o=x.createOscillator(),f1=x.createBiquadFilter(),f2=x.createBiquadFilter(),l=x.createBiquadFilter(),g=x.createGain(),p=pan();
      o.type='sawtooth';o.frequency.setValueAtTime(base*1.08,t);o.frequency.linearRampToValueAtTime(base,t+len*.3);o.frequency.exponentialRampToValueAtTime(base*.7,t+len);
      f1.type='bandpass';f1.frequency.value=1250;f1.Q.value=3;f2.type='bandpass';f2.frequency.value=2500;f2.Q.value=4;l.type='lowpass';l.frequency.value=lp;
      g.gain.setValueAtTime(1e-4,t);g.gain.linearRampToValueAtTime(v,t+.02);g.gain.setValueAtTime(v*.8,t+len*.6);g.gain.exponentialRampToValueAtTime(1e-4,t+len);
      o.connect(f1);o.connect(f2);f1.connect(l);f2.connect(l);l.connect(g);if(p)p.pan.value=pn;out(g,p);o.start(t);o.stop(t+len+.02);
      hit(NW,t,{f0:1800,q:1.5,v:v*.35,at:.01,len,pan:pn,lp})}};
  // ---- the pause menu: a City sound slider under the buttons
  const ui=()=>{const s=document.getElementById('snd');if(!s||document.getElementById('ambv'))return;const box=s.closest('.tiles')||s,d=document.createElement('div');d.id='ambv';
    d.innerHTML='<span>City sound</span><input id="ambr" type="range" min="0" max="100" step="1" aria-label="City sound volume">';box.after(d);const r=d.querySelector('input');r.value=Math.round(vol*100);
    r.addEventListener('input',()=>{vol=r.value/100;try{localStorage.setItem('mdAmb2',String(vol))}catch(_){}start()});
    const st=document.createElement('style');st.textContent='#ambv{display:flex;align-items:center;justify-content:flex-end;gap:12px;margin-top:10px;width:min(300px,70vw);font:600 18px/1 var(--fh,sans-serif);letter-spacing:.06em;text-transform:uppercase;color:inherit;opacity:.85}#ambv input{flex:1;accent-color:var(--yel,#ff8c2b);min-height:30px}';document.head.append(st)};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ui);else setTimeout(ui,0);
  // ---- every frame: crowd syllables; ten times a second: where everything is
  const H=new Map();
  const tick=dt=>{if(!x)return;
    // the pause menu's Sound switch: while it is off, the context sleeps (no work at all)
    if(++chk%30===1){const s=document.getElementById('snd'),m=!!s&&s.getAttribute('aria-pressed')==='true';if(m!==muted){muted=m;if(m)x.suspend();else if(!document.hidden)x.resume()}}
    if(muted||x.state!=='running')return;const t=x.currentTime;
    for(const v of voices)if(t>=v.n){v.n=t+.08+R()*.17;const a=R()<.22?0:.25+.75*R(),j=R()*v.P.length|0;v.P.forEach((g,i)=>g.gain.linearRampToValueAtTime(i===j?a:0,t+.035))}
    acc+=dt;if(acc<.1)return;const st=acc;acc=0;
    const c=ear(),air=cl(1-(cam.position.y-80)/260,0,1),gnd=cl(1-(cam.position.y-25)/90,0,1),h=hour(),LF=typeof LIFE!=='undefined'?LIFE:{p:1,w:1,c:1};
    // master: fade in, the slider, voice chat, the pause menu, height
    let duck=1;try{if(VOICE&&VOICE.on)duck=VOICE.talking?.32:.72}catch(_){}
    fade=Math.min(1,fade+st/4);to(bus.gain,vol*fade*duck*(walk.pause?.5:1)*(.15+.85*air),.25);
    // the sea
    const WL=MOVES.wall||[];let b=1e18,bx=0,bz=0;for(let i=0;i<WL.length;i++){const p=WL[i],e=(p.x-c.x)**2+(p.z-c.z)**2;if(e<b){b=e;bx=p.x;bz=p.z}}
    if(WL.length){const d=Math.sqrt(b),Z=U.uWnd.value.z,sw=.5+.5*Math.sin(t*.8+Math.sin(t*.17)*2.2),near=1/(1+(d/32)**2),mid=1/(1+d/220),pn=side(bx-c.x,bz-c.z)*cl(d/25,0,1);
      to(sea.g.gain,(.05*mid+.5*near)*(.45+.55*Z)*(.55+.45*sw*sw),.35);to(sea.f.frequency,300+500*near+700*sw*near*Z,.4);to(surf.g.gain,.06*near*near*(.3+.7*Z)*sw,.3);
      if(sea.p)to(sea.p.pan,pn,.4);if(surf.p)to(surf.p.pan,pn,.4)}
    // traffic: the city's hum, tyres of the cars near you, horns
    const NR=typeof carPts!=='undefined'&&carPts&&carPts.userData.NR||[];let w=0,sx=0,sz=0,n=0;
    for(const k of NR){if(k.gone)continue;const dx=k.x-c.x,dz=k.z-c.z,d=Math.hypot(dx,dz)||1;if(d>280)continue;const sp=Math.abs(k.v||0)*(k.g==null?1:k.g),q=(.2+Math.min(1,sp/12))/(1+(d/20)**2);w+=q;sx+=dx/d*q;sz+=dz/d*q;n+=1/(1+d/70)}
    to(hum.g.gain,(.04+.16*LF.c)*gnd,.6);to(roar.g.gain,Math.min(.32,w*.38)*gnd,.25);to(roar.f.frequency,500+Math.min(900,w*900),.3);if(roar.p&&w>0)to(roar.p.pan,side(sx,sz),.3);
    const hr=Math.min(.25,(.015+.04*n)*(.15+LF.c))*gnd;if(R()<hr*st){let k=null;for(let i=0;i<6&&!k;i++){const q=NR[R()*NR.length|0];if(q&&!q.gone){const d=Math.hypot(q.x-c.x,q.z-c.z);if(d>12&&d<300)k=q}}
      if(k)horn(Math.hypot(k.x-c.x,k.z-c.z),side(k.x-c.x,k.z-c.z));else if(LF.c>.3)horn(320+R()*350,(R()-.5)*1.4)}
    // the local train: the nearest coach of any train on the line
    const T=self.TRN;let td=1e9,tv=0,tx=0,tz=0;if(T)T.lines.forEach((L,li)=>L.R.forEach((q,r)=>{for(let k=0;k<T.N;k+=2){const o=T.coach(li,r,k),e=Math.hypot(o.x-c.x,o.z-c.z);if(e<td){td=e;tv=Math.abs(q.v||0);tx=o.x-c.x;tz=o.z-c.z}}
      const id=li+','+r,mv=Math.abs(q.v||0)>.6,was=H.get(id);H.set(id,mv);if(mv&&was===false&&R()<.8){const o=T.coach(li,r,0),d=Math.hypot(o.x-c.x,o.z-c.z);if(d<1100)trainHorn(d,side(o.x-c.x,o.z-c.z))}}));
    const tk=cl(tv/20,0,1),tn=1/(1+(td/110)**2);to(rail.g.gain,(.02+.5*tk)*tn*gnd,.4);to(rail.f.frequency,140+200*tk+400*tn*tk,.4);if(rail.p)to(rail.p.pan,side(tx,tz),.4);
    if(tv>1&&td<450){ph+=tv*st/13;if(ph>=1){ph-=Math.floor(ph);N.clack++;const v=.07*tk*tn*gnd+.003,pn=side(tx,tz),lp=dull(td);hit(NW,t,{f0:1400,q:2,v,at:.003,len:.07,pan:pn,lp});hit(NW,t+.06+.4/tv,{f0:1200,q:2,v:v*.8,at:.003,len:.07,pan:pn,lp})}}
    // crows: around you, more by the sea wall where they perch
    const cr=crv(CROW,h)*(.35+.65*(WL.length?1/(1+Math.sqrt(b)/60):.3))*gnd;if(R()<cr*.55*st)caw(12+R()*110,(R()-.5)*1.6);
    // the crowd: along the promenade with the hour's walkers, a little on any pavement
    const prom=WL.length?1/(1+((Math.sqrt(b)-6)/28)**2):0;to(chat.gain,Math.min(.5,(.55*LF.p*prom+.12*LF.w)*gnd),.5)};
  // for testing: how loud each layer is set and how many one-off sounds have played
  const dbg=()=>x?{state:x.state,muted,bus:+bus.gain.value.toFixed(3),sea:+sea.g.gain.value.toFixed(3),surf:+surf.g.gain.value.toFixed(3),hum:+hum.g.gain.value.toFixed(3),roar:+roar.g.gain.value.toFixed(3),
    rail:+rail.g.gain.value.toFixed(3),chat:+chat.gain.value.toFixed(3),...N}:null;
  return{tick,splash,start,dbg,get vol(){return vol}}})();self.AMB=AMB;
