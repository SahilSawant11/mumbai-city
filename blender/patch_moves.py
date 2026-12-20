# marine-drive.html: punch, kick, sit and hug (blender/real_moves.js). Run after patch_waves.py (blender/md.sh does).
# - R punches (left and right in turn), T kicks, X sits or stands, H hugs; on phones Punch and Kick sit by Jump, Hug and Sit above Fly.
# - Punches and kicks land on the crowd too: the promenade people (mdCrowd) stagger back, then turn and tell you off; pavement
#   walkers (crowd) stop and lean back.
# - Sit takes the nearest bench or the sea wall top within about 2 m (facing the sea, legs over the edge), otherwise the ground.
# - Ragdolls (blender/real_rag.js): a knocked-down person goes limp and falls the way the hit sent them, then lies where
#   they land and gets up from there (the crowd shader reads their bones from a small texture, clip 100 + row).
# - Health and damage (GTA style): hits take health, the reaction depends on the hit (flinch, rock back, spin, double
#   over), heavy hits knock hurt people down for longer the lower they are, at none they're knocked out with stars round
#   the head, then get up groggy and limp off. Bystanders scatter or film it. The page clock slows for a moment on a
#   knockout (MOVES.ts()). You have health too, and go down at none.
# - Swinging is gone: E no longer throws a line.
# - Poses are made in code on top of the hero's clips; the moves go over the network in spare bytes of the packet (real_net.js),
#   so the room server needs no change.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_moves: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# the moves code, before the multiplayer code that uses it
R("// ---- multiplayer (blender/real_net.js","const RAGJ="+open(ROOT+'/blender/real_rag.json').read().strip()+";\n"+open(ROOT+'/blender/real_rag.js').read()+open(ROOT+'/blender/real_moves.js').read()+"// ---- multiplayer (blender/real_net.js")
# the ragdolls move each frame, before the crowd is drawn
R("if(crowd)crowd(dt);if(mdPeople)mdPeople(dt);","RAG.step(dt);if(crowd)crowd(dt);if(mdPeople)mdPeople(dt);")
# the sea wall line, for seats on the wall
R("const WL=[];{const w=C.wall||[];for(let i=0;i<w.length;i+=2)WL.push({x:w[i],z:w[i+1]})}",
  "const WL=[];{const w=C.wall||[];for(let i=0;i<w.length;i+=2)WL.push({x:w[i],z:w[i+1]})}MOVES.wall=WL;")
# each step on foot: the move's clock first, then the controls (still while seated or hugging), the seat or hug spot, the poses
R("bodyY=hero.position.y;if(walk.ride){rideStep(dt);return}","MOVES.pre(dt);bodyY=hero.position.y;if(walk.ride){rideStep(dt);return}")
R("  const ix=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+j.x,iz=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)-j.y;\n",
  "  let ix=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0)+j.x,iz=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0)-j.y;if(MOVES.hold(ix,iz,k)){ix=0;iz=0}\n")
R("p.set(nx,ny,nz);","p.set(nx,ny,nz);MOVES.pin(p,v);")
R("heroPose(dt,hs,run);","heroPose(dt,hs,run);MOVES.me(dt);")
R("ctl.target.set(p.x,p.y+1.6,p.z);","ctl.target.set(p.x,p.y+1.6-MOVES.low(),p.z);")
# a little camera shake when a hit lands, after the camera is placed
R("cam.fov+=(55+Math.min(25,v.length()*.7)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();","MOVES.shakeCam(cam,dt);cam.fov+=(55+Math.min(25,v.length()*.7)-cam.fov)*Math.min(1,dt*3);cam.updateProjectionMatrix();")
# the flight trails also streak off the fist or the kicking foot through a punch or kick
R("const trails=dt=>{const k=walk.fly?Math.max(0,Math.min(1,(walk.v.length()-16)/30)):0,u=trM.material.uniforms.uK;u.value+=(k*.55-u.value)*Math.min(1,dt*4);",
  "const trails=dt=>{const k=walk.fly?Math.max(0,Math.min(1,(walk.v.length()-16)/30)):0,u=trM.material.uniforms.uK,ms=MOVES.streak();u.value+=(Math.max(k*.55,ms*.9)-u.value)*Math.min(1,dt*(ms>0||u.value>k*.55+.05?24:4));")
