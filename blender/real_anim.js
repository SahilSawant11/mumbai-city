// ---- motion-captured hero clips (blender/real_anim.js, added to marine-drive.html by blender/patch_anim.py, clips from blender/real_mocap.py)
// Ground: Idle, Walk, Run (a jog) and Sprint are blended by speed. Each clip has its natural speed, and all three cycles start on
// the same foot and play at one shared stride rate, so they stay in step while blending and the feet don't slide.
// Turning leans the body into the turn. Moves: the jab, cross, hook, kick and the guard between punches are clips, timed to the
// moves in blender/real_moves.js; benches and the sea wall use sitting down, seated and standing up clips. Hugs, sitting on the
// ground and being hit still use the poses made in code. Other players play the same clips from the same packet fields.
const ANIM=(()=>{
  // natural speed (m/s), cycle length (s) and stride per cycle (m) of the walk, jog and sprint, as blender/real_mocap.py printed them
  const V={Walk:1.496,Run:3.281,Sprint:6.23},D={Walk:1.0667,Run:.7667,Sprint:.6},L={Walk:1.596,Run:2.515,Sprint:3.738},GO=['Walk','Run','Sprint'];
  const ground=(T,hs)=>{const m=Math.min(1,hs/.9);T.Idle=1-m;
    if(hs<=V.Run){const k=Math.max(0,Math.min(1,(hs-V.Walk)/(V.Run-V.Walk)));T.Walk=m*(1-k);T.Run=m*k}
    else{const k=Math.min(1,(hs-V.Run)/(V.Sprint-V.Run));T.Run=1-k;T.Sprint=k}};
  // one stride rate for all three: cycles per second from the speed and the blended stride
  const rate=(A,hs)=>{let w=0,l=0;for(const k of GO)if(A[k]){const x=A[k].getEffectiveWeight();w+=x;l+=x*L[k]}const f=Math.max(hs,.5)/(w>.01?l/w:L.Walk);for(const k of GO)if(A[k])A[k].timeScale=f*D[k]};
  // lean into turns on foot (walk.dy is how far the heading still has to turn), added on top of the flight bank
  let lv=0;const lean=(hs,dt)=>{const g=walk.onG&&!walk.fly?-Math.max(-.14,Math.min(.14,(walk.dy||0)*.35*Math.min(1,hs/5))):0;lv+=(g-lv)*Math.min(1,dt*6);return lv};
  // the packet: clip weights as fractions (byte 24+), the jog and sprint share the Run byte, the sprint share rides in byte 1
  const pack=(dv,CL,sw)=>{const A=HA.a,g=k=>A[k]?Math.max(0,Math.min(1,A[k].getEffectiveWeight())):0;CL.forEach((k,i)=>dv.setUint8(24+i,Math.round(g(k)*255)));
    const r=g('Run'),s=g('Sprint'),t=Math.min(1,r+s);dv.setUint8(26,Math.round(t*255));dv.setUint8(1,(sw?1:0)|(Math.round(t>.01?s/(r+s)*127:0)<<1))};
  const them=(a,c)=>{const r=a.acts.Run,s=a.acts.Sprint;if(!r||!s)return;const w=c.w[2]||0,sp=c.sp||0;r.setEffectiveWeight(w*(1-sp));s.setEffectiveWeight(w*sp);s.timeScale=(c.rs||1)/D.Run*D.Sprint};
  // ---- the moves: sample a clip and turn the bones toward it, after the mixer has posed them
  let C=null;const q=new THREE.Quaternion(),v=new THREE.Vector3();
  const init=()=>{C={};for(const c of HA.G.animations){const o={d:c.duration,b:{}};for(const tr of c.tracks){const i=tr.name.lastIndexOf('.'),n=tr.name.slice(0,i),p=tr.name.slice(i+1);(o.b[n]=o.b[n]||{})[p]=tr.createInterpolant()}C[c.name]=o}};
  const CLIP={1:'Jab',2:'Cross',11:'Hook',3:'Kick',10:'Guard'},SEAT={5:1,6:1},LEG={thighL:1,shinL:1,footL:1,thighR:1,shinR:1,footR:1};
  const NM=['hips','spine','chest','head','armL','foreL','handL','armR','foreR','handR','thighL','shinL','footL','thighR','shinR','footR'];
  const put=(sc,k,name,t,w,lw)=>{const c=C[name];if(!c)return false;const B=k.ab&&k.ab.sc===sc?k.ab:(k.ab={sc,b:NM.map(n=>sc.getObjectByName(n))});
    t=Math.max(0,Math.min(c.d,t));B.b.forEach((b,i)=>{const n=NM[i],x=c.b[n];if(!b||!x)return;const ww=LEG[n]?w*lw:w;if(ww<=.002)return;
      if(x.quaternion){q.fromArray(x.quaternion.evaluate(t));b.quaternion.slerp(q,ww)}if(x.position){v.fromArray(x.position.evaluate(t));b.position.lerp(v,w*lw)}});return true};
  // a move on one body: false if it has no clip (then the code poses are used). s keeps the seat's own state for this track
  const move=(sc,k,s,m,t,w,lw,dt)=>{if(!C){if(!HA.G)return false;init()}if(w<=.002&&!SEAT[m])return !!CLIP[m];
    if(CLIP[m]){const d=C[CLIP[m]]?C[CLIP[m]].d:1;return put(sc,k,CLIP[m],m===10?t%d:t,w,lw)}
    if(!SEAT[m]||!C.Sit)return false;
    // seats: sitting down while the move is new, then seated; once the weight starts to fall you are getting up
    if(s.m!==m||w<=.002&&s.w>.002||t<.5&&s.t>t+.05){s.m=m;s.seat=0;s.up=0;s.st=0;s.w=null}s.t=t;const up=s.w!=null&&w<s.w-1e-4&&(s.seat||t>.3);s.w=w;if(w<=.002)return true;
    if(up||s.up){s.up=1;return put(sc,k,'StandUp',(1-w)*C.StandUp.d,Math.min(1,w*6),1)}
    if(!s.seat&&t<C.SitDown.d)return put(sc,k,'SitDown',t,Math.min(1,w*3),1);
    s.seat=1;s.st=(s.st||0)+dt;return put(sc,k,'Sit',s.st%C.Sit.d,w,1)};
  // how far a move lowers the whole body: the clips carry their own crouch; on the sea wall the seat is the wall top
  const drop=(m,P)=>m===5||CLIP[m]?0:m===6?.5:P&&P.drop||0;
  return{ground,rate,lean,pack,them,move,drop}})();
