# marine-drive.html: a living roadside on Marine Drive. Run after patch_life.py (blender/md.sh does).
# - Palms bend and sway in a breeze off the sea (uWnd: direction from the sea wall, strength from the game clock: calm at dawn,
#   strongest in the evening), with gusts that roll inland. Done in the palm leaf shader, so it costs nothing extra.
#   The shadow map is drawn rarely and still, so palm shadows do not sway.
# - House crows sit on the top of the sea wall near you: they hop, peck, caw and look around, fly off when you walk up or sprint
#   past and land further along. Around sunset they fly inland to roost and come back after sunrise; the crows circling
#   overhead follow the same clock. Perched crows are the pigeon model in crow colours (the crow model has its wings spread).
# - Stray dogs nap on the promenade by the wall and next to tea carts: they breathe, lift their head and watch you when you
#   come close, thump their tail if you stop by them, and look around now and then. At night some lie awake, heads up.
#   Built from a few tubes (no textures), one instanced draw, about 650 triangles a dog.
# Fewer of each on phones (LITE). New dogs and crows only appear out of sight.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_road: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- wind: x,y = direction it blows (sea to land, on the ground plane), z = strength 0..1
R("uNight:{value:0},uDay:{value:1},uLit:{value:.5},","uNight:{value:0},uDay:{value:1},uLit:{value:.5},uWnd:{value:new THREE.Vector4(1,0,.6,0)},")
R("vertexShader:`attribute vec4 aC;uniform float uT;varying vec3 vW,vN,vP;varying vec4 vK;varying vec2 vT;varying float vI;void main(){vec3 q=position;vI=.5;",
  "vertexShader:`attribute vec4 aC;uniform float uT;uniform vec4 uWnd;varying vec3 vW,vN,vP;varying vec4 vK;varying vec2 vT;varying float vI;void main(){vec3 q=position;vI=.5;")
R("""  p=modelMatrix*p;float f=dot(p.xyz,vec3(.9,.5,.7)),gs=.6+.4*sin(uT*.35+f*.05);
""","""  p=modelMatrix*p;float f=dot(p.xyz,vec3(.9,.5,.7)),gs=.6+.4*sin(uT*.35+f*.05);
  #if SHAPE==0
  {vec2 tb=modelMatrix[3].xz;
  #ifdef USE_INSTANCING
  tb+=instanceMatrix[3].xz;
  #endif
  float w=dot(tb,uWnd.xy)*.15,hb=clamp(q.y/9.5,0.,1.25);hb*=hb;float g=uWnd.z*(.62+.38*sin(uT*.75-w+vI*2.)+.18*sin(uT*1.9-w*1.7+vI*5.));
  p.xz+=(uWnd.xy*g*.42+vec2(-uWnd.y,uWnd.x)*uWnd.z*.09*sin(uT*1.2+vI*6.28))*hb;p.y-=hb*g*g*.05;gs*=.6+.7*uWnd.z;}
  #endif
""")

# ---- bird material: a fourth look (uFl 3) for perched crows drawn with the pigeon model: black, grey neck, no wing flap
R("uniform float uT,uFl;varying vec3 vW,vN,vC;","uniform float uT,uFl;varying float vG;varying vec3 vW,vN,vC;")
R("varying vec3 vW,vN,vC;varying vec2 vT;void main(){vec3 q=position;vC=vec3(1.);",
  "varying vec3 vW,vN,vC;varying vec2 vT;void main(){vec3 q=position;vC=vec3(1.);vG=smoothstep(.13,.18,q.y)*smoothstep(-.03,.04,q.z)*(1.-smoothstep(.23,.26,q.y));")
