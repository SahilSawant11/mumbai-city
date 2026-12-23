// ---- moves (blender/real_moves.js, added to marine-drive.html by blender/patch_moves.py): punch, kick, sit and hug.
// Keys R punch (left and right in turn), T kick, X sit or stand, H hug; on phones the four buttons sit by Jump and Fly.
// Punches and kicks turn you to the nearest person in front (anyone near you on a phone) and step you in if they're just out
// of reach. They land on other players and on the crowd: the promenade people stagger back, then turn and tell you off, and
// pavement walkers stop and lean back.
// Sit takes the nearest bench or the Marine Drive sea wall within about 2 m (on the wall you face the sea, legs over the
// edge), otherwise the ground. Hug: press H near another player and open your arms; when they press H too you both step in.
// Health, GTA style: everyone has some. Jabs, crosses, hooks and kicks take different amounts (more from behind) and land
// differently: a jab makes them flinch, a cross rocks them back, a hook spins them, a kick doubles them over. Heavy hits on
// someone already hurt knock them down, and the lower their health the longer they stay down; at none they're knocked out
// (stars over the head for a while, a slow-motion moment), then get up groggy and limp off. A health bar shows over whoever
// you last hit. People nearby scatter, and some film it on their phones. You have health too: the crowd's punches and
// other players' hits take it, it comes back if you keep out of trouble, and at none you go down for a couple of seconds
// (other players see you fall; players you blocked can't hit you).
// The hero model has no clips for these, so the poses are made here, on top of whatever the clips are doing: each limb is
// turned to point a given way in the body's frame (x the character's left, y up, z forward), the spine and head get small
// turns, and sitting lowers the whole body. The same code poses your hero and the other players (blender/real_net.js).
// In multiplayer the move rides in spare bytes of the 48-byte packet (2 move, 3 time, 33 weight, 34 who, 35 hit count),
// which the room server already passes on unchanged.
const MOVES=(()=>{
  const C={punchL:1,punchR:2,kick:3,sitG:4,sitB:5,sitW:6,want:7,hug:8,hit:9,guard:10};
  // length, fade in, fade out (seconds); what follows a punch is the guard
  // parkour (driven by blender/real_parkour.js): 13 vault, 14 ledge climb, 15 and 16 wall run (wall on the left, on the right),
  // 17 landing roll, 18 hard landing, 19 a quick climb up onto something low
  const T={13:[.55,.04,.12],14:[.9,.05,.12],15:[5,.1,.18],16:[5,.1,.18],17:[.72,.04,0],18:[.38,.02,.16],19:[.5,.04,.12],12:[2.6,.08,.3],1:[.42,.05,0],2:[.42,.05,0],11:[.5,.05,0],3:[.72,.08,.14],4:[1e9,.35,.3],5:[1e9,.35,.3],6:[1e9,.35,.3],7:[5,.25,.3],8:[3.2,.3,.35],9:[.55,.04,.25],10:[.75,.01,.3]};
  const SIT=m=>m>=4&&m<=6,HOLD=m=>SIT(m)||m===8,FULL=m=>HOLD(m)||m===12||m>=13&&m<=19;
  // ---- poses: limb directions (body frame) and turns [x pitch forward, y turn left, z]; drop lowers the body (m)
  // Each move is a few key poses with timing: a wind-up, a fast snap (eased out), a short hold, a recovery.
  const O=(...ps)=>Object.assign({},...ps);
  // fighting stance: left foot forward, knees bent, body turned a little to the right, eyes and fists up
  const GUARD={thighL:[.12,-.95,.3],shinL:[.04,-1,-.04],thighR:[-.12,-.95,-.24],shinR:[-.04,-1,-.3],
    armL:[.3,-.68,.45],foreL:[-.28,.78,.55],armR:[-.32,-.72,.3],foreR:[.3,.8,.5],hips:[0,-.28,0],chest:[.06,-.08,0],head:[.04,.34,0],drop:.08};
  // jab with the lead (left) hand, cross with the rear (right): load, snap, hold, back to the guard
  const JAB0=O(GUARD,{chest:[.06,.08,0],head:[.04,.2,0],drop:.1}),
    JAB=O(GUARD,{armL:[.05,.1,1],foreL:[.03,.08,1],chest:[.1,-.45,0],hips:[0,-.38,0],head:[.06,.78,0],spine:[.08,0,0],thighL:[.12,-.9,.38],drop:.11});
  const CRS0=O(GUARD,{armR:[-.4,-.6,-.1],foreR:[.12,.85,.35],chest:[.04,-.3,0],hips:[0,-.4,0],head:[.04,.68,0],drop:.11}),
    CRS=O(GUARD,{armR:[-.06,.08,1],foreR:[-.02,.06,1],chest:[.14,.5,0],hips:[0,.15,0],head:[.06,-.62,0],spine:[.14,0,0],thighR:[-.1,-.96,-.32],shinR:[0,-1,-.12],thighL:[.12,-.88,.42],shinL:[.04,-1,.04],drop:.12});
  // front snap kick with the rear leg: knee up, snap out leaning back with the arms for balance, knee back, foot down
  // the left hook that ends a combo: load the hips to the right, then swing the bent arm across with the whole body
  const HK0=O(GUARD,{armL:[.55,-.45,.35],foreL:[.1,.85,.45],chest:[.04,.3,0],hips:[0,-.1,0],head:[.04,.1,0],drop:.12}),
    HK=O(GUARD,{armL:[.75,.14,.55],foreL:[-.78,.06,.62],chest:[.1,-.75,0],hips:[0,-.45,0],head:[.06,1.05,0],spine:[.1,0,0],thighL:[.14,-.92,.34],shinL:[.05,-1,0],drop:.12});
  const KA={armL:[.45,-.5,.55],foreL:[-.2,.7,.65],armR:[-.6,-.55,-.35],foreR:[-.25,-.5,-.3]};
  const KCH=O(KA,{thighL:[.08,-.98,.12],shinL:[.03,-1,-.1],thighR:[-.06,-.05,1],shinR:[0,-1,.18],hips:[0,.1,0],spine:[-.12,0,0],head:[.1,0,0],drop:.07}),
    KSN=O(KA,{thighL:[.08,-.98,.08],shinL:[.03,-1,-.12],thighR:[-.03,.38,1],shinR:[0,.5,1],hips:[0,.2,0],spine:[-.38,0,0],head:[.3,-.1,0],drop:.05});
  // taking a hit: head snaps back, arms fly up, a step back; then catching yourself
  const HIT0={head:[-.65,.2,0],spine:[-.38,0,0],chest:[0,.25,0],armL:[.75,-.1,.35],foreL:[.4,.6,.3],armR:[-.7,-.25,.5],foreR:[-.3,.5,.5],thighR:[-.1,-.92,-.38],shinR:[0,-1,-.15],thighL:[.1,-.98,.1],shinL:[0,-1,0],drop:.06},
    HIT1={head:[-.22,0,0],spine:[-.14,0,0],chest:[0,0,0],armL:[.5,-.6,.3],foreL:[.3,-.2,.8],armR:[-.5,-.6,.3],foreR:[-.3,-.2,.8],thighR:[-.1,-.97,-.2],shinR:[0,-1,-.05],thighL:[.1,-.97,.05],shinL:[0,-1,0],drop:.04};
  // knocked down: flat on your back (rx tips the whole body back), arms out; then up onto one knee, then standing
  const LIE={armL:[.95,-.12,.12],foreL:[.85,.3,.2],armR:[-.95,-.12,.12],foreR:[-.85,.3,.2],thighL:[.14,-1,.04],shinL:[.06,-1,0],thighR:[-.12,-1,.1],shinR:[-.04,-1,.12],head:[-.2,.35,0],spine:[-.05,0,0],rx:1.5,drop:0},
    KNEE={thighL:[.12,0,1],shinL:[0,-1,.05],thighR:[-.12,-1,.05],shinR:[0,-.15,-1],armL:[.35,-.9,.25],foreL:[.2,-.9,.35],armR:[-.35,-.9,.2],foreR:[-.2,-.9,.3],spine:[.3,0,0],head:[.15,0,0],rx:0,drop:.48},
    SITUP={thighL:[.15,.4,1],shinL:[0,-.82,.55],thighR:[-.12,.02,1],shinR:[0,-.06,1],spine:[-.2,0,0],head:[.25,0,0],armL:[.3,-.8,-.55],foreL:[.06,-.9,-.3],armR:[-.3,-.8,-.55],foreR:[-.06,-.9,-.3],rx:0,drop:.84},
    STAND={thighL:[.08,-1,0],shinL:[0,-1,0],thighR:[-.08,-1,0],shinR:[0,-1,0],armL:[.25,-.95,0],foreL:[.2,-.95,.1],armR:[-.25,-.95,0],foreR:[-.2,-.95,.1],rx:0,drop:0};
  // ---- parkour poses
  // vault: a hand planted on the top, legs tucked and swung through to one side, then out and down
  const VPL={armL:[.15,-.75,.65],foreL:[.1,-1,.2],armR:[-.6,.2,.6],foreR:[-.4,.4,.7],thighL:[.55,-.25,.8],shinL:[.6,-.75,.1],thighR:[.35,-.2,.9],shinR:[.5,-.8,0],hips:[0,.25,.35],spine:[.35,0,0],head:[-.1,0,0],drop:-.05},
    VOV={armL:[.35,-.5,.4],foreL:[.2,-.8,.3],armR:[-.7,.1,.3],foreR:[-.5,.3,.5],thighL:[.25,-.4,.9],shinL:[.2,-.6,.8],thighR:[.05,-.5,.9],shinR:[.05,-.7,.7],hips:[0,.1,.15],spine:[.1,0,0],head:[.05,0,0],drop:-.1},
    LAND={thighL:[.1,-.6,.8],shinL:[0,-1,-.15],thighR:[-.1,-.6,.8],shinR:[0,-1,-.15],armL:[.6,-.6,.4],foreL:[.3,-.5,.8],armR:[-.6,-.6,.4],foreR:[-.3,-.5,.8],spine:[.35,0,0],head:[-.2,0,0],drop:.42};
  // ledge climb: hanging by the hands, pulling up with a knee onto the edge, pushing up on straight arms, standing
  const HANG={armL:[.28,1,.2],foreL:[.2,1,.25],armR:[-.28,1,.2],foreR:[-.2,1,.25],thighL:[.08,-1,-.12],shinL:[0,-1,-.2],thighR:[-.08,-1,-.05],shinR:[0,-1,-.15],spine:[-.05,0,0],head:[-.35,0,0],drop:0},
    PULL={armL:[.45,-.1,.75],foreL:[.1,.6,.8],armR:[-.45,-.1,.75],foreR:[-.1,.6,.8],thighL:[.08,-1,.1],shinL:[0,-1,-.3],thighR:[-.1,.15,1],shinR:[0,-1,.15],spine:[.3,0,0],head:[-.2,0,0],drop:0},
    PUSH={armL:[.3,-1,.15],foreL:[.2,-1,.25],armR:[-.3,-1,.15],foreR:[-.2,-1,.25],thighL:[.1,.2,1],shinL:[0,-1,0],thighR:[-.1,-.3,.95],shinR:[0,-1,-.3],spine:[.45,0,0],head:[-.25,0,0],drop:.35};
  // landing roll: crouch, tuck, over the shoulder (roll turns the whole body about its middle), up into a crouch, stand
  const TUCK={thighL:[.12,.3,1],shinL:[0,-.9,-.4],thighR:[-.12,.3,1],shinR:[0,-.9,-.4],armL:[.4,-.3,.85],foreL:[-.2,-.4,.9],armR:[-.4,-.3,.85],foreR:[.2,-.4,.9],spine:[.6,0,0],head:[.5,0,0],drop:.55};
  // the wall run: legs running on the wall, the body leaning out from it, the far arm out for balance; s 1 wall on the left
  const wrP=(t,s)=>{const a=Math.sin(t*15),b=Math.cos(t*15);return{thighL:[.15,-.7+.25*Math.abs(a),.75*a],shinL:[0,-1,-.7*Math.max(0,-b)],thighR:[-.15,-.7+.25*Math.abs(a),-.75*a],shinR:[0,-1,-.7*Math.max(0,b)],
    armL:s>0?[.4,-.7,.25-.4*a]:[.95,.25,.2],foreL:s>0?[.2,-.5,.8]:[.85,.4,.3],armR:s>0?[-.95,.25,.2]:[-.4,-.7,.25+.4*a],foreR:s>0?[-.85,.4,.3]:[-.2,-.5,.8],
    hips:[0,0,.42*s],spine:[.12,0,0],head:[0,0,-.3*s],drop:0}};
  const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x),snap=x=>x<=0?0:x>=1?1:1-(1-x)**3,lerp=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
  // blend two poses; a turn or drop missing from one counts as none, a limb missing from one keeps the other's way
  const TURNS={hips:1,spine:1,chest:1,head:1},Z3=[0,0,0];
  const mixP=(A,B,k,e)=>{k=e==='o'?snap(k):ease(k);const o={};for(const n of new Set([...Object.keys(A),...Object.keys(B)])){const a=A[n],b=B[n];
    o[n]=n==='drop'||n==='rx'?(a||0)+((b||0)-(a||0))*k:a&&b?lerp(a,b,k):TURNS[n]?lerp(a||Z3,b||Z3,k):a||b}return o};
  // key poses [time, pose, 'o' for a snap] played through
  const seq=K=>t=>{if(t<=K[0][0])return K[0][1];for(let i=1;i<K.length;i++)if(t<K[i][0]){const[a,A]=K[i-1],[b,B,e]=K[i];return mixP(A,B,(t-a)/(b-a),e)}return K[K.length-1][1]};
  const ROLL=k=>O(TUCK,{roll:[k*Math.PI*2]});
  const SEQ={13:seq([[0,STAND],[.1,VPL],[.3,VOV],[.55,STAND]]),
    14:seq([[0,HANG],[.3,HANG],[.5,PULL],[.72,PUSH],[.9,STAND]]),19:seq([[0,PULL],[.2,PUSH],[.5,STAND]]),
    17:seq([[0,O(LAND,{roll:[0]})],[.08,ROLL(.02)],[.42,ROLL(.85)],[.55,O(LAND,{roll:[1]})],[.72,O(STAND,{roll:[1]})]]),18:seq([[0,STAND],[.06,LAND,'o'],[.2,LAND],[.38,STAND]]),
    1:seq([[0,GUARD],[.05,JAB0],[.1,JAB,'o'],[.2,JAB],[.42,GUARD]]),2:seq([[0,GUARD],[.07,CRS0],[.13,CRS,'o'],[.22,CRS],[.42,GUARD]]),
    3:seq([[0,GUARD],[.12,KCH],[.22,KSN,'o'],[.34,KSN],[.48,KCH],[.72,GUARD]]),11:seq([[0,GUARD],[.07,HK0],[.15,HK,'o'],[.25,HK],[.5,GUARD]]),9:seq([[0,HIT1],[.06,HIT0,'o'],[.28,HIT1],[.55,HIT1]]),12:seq([[0,HIT0],[.12,O(HIT0,{rx:.25})],[.42,LIE,'o'],[1.6,LIE],[1.95,SITUP],[2.25,KNEE],[2.6,STAND]])};
  const STRIKE={1:.1,2:.13,3:.22,11:.15},PUNCH=m=>m===1||m===2||m===11;
  // open arms, a little bounce while you wait
  const wantP=t=>{const b=Math.sin(t*6)*.06;return{armL:[.85,.25+b,.45],foreL:[.55,.45+b,.7],armR:[-.85,.25+b,.45],foreR:[-.55,.45+b,.7],spine:[-.05,0,0],head:[-.08,0,0]}};
  // the hug: one arm over the shoulder, one under; chin over their shoulder, a slight sway, a couple of pats on the back
  const hugP=t=>{const pat=t>1&&t<2.6?Math.max(0,Math.sin(t*11))*.28:0;return{armL:[.5,.22,.84],foreL:[-.92,.18,.3],armR:[-.42,-.18,.88],foreR:[.9,-.1+pat,.38],spine:[.16,0,0],head:[.12,.5,0],hips:[0,0,Math.sin(t*2.2)*.05]}};
  // seats: on the ground leaning back on your hands with a knee up; on a bench sitting back; on the wall leaning forward, legs swinging
  const SITG={thighL:[.15,.55,1],shinL:[0,-.82,.55],thighR:[-.12,.02,1],shinR:[0,-.06,1],spine:[-.28,0,0],head:[.18,0,0],armL:[.3,-.8,-.55],foreL:[.06,-.9,-.3],armR:[-.3,-.8,-.55],foreR:[-.06,-.9,-.3],drop:.84};
  const SITB={thighL:[.1,.03,1],shinL:[0,-1,.15],thighR:[-.08,.06,1],shinR:[0,-1,.2],spine:[-.12,0,0],head:[.08,0,0],armL:[.2,-.85,.25],foreL:[.02,-.4,1],armR:[-.2,-.85,.25],foreR:[-.02,-.4,1],drop:.43};
  const sitw=t=>{const a=Math.sin(t*2.5)*.18;return{thighL:[.1,-.12,1],thighR:[-.1,-.12,1],shinL:[0,-1,-.1+a],shinR:[0,-1,-.1-a],spine:[.16,0,0],head:[-.05,0,0],armL:[.4,-.85,.15],foreL:[.05,-1,.1],armR:[-.4,-.85,.15],foreR:[-.05,-1,.1],drop:.85}};
  const pose=(m,t)=>SEQ[m]?SEQ[m](t):m===4?SITG:m===5?SITB:m===6?sitw(t):m===7?wantP(t):m===8?hugP(t):m===10?GUARD:m===15?wrP(t,1):m===16?wrP(t,-1):null;
  // ---- turning the bones (after the clips have posed them)
  const Y=new THREE.Vector3(0,1,0),qf=new THREE.Quaternion(),q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),v1=new THREE.Vector3(),v2=new THREE.Vector3(),e1=new THREE.Euler();
  const LIMBS=['armL','foreL','armR','foreR','thighL','shinL','thighR','shinR'],NAMES=['hips','spine','chest','head',...LIMBS];
  const bones=sc=>{const B={};NAMES.forEach(n=>{B[n]=sc.getObjectByName(n)});return B.hips&&B.armL&&B.thighL?B:null};
  const LEG={thighL:1,shinL:1,thighR:1,shinR:1};
  const turn=(B,P,w,lw=1)=>{if(!P||w<=.002)return;const W=Math.min(1,w);
    for(const k of['hips','spine','chest','head'])if(P[k]&&B[k]){e1.set(P[k][0]*W,P[k][1]*W,P[k][2]*W);B[k].quaternion.multiply(q1.setFromEuler(e1))}
    B.hips.parent.getWorldQuaternion(qf);
    for(const k of LIMBS){const d=P[k],b=B[k],ww=LEG[k]?W*lw:W;if(!d||!b||ww<=.002)continue;b.parent.getWorldQuaternion(q2).invert();
      v1.fromArray(d).normalize().applyQuaternion(qf).applyQuaternion(q2);v2.copy(Y).applyQuaternion(b.quaternion);
      q1.setFromUnitVectors(v2,v1).multiply(b.quaternion);b.quaternion.slerp(q1,ww);b.updateMatrixWorld(true)}};
  // one body's move: what it's doing now, plus the move it is fading out of
  const track=()=>({m:0,t:0,w:0,pm:0,pt:0,pw:0});
  const set=(k,m,t,w)=>{if(m!==k.m){if(k.m&&k.w>.02){k.pm=k.m;k.pt=k.t;k.pw=k.w}k.m=m}k.t=t;k.w=w};
  // lw: how much the legs follow the move (less while walking or running, so the stride carries on)
  const show=(k,B,sc,dt,lw=1)=>{if(k.pw>0){k.pw=Math.max(0,k.pw-dt*6);k.pt+=dt}const la=FULL(k.pm)?1:lw,lb=FULL(k.m)?1:lw;
    const a=k.pw>0?pose(k.pm,k.pt):null,b=k.m?pose(k.m,k.t):null,drop=(a&&a.drop||0)*k.pw*la+(b&&b.drop||0)*k.w*lb,rx=(a&&a.rx||0)*k.pw+(b&&b.rx||0)*k.w;
    // rx: lying down, the body tipped back about the feet (only touched while it's in use, so nothing else's turn is undone)
    if(rx>.001||k.rx){sc.rotation.x=-rx;k.rx=rx>.001?rx:0}
    sc.position.y=-1-Math.min(1.2,drop)+Math.sin(Math.min(rx,1.57))*.14;
    const ro=b&&b.roll?b.roll[0]*k.w:0;if(ro||k.ro){sc.rotation.x=ro;sc.position.y+=.95-.95*Math.cos(ro);sc.position.z=-.95*Math.sin(ro);k.ro=ro}
    if(B){turn(B,a,k.pw,la);turn(B,b,k.w,lb)}};
  // ---- your own hero
  const S=Object.assign(track(),{hp:100,hurt:9,len:0,fi:.1,fo:.1,tg:0,hs:0,hd:0,pin:null,from:null,yaw:0,lone:0,lost:0,asked:new Map()});
  let HB=null;
  const start=(m,o)=>{const[l,fi,fo]=T[m];if(m!==S.m&&S.m&&S.w>.02){S.pm=S.m;S.pt=S.t;S.pw=S.w}S.m=m;S.t=0;S.len=o&&o.len||l;S.fi=fi;S.fo=fo;if(!(PUNCH(m)||m===10))S.w=0;S.hd=0;S.pin=o&&o.pin||null;S.tg=o&&o.tg||0;if(o&&o.yaw!=null)S.yaw=o.yaw};
  const stop=()=>{if(S.m&&S.len>S.t+S.fo)S.len=S.t+S.fo};
  const clear=()=>{S.m=S.pm=0;S.w=S.pw=0;S.pin=null;S.tg=0;if(HA.G){HA.G.scene.position.y=-1;HA.G.scene.position.z=0;HA.G.scene.rotation.x=0;S.rx=0;S.ro=0}};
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
  // m: the move that landed. How much it takes (a hit from behind takes half as much again), and the reaction it gets
  const KIND={1:'jab',2:'cross',11:'hook',3:'kick'},DMG={1:12,2:16,11:26,3:30};
  const strike=(t,m)=>{const n=net(),d=t.d||1,dx=t.dx/d,dz=t.dz/d,kick=m===3||m===11,pw=(x,y,z)=>{if(n&&n.pow)n.pow(x,y,z,kick)};S.freeze=kick?.09:.07;S.shake=kick?.6:.42;flash();sfx(kick?2:1);
    if(t.k===0){S.tg=t.p.id;S.hs=(S.hs+1)&255;const c=t.p.cur;pw(c.x,c.y+1.9,c.z);return}
    const a=t.a,yaw=t.k===1?a.yaw:a.hy!=null&&a.hu>0?a.hy:Math.atan2(a.tx||0,a.tz||1),back=Math.sin(yaw)*dx+Math.cos(yaw)*dz>.3;
    let dmg=DMG[m]*(back?1.5:1)*(.85+Math.random()*.3);const hp0=a.hp==null?100:a.hp,ko=hp0>0&&hp0-dmg<=0;if(ko){slowmo();S.shake=1;S.freeze=.12}
    scare(hero.position.x,hero.position.z);mark(a,t.k);
    if(t.k===1){const w=a.ow&&a.ow.st?a.ow:(a.ow={hits:0});w.hit=1;w.dx=dx;w.dz=dz;w.f=kick?1.4:1;w.kind=KIND[m];w.dmg=dmg;w.side=Math.random()<.5?1:-1;w.hits++;pw(a.x,a.y+1.7,a.z);return}
    // a pavement walker: what happens to them is worked out here, and the crowd code plays it (a.hu counts down)
    a.hp=Math.max(0,hp0-dmg);pw(a.px,a.py+1.7,a.pz);
    if(a.hu>0&&a.kd){a.jo=.2;if(a.rgt!=null&&!a.st2)RAG.push(a.rgt,dx,dz,2.6);if(a.hp<=0&&!a.ko){a.ko=1;a.hu+=18;a.ht+=18;a.lie+=18}return}
    const down=a.hp<=0||kick&&(a.hp<55||Math.random()<.35);a.kd=down;a.ko=a.hp<=0;a.lie=a.ko?20:down?2.9+(1-a.hp/100)*3:0;a.rgq=down?1:0;a.rgf=(kick?4.4:3.6)+(a.ko?1:0);a.rgd=false;a.st2=0;a.ht=a.hu=down?a.lie+(a.ko?1.6:1):m===1?.45:m===3?.8:.65;
    a.hy=Math.atan2(-dx,-dz);const f=down?1.5:m===1?.45:1;a.kx=dx*f;a.kz=dz*f;a.lp=a.hp<40;a.fl0=3+Math.random()*2.5;a.dz=a.ko?2.5:down?1.2:0;
    // they run (or limp) off afterwards, away from you
    if((a.tx||0)*dx+(a.tz||0)*dz<0)a.dir*=-1};
  // people near a fight get out of the way (pavement walkers here; the promenade crowd has its own in real_crowd's brawl)
  let scT=0;const scare=(x,z)=>{const now=performance.now();if(now-scT<1500||typeof crowd==='undefined'||!crowd||!crowd.Q)return;scT=now;
    for(const a of crowd.Q){if(!(a.w>=0)||a.px==null||a.hu>0||a.fl>0)continue;const dx=a.px-x,dz=a.pz-z,d=Math.hypot(dx,dz);if(d>13||d<.5)continue;
      a.fl=2.5+Math.random()*2.5;a.lp=0;if((a.tx||0)*dx+(a.tz||0)*dz<0)a.dir*=-1}};
  // ---- slow motion for a moment when someone is knocked out (the page's clock is multiplied by ts())
  let smT=0;const slowmo=()=>{smT=performance.now()+420};const ts=()=>performance.now()<smT?.3:1;
  // a punch can follow a punch once it's on its way back, or the guard, a seat or open arms
  // jab, cross, then a hook to finish, as long as each press comes before the guard drops
  const punch=()=>{if(!able()||!walk.onG)return;if(PUNCH(S.m)?S.t<.2:S.m===3||S.m===8||S.m===12||S.m===9&&S.t<.4)return;
    const nx=PUNCH(S.m)||S.m===10&&S.w>.3?{1:2,2:11,11:1,10:S.last===1?2:S.last===2?11:1}[S.m]:1;S.last=nx;start(nx);aim(1.25,true);sfx(0)};
  const kick=()=>{if(!able()||!walk.onG||S.m===3||S.m===9||S.m===12)return;start(3);aim(1.55,true);setTimeout(()=>sfx(0),120)};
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
  const sit=()=>{if(S.m===12)return;if(SIT(S.m)&&S.len>1e8){stop();return}if(!able()||!walk.onG)return;const s=seat(),h=hero.position;S.from=h.clone();
    if(s)start(s.m,{pin:new THREE.Vector3(s.x,s.y,s.z),yaw:s.yaw});else start(4,{pin:h.clone(),yaw:walk.yaw})};
  const hug=()=>{if(S.m===12)return;if(S.m===8||S.m===7){stop();return}if(!able()||!walk.onG)return;const n=net(),me=n&&n.id,L=others(3);
    const w=L.find(([p])=>p.cur.mv===7&&p.cur.tg===me)||L[0];if(SIT(S.m))stop();
    if(w){walk.yaw=Math.atan2(w[2],w[3]);start(7,{tg:w[0].id})}else start(7,{len:2.5})};
  const ACT={punch,kick,sit,hug};
  // a hit landed on you (seen in the attacker's packet): stagger away from them
  const hitMe=(dx,dz)=>{if(!walk.on||walk.fly||walk.ride||walk.boat||S.m===12)return;const d=Math.hypot(dx,dz)||1;if(walk.swing)walk.swing=null;
    start(9);S.freeze=.05;S.shake=.75;flash();walk.v.x+=dx/d*5;walk.v.z+=dz/d*5;walk.v.y=Math.max(walk.v.y,3.5);walk.onG=false;walk.yaw=Math.atan2(-dx,-dz)};
  // a crowd person's punch lands on you
  const npcHit=(x,y,z)=>{const h=hero.position;if(S.m===9&&S.t<.3||S.m===12)return false;hitMe(h.x-x,h.z-z);sfx(1);const n=net();if(n&&n.pow)n.pow(h.x,h.y+1.9,h.z,false);hurt(8+Math.random()*5);return true};
  // your health: hits take it, the edges of the screen flash red (more as it gets low), and at none you go down
  const hurt=n=>{if(S.m===12||!walk.on)return;S.hp=Math.max(0,S.hp-n);S.hurt=0;red(Math.min(1,n/20+(1-S.hp/100)*.6));
    if(S.hp<=0){start(12);S.w=0;S.freeze=.12;S.shake=1;sfx(2);walk.v.x*=.3;walk.v.z*=.3}};
  // ---- sounds, made on the spot: a whoosh for a swing, a thud for a hit (bigger for a kick or hook)
  let AC=null,NZ=null;const sfx=k=>{try{if(!AC){AC=new(window.AudioContext||window.webkitAudioContext)();const b=AC.createBuffer(1,AC.sampleRate*.4,AC.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;NZ=b}
    if(AC.state==='suspended')AC.resume();const t=AC.currentTime,src=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();src.buffer=NZ;src.connect(f);f.connect(g);g.connect(AC.destination);
    if(k===0){f.type='bandpass';f.Q.value=1.2;f.frequency.setValueAtTime(500,t);f.frequency.exponentialRampToValueAtTime(2600,t+.14);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.12,t+.05);g.gain.exponentialRampToValueAtTime(.001,t+.18);src.start(t);src.stop(t+.2);return}
    f.type='lowpass';f.frequency.value=k===2?700:1100;g.gain.setValueAtTime(k===2?.7:.5,t);g.gain.exponentialRampToValueAtTime(.001,t+.16);src.start(t);src.stop(t+.18);
    const o=AC.createOscillator(),og=AC.createGain();o.type='sine';o.frequency.setValueAtTime(k===2?95:130,t);o.frequency.exponentialRampToValueAtTime(42,t+.18);og.gain.setValueAtTime(k===2?.8:.55,t);og.gain.exponentialRampToValueAtTime(.001,t+.22);o.connect(og);og.connect(AC.destination);o.start(t);o.stop(t+.24)}catch(_){}};
  // ---- each frame, from stepWalk: before the step, while reading the controls, after the position is set, after the clips
  const pre=dt=>{if(!HA.G)return;S.dt=dt;if(!WL&&MOVES.wall)WL=MOVES.wall;
    if(!able()){if(S.m||S.pw)clear();return}
    if(S.shake>0)S.shake=Math.max(0,S.shake-dt*2.6);S.hurt+=dt;if(S.hurt>3&&S.hp<100&&S.m!==12)S.hp=Math.min(100,S.hp+dt*9);marks(dt);
    if(!S.m)return;if(S.freeze>0){S.freeze-=dt;return}S.t+=dt;const fade=Math.min(1,dt/Math.max(.01,S.fi));
    if(S.t>=S.len){if(PUNCH(S.m)){start(10);S.w=1}else{if(S.m===12)S.hp=Math.max(S.hp,45);S.m=0;S.w=0;S.pin=null;S.tg=0;return}}
    const out=S.fo>0?Math.max(0,Math.min(1,(S.len-S.t)/S.fo)):1;S.w=Math.min(out,S.w+fade);
    // the hug: once you both want it, step in; it ends when either of you lets go
    if(S.m===7&&S.tg){const p=pl(S.tg),c=p&&p.cur,n=net();if(!c||!n.id){stop();return}
      if((c.mv===7||c.mv===8)&&c.tg===n.id&&Math.hypot(c.x-hero.position.x,c.z-hero.position.z)<3.2)start(8,{tg:S.tg})}
    if(S.m===8&&S.len>S.t+S.fo){const p=pl(S.tg),c=p&&p.cur,n=net();const ok=c&&n&&n.id&&(c.mv===7||c.mv===8)&&c.tg===n.id;S.lost=ok?0:S.lost+dt;if(S.lost>.6||!c)stop();
      else{const h=hero.position,dx=h.x-c.x,dz=h.z-c.z,d=Math.hypot(dx,dz)||1,mx=(h.x+c.x)/2,mz=(h.z+c.z)/2;S.pin=new THREE.Vector3(mx+dx/d*.2,h.y,mz+dz/d*.2);S.yaw=Math.atan2(-dx,-dz)}}};
  // true while the controls shouldn't move you; moving or jumping gets you up from a seat or out of a hug
  const hold=(ix,iz,k)=>{if(!S.m)return false;if(S.m===14||S.m===19)return true;if(S.m===12){walk.v.x*=.85;walk.v.z*=.85;if(k.Space)walk.spPrev=true;return true}const go=Math.abs(ix)+Math.abs(iz)>.2||k.Space;
    if(HOLD(S.m)&&go&&S.len>S.t+S.fo)stop();if(HOLD(S.m)||S.m===3){if(k.Space)walk.spPrev=true;return true}return S.m===9&&S.t<.3};
  const pin=(p,v)=>{if(!S.pin||!HOLD(S.m))return;const leaving=S.len<1e8&&S.t>S.len-S.fo,tgt=leaving&&SIT(S.m)&&S.from?S.from:S.pin,k=Math.min(1,(S.dt||.016)*10);
    p.lerp(tgt,k);v.set(0,0,0);walk.onG=true;if(!leaving)walk.yaw+=Math.atan2(Math.sin(S.yaw-walk.yaw),Math.cos(S.yaw-walk.yaw))*k;hero.rotation.y=walk.yaw};
  const me=dt=>{if(!HA.G)return;if(!HB)HB=bones(HA.G.scene);const up=HA.up;HA.up=0;
    // a landed punch or kick: who, counted so the other player sees each hit once
    if(STRIKE[S.m]&&!S.hd&&S.t>=STRIKE[S.m]){S.hd=1;const t=aim(S.m===3?1.55:1.25,false);if(t)strike(t,S.m)}
    // with the comic look the clips step on twos, so the poses do too
    const lw=S.m===12?1:1-Math.min(1,Math.hypot(walk.v.x,walk.v.z)/2.5);S.acc=(S.acc||0)+dt;if(up||!COMIC){show(S,HB,HA.G.scene,S.acc,lw);S.acc=0}};
  // ---- the packet
  const out=()=>({m:S.m,t:SIT(S.m)?S.t%2.513:Math.min(2.55,S.t),w:S.w,tg:S.tg,hs:S.hs});
  // a packet from another player: hug requests to you, and hits on you
  const got=(p,s)=>{const n=net(),id=n&&n.id;if(!id)return;
    if(s.mv===7&&s.tg===id&&!S.asked.get(p.id)){S.asked.set(p.id,1);if(!(S.m===7&&S.tg===p.id))toast(p.name+' wants a hug. '+(TOUCH?'Tap Hug.':'Press H.'))}
    else if(!(s.mv===7&&s.tg===id))S.asked.delete(p.id);
    if(p.hs==null){p.hs=s.hs;return}if(s.hs===p.hs)return;p.hs=s.hs;
    if(s.tg!==id||!(PUNCH(s.mv)||s.mv===3||s.mv===10)||SOCIAL.blocked(p.id))return;
    const h=hero.position,dx=h.x-s.x,dz=h.z-s.z;if(dx*dx+dz*dz>3.5*3.5||Math.abs(h.y-s.y)>2)return;hitMe(dx,dz);sfx(s.mv===3||s.mv===11?2:1);if(n.pow)n.pow(h.x,h.y+1.9,h.z,s.mv===3||s.mv===11);hurt({1:8,2:10,11:16,3:18}[s.mv]||8)};
  // another player's avatar: their move, from their packets
  const them=(a,c,dt)=>{if(!a.B)a.B=bones(a.sc)||0;const k=a.mv||(a.mv=track());set(k,c.mv||0,c.mt||0,c.mw||0);show(k,a.B||null,a.sc,dt,1-Math.min(1,(c.w[1]||0)+(c.w[2]||0)))};
  // ---- keys and the phone buttons
  addEventListener('keydown',e=>{if(!walk.on||walk.pause||e.repeat||e.target.tagName==='INPUT'||e.target.tagName==='TEXTAREA'||e.metaKey||e.ctrlKey||e.altKey)return;
    const f={KeyR:punch,KeyT:kick,KeyX:sit,KeyH:hug}[e.code];if(f){e.preventDefault();f()}});
  const ui=()=>{const box=document.getElementById('mvs');if(!box)return;
    box.querySelectorAll('[data-mv]').forEach(x=>x.addEventListener('pointerdown',e=>{e.preventDefault();ACT[x.dataset.mv]()}))};
  if(document.readyState==='loading')addEventListener('DOMContentLoaded',ui);else setTimeout(ui,0);
  // ---- effects
  // streaks off the fist (or the kicking foot) through the snap; drawn by the flight trails
  const streak=()=>{const m=S.m,t=S.t;if(!walk.on)return 0;if(PUNCH(m))return t>.03&&t<.26?1-Math.max(0,t-.18)/.08:0;if(m===3)return t>.13&&t<.4?1-Math.max(0,t-.32)/.08:0;return 0};
  // a kicked crowd person: down on their back over .3 s, lying till 1.6 s, back up by 2.2 s (elapsed time in, lean back out)
  // L: until when they lie there, U: how long getting up takes (slow when groggy)
  const down=(e,L=1.6,U=.6)=>e<.3?1.45*snap(e/.3):e<L?1.45:e<L+U?1.45*(1-ease((e-L)/U)):0;
  const limbs=()=>S.m===3?['handL','footR']:['handL','handR'];
  // the camera shakes a little when a hit lands (called after the camera is placed each step)
  const shakeCam=(c,dt)=>{if(!(S.shake>0))return;const a=S.shake*S.shake;c.position.x+=(Math.random()-.5)*a*.16;c.position.y+=(Math.random()-.5)*a*.12;c.rotateZ((Math.random()-.5)*a*.05)};
  // in comic mode the frame flashes white for an instant
  // (a plain layer, shown only for the flash: a blended layer over the game costs phones a lot of memory)
  let fl=null,flT=0;const flash=()=>{if(!COMIC)return;if(!fl){fl=document.createElement('div');fl.style.cssText='position:fixed;inset:0;z-index:1;pointer-events:none;background:#fff;opacity:.35;display:none';document.body.append(fl)}
    fl.style.display='block';clearTimeout(flT);flT=setTimeout(()=>{fl.style.display='none'},60)};
  // the edges of the screen flash red when you're hurt (shown only for the flash, like the white one)
  let rd=null,rdT=0;const red=k=>{if(!rd){rd=document.createElement('div');rd.style.cssText='position:fixed;inset:0;z-index:1;pointer-events:none;display:none;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 52%,rgba(190,18,18,.85) 100%)';document.body.append(rd)}
    rd.style.opacity=String(.35+.6*k);rd.style.display='block';clearTimeout(rdT);rdT=setTimeout(()=>{rd.style.display='none'},140+200*k)};
  // stars going round the head of anyone knocked down or dazed, and a health bar over whoever you hit last.
  // The crowd code calls stars() each frame for each dazed person; a slot nobody asked for this frame is hidden.
  let SG=null;const SL=new Map(),SV=new THREE.Vector3();
  const sprite=(tex,col,w,h)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:tex||null,color:col,depthTest:false,transparent:true}));m.scale.set(w,h,1);m.renderOrder=30;m.frustumCulled=false;return m};
  const starTex=()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');g.translate(32,32);g.beginPath();for(let i=0;i<10;i++){const r=i%2?11:27,q=i*Math.PI/5-Math.PI/2;g.lineTo(Math.cos(q)*r,Math.sin(q)*r)}g.closePath();
    g.lineWidth=6;g.strokeStyle='#111014';g.stroke();g.fillStyle='#ffd21f';g.fill();return new THREE.CanvasTexture(c)};
  const stars=(o,x,y,z,yaw,lay,sc=1)=>{if(!SG){const t=starTex();SG=[];for(let i=0;i<6;i++){const g=new THREE.Group();for(let j=0;j<3;j++)g.add(sprite(t,0xffffff,.2,.2));g.visible=false;scene.add(g);SG.push({g,o:null,ts:0})}}
    let s=SL.get(o);if(!s){s=SG.find(q=>!q.o);if(!s)return;s.o=o;SL.set(o,s)}s.ts=performance.now();s.g.visible=true;const k=Math.max(0,Math.min(1,lay));
    s.g.position.set(x-Math.sin(yaw)*1.35*k*sc,y+(1.3*(1-k)-.25*k)*sc,z-Math.cos(yaw)*1.35*k*sc)};
  const HB2={o:null,k:0,t:0,bg:null,fg:null};
  const mark=(o,k)=>{HB2.o=o;HB2.k=k;HB2.t=2.6};
  const marks=dt=>{const now=performance.now(),q=now/1e3;
    if(SG)for(const s of SG){if(!s.o)continue;if(now-s.ts>150){s.g.visible=false;SL.delete(s.o);s.o=null;continue}s.g.children.forEach((c,j)=>{const a=q*4+j*2.094;c.position.set(Math.cos(a)*.26,Math.sin(a*2)*.03,Math.sin(a)*.26)})}
    const o=HB2.o;if(!HB2.bg){HB2.bg=sprite(null,0x111014,.62,.09);HB2.fg=sprite(null,0xffd21f,.56,.05);HB2.fg.center.set(0,.5);HB2.bg.visible=HB2.fg.visible=false;scene.add(HB2.bg,HB2.fg)}
    HB2.t-=dt;const on=!!o&&HB2.t>0&&walk.on;HB2.bg.visible=HB2.fg.visible=on;if(!on)return;
    const x=HB2.k===1?o.x:o.px,y=HB2.k===1?o.y:o.py,z=HB2.k===1?o.z:o.pz,lay=HB2.k===1?Math.abs(o.tl||0)/1.45:o.hu>0&&o.kd?down((o.ht||0)-o.hu,o.lie)/1.45:0,yaw=(HB2.k===1?o.yaw:o.hy||0)+((HB2.k===1?o.tl:(o.sg||1))<0?Math.PI:0),k=Math.max(0,Math.min(1,lay)),hp=Math.max(0,Math.min(1,(o.hp==null?100:o.hp)/100));
    SV.set(x-Math.sin(yaw)*1.35*k,y+1.62*(1-k)+.15*k,z-Math.cos(yaw)*1.35*k);{const r=o.rgs!=null?o.rgs:o.rgt;if(r!=null&&RAG.head(r,RAG.HV))SV.copy(RAG.HV).y+=.3}HB2.bg.position.copy(SV);HB2.fg.position.copy(SV);
    cam.getWorldDirection(SV);const rx=-SV.z,rz=SV.x,rl=Math.hypot(rx,rz)||1;HB2.fg.position.x-=rx/rl*.28;HB2.fg.position.z-=rz/rl*.28;
    HB2.fg.scale.x=Math.max(.001,.56*hp);HB2.fg.material.color.setHex(hp>.5?0xffd21f:hp>.2?0xff8a1f:0xe8432e);HB2.bg.material.opacity=HB2.fg.material.opacity=Math.min(1,HB2.t*2)};
  // how far the camera's aim comes down while you sit
  const low=()=>HA.G?Math.max(0,-1-HA.G.scene.position.y)*.6+(S.rx||0)*.75:0;
  return{play:(m,o)=>start(m,o),end:()=>stop(),ts,stars,scare,hurt,strike,C,pose,turn,bones,track,set,show,pre,hold,pin,me,out,got,them,low,streak,limbs,shakeCam,down,npcHit,act:ACT,wall:null,get state(){return S},get hp(){return S.hp}}})();
