# marine-drive.html: the city gets busy and quiet with the clock. Run after patch_day.py (blender/md.sh does).
# Today's evening crowd and traffic are the most it ever shows; every other hour shows a share of them (LIFE, from the shared game
# clock, so everyone in a room sees the same busyness): a few walkers and taxis from 1 to 5 am, joggers at dawn, a thin promenade in
# the midday sun, office traffic, the full evening walk. People and cars only leave or arrive behind the camera or far away, so
# nothing pops, and the ones that are off the street are not moved at all, so a quiet hour is cheaper than a busy one.
# Fewer windows stay lit after 1 am, and the tea carts' vendors go home. ?busy keeps the evening numbers all day.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_life: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- the curves: share of today's numbers at each hour (p promenade people, w pavement people, c cars, win lit windows, jog joggers)
R("// ---- A real day:","""// ---- How busy the city is at each hour, as a share of the evening crowd and traffic. Points are [hour, share], straight lines between
const LIFE={p:1,w:1,c:1,win:.5,cart:1,jog:0},LIFE_K={
  p:[[0,.35],[1,.2],[2,.1],[4.5,.1],[5.5,.35],[6.5,.5],[8,.4],[9.5,.3],[16,.3],[17,.6],[18.5,.95],[19,1],[21,.95],[22,.6],[24,.35]],
  w:[[0,.32],[1,.18],[2,.1],[4.5,.1],[6,.3],[8,.6],[9.5,.7],[17,.75],[18.5,1],[21,.9],[22,.6],[24,.32]],
  c:[[0,.35],[1,.2],[2,.15],[4.5,.15],[6,.3],[7.5,.45],[9,.9],[10,1],[11,.95],[12.5,.75],[16,.8],[18,1],[21,.85],[22,.5],[24,.35]],
  win:[[0,.38],[1,.2],[2,.12],[4.5,.12],[6,.3],[8,.25],[17,.45],[19,.55],[22,.5],[24,.38]],
  jog:[[0,0],[4.5,0],[5.5,.35],[7.5,.3],[9,.05],[11,0],[24,0]]},LIFE_BUSY=/[?&]busy\\b/.test(location.search);
const lifeAt=h=>{h=((h%24)+24)%24;for(const k in LIFE_K){const A=LIFE_K[k];let i=1;while(i<A.length-1&&A[i][0]<h)i++;const[a0,v0]=A[i-1],[a1,v1]=A[i];LIFE[k]=v0+(v1-v0)*Math.max(0,Math.min(1,(h-a0)/(a1-a0||1)))}
  LIFE.cart=h>=6.5||h<.75?1:0;if(LIFE_BUSY)Object.assign(LIFE,{p:1,w:1,c:1,win:.5,cart:1,jog:0});U.uLit.value=LIFE.win};
// somewhere the player can't see it appear or go: further than R, or behind the camera and not right next to it
const lifeOut=(x,z,R)=>{const c=cam.position,X=x-c.x,Z=z-c.z,d2=X*X+Z*Z;if(d2>R*R)return true;const e=cam.matrixWorld.elements;return d2>14*14&&X*e[8]+Z*e[10]>.3*Math.sqrt(d2)};
// ---- A real day:""")
R("const dayTick=force=>{const h=hourNow();if(!force&&Math.abs(h-dayH)<.01)return;dayH=h;",
  "const dayTick=force=>{const h=hourNow();if(!force&&Math.abs(h-dayH)<.01)return;dayH=h;lifeAt(h);")

# ---- lit windows: near rooms (half lit in the evening today) and the far window clusters both follow uLit
R("uNight:{value:0},uDay:{value:1},","uNight:{value:0},uDay:{value:1},uLit:{value:.5},")
R("fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT;varying vec3 vW,vN;varying vec4 vK;varying vec2 vT;varying float vI;${FOG}${NOISE}${SHF}${ENV}",
  "fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight,uT,uLit;varying vec3 vW,vN;varying vec4 vK;varying vec2 vT;varying float vI;${FOG}${NOISE}${SHF}${ENV}")
R("float lit=step(.50,h2(id+11.7+vI*3.))","float lit=step(1.-uLit,h2(id+11.7+vI*3.))")
R("uniform float uNight,uFogD,uT;varying vec3 vW,vN,vC;varying vec2 vUV,vB;","uniform float uNight,uFogD,uT,uLit;varying vec3 vW,vN,vC;varying vec2 vUV,vB;")
R("step(.76,q1)","step(1.-.48*uLit,q1)")

# ---- Marine Drive promenade groups (blender/real_crowd.js): how many, who leaves, joggers at dawn, vendors home at night
R("const want=()=>Math.round(NG*(.62+.38*Math.sin(Math.min(1,(1-U.uNight.value*.45))*1.57)));","const want=()=>Math.max(2,Math.round(NG*LIFE.p));")
R("const roll=()=>{let r=R();","const roll=()=>{if(R()<LIFE.jog)return'jog';let r=R();")
R("if(!(jump||mode)||Math.abs(s-hS)>4)G.push(make(role,s))}mode=false;",
  """if(!(jump||mode)||Math.abs(s-hS)>4)G.push(make(role,s))}const fst=jump||mode;mode=false;
    // too many for the hour: one group at a time goes home, once nobody in it can be seen
    if(G.length>N)for(let i=G.length-1;i>=0;i--){const g=G[i];if(g.st!==9&&g.A.every(a=>fst||lifeOut(a.x,a.z,110))){if(g.c)g.c.use[g.i]=0;G.splice(i,1);break}}""")