R("if(uFl>0.){float w=","if(uFl>0.&&uFl<2.5){float w=")
R("uniform float uNight,uFl;varying vec3 vW,vN,vC;varying vec2 vT;","uniform float uNight,uFl;varying vec3 vW,vN,vC;varying vec2 vT;varying float vG;")
R("if(uFl>1.5)d=d*.6+vec3(.30,.32,.36);","if(uFl>2.5)d=mix(vec3(.035,.034,.04)+dot(d,vec3(.3,.59,.11))*vec3(.09,.09,.1),vec3(.30,.30,.32),vG*.85);else if(uFl>1.5)d=d*.6+vec3(.30,.32,.36);")

# ---- the gliding crows go home at dusk too: the ones not wanted climb away and are hidden, and come down again at dawn
R("o.position.set(px,q.h+Math.sin(t*.4+i)*1.2,pz);",
  "q.off=Math.max(0,Math.min(1,(q.off||0)+dt*(i<RC.g?-.1:.1)));o.position.set(px,q.h+q.off*70+Math.sin(t*.4+i)*1.2,pz);")
R("o.scale.setScalar(.72)","o.scale.setScalar(q.off>.98?1e-4:.72)")

# ---- crows on the sea wall and stray dogs, set up next to the pigeons
R("    birds=(dt,t)=>{const c=hero.position,on=cam.position.y<120;G.visible=A2.visible=K.visible=on;if(!on)return;",
r"""    // ---- living roadside (blender/patch_road.py): crows on the sea wall, stray dogs napping near you, the breeze in the palms
    const RD=LITE?{c:8,d:6}:{c:14,d:10},ro=new THREE.Object3D(),RC={g:CR},PI2=[];let rFirst=true,rWas=false;
    for(let i=0;i<WL.length-1;i++)if(WL[i].z>2920&&WL[i].z<4460&&WL[i+1].z>2920&&WL[i+1].z<4460)PI2.push(i);
    {let x=0,z=0;for(const i of PI2){x-=WL[i].nx;z-=WL[i].nz}const l=Math.hypot(x,z);if(l>0)U.uWnd.value.set(x/l,z/l,.6,0)}
    const curve=(A,h)=>{let i=1;while(i<A.length-1&&A[i][0]<h)i++;const[a0,v0]=A[i-1],[a1,v1]=A[i];return v0+(v1-v0)*Math.max(0,Math.min(1,(h-a0)/(a1-a0||1)))};
    const WIND=[[0,.5],[4,.35],[6,.18],[8,.3],[11,.5],[14,.72],[17,.95],[19.5,1],[22,.75],[24,.5]],crowsOut=h=>Math.max(0,Math.min(1,(h-6.4)/.8,(18.6-h)/.8));
    // a point on the wall: segment i, t along it, o across it (o<0 towards the sea; the flat top runs from -1.15 to 1.35)
    const wallAt=(i,t,o)=>{const p=WL[i],b=WL[i+1];return[p.x+(b.x-p.x)*t-p.nx*o,p.z+(b.z-p.z)*t-p.nz*o]};
    // a wall segment d0..d1 metres along the wall from you, either way (the wall is long: picking anywhere would rarely land near you)
    let segL=4;{let L=0;for(const i of PI2)L+=Math.hypot(WL[i+1].x-WL[i].x,WL[i+1].z-WL[i].z);if(PI2.length)segL=L/PI2.length||4}
    const nearSeg=(d0,d1)=>{const c=hero.position;let j=0,b=1e18;for(let k=0;k<PI2.length;k++){const p=WL[PI2[k]],d=(p.x-c.x)**2+(p.z-c.z)**2;if(d<b){b=d;j=k}}const o=Math.round((d0+Math.random()*(d1-d0))/segL)*(Math.random()<.5?-1:1);return PI2[Math.max(0,Math.min(PI2.length-1,j+o))]};
    const perch=(d0,d1,hid)=>{const c=hero.position;if(PI2.length)for(let k=0;k<14;k++){const i=nearSeg(d0,d1),[x,z]=wallAt(i,Math.random(),-.8+Math.random()*1.9),d=Math.hypot(x-c.x,z-c.z);if(d>d0&&d<d1&&(!hid||lifeOut(x,z,70)))return{i,x,z}}return null};
    const KC=new THREE.InstancedMesh(PROPS.Pigeon,bm('Pigeon',3),RD.c),KF=new THREE.InstancedMesh(PROPS.Crow,bm('Crow',1),RD.c),CW=[];
    [KC,KF].forEach(m=>{m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.userData.noCast=true;m.count=0;scene.add(m);details.push(m);m.setColorAt(0,cc.setRGB(1,1,1))});
    for(let k=0;k<RD.c;k++)CW.push({s:2,i:0,x:0,y:0,z:0,a:0,t:0,u:1,m:0,vx:0,vy:0,vz:0,tx:0,tz:0,d:0,ft:0,roost:false});
    const crowTick=(dt,c,h,spd)=>{const n=Math.round(RD.c*crowsOut(h)),sc=spd>5?9:4.5;let a=0,b=0;
      CW.forEach((w,k)=>{const want=k<n;
        if(w.s===2){if(!want)return;const p=perch(rFirst?6:25,rFirst?90:100,!rFirst);if(!p)return;w.i=p.i;w.tx=p.x;w.tz=p.z;w.ft=0;w.roost=false;
          if(rFirst){w.s=0;w.x=p.x;w.z=p.z;w.y=1.3;w.a=Math.random()*6.3;w.t=Math.random()*2;w.u=w.t||1;w.m=0}
          else{const g=Math.random()*6.3;w.s=1;w.d=0;w.x=c.x+Math.sin(g)*80;w.z=c.z+Math.cos(g)*80;w.y=28;w.vx=w.vy=w.vz=0}}
        if(w.s===0){const d2=(w.x-c.x)**2+(w.z-c.z)**2;
          if(want&&d2>130*130&&lifeOut(w.x,w.z,70)){w.s=2;return}
          if(!want||(walk.on&&d2<sc*sc&&Math.abs(c.y-1.3)<4)){/* off: further along the wall, or inland to roost */const p=want?perch(18,60,false):null,g=Math.atan2(w.x-c.x,w.z-c.z)+(Math.random()-.5)*1.2;
            w.s=1;w.ft=0;w.roost=!p;w.d=want?Math.random()*.25:Math.random()*20;w.vx=Math.sin(g)*3;w.vz=Math.cos(g)*3;w.vy=3+Math.random()*2;
            if(p){w.i=p.i;w.tx=p.x;w.tz=p.z}else{w.tx=w.x+U.uWnd.value.x*250;w.tz=w.z+U.uWnd.value.y*250}}
          else{w.t-=dt;if(w.t<0){const r=Math.random();w.m=r<.22?1:r<.5?2:r<.64?3:0;w.t=w.u=w.m===1?.32:w.m===2?.45:w.m===3?.7:.8+Math.random()*2.4;
              if(w.m===1){const p=WL[w.i],sd=Math.random()<.5?-1:1;w.hx=p.dx*sd*.22;w.hz=p.dz*sd*.22;w.da=(Math.random()-.5)*1.6}else if(w.m===0&&Math.random()<.5)w.a+=(Math.random()-.5)*1.4}
            const f=1-Math.max(0,w.t)/w.u;let y=1.3,pi=0;
            if(w.m===1){y+=Math.sin(f*Math.PI)*.12;w.x+=w.hx*dt/w.u;w.z+=w.hz*dt/w.u;w.a+=w.da*dt/w.u}else if(w.m===2)pi=Math.sin(f*Math.PI)*.7;else if(w.m===3)pi=-Math.sin(f*Math.PI)*.35;
            ro.position.set(w.x,y,w.z);ro.rotation.set(pi,w.a,0,'YXZ');ro.scale.set(1.12,1.22,1.3);ro.updateMatrix();KC.setMatrixAt(a++,ro.matrix);return}}
        if(w.s===1){if(w.d>0){w.d-=dt;ro.position.set(w.x,w.y,w.z);ro.rotation.set(0,w.a,0,'YXZ');ro.scale.set(1.12,1.22,1.3);ro.updateMatrix();KC.setMatrixAt(a++,ro.matrix);return}
          w.ft+=dt;const dx=w.tx-w.x,dz=w.tz-w.z,l=Math.hypot(dx,dz)||1,land=!w.roost&&l<22,sp=Math.min(10,3+l*.45),q=Math.min(1,dt*1.6);
          w.vx+=(dx/l*sp-w.vx)*q;w.vz+=(dz/l*sp-w.vz)*q;w.vy+=(((land?1.3+l*.18:w.roost?40:8+Math.sin(k*3)*2)-w.y)*.8-w.vy)*q;
          w.x+=w.vx*dt;w.z+=w.vz*dt;w.y+=w.vy*dt;w.a=Math.atan2(w.vx,w.vz);
          if(w.roost){if(w.y>30||(w.x-c.x)**2+(w.z-c.z)**2>120*120){w.s=2;return}}
          else if(l<.9||(w.ft>12&&l<3)){w.s=0;w.x=w.tx;w.z=w.tz;w.y=1.3;w.m=0;w.t=w.u=.4;w.ft=0}
          else if(w.y<1.35)w.y=1.35;
          ro.position.set(w.x,w.y,w.z);ro.rotation.set(-w.vy*.06,w.a,0,'YXZ');ro.scale.setScalar(.62);ro.updateMatrix();KF.setMatrixAt(b,ro.matrix);KF.setColorAt(b++,cc.setRGB(.85,1.1,k*.37%1))}});
      KC.count=a;KF.count=b;KC.instanceMatrix.needsUpdate=KF.instanceMatrix.needsUpdate=true;if(KF.instanceColor)KF.instanceColor.needsUpdate=true};
    // stray dogs lying curled up: body (part 0) breathes, head (part 1) lifts and turns about the neck, tail (part 2) thumps
    const DG=(()=>{const g=new MDK.Geo(),T=(Q,n,sh,pt,cap=true)=>g.tube(Q,n,[sh,pt,0],cap);
      T([[0,.15,-.37,.06],[0,.18,-.26,.135],[0,.19,-.08,.155],[0,.2,.12,.14],[0,.22,.25,.11],[0,.23,.31,.08]],9,1,0);
      for(const sd of[-1,1]){T([[sd*.12,.13,-.24,.085],[sd*.15,.08,-.12,.06],[sd*.13,.05,0,.04],[sd*.1,.035,.06,.03]],6,1,0);T([[sd*.09,.03,.04,.031],[sd*.08,.03,.13,.028]],5,2,0);
        T([[sd*.075,.12,.23,.05],[sd*.075,.06,.34,.04],[sd*.07,.035,.45,.032]],6,1,0);T([[sd*.07,.033,.44,.033],[sd*.07,.03,.55,.03]],5,2,0)}
      T([[0,.23,.28,.085],[0,.19,.37,.08],[0,.15,.44,.075]],7,1,1,false);T([[0,.15,.43,.085],[0,.145,.5,.08],[0,.13,.56,.062]],8,1,1,false);
      T([[0,.13,.555,.062],[0,.115,.62,.045],[0,.105,.665,.03]],7,.72,1);T([[0,.105,.66,.028],[0,.105,.69,.013]],5,-1,1);
      for(const sd of[-1,1])T([[sd*.045,.2,.47,.03],[sd*.055,.25,.465,.017],[sd*.06,.28,.46,.003]],4,.8,1);
      T([[0,.17,-.36,.035],[.08,.11,-.44,.03],[.17,.055,-.42,.025],[.23,.04,-.32,.02],[.25,.04,-.22,.011]],5,1,2);
      const G2=new THREE.BufferGeometry();G2.setAttribute('position',new THREE.Float32BufferAttribute(g.p,3));G2.setAttribute('normal',new THREE.Float32BufferAttribute(g.n,3));G2.setAttribute('aD',new THREE.Float32BufferAttribute(g.c,3));G2.setIndex(g.i);return G2})();
    const dogM=new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,vertexShader:`attribute vec3 aD;attribute vec4 aS;attribute float aY;uniform float uT;varying vec3 vW,vN,vC;
      vec3 rx(vec3 v,float a){float c=cos(a),s=sin(a);return vec3(v.x,c*v.y-s*v.z,s*v.y+c*v.z);}
      vec3 ry(vec3 v,float a){float c=cos(a),s=sin(a);return vec3(c*v.x+s*v.z,v.y,c*v.z-s*v.x);}
      void main(){vec3 q=position,n=normal,k=vec3(1.);
      #ifdef USE_INSTANCING_COLOR
      k=instanceColor;
      #endif
      if(aD.y<.5){float b=1.+.04*sin(uT*1.7+aS.x*6.28)*(1.-.6*aS.y);q.y=.02+(q.y-.02)*b;q.x*=b;}
      else if(aD.y<1.5){vec3 v=vec3(0.,.23,.28),d=q-v;float u=-aS.y*.8;d=ry(rx(d,u),aY);n=ry(rx(n,u),aY);q=v+d;}
      else{vec3 v=vec3(0.,.17,-.36),d=q-v;float w=aS.z*.45*sin(uT*10.+aS.x*9.);d=ry(d,w);n=ry(n,w);q=v+d;}
      vC=aD.x<0.?vec3(.03):aD.x>1.5?mix(k,vec3(.82,.76,.66),aS.w):k*aD.x;
      vec4 p=instanceMatrix*vec4(q,1.);vW=p.xyz;vN=mat3(instanceMatrix)*n;gl_Position=projectionMatrix*viewMatrix*p;}`,
      fragmentShader:`uniform vec3 uSun,uSunCol,uAmb;uniform float uNight;varying vec3 vW,vN,vC;${FOG}${SHF}
      void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 S=normalize(uSun);float sh=shF(vW+vec3(0.,.1,0.));vec3 c=vC*(uAmb*(.75+.3*N.y)+uSunCol*(.12+max(dot(N,S),0.))*1.25*sh);gl_FragColor=vec4(LIN(c),1.);}`});
    const ND=RD.d,DS=new THREE.InstancedBufferAttribute(new Float32Array(ND*4),4),DY=new THREE.InstancedBufferAttribute(new Float32Array(ND),1);DS.setUsage(THREE.DynamicDrawUsage);DY.setUsage(THREE.DynamicDrawUsage);DG.setAttribute('aS',DS);DG.setAttribute('aY',DY);
    const DM=new THREE.InstancedMesh(DG,dogM,ND);DM.frustumCulled=false;DM.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(DM);details.push(DM);contact(DM,.5,.95,.55,.015);
    ro.position.set(0,-1e4,0);ro.rotation.set(0,0,0);ro.scale.setScalar(1e-4);ro.updateMatrix();for(let k=0;k<ND;k++){DM.setMatrixAt(k,ro.matrix);DM.setColorAt(k,cc.setRGB(1,1,1))}
    const COAT=[[.62,.42,.24],[.70,.53,.33],[.45,.28,.15],[.09,.08,.075],[.78,.70,.58],[.55,.36,.2]],DOG=[];
    for(let k=0;k<ND;k++)DOG.push({on:false,x:0,y:0,z:0,a:0,hu:0,wg:0,yw:0,ly:0,lk:3+Math.random()*30,lt:0,al:false,pa:0,ph:Math.random()});
    const dogSpot=(d0,d1,hid)=>{const c=hero.position,C2=STALL.cart||[];for(let k=0;k<16;k++){let x,z,a;
        if(C2.length&&Math.random()<.3){const q=C2[Math.random()*C2.length|0],g=Math.random()*6.3,r=1.6+Math.random();x=q.x+Math.sin(g)*r;z=q.z+Math.cos(g)*r;a=Math.random()*6.3}
        else{if(!PI2.length)continue;const i=nearSeg(d0,d1),p=WL[i];if(!(p.w>3.6))continue;[x,z]=wallAt(i,Math.random(),2.15+Math.random()*Math.min(1.4,p.w-3.4));a=p.a+(Math.random()<.5?0:Math.PI)+(Math.random()-.5)*.6}
        const d=Math.hypot(x-c.x,z-c.z);if(d<d0||d>d1||onRoad(x,z,.5)||inB(x,z)||(hid&&!lifeOut(x,z,60))||DOG.some(e=>e.on&&Math.hypot(e.x-x,e.z-z)<3))continue;return{x,z,a}}return null};
    const dogTick=(dt,t,c,h,spd)=>{let ch=false;const nt=h>=21||h<5.2;
      DOG.forEach((g,k)=>{if(!g.on||((g.x-c.x)**2+(g.z-c.z)**2>140*140&&lifeOut(g.x,g.z,70))){const p=dogSpot(rFirst?6:30,rFirst?90:100,!rFirst);
          if(p){g.on=true;g.x=p.x;g.z=p.z;g.a=p.a;g.y=hgt(p.x,p.z)+.535;g.hu=g.wg=g.yw=0;g.al=Math.random()<.45;g.pa=Math.random()<.4?.5+Math.random()*.5:0;DM.setColorAt(k,cc.setRGB(...COAT[Math.random()*COAT.length|0]));
            ro.position.set(g.x,g.y,g.z);ro.rotation.set(0,g.a,0);ro.scale.setScalar(.92+Math.random()*.2);ro.updateMatrix();DM.setMatrixAt(k,ro.matrix);ch=true}else if(!g.on)return}
        const dx=c.x-g.x,dz=c.z-g.z,d=Math.hypot(dx,dz),near=walk.on&&d<(spd>5?7:5)&&Math.abs(c.y-g.y)<3;
        g.lk-=dt;if(g.lk<0){g.lk=g.lt>0?8+Math.random()*40:2+Math.random()*3;g.lt=g.lt>0?0:1;g.ly=(Math.random()-.5)*1.6}
        const alert=nt&&g.al;let hu=near||g.lt>0?1:alert?.85:0,yw=0;
        if(near){const an=Math.atan2(dx,dz)-g.a;yw=Math.max(-1.1,Math.min(1.1,Math.atan2(Math.sin(an),Math.cos(an))))}else if(g.lt>0)yw=g.ly;else if(alert)yw=Math.sin(t*.3+k)*.7;
        g.hu+=(hu-g.hu)*Math.min(1,dt*(near&&spd>5?6:2));g.yw+=(yw-g.yw)*Math.min(1,dt*2.5);g.wg+=((near&&d<3.2&&spd<2?1:0)-g.wg)*Math.min(1,dt*2);
        DS.setXYZW(k,g.ph,g.hu,g.wg,g.pa);DY.setX(k,g.yw);if(d<1.2)shove(g.x,g.z,g.y)});
      DS.needsUpdate=DY.needsUpdate=true;if(ch){DM.instanceMatrix.needsUpdate=true;if(DM.instanceColor)DM.instanceColor.needsUpdate=true}};
    const roadTick=(dt,t,on)=>{KC.visible=KF.visible=DM.visible=on;if(!on)return;const h=hourNow(),c=hero.position,spd=walk.on?Math.hypot(walk.v.x,walk.v.z):0;
      if(walk.on&&!rWas){rFirst=true;DOG.forEach(g=>{g.on=false});CW.forEach(w=>{w.s=2})}rWas=walk.on;
      U.uWnd.value.z=curve(WIND,h);RC.g=Math.round(CR*crowsOut(h));crowTick(dt,c,h,spd);dogTick(dt,t,c,h,spd);rFirst=false};
    birds=(dt,t)=>{const c=hero.position,on=cam.position.y<120;G.visible=A2.visible=K.visible=on;roadTick(dt,t,on);if(!on)return;""")

open(P,'w').write(s); print('patch_road ok',len(s))