R("['handL','handR'].forEach((n,s)=>{const b=HA[n]||(HA[n]=HA.pv&&HA.pv.getObjectByName(n));if(!b)return;b.getWorldPosition(trV);const H=trH[s];",
  "MOVES.limbs().forEach((n,s)=>{const b=HA[n]||(HA[n]=HA.pv&&HA.pv.getObjectByName(n));if(!b)return;b.getWorldPosition(trV);const H=trH[s];if(H.n!==n){H.length=0;H.n=n}")
# swinging is gone: E no longer throws a line (the climbing pose that shares its clip stays)
R("wantS=(k.KeyE||walk.sw)&&!walk.fly,","wantS=false,")
# say when the clips have just posed the hero (on twos with the comic look), so the moves pose on top of a fresh pose
R("if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0}}else HA.m.update(dt);","if(HA.tw>=1/12){HA.m.update(HA.tw);HA.tw=0;HA.up=1}}else{HA.m.update(dt);HA.up=1}")
# keys list and phone buttons
R("['E','Swing'],['B','Black hole']","['R T','Punch, kick'],['X','Sit'],['H','Hug'],['B','Black hole']")
R('<button id="swing">Fly</button>','<button id="swing">Fly</button><div id="mvs"><button type="button" data-mv="punch">Punch</button><button type="button" data-mv="kick">Kick</button><button type="button" data-mv="hug">Hug</button><button type="button" data-mv="sit">Sit</button></div>')
R("#hint{display:none;",
  "#mvs{display:none}#mvs button{position:fixed;z-index:2;touch-action:none;padding:0;border-radius:50%;background:var(--paper);color:var(--ink);border:3px solid var(--ink);font-weight:800;font-size:13px;width:52px;height:52px}"
  "#mvs [data-mv=punch]{right:118px;bottom:36px;width:74px;height:74px;border-width:4px;font-size:16px}#mvs [data-mv=kick]{right:127px;bottom:122px;width:58px;height:58px;font-size:14px}#mvs [data-mv=hug]{right:40px;bottom:228px}#mvs [data-mv=sit]{right:40px;bottom:290px}"
  "@media(pointer:coarse){.walking:not(.flying) #mvs{display:block}}"
  "body.comic #mvs button{font-family:Bangers,Mukta,system-ui,sans-serif;font-size:17px;letter-spacing:.05em;box-shadow:3px 3px 0 var(--ink)}body.comic #mvs [data-mv=punch]{font-size:21px;background:var(--dots),var(--board)}body.comic #mvs button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}"
  "#hint{display:none;")