R("for(const L of[G,ST])for(const g of L)for(const a of g.A)if(!a.sit&&Math.abs(a.s-hS)<70)near.push(a);",
  "for(const L of[G,ST])for(const g of L)if(!g.gone)for(const a of g.A)if(!a.sit&&Math.abs(a.s-hS)<70)near.push(a);")
R("const g=L[gi],d0=Math.hypot(g.A[0].x-c.x,g.A[0].z-c.z);if(d0>165)continue;",
  "const g=L[gi],d0=Math.hypot(g.A[0].x-c.x,g.A[0].z-c.z);if(g.c&&L===ST){if(g.gone!==!LIFE.cart&&(fst||g.A.every(a=>lifeOut(a.x,a.z,110))))g.gone=!LIFE.cart;if(g.gone)continue}if(d0>165)continue;")
R("const c=carts.find(c=>c.on&&","const c=LIFE.cart&&carts.find(c=>c.on&&")

# ---- the older promenade crowd (peds): a share of it is off the street; those aren't moved
R("""const po=new THREE.Object3D();
   peds=dt=>{if(!PM[0].visible)return;const c=cam.position;PN.forEach(m=>{m.count=0});for(let k=0;k<NP;k++){const a=P[k];""",
  """const po=new THREE.Object3D();let pOn=NP,pCu=0,pAll=1;
   peds=dt=>{if(!PM[0].visible)return;const c=cam.position;PN.forEach(m=>{m.count=0});
     {const NA=Math.round(NP*LIFE.p),all=pAll;pAll=0;for(let t=0;t<(all?NP:80)&&pOn!==NA;t++){pCu=(pCu+1)%NP;const a=P[pCu],b=5*a.i;if(!a.gone===(pOn>NA)&&(all||lifeOut(promP[b],promP[b+1],130))){a.gone=!a.gone;pOn+=a.gone?-1:1;
       if(a.gone){po.position.set(0,-1e4,0);po.rotation.set(0,0,0);po.scale.setScalar(1e-4);po.updateMatrix();PM[pCu%14].setMatrixAt(pCu/14|0,po.matrix)}}}}
     for(let k=0;k<NP;k++){const a=P[k];if(a.gone)continue;""")

# ---- people on the pavements and at the zebra crossings
R("crowd=(dt,first)=>{pdt=Math.min(dt,.05);const c=cam.position,on=c.y<230;M3.concat(H3).forEach(m=>{m.visible=on});XP.length=0;if(!on)return;cf++;",
  "crowd=(dt,first)=>{pdt=Math.min(dt,.05);const c=cam.position,on=c.y<230;M3.concat(H3).forEach(m=>{m.visible=on});XP.length=0;if(!on)return;cf++;const LW=Math.round(NW*LIFE.w),LX=Math.round((NC2-NW)*LIFE.w);")
R("let sc=0,amp=1;if(k>=NW){sc=cross(a,dt,first);amp=a.amp||0}else if(a.w<0)spawn(a,first?5:60);",
  "let sc=0,amp=1;const wn=k<NW?k<LW:k-NW<LX;if(k>=NW){if(!wn&&a.x&&!a.go&&(first||lifeOut(a.x[0],a.x[1],120)))a.x=null;if(wn||a.x){sc=cross(a,dt,first);amp=a.amp||0}}else if(a.w<0&&wn)spawn(a,first?5:60);")
R("if(a.bad>2||(x-c.x)**2+(z-c.z)**2>155*155)a.w=-1;","if(a.bad>2||(x-c.x)**2+(z-c.z)**2>155*155||!wn&&(first||lifeOut(x,z,110)))a.w=-1;")

# ---- traffic: cars off the road for the hour are parked out of the world and skipped; they come back out of sight
R("let carF=0,simT=0;","let carF=0,simT=0,carAll=1;")
R("cars.forEach((k,n)=>{k.g=k.g==null",
  """const cL=Math.round(NL*Math.max(.12,LIFE.c)),cD=Math.round((cars.length-NL)*Math.max(.12,LIFE.c)),cAll=carAll;carAll=0;let cBack=0;
  cars.forEach((k,n)=>{const wn=n<NL?n<cL:n-NL<cD;
    if(k.gone){if(!wn||cBack>=6)return;cBack++;
      if(n<NL&&cam.position.y<260){const c0=k.c,s0=k.s;for(let t=0;t<4&&k.gone;t++){UD.local(k,cx,cz,false);if(k.c!==c0||k.s!==s0){k.gone=false;k.far=false;k.seen=true}}}
      else if(UD.away(k)){k.gone=false;k.x=null;if(n<NL){k.far=true;k.seen=true}}
      if(k.gone)return}
    else if(!wn&&(cAll||k.x!=null&&lifeOut(k.x,k.z,n<NL?200:260))){const q=k.c.q,i=q.indexOf(k);if(i>=0)q.splice(i,1);k.gone=true;k.x=k.dx=null;k.g=0;k.stop=false;
      co.position.set(0,-1e4,0);co.rotation.set(0,0,0);co.scale.set(1e-4,1e-4,1e-4);co.updateMatrix();carBody.setMatrixAt(n,co.matrix);carCab.setMatrixAt(n,co.matrix);a.array[n*3]=a.array[n*3+2]=0;a.array[n*3+1]=-1e4;return}
    k.g=k.g==null""")

open(P,'w').write(s); print('patch_life ok',len(s))
