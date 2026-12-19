# marine-drive.html: punch, kick, sit and hug (blender/real_moves.js). Run after patch_waves.py (blender/md.sh does).
# - R punches (left and right in turn), T kicks, X sits or stands, H hugs; on phones Punch and Kick sit by Jump, Hug and Sit above Fly.
# - Punches and kicks land on the crowd too: the promenade people (mdCrowd) stagger back, then turn and tell you off; pavement
#   walkers (crowd) stop and lean back.
# - Sit takes the nearest bench or the sea wall top within about 2 m (facing the sea, legs over the edge), otherwise the ground.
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
R("// ---- multiplayer (blender/real_net.js",open(ROOT+'/blender/real_moves.js').read()+"// ---- multiplayer (blender/real_net.js")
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
"""  // ---- a fight. blender/real_moves.js lands the hits and sets a.ow.hit (with the direction and how heavy). A punch staggers
  // them; a kick, the hook that ends a combo or a third hit knocks them down. Then most put their fists up and come at you
  // (fight motions from blender/people_fight.py), the rest run off; they give up after a while or once you're well away,
  // and tell you off. People sitting, vendors and anyone fixed in place only rock back and tell you off.
  const FG=18,FW=19,FP=20,FH=21,FD=22,TAU=6.2832;
  const fset=(a,c,b)=>{if(a.clip!==c){a.prev=a.clip;a.clip=c;a.bl=b}};
  const walkTo=(a,ux,uz,sp,dt)=>{const nx=a.x+ux*sp*dt,nz=a.z+uz*sp*dt;if(objTop(nx,nz,.2)>.75||onRoad(nx,nz,.1))return 0;a.x=nx;a.z=nz;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1];return sp*dt};
  const brawl=(g,dt)=>{let left=false;for(const a of g.A){const w=a.ow;a.v=0;
      if(!w){a.look=1;a.fy=Math.atan2(hp.x-a.x,hp.z-a.z);if(!a.sit)set(a,CLP.look);turn(a,dt,4);continue}
      left=true;const dx=hp.x-a.x,dz=hp.z-a.z,d=Math.hypot(dx,dz)||1,ux=dx/d,uz=dz/d,still=a.sit||a.fix,face=r=>{a.fy=Math.atan2(ux,uz);turn(a,dt,r)};
      if(w.hit){w.hit=0;w.t=0;w.pd=0;a.fy=a.yaw=Math.atan2(-w.dx,-w.dz);w.st=!still&&(w.f>1.2||w.hits>=3)?'down':'hit';if(w.st==='down')w.hits=0;w.ft=w.ft||0}
      w.t+=dt;a.look=0;const st=w.st,stride=k=>TAU/((SP[a.k][k]||1.5)*a.sc);
      if(still){a.tl=w.t<.45?Math.sin(Math.PI*w.t/.45)*(a.sit?.15:.35):0;set(a,w.t<.45?(a.sit?2:CLP.idle):a.sit?CLP.sittalk:CLP.talk);if(w.t>3.2){a.ow=null;a.tl=0;if(a.home!=null)a.fy=a.home}continue}
      const next=()=>{w.st=w.mode||(w.mode=R()<.72?'fight':'flee');w.t=0};
      if(st==='hit'){fset(a,FH,.75);a.ph=TAU*Math.min(.9,w.t/.55);a.tl=0;if(w.t<.3)walkTo(a,w.dx,w.dz,(1-w.t/.3)*3*w.f,dt);if(w.t>.55)next()}
      else if(st==='down'){a.tl=MOVES.down(w.t);fset(a,w.t<1.6?FD:FG,.5);if(w.t<.3)walkTo(a,w.dx,w.dz,(1-w.t/.3)*4,dt);if(w.t>2.2){a.tl=0;next()}}
      else if(st==='fight'){w.ft+=dt;face(8);if(w.ft>14||d>16||!walk.on||walk.fly||hp.y>a.y+2.5){w.st='mad';w.t=0}
        else if(d>1.1){fset(a,FW,.6);a.ph+=walkTo(a,ux,uz,d>4?2.6:1.7,dt)*stride(1)}
        else{fset(a,FG,.6);w.cd=(w.cd==null?.35:w.cd)-dt;if(w.cd<=0){w.st='punch';w.t=0;w.pd=0}}}
      else if(st==='punch'){fset(a,FP,.85);a.ph=TAU*Math.min(.92,w.t/.5);face(8);
        if(!w.pd&&w.t>=.16){w.pd=1;if(d<1.4&&Math.abs(hp.y-a.y)<1.2&&walk.on&&!walk.fly)MOVES.npcHit(a.x,a.y,a.z)}if(w.t>=.5){w.st='fight';w.t=0;w.cd=.7+R()*.9}}
      else if(st==='flee'){fset(a,CLP.run,.6);a.fy=Math.atan2(-ux,-uz);turn(a,dt,8);a.ph+=walkTo(a,-ux,-uz,4.2,dt)*stride(3);if(w.t>4||d>22){w.st='mad';w.t=0}}
      else{set(a,CLP.talk);face(5);if(w.t>2.6){a.ow=null;a.tl=0}}}
    if(!left)g.A.forEach(a=>{a.look=0;a.tl=0})};
  // the waving passer-by: you stand still and face somebody close""")
R("if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}",
  "let hu=false;for(const a of g.A)if(a.ow)hu=true;if(hu)brawl(g,Math.min(g.lod,.2));else if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}")