# ---- the crowd fights back (MOVES sets a.ow.hit on a promenade person, a.hu on a pavement walker)
R("  // the waving passer-by: you stand still and face somebody close",
"""  // ---- a fight. blender/real_moves.js lands the hits and sets a.ow.hit with the direction, the kind of hit (jab, cross,
  // hook, kick) and the damage. Everyone has health (a.hp, 100). A jab makes them flinch, a cross rocks them back, a hook
  // spins them, a kick doubles them over; a heavy hit on someone hurt (or a run of hits) knocks them down, for longer the
  // lower their health, and at none they're knocked out (lying a long while, stars round the head). Getting up is slow and
  // groggy. Then most put their fists up and come at you (fight motions from blender/people_fight.py), some run off, and
  // anyone badly hurt limps away. People nearby scatter, and some stop to film it. People sitting, vendors and anyone fixed
  // in place only rock back and tell you off.
  const FG=18,FW=19,FP=20,FH=21,FD=22,TAU=6.2832;
  const fset=(a,c,b)=>{if(a.clip!==c){a.prev=a.clip;a.clip=c;a.bl=b}};
  const walkTo=(a,ux,uz,sp,dt)=>{const nx=a.x+ux*sp*dt,nz=a.z+uz*sp*dt;if(objTop(nx,nz,.2)>.75||onRoad(nx,nz,.1))return 0;a.x=nx;a.z=nz;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1];return sp*dt};
  // bystanders within about 15 m of the first hit: those who can, run; some stand back and film on their phones
  const HV=new THREE.Vector3();
  const alarm=(x,z,g0)=>{for(const L of[G,ST])for(const g of L){if(g===g0||g.gone)continue;const a0=g.A[0];if(!a0||Math.abs(a0.x-x)>16||Math.abs(a0.z-z)>16)continue;
      const film=R()<.45;for(const a of g.A){if(a.ow||Math.hypot(a.x-x,a.z-z)>15)continue;a.ow={by:a.sit||a.fix?'gasp':film?'film':'scatter',t:-R()*.6,dur:film?6+R()*5:2.5+R()*2}}}};
  const brawl=(g,dt)=>{let left=false;for(const a of g.A){const w=a.ow;a.v=0;
      if(!w){a.look=1;a.fy=Math.atan2(hp.x-a.x,hp.z-a.z);if(!a.sit)set(a,CLP.look);turn(a,dt,4);continue}
      left=true;const dx=hp.x-a.x,dz=hp.z-a.z,d=Math.hypot(dx,dz)||1,ux=dx/d,uz=dz/d,still=a.sit||a.fix,face=r=>{a.fy=Math.atan2(ux,uz);turn(a,dt,r)},stride=k=>TAU/((SP[a.k][k]||1.5)*a.sc);
      if(a.hp==null)a.hp=100;
      // a bystander, until they're hit themselves
      if(w.by&&!w.hit){w.t+=dt;if(w.t<0)continue;a.look=0;
        if(w.by==='gasp'){face(4);set(a,a.sit?CLP.sittalk:CLP.talk)}
        else if(w.by==='film'){face(6);if(d<4.5){fset(a,CLP.walk,.5);a.ph+=walkTo(a,-ux,-uz,1,dt)*stride(1)}else set(a,CLP.phone)}
        else{fset(a,CLP.run,.6);a.fy=Math.atan2(-ux,-uz);turn(a,dt,8);a.ph+=walkTo(a,-ux,-uz,3.8,dt)*stride(3)}
        if(w.t>w.dur){a.ow=null;if(a.home!=null)a.fy=a.home}continue}
      if(w.by){w.by=0;w.t=0}
      if(w.hit){w.hit=0;a.hp=Math.max(0,a.hp-(w.dmg||15));
        if(w.st==='down'||w.st==='ko'){w.jo=.2;if(a.rgs!=null&&!w.st2)RAG.push(a.rgs,w.dx,w.dz,2.6);if(w.t>w.lie)w.t=Math.max(.3,w.st2?2.3:.3);if(a.hp<=0&&w.st!=='ko'){w.st='ko';w.lie=22}}
        else{w.t=0;w.pd=0;a.fy=a.yaw=Math.atan2(-w.dx,-w.dz);a.rl=0;const heavy=w.kind==='hook'||w.kind==='kick',T=w.T||0;w.cb=T-(w.lh==null?-9:w.lh)<1.3?(w.cb||0)+1:1;w.lh=T;
          w.st=still?'hit':a.hp<=0?'ko':heavy&&(a.hp<55||w.cb>=3||R()<.3)||w.cb>=4?'down':w.kind==='jab'?'flinch':w.kind==='hook'?'spin':w.kind==='kick'?'gut':'hit';
          if(w.st==='ko')w.lie=22;else if(w.st==='down')w.lie=2.9+(1-a.hp/100)*3;w.rg=null;w.st2=0;if(w.st==='down'||w.st==='ko')w.cb=0;w.ft=w.ft||0}
        if(!w.al){w.al=1;alarm(a.x,a.z,g)}}
      w.t+=dt;w.T=(w.T||0)+dt;if(w.jo>0)w.jo-=dt;a.look=0;const st=w.st;
      if(still){a.tl=w.t<.45?Math.sin(Math.PI*w.t/.45)*(a.sit?.15:.35):0;set(a,w.t<.45?(a.sit?2:CLP.idle):a.sit?CLP.sittalk:CLP.talk);if(w.t>3.2){a.ow=null;a.tl=0;a.hp=Math.max(a.hp,60);if(a.home!=null)a.fy=a.home}continue}
      const next=()=>{w.st=a.hp<35?'limp':w.mode||(w.mode=R()<.72?'fight':'flee');w.t=0};
      // lying there: down over .3 s, until L, getting up over U; a hit meanwhile jolts them
      // A ragdoll first where one is free: limp for RT seconds, then placed where the body lies (back or front up) and faded
      // into the lying motion; without one, tipped over as before. w.sg: 1 lying on the back, -1 on the front.
      const RT=2.2,lay=(L,U)=>{if(w.rg==null){w.rg=-1;w.sg=1;a.tl=a.rl=0;const f=w.kind==='kick'?4.6:w.kind==='hook'?4.1:3.4,M=RAG.mat(a.x,a.y,a.z,0,a.yaw,0,a.sc),s=RAG.start(a,a.k,386,M,w.dx,w.dz,a.hp<=0?f+1:f);
          if(s>=0){w.rg=s;a.rgs=s;a.prev=a.clip=100+s;a.bl=1}}
        if(w.rg>=0&&!w.st2){if(w.t<RT){a.tl=a.rl=0;const h=RAG.head(w.rg,HV);if(h&&w.t>.5)MOVES.stars(a,h.x,h.y-1.25*a.sc,h.z,0,0,a.sc);return 0}
          const Q=RAG.lie(w.rg);a.x=Q.x;a.z=Q.z;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1];a.yaw=a.fy=Q.yaw;w.sg=Q.back?1:-1;a.tl=w.sg*1.45;a.prev=100+w.rg;a.clip=FD;a.bl=0;w.st2=1}
        if(a.rgs!=null&&a.bl>=1){RAG.free(a.rgs);a.rgs=null}
        const k=w.rg>=0?MOVES.down(Math.max(w.t,.3),L,U):MOVES.down(w.t,L,U);a.tl=w.sg*(k+(w.jo>0?Math.sin(w.jo*30)*.08:0));a.rl=0;if(a.rgs==null)fset(a,w.t<L+.15?FD:FG,.5);
        if(w.rg<0&&w.t<.3)walkTo(a,w.dx,w.dz,(1-w.t/.3)*4.5,dt);if(w.t>.3)MOVES.stars(a,a.x,a.y,a.z,w.sg>0?a.yaw:a.yaw+Math.PI,k/1.45,a.sc);return k};
      if(st==='flinch'){fset(a,FH,.8);a.ph=TAU*Math.min(.9,w.t/.4);a.tl=Math.sin(Math.PI*Math.min(1,w.t/.4))*.15;if(w.t<.2)walkTo(a,w.dx,w.dz,(1-w.t/.2)*3.5,dt);if(w.t>.4){a.tl=0;next()}}
      else if(st==='hit'){fset(a,FH,.75);a.ph=TAU*Math.min(.9,w.t/.55);a.tl=Math.sin(Math.PI*Math.min(1,w.t/.55))*.28;if(w.t<.3)walkTo(a,w.dx,w.dz,(1-w.t/.3)*3.2*(w.f||1),dt);if(w.t>.55){a.tl=0;next()}}
      else if(st==='spin'){fset(a,FH,.75);a.ph=TAU*Math.min(.9,w.t/.7);const s=w.side||1;if(w.t<.3)a.yaw+=s*2.4*dt;a.fy=a.yaw;a.rl=s*Math.sin(Math.PI*Math.min(1,w.t/.7))*.32;if(w.t<.35)walkTo(a,w.dx,w.dz,(1-w.t/.35)*3,dt);if(w.t>.7){a.rl=0;next()}}
      else if(st==='gut'){fset(a,FH,.6);a.ph=TAU*Math.min(.5,w.t/1.6);a.tl=-Math.sin(Math.PI*Math.min(1,w.t/.85))*.5;if(w.t<.3)walkTo(a,w.dx,w.dz,(1-w.t/.3)*5,dt);if(w.t>.85){a.tl=0;next()}}
      else if(st==='down'){lay(w.lie,.9);if(w.t>w.lie+.9){a.tl=0;w.st='daze';w.t=0;w.dd=1.2}}
      else if(st==='ko'){lay(w.lie,1.4);if(w.t>w.lie+1.4){a.tl=0;w.st='daze';w.t=0;w.dd=2.6}}
      else if(st==='daze'){set(a,CLP.idle);const f=1-w.t/w.dd;a.rl=Math.sin(w.T*5)*.12*f;a.tl=Math.sin(w.T*3.3)*.05*f;MOVES.stars(a,a.x,a.y,a.z,a.yaw,0,a.sc);if(w.t>w.dd){a.rl=a.tl=0;next()}}
      else if(st==='limp'){fset(a,CLP.walk,.6);a.fy=Math.atan2(-ux,-uz);turn(a,dt,4);a.ph+=walkTo(a,-ux,-uz,1,dt)*stride(1)*1.15;a.rl=Math.sin(a.ph)*.09;a.tl=.06;if(w.t>7||d>22){a.rl=a.tl=0;w.st='mad';w.t=0}}
      else if(st==='fight'){w.ft+=dt;face(8);if(a.hp<35){w.st='limp';w.t=0}else if(w.ft>14||d>16||!walk.on||walk.fly||hp.y>a.y+2.5){w.st='mad';w.t=0}
        else if(d>1.1){fset(a,FW,.6);a.ph+=walkTo(a,ux,uz,d>4?2.6:1.7,dt)*stride(1)}
        else{fset(a,FG,.6);w.cd=(w.cd==null?.35:w.cd)-dt;if(w.cd<=0){w.st='punch';w.t=0;w.pd=0}}}
      else if(st==='punch'){fset(a,FP,.85);a.ph=TAU*Math.min(.92,w.t/.5);face(8);
        if(!w.pd&&w.t>=.16){w.pd=1;if(d<1.4&&Math.abs(hp.y-a.y)<1.2&&walk.on&&!walk.fly)MOVES.npcHit(a.x,a.y,a.z)}if(w.t>=.5){w.st='fight';w.t=0;w.cd=.7+R()*.9}}
      else if(st==='flee'){fset(a,CLP.run,.6);a.fy=Math.atan2(-ux,-uz);turn(a,dt,8);a.ph+=walkTo(a,-ux,-uz,4.2,dt)*stride(3);if(w.t>4||d>22){w.st='mad';w.t=0}}
      else{set(a,CLP.talk);face(5);if(w.t>2.6){a.ow=null;a.tl=a.rl=0;a.hp=Math.max(a.hp,60)}}}
    if(!left)g.A.forEach(a=>{a.look=0;a.tl=0;a.rl=0})};
  // the waving passer-by: you stand still and face somebody close""")
