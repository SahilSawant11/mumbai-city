// ---- moves (blender/real_moves.js, added to marine-drive.html by blender/patch_moves.py): punch, kick, sit and hug.
// Keys R punch (left and right in turn), T kick, X sit or stand, H hug; on phones the four buttons sit by Jump and Fly.
// Punches and kicks turn you to the nearest person in front (anyone near you on a phone) and step you in if they're just out
// of reach. They land on other players and on the crowd: the promenade people stagger back, then turn and tell you off, and
// pavement walkers stop and lean back.
// Sit takes the nearest bench or the Marine Drive sea wall within about 2 m (on the wall you face the sea, legs over the
// edge), otherwise the ground. Hug: press H near another player and open your arms; when they press H too you both step in.
// A punch or kick that lands makes the other player stagger back (no health, no knockouts; players you blocked can't push you).
// The hero model has no clips for these, so the poses are made here, on top of whatever the clips are doing: each limb is
// turned to point a given way in the body's frame (x the character's left, y up, z forward), the spine and head get small
// turns, and sitting lowers the whole body. The same code poses your hero and the other players (blender/real_net.js).
// In multiplayer the move rides in spare bytes of the 48-byte packet (2 move, 3 time, 33 weight, 34 who, 35 hit count),
// which the room server already passes on unchanged.
const MOVES=(()=>{
  const C={punchL:1,punchR:2,kick:3,sitG:4,sitB:5,sitW:6,want:7,hug:8,hit:9,guard:10};
  // length, fade in, fade out (seconds); what follows a punch is the guard
  const T={1:[.42,.05,0],2:[.42,.05,0],3:[.72,.08,.14],4:[1e9,.35,.3],5:[1e9,.35,.3],6:[1e9,.35,.3],7:[5,.25,.3],8:[3.2,.3,.35],9:[.55,.04,.25],10:[.75,.01,.3]};
  const SIT=m=>m>=4&&m<=6,HOLD=m=>SIT(m)||m===8;
  // ---- poses: limb directions (body frame) and turns [x pitch forward, y turn left, z]; drop lowers the body (m)
  const mir=d=>[-d[0],d[1],d[2]];
  const P2=(a,f,o)=>Object.assign({armL:a[0],foreL:a[1],armR:mir(a[2]||a[0]),foreR:mir(a[3]||a[1])},o||{});
  const GUARD={armL:[.3,-.7,.4],foreL:[-.3,.75,.6],armR:[-.3,-.7,.4],foreR:[.3,.75,.6],head:[.05,0,0]};
  const pun=s=>{const k=s>0?['armL','foreL']:['armR','foreR'];return Object.assign({},GUARD,{[k[0]]:[-.12*s,.1,1],[k[1]]:[-.06*s,.1,1],chest:[.05,-.5*s,0],hips:[0,-.15*s,0],head:[0,.35*s,0]})};
  const PUN={1:pun(1),2:pun(-1)};
  const KARMS={armL:[.6,-.55,.25],foreL:[.45,-.15,.8],armR:[-.55,-.55,-.4],foreR:[-.3,-.65,-.2]};
  const K0=Object.assign({thighR:[-.04,-1,0],shinR:[0,-1,0],spine:[0,0,0]},KARMS),
    K1=Object.assign({thighR:[-.05,-.05,1],shinR:[0,-1,.15],spine:[-.15,0,0]},KARMS),
    K2=Object.assign({thighR:[-.03,.3,1],shinR:[0,.4,1],spine:[-.3,0,0]},KARMS);
  const HIT=P2([[.7,-.25,.45],[.5,.55,.35]],null,{spine:[-.35,0,0],head:[-.3,0,0]});
  const WANT=P2([[.85,.25,.45],[.55,.45,.7]],null,{head:[-.08,0,0]});
  const HUG={armL:[.45,.12,.88],foreL:[-.85,.1,.5],armR:[-.45,-.12,.88],foreR:[.85,-.05,.5],spine:[.12,0,0],head:[0,.45,0]};
  const SITG=Object.assign(P2([[.06,-.5,.75],[0,-.55,.8]]),{thighL:[.16,.45,1],shinL:[0,-.75,.6],thighR:[-.16,.45,1],shinR:[0,-.75,.6],spine:[.1,0,0],drop:.75});
  const SITB=Object.assign(P2([[.12,-.85,.35],[0,-.3,1]]),{thighL:[.1,.03,1],shinL:[0,-1,.08],thighR:[-.1,.03,1],shinR:[0,-1,.08],drop:.43});
  const SITW=Object.assign(P2([[.45,-.85,-.15],[.1,-1,.05]]),{thighL:[.1,-.12,1],thighR:[-.1,-.12,1],drop:.85});
  const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x),lerp=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
  // blend two poses; a turn or drop missing from one counts as none, a limb missing from one keeps the other's way
  const TURNS={hips:1,spine:1,chest:1,head:1},Z3=[0,0,0];
  const mixP=(A,B,k)=>{k=ease(k);const o={};for(const n of new Set([...Object.keys(A),...Object.keys(B)])){const a=A[n],b=B[n];
    o[n]=n==='drop'?(a||0)+((b||0)-(a||0))*k:a&&b?lerp(a,b,k):TURNS[n]?lerp(a||Z3,b||Z3,k):a||b}return o};
  const pose=(m,t)=>{
    if(m===1||m===2)return t<.1?mixP(GUARD,PUN[m],t/.1):t<.18?PUN[m]:mixP(PUN[m],GUARD,(t-.18)/.24);
    if(m===3)return t<.18?mixP(K0,K1,t/.18):t<.32?mixP(K1,K2,(t-.18)/.14):t<.48?mixP(K2,K1,(t-.32)/.16):mixP(K1,K0,(t-.48)/.24);
    if(m===6){const a=Math.sin(t*2.5)*.18;return Object.assign({shinL:[0,-1,-.1+a],shinR:[0,-1,-.1-a]},SITW)}
    return{4:SITG,5:SITB,7:WANT,8:HUG,9:HIT,10:GUARD}[m]||null};
  // ---- turning the bones (after the clips have posed them)
  const Y=new THREE.Vector3(0,1,0),qf=new THREE.Quaternion(),q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),v1=new THREE.Vector3(),v2=new THREE.Vector3(),e1=new THREE.Euler();
  const LIMBS=['armL','foreL','armR','foreR','thighL','shinL','thighR','shinR'],NAMES=['hips','spine','chest','head',...LIMBS];
  const bones=sc=>{const B={};NAMES.forEach(n=>{B[n]=sc.getObjectByName(n)});return B.hips&&B.armL&&B.thighL?B:null};
  const turn=(B,P,w)=>{if(!P||w<=.002)return;const W=Math.min(1,w);
    for(const k of['hips','spine','chest','head'])if(P[k]&&B[k]){e1.set(P[k][0]*W,P[k][1]*W,P[k][2]*W);B[k].quaternion.multiply(q1.setFromEuler(e1))}
    B.hips.parent.getWorldQuaternion(qf);
    for(const k of LIMBS){const d=P[k],b=B[k];if(!d||!b)continue;b.parent.getWorldQuaternion(q2).invert();
      v1.fromArray(d).normalize().applyQuaternion(qf).applyQuaternion(q2);v2.copy(Y).applyQuaternion(b.quaternion);
      q1.setFromUnitVectors(v2,v1).multiply(b.quaternion);b.quaternion.slerp(q1,W);b.updateMatrixWorld(true)}};
  // one body's move: what it's doing now, plus the move it is fading out of
  const track=()=>({m:0,t:0,w:0,pm:0,pt:0,pw:0});
  const set=(k,m,t,w)=>{if(m!==k.m){if(k.m&&k.w>.02){k.pm=k.m;k.pt=k.t;k.pw=k.w}k.m=m}k.t=t;k.w=w};
  const show=(k,B,sc,dt)=>{if(k.pw>0){k.pw=Math.max(0,k.pw-dt*6);k.pt+=dt}
    const a=k.pw>0?pose(k.pm,k.pt):null,b=k.m?pose(k.m,k.t):null,drop=(a&&a.drop||0)*k.pw+(b&&b.drop||0)*k.w;
    sc.position.y=-1-Math.min(1.2,drop);if(B){turn(B,a,k.pw);turn(B,b,k.w)}};
  // ---- your own hero
  const S=Object.assign(track(),{len:0,fi:.1,fo:.1,tg:0,hs:0,hp:0,pin:null,from:null,yaw:0,lone:0,lost:0,asked:new Map()});
  let HB=null;
  const start=(m,o)=>{const[l,fi,fo]=T[m];if(m!==S.m&&S.m&&S.w>.02){S.pm=S.m;S.pt=S.t;S.pw=S.w}S.m=m;S.t=0;S.len=o&&o.len||l;S.fi=fi;S.fo=fo;if(!(m===1||m===2||m===10))S.w=0;S.hp=0;S.pin=o&&o.pin||null;S.tg=o&&o.tg||0;if(o&&o.yaw!=null)S.yaw=o.yaw};
  const stop=()=>{if(S.m&&S.len>S.t+S.fo)S.len=S.t+S.fo};
  const clear=()=>{S.m=S.pm=0;S.w=S.pw=0;S.pin=null;S.tg=0;if(HA.G)HA.G.scene.position.y=-1};
  const net=()=>typeof NET!=='undefined'&&NET?NET:null,pl=id=>{const n=net();return n&&id?n.players.get(id):null};
  const able=()=>walk.on&&!walk.pause&&!walk.fly&&!walk.swing&&!walk.ride&&!walk.boat;
  const fwd=()=>[Math.sin(walk.yaw),Math.cos(walk.yaw)];
  // other players near you: [p, distance, x, z] (blocked ones left out)
  const others=R=>{const n=net(),h=hero.position,L=[];if(!n||!n.id)return L;for(const p of n.players.values()){const c=p.cur;if(!c||!p.av||!p.av.root.visible||SOCIAL.blocked(p.id))continue;
    const dx=c.x-h.x,dz=c.z-h.z,d=Math.hypot(dx,dz);if(d<R&&Math.abs(c.y-h.y)<1.6)L.push([p,d,dx,dz])}return L.sort((a,b)=>a[1]-b[1])};
  // what a punch or kick can land on: other players (k 0), the promenade crowd (k 1, mdPeople) and pavement walkers (k 2, crowd)
  const targets=R=>{const h=hero.position,L=[];for(const[p,d,dx,dz]of others(R))L.push({k:0,p,d,dx,dz});
    if(typeof mdPeople!=='undefined'&&mdPeople&&mdPeople.G)for(const G of[mdPeople.G,mdPeople.ST])for(const g of G){if(g.gone)continue;const a0=g.A[0];if(Math.abs(a0.x-h.x)>R+5||Math.abs(a0.z-h.z)>R+5)continue;
      for(const a of g.A){const dx=a.x-h.x,dz=a.z-h.z,d=Math.hypot(dx,dz);if(d<R&&Math.abs(a.y-h.y)<1.6)L.push({k:1,a,d,dx,dz})}}
    if(typeof crowd!=='undefined'&&crowd&&crowd.Q)for(const a of crowd.Q){if(!(a.w>=0)||a.px==null)continue;const dx=a.px-h.x,dz=a.pz-h.z,d=Math.hypot(dx,dz);if(d<R&&Math.abs(a.py-h.y)<1.6)L.push({k:2,a,d,dx,dz})}
    return L.sort((a,b)=>a.d-b.d)};
  const TOUCH=matchMedia('(pointer:coarse)').matches;
  // turn to the nearest one in front (any side on a phone); step in when they're just out of reach. Returns it if within reach.
  const aim=(R,lunge)=>{const[fx,fz]=fwd();for(const t of targets(R+(TOUCH?1.3:.8))){if(t.d>.05&&!TOUCH&&(t.dx*fx+t.dz*fz)/t.d<.2)continue;
      if(t.d>.05){walk.yaw=Math.atan2(t.dx,t.dz);hero.rotation.y=walk.yaw}if(lunge&&t.d>R-.2){const k=Math.min(4.5,(t.d-R+.5)*4.5);walk.v.x+=t.dx/t.d*k;walk.v.z+=t.dz/t.d*k}return t.d<R+.25?t:null}return null};
  // a hit lands: the player sees it in your next packets (who, and the hit count going up); crowd people react here
  const strike=(t,kick)=>{const n=net(),d=t.d||1,dx=t.dx/d,dz=t.dz/d,pw=(x,y,z)=>{if(n&&n.pow)n.pow(x,y,z,kick)};
    if(t.k===0){S.tg=t.p.id;S.hs=(S.hs+1)&255;const c=t.p.cur;pw(c.x,c.y+1.9,c.z)}
    else if(t.k===1){const a=t.a;a.ow={t:0,dx,dz,f:kick?1.4:1};pw(a.x,a.y+1.7,a.z)}
    else{const a=t.a;a.hu=2;a.hy=Math.atan2(-dx,-dz);a.kx=dx*(kick?1.3:1);a.kz=dz*(kick?1.3:1);pw(a.px,a.py+1.7,a.pz)}};
  // a punch can follow a punch once it's on its way back, or the guard, a seat or open arms
  const punch=()=>{if(!able()||!walk.onG)return;if(S.m===1||S.m===2?S.t<.2:S.m===3||S.m===8||S.m===9&&S.t<.4)return;S.side=-(S.side||1);start(S.side>0?1:2);aim(1.25,true)};
  const kick=()=>{if(!able()||!walk.onG||S.m===3||S.m===9)return;start(3);aim(1.55,true)};
  // seats: the sea wall top (o from the wall line, + inland; the top runs 1.35 .. -1.15, sea face beyond) and benches
  let WL=null;
  const seat=()=>{const h=hero.position;let best=null,bd=2.3;
    if(WL)for(let i=0;i<WL.length-1;i++){const a=WL[i],b=WL[i+1];if(a.nx==null)continue;if(Math.abs(a.x-h.x)>30||Math.abs(a.z-h.z)>30)continue;
      const ex=b.x-a.x,ez=b.z-a.z,L2=ex*ex+ez*ez||1,t=Math.max(0,Math.min(1,((h.x-a.x)*ex+(h.z-a.z)*ez)/L2)),x=a.x+ex*t+a.nx*.85,z=a.z+ez*t+a.nz*.85,d=Math.hypot(x-h.x,z-h.z);
      if(d<bd&&h.y<1.9&&h.y>-.2){bd=d;best={m:6,x,y:1.30,z,yaw:Math.atan2(a.nx,a.nz)}}}
    for(const t of STALL.bench||[]){const fx=Math.sin(t.a),fz=Math.cos(t.a),sx=Math.cos(t.a),sz=-Math.sin(t.a);
      for(const u of[0,-.42,.42]){const x=t.x+sx*u,z=t.z+sz*u,d=Math.hypot(x-h.x,z-h.z);if(d>=bd)continue;
        if(others(30).some(([p])=>Math.hypot(p.cur.x-x,p.cur.z-z)<.4))continue;bd=d;best={m:5,x,y:gAt(t.x+fx*1.2,t.z+fz*1.2),z,yaw:t.a}}}
    return best};
  const sit=()=>{if(SIT(S.m)&&S.len>1e8){stop();return}if(!able()||!walk.onG)return;const s=seat(),h=hero.position;S.from=h.clone();
    if(s)start(s.m,{pin:new THREE.Vector3(s.x,s.y,s.z),yaw:s.yaw});else start(4,{pin:h.clone(),yaw:walk.yaw})};
  const hug=()=>{if(S.m===8||S.m===7){stop();return}if(!able()||!walk.onG)return;const n=net(),me=n&&n.id,L=others(3);
    const w=L.find(([p])=>p.cur.mv===7&&p.cur.tg===me)||L[0];if(SIT(S.m))stop();
    if(w){walk.yaw=Math.atan2(w[2],w[3]);start(7,{tg:w[0].id})}else start(7,{len:2.5})};
  const ACT={punch,kick,sit,hug};
  // a hit landed on you (seen in the attacker's packet): stagger away from them
  const hitMe=(dx,dz)=>{if(!walk.on||walk.fly||walk.ride||walk.boat)return;const d=Math.hypot(dx,dz)||1;if(walk.swing)walk.swing=null;
    start(9);walk.v.x+=dx/d*5;walk.v.z+=dz/d*5;walk.v.y=Math.max(walk.v.y,3.5);walk.onG=false;walk.yaw=Math.atan2(-dx,-dz)};
  // ---- each frame, from stepWalk: before the step, while reading the controls, after the position is set, after the clips
  const pre=dt=>{if(!HA.G)return;S.dt=dt;if(!WL&&MOVES.wall)WL=MOVES.wall;
    if(!able()){if(S.m||S.pw)clear();return}
    if(!S.m)return;S.t+=dt;const fade=Math.min(1,dt/Math.max(.01,S.fi));
    if(S.t>=S.len){if(S.m===1||S.m===2){start(10);S.w=1}else{S.m=0;S.w=0;S.pin=null;S.tg=0;return}}
    const out=S.fo>0?Math.max(0,Math.min(1,(S.len-S.t)/S.fo)):1;S.w=Math.min(out,S.w+fade);
    // the hug: once you both want it, step in; it ends when either of you lets go
    if(S.m===7&&S.tg){const p=pl(S.tg),c=p&&p.cur,n=net();if(!c||!n.id){stop();return}
      if((c.mv===7||c.mv===8)&&c.tg===n.id&&Math.hypot(c.x-hero.position.x,c.z-hero.position.z)<3.2)start(8,{tg:S.tg})}
    if(S.m===8&&S.len>S.t+S.fo){const p=pl(S.tg),c=p&&p.cur,n=net();const ok=c&&n&&n.id&&(c.mv===7||c.mv===8)&&c.tg===n.id;S.lost=ok?0:S.lost+dt;if(S.lost>.6||!c)stop();
      else{const h=hero.position,dx=h.x-c.x,dz=h.z-c.z,d=Math.hypot(dx,dz)||1,mx=(h.x+c.x)/2,mz=(h.z+c.z)/2;S.pin=new THREE.Vector3(mx+dx/d*.26,h.y,mz+dz/d*.26);S.yaw=Math.atan2(-dx,-dz)}}};
  // true while the controls shouldn't move you; moving or jumping gets you up from a seat or out of a hug
  const hold=(ix,iz,k)=>{if(!S.m)return false;const go=Math.abs(ix)+Math.abs(iz)>.2||k.Space;
    if(HOLD(S.m)&&go&&S.len>S.t+S.fo)stop();if(HOLD(S.m)||S.m===3){if(k.Space)walk.spPrev=true;return true}return S.m===9&&S.t<.3};
  const pin=(p,v)=>{if(!S.pin||!HOLD(S.m))return;const leaving=S.len<1e8&&S.t>S.len-S.fo,tgt=leaving&&SIT(S.m)&&S.from?S.from:S.pin,k=Math.min(1,(S.dt||.016)*10);
    p.lerp(tgt,k);v.set(0,0,0);walk.onG=true;if(!leaving)walk.yaw+=Math.atan2(Math.sin(S.yaw-walk.yaw),Math.cos(S.yaw-walk.yaw))*k;hero.rotation.y=walk.yaw};
  const me=dt=>{if(!HA.G)return;if(!HB)HB=bones(HA.G.scene);const up=HA.up;HA.up=0;
    // a landed punch or kick: who, counted so the other player sees each hit once
    if((S.m===1||S.m===2)&&!S.hp&&S.t>=.12||S.m===3&&!S.hp&&S.t>=.3){S.hp=1;const t=aim(S.m===3?1.55:1.25,false);if(t)strike(t,S.m===3)}
    // with the comic look the clips step on twos, so the poses do too
    S.acc=(S.acc||0)+dt;if(up||!COMIC){show(S,HB,HA.G.scene,S.acc);S.acc=0}};
  // ---- the packet
  const out=()=>({m:S.m,t:SIT(S.m)?S.t%2.513:Math.min(2.55,S.t),w:S.w,tg:S.tg,hs:S.hs});
  // a packet from another player: hug requests to you, and hits on you
  const got=(p,s)=>{const n=net(),id=n&&n.id;if(!id)return;
    if(s.mv===7&&s.tg===id&&!S.asked.get(p.id)){S.asked.set(p.id,1);if(!(S.m===7&&S.tg===p.id))toast(p.name+' wants a hug. '+(TOUCH?'Tap Hug.':'Press H.'))}
    else if(!(s.mv===7&&s.tg===id))S.asked.delete(p.id);
    if(p.hs==null){p.hs=s.hs;return}if(s.hs===p.hs)return;p.hs=s.hs;
    if(s.tg!==id||!(s.mv===1||s.mv===2||s.mv===3||s.mv===10)||SOCIAL.blocked(p.id))return;
    const h=hero.position,dx=h.x-s.x,dz=h.z-s.z;if(dx*dx+dz*dz>3.5*3.5||Math.abs(h.y-s.y)>2)return;hitMe(dx,dz);if(n.pow)n.pow(h.x,h.y+1.9,h.z,s.mv===3)};
  // another player's avatar: their move, from their packets
  const them=(a,c,dt)=>{if(!a.B)a.B=bones(a.sc)||0;const k=a.mv||(a.mv=track());set(k,c.mv||0,c.mt||0,c.mw||0);show(k,a.B||null,a.sc,dt)};
  // ---- keys and the phone buttons
  addEventListener('keydown',e=>{if(!walk.on||walk.pause||e.repeat||e.target.tagName==='INPUT'||e.target.tagName==='TEXTAREA'||e.metaKey||e.ctrlKey||e.altKey)return;
    const f={KeyR:punch,KeyT:kick,KeyX:sit,KeyH:hug}[e.code];if(f){e.preventDefault();f()}});
  const ui=()=>{const box=document.getElementById('mvs');if(!box)return;
    box.querySelectorAll('[data-mv]').forEach(x=>x.addEventListener('pointerdown',e=>{e.preventDefault();ACT[x.dataset.mv]()}))};
  if(document.readyState==='loading')addEventListener('DOMContentLoaded',ui);else setTimeout(ui,0);
  // how far the camera's aim comes down while you sit
  const low=()=>HA.G?Math.max(0,-1-HA.G.scene.position.y)*.6:0;
  return{C,pose,turn,bones,track,set,show,pre,hold,pin,me,out,got,them,low,act:ACT,wall:null,get state(){return S}}})();