R("o.position.set(a.x,a.y,a.z);o.rotation.set(0,a.yaw,0);o.scale.setScalar(a.sc)","o.position.set(a.x,a.y,a.z);o.rotation.set(-(a.tl||0),a.yaw,0,'YXZ');o.scale.setScalar(a.sc)")
# pavement walkers: stop for 2 s, face you, lean back and give way a little; where they are, for aiming
R("crowd=(dt,first)=>{pdt=Math.min(dt,.05);","crowd=(dt,first)=>{crowd.Q=Q;pdt=Math.min(dt,.05);")
R("if(k<NW&&a.w>=0){const w=W[a.w];a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*4.1;","if(k<NW&&a.w>=0){const w=W[a.w],hu=a.hu>0;if(hu)a.hu-=dt;else{a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*4.1}")
R("else{const y=hgt(x,z)+.54;if(walk.on)shove(x,z,y);co.position.set(x,y,z);co.rotation.set(0,Math.atan2(dx*a.dir,dz*a.dir),0);sc=a.sc}}",
  "else{const y=hgt(x,z)+.54;if(walk.on)shove(x,z,y);const e=2-(a.hu||0),dd=hu?.7*Math.min(1,e/.2)*Math.min(1,a.hu/.6):0;co.position.set(x+(a.kx||0)*dd,y,z+(a.kz||0)*dd);a.px=co.position.x;a.pz=co.position.z;a.py=y;co.rotation.set(hu?-(a.kd?MOVES.down(3-a.hu):Math.max(0,a.hu-1.4)*.55):0,hu?a.hy:Math.atan2(dx*a.dir,dz*a.dir),0,'YXZ');sc=a.sc}}")
# no head turning toward you mid-fight or while knocked down
R("const z=d2<60*60?heedHero(a,a.x,a.y,a.z,a.yaw,dt,a.want||0,0):0;","const z=d2<60*60&&!a.ow?heedHero(a,a.x,a.y,a.z,a.yaw,dt,a.want||0,0):0;")
# pavement walkers: the hit motion when punched, lying limp when kicked (blender/people_fight.py); no head turn meanwhile
R("at.setXYZW(n,a.ph,amp>.5?a.wk:8,d<1600?heedHero(a,p.x,p.y,p.z,co.rotation.y,pdt):0,1)","at.setXYZW(n,a.ph,a.hu>0?(a.kd?(3-a.hu<1.6?22:0):21):amp>.5?a.wk:8,d<1600&&!(a.hu>0)?heedHero(a,p.x,p.y,p.z,co.rotation.y,pdt):0,1)")
R("const w=W[a.w],hu=a.hu>0;if(hu)a.hu-=dt;else{","const w=W[a.w],hu=a.hu>0;if(hu){a.hu-=dt;if(!a.kd)a.ph=6.2832*Math.min(.9,(2-a.hu)/.55)}else{")
# the fight motions (blender/people_fight.py) in a small texture of their own, read when the frame number is past people.bin's
# own frames (clips 18 to 22). Its own texture rather than a bigger copy of the main one, so loading needs no extra memory on phones.
R("const pplLoad=()=>Promise.all([fetch('assets/real/people/people.json?v=3').then(r=>r.json()),fetch('assets/real/people/people.bin?v=3').then(r=>r.arrayBuffer())]).then(([J,B])=>{PPJ=J;",
  "const FCL={fguard:[346,8,1.25],fwalk:[354,16,0],fpunch:[370,12,0],fhit:[382,10,0],fdown:[392,4,.6]};"
  "const pplLoad=()=>Promise.all([fetch('assets/real/people/people.json?v=3').then(r=>r.json()),fetch('assets/real/people/people.bin?v=3').then(r=>r.arrayBuffer()),fetch('assets/real/people/fight.bin?v=1').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)]).then(([J,B,FB])=>{"
  "{const f0=Math.floor(J.w*J.h/(J.nb*2));if(FB&&f0===FCL.fguard[0]){const f=new Int16Array(FB),h=Math.ceil(f.length/4/J.w),d=new Int16Array(J.w*h*4);d.set(f);const t=new THREE.DataTexture(d,J.w,h,THREE.RGBAIntegerFormat,THREE.ShortType);"
  "t.internalFormat='RGBA16I';t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.needsUpdate=true;PPU.tF.value=t;PPU.uF0.value=f0;J={...J,clips:{...J.clips,...FCL}}}"
  "else{const c=J.clips;J={...J,clips:{...c,fguard:c.idle,fwalk:c.walk,fpunch:c.talk,fhit:c.look,fdown:c.idle}}}}PPJ=J;")
R("uniform isampler2D tV;uniform int nb;","uniform isampler2D tV,tF;uniform int nb,uF0;")
R(" vec4 bT(int f,float b,int k){int i=(f*nb+int(b+.5))*2+k;return vec4(texelFetch(tV,ivec2(i%2048,i/2048),0))/32767.;}",
  " vec4 bT(int f,float b,int k){if(f>=uF0){int i=((f-uF0)*nb+int(b+.5))*2+k;return vec4(texelFetch(tF,ivec2(i%2048,i/2048),0))/32767.;}int i=(f*nb+int(b+.5))*2+k;return vec4(texelFetch(tV,ivec2(i%2048,i/2048),0))/32767.;}")
R("uniform vec3 uCl[18];","uniform vec3 uCl[24];")
R("PPU={tV:{value:null},nb:{value:1},uCl:{value:Array.from({length:18},",
  "PPU={tV:{value:null},tF:{value:(()=>{const t=new THREE.DataTexture(new Int16Array(4),1,1,THREE.RGBAIntegerFormat,THREE.ShortType);t.internalFormat='RGBA16I';t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.needsUpdate=true;return t})()},uF0:{value:100000},nb:{value:1},uCl:{value:Array.from({length:24},")
open(P,'w').write(s); print('patch_moves ok',len(s))