R("if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}",
  "let hu=false;for(const a of g.A)if(a.ow)hu=true;if(hu)brawl(g,Math.min(g.lod,.2));else if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}")
R("o.position.set(a.x,a.y,a.z);o.rotation.set(0,a.yaw,0);o.scale.setScalar(a.sc)","o.position.set(a.x,a.y,a.z);o.rotation.set(-(a.tl||0),a.yaw,a.rl||0,'YXZ');o.scale.setScalar(a.sc)")
R("o.updateMatrix();m.setMatrixAt(i,o.matrix);m.setColorAt(i,a.c);","o.updateMatrix();m.setMatrixAt(i,o.matrix);m.setColorAt(i,a.c);if(a.rgs!=null)RAG.draw(a.rgs,o.matrix);")
# pavement walkers: stop for 2 s, face you, lean back and give way a little; where they are, for aiming
R("crowd=(dt,first)=>{pdt=Math.min(dt,.05);","crowd=(dt,first)=>{crowd.Q=Q;pdt=Math.min(dt,.05);")
# (a.hu: time left in a hit reaction or knockdown, a.ht its length, a.kd down, a.lie lying until, a.fl running or limping
# away, a.lp limping, a.dz dazed after getting up, a.hp health; real_moves.js sets them when a hit lands)
R("if(k<NW&&a.w>=0){const w=W[a.w];a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*4.1;",
  "if(k<NW&&a.w>=0){const w=W[a.w],hu=a.hu>0;if(hu){a.hu-=dt;if(a.jo>0)a.jo-=dt;if(!a.kd)a.ph=6.2832*Math.min(.9,(a.ht-a.hu)/.55);if(a.hu<=0){a.fl=a.fl0||0;a.fl0=0}}"
  "else{const f=a.fl>0?(a.lp?.75:2.6):1;if(a.fl>0)a.fl-=dt;if(a.dz>0)a.dz-=dt;if(a.hp!=null&&a.hp<100)a.hp=Math.min(100,a.hp+dt*2);a.s+=a.dir*a.v*f*dt;a.ph+=dt*a.v*4.1*(a.fl>0&&!a.lp?.62:f)}")
R("else{const y=hgt(x,z)+.54;if(walk.on)shove(x,z,y);co.position.set(x,y,z);co.rotation.set(0,Math.atan2(dx*a.dir,dz*a.dir),0);sc=a.sc}}",
  "else{const y=hgt(x,z)+.54;if(walk.on)shove(x,z,y);const e=(a.ht||2)-(a.hu||0),dd=hu?(a.kd?1.1:.7)*Math.min(1,e/.2)*Math.min(1,a.hu/.6):0,dn=hu&&a.kd?MOVES.down(e,a.lie,a.ko?1.2:.6):0;"
  "co.position.set(x+(a.kx||0)*dd,y,z+(a.kz||0)*dd);a.px=co.position.x;a.pz=co.position.z;a.py=y;a.tx=dx*a.dir;a.tz=dz*a.dir;const ry=hu?a.hy:Math.atan2(dx*a.dir,dz*a.dir);"
  "co.rotation.set(hu?-(a.kd?dn+(a.jo>0?Math.sin(a.jo*30)*.08:0):Math.sin(Math.PI*Math.min(1,e/a.ht))*.3):0,ry,a.fl>0&&a.lp?Math.sin(a.ph)*.09:a.dz>0?Math.sin(a.dz*9)*.1:0,'YXZ');"
  "if(dn>.2||a.dz>0)MOVES.stars(a,a.px,y,a.pz,ry,dn/1.45,a.sc);sc=a.sc}}")
# walkers: a ragdoll first where one is free (a.rgt its row), then placed where the body lies (a.gx, a.gz from the path,
# a.sg back or front up) and faded into lying down (a.wbl) over a third of a second
R("const e=(a.ht||2)-(a.hu||0),dd=hu?(a.kd?1.1:.7)*Math.min(1,e/.2)*Math.min(1,a.hu/.6):0,dn=hu&&a.kd?MOVES.down(e,a.lie,a.ko?1.2:.6):0;",
  "const e=(a.ht||2)-(a.hu||0);if(hu&&a.rgq){a.rgq=0;co.position.set(x,y,z);co.rotation.set(0,a.hy,0);co.scale.setScalar(a.sc);co.updateMatrix();const s=RAG.start(a,ty,386,co.matrix,-Math.sin(a.hy),-Math.cos(a.hy),a.rgf||3.5);a.rgt=s>=0?s:null;a.rgd=s>=0;a.sg=1;a.gx=a.gz=0;a.wbl=1}"
  "if(a.rgt!=null&&a.wbl>=1&&e>=2.2&&!a.st2){const Q=RAG.lie(a.rgt);a.gx=Q.x-x;a.gz=Q.z-z;a.hy=Q.yaw;a.sg=Q.back?1:-1;a.wbl=0;a.st2=1}if(a.wbl<1){a.wbl=Math.min(1,a.wbl+pdt*2.8);if(a.wbl>=1&&a.rgt!=null){RAG.free(a.rgt);a.rgt=null}}"
  "const rg=hu&&a.rgd,dd=rg?(a.st2?Math.min(1,a.hu/.6):0):hu?(a.kd?1.1:.7)*Math.min(1,e/.2)*Math.min(1,a.hu/.6):0,dn=hu&&a.kd?(rg&&!a.st2?0:rg?MOVES.down(Math.max(e,.3),a.lie,a.ko?1.2:.6):MOVES.down(e,a.lie,a.ko?1.2:.6)):0;")
R("co.position.set(x+(a.kx||0)*dd,y,z+(a.kz||0)*dd);","co.position.set(x+(rg?a.gx:a.kx||0)*dd,y,z+(rg?a.gz:a.kz||0)*dd);")
R("co.rotation.set(hu?-(a.kd?dn+","co.rotation.set(hu?-(a.kd?(a.sg||1)*dn+")
R("if(dn>.2||a.dz>0)MOVES.stars(a,a.px,y,a.pz,ry,dn/1.45,a.sc);","if(rg&&a.rgt!=null&&!a.st2){const h=RAG.head(a.rgt,RAG.HV);if(h&&e>.5)MOVES.stars(a,h.x,h.y-1.25*a.sc,h.z,0,0,a.sc)}else if(dn>.2||a.dz>0)MOVES.stars(a,a.px,y,a.pz,(a.sg||1)>0?ry:ry+Math.PI,dn/1.45,a.sc);")
R("co.scale.setScalar(sc);co.updateMatrix();h.setMatrixAt(n,co.matrix);","co.scale.setScalar(sc);co.updateMatrix();h.setMatrixAt(n,co.matrix);if(a.rgt!=null)RAG.draw(a.rgt,co.matrix);")
R("co.scale.setScalar(sc||1e-4);co.updateMatrix();m.setMatrixAt(j,co.matrix);","co.scale.setScalar(sc||1e-4);co.updateMatrix();m.setMatrixAt(j,co.matrix);if(sc&&a.rgt!=null)RAG.draw(a.rgt,co.matrix);")
R("else if(a.w<0&&wn)spawn(a,first?5:60);","else if(a.w<0&&wn){if(a.rgt!=null){RAG.free(a.rgt);a.rgt=null}spawn(a,first?5:60);a.hu=a.fl=a.fl0=a.dz=0;a.hp=null;a.rgd=false;a.st2=0}")
# no head turning toward you mid-fight or while knocked down
R("const z=d2<60*60?heedHero(a,a.x,a.y,a.z,a.yaw,dt,a.want||0,0):0;","const z=d2<60*60&&!a.ow?heedHero(a,a.x,a.y,a.z,a.yaw,dt,a.want||0,0):0;")
# pavement walkers: the hit motion when punched, lying limp when kicked (blender/people_fight.py); no head turn meanwhile
R("at.setXYZW(n,a.ph,amp>.5?a.wk:8,d<1600?heedHero(a,p.x,p.y,p.z,co.rotation.y,pdt):0,1)","at.setXYZW(n,a.ph,a.rgt!=null&&a.wbl>=1?100+a.rgt:a.hu>0?(a.kd?((a.ht-a.hu)<a.lie+.15?22:0):21):a.fl>0&&!a.lp?3:amp>.5?a.wk:8,d<1600&&!(a.hu>0)&&!(a.fl>0)?heedHero(a,p.x,p.y,p.z,co.rotation.y,pdt):0,a.rgt!=null&&a.wbl<1?-(100+a.rgt+1+a.wbl*.98):1)")
# a moment of slow motion when someone is knocked out
R("Math.min(clk.getDelta(),.05)*slow()","Math.min(clk.getDelta(),.05)*slow()*MOVES.ts()")
# the fight motions (blender/people_fight.py) in a small texture of their own, read when the frame number is past people.bin's
# own frames (clips 18 to 22). Its own texture rather than a bigger copy of the main one, so loading needs no extra memory on phones.
R("const pplLoad=()=>Promise.all([fetch('assets/real/people/people.json?v=3').then(r=>r.json()),fetch('assets/real/people/people.bin?v=3').then(r=>r.arrayBuffer())]).then(([J,B])=>{PPJ=J;",
  "const FCL={fguard:[346,8,1.25],fwalk:[354,16,0],fpunch:[370,12,0],fhit:[382,10,0],fdown:[392,4,.6]};"
  "const pplLoad=()=>Promise.all([fetch('assets/real/people/people.json?v=3').then(r=>r.json()),fetch('assets/real/people/people.bin?v=3').then(r=>r.arrayBuffer()),fetch('assets/real/people/fight.bin?v=1').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)]).then(([J,B,FB])=>{"
  "{const f0=Math.floor(J.w*J.h/(J.nb*2));if(FB&&f0===FCL.fguard[0]){const f=new Int16Array(FB),h=Math.ceil(f.length/4/J.w),d=new Int16Array(J.w*h*4);d.set(f);const t=new THREE.DataTexture(d,J.w,h,THREE.RGBAIntegerFormat,THREE.ShortType);"
  "t.internalFormat='RGBA16I';t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.needsUpdate=true;PPU.tF.value=t;PPU.uF0.value=f0;RAG.frames={A:f,nb:J.nb,f0};J={...J,clips:{...J.clips,...FCL}}}"
  "else{const c=J.clips;J={...J,clips:{...c,fguard:c.idle,fwalk:c.walk,fpunch:c.talk,fhit:c.look,fdown:c.idle}}}}PPJ=J;")
R("uniform isampler2D tV;uniform int nb;","uniform isampler2D tV,tF;precision highp sampler2D;uniform sampler2D tR;uniform int nb,uF0;")
R(" void clip(int c,out vec3 p,out vec3 n,out vec3 hp){vec3 k=uCl[c];",
  " void rb(int s,float j,float w,vec3 r,inout vec3 p,inout vec3 n){int b=int(j+.5)%52;vec4 q=texelFetch(tR,ivec2(b*2,s),0);p+=w*(qr(q,r)+texelFetch(tR,ivec2(b*2+1,s),0).xyz);n+=w*qr(q,aN.xyz);}\n"
  " void clip(int c,out vec3 p,out vec3 n,out vec3 hp){hp=vec3(0.);if(c>=100){int s=c-100;p=n=vec3(0.);rb(s,aB.x,aW.x,position,p,n);if(aW.y>0.)rb(s,aB.y,aW.y,position,p,n);if(aW.z>0.)rb(s,aB.z,aW.z,position,p,n);if(aW.w>0.)rb(s,aB.w,aW.w,position,p,n);return;}vec3 k=uCl[c];")
R(" vec4 bT(int f,float b,int k){int i=(f*nb+int(b+.5))*2+k;return vec4(texelFetch(tV,ivec2(i%2048,i/2048),0))/32767.;}",
  " vec4 bT(int f,float b,int k){if(f>=uF0){int i=((f-uF0)*nb+int(b+.5))*2+k;return vec4(texelFetch(tF,ivec2(i%2048,i/2048),0))/32767.;}int i=(f*nb+int(b+.5))*2+k;return vec4(texelFetch(tV,ivec2(i%2048,i/2048),0))/32767.;}")
R("uniform vec3 uCl[18];","uniform vec3 uCl[24];")
R("PPU={tV:{value:null},nb:{value:1},uCl:{value:Array.from({length:18},",
  "PPU={tV:{value:null},tF:{value:(()=>{const t=new THREE.DataTexture(new Int16Array(4),1,1,THREE.RGBAIntegerFormat,THREE.ShortType);t.internalFormat='RGBA16I';t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.needsUpdate=true;return t})()},uF0:{value:100000},tR:{value:null},nb:{value:1},uCl:{value:Array.from({length:24},")
open(P,'w').write(s); print('patch_moves ok',len(s))
