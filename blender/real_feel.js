// ---- game feel (blender/real_feel.js, added to marine-drive.html by blender/patch_feel.py, run last by blender/md.sh)
// Small touches that make moving and fighting feel weighty, all in code and cheap enough for low-end phones:
// - the camera's aim point trails the hero a little (never more than about half a metre) and eases up and down with jumps,
//   so the hero leads the frame when you set off and the view doesn't jerk on steps, kerbs and landings
// - landing dips the camera a touch, more for a bigger drop, and springs back
// - landings kick up a ring of dust (and so does stopping hard from a sprint or turning sharply), one draw for all of it
// - the hero leans a little into speeding up and back when braking
// - a landed hit shakes the camera with smooth noise instead of frame-to-frame jitter, and pinches the view for an instant
self.FEEL=(()=>{
  const N=LITE?20:36,tg=new THREE.Vector3(),last=new THREE.Vector3(1e9,0,0);let dipY=0,dipV=0,tilt=0,hvP=0,acc=0,skidT=0,shP=0,ph=Math.random()*9;
  // ---- the dust: a pool of soft round billboards, drawn as one instanced mesh
  const P=[];for(let i=0;i<N;i++)P.push({p:new THREE.Vector3(),v:new THREE.Vector3(),t:1,L:1,s0:.3,s1:.8,a:0});
  const geo=new THREE.InstancedBufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-.5,-.5,0,.5,-.5,0,.5,.5,0,-.5,.5,0]),3));geo.setIndex([0,1,2,0,2,3]);
  const iP=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4),iA=new THREE.InstancedBufferAttribute(new Float32Array(N),1);iP.setUsage(THREE.DynamicDrawUsage);iA.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('iP',iP);geo.setAttribute('iA',iA);geo.instanceCount=0;
  const mat=new THREE.ShaderMaterial({uniforms:{uNight:U.uNight},transparent:true,depthWrite:false,
    vertexShader:`attribute vec4 iP;attribute float iA;varying vec2 vU;varying float vA;void main(){vec4 m=viewMatrix*vec4(iP.xyz,1.);m.xy+=position.xy*iP.w;vU=position.xy;vA=iA;gl_Position=projectionMatrix*m;}`,
    fragmentShader:`uniform float uNight;varying vec2 vU;varying float vA;void main(){float r=length(vU)*2.;float a=1.-smoothstep(.15,1.,r);a*=a*vA;if(a<.004)discard;gl_FragColor=vec4(mix(vec3(.80,.74,.64),vec3(.19,.2,.24),uNight),a);}`});
  const dust=new THREE.Mesh(geo,mat);dust.frustumCulled=false;dust.renderOrder=2;dust.userData.noCast=true;dust.visible=false;scene.add(dust);
  let nx=0;const puff=(x,y,z,vx,vz,a,s0,s1,L)=>{const q=P[nx];nx=(nx+1)%N;q.p.set(x,y,z);q.v.set(vx,.35+Math.random()*.5,vz);q.t=0;q.L=L;q.a=a;q.s0=s0;q.s1=s1};
  // a ring at the feet: n puffs, flung out at speed sp, carried a bit along the hero's own motion
  const ring=(p,n,sp,a,sz,v)=>{const o=Math.random()*6.283,cx=v?v.x*.25:0,cz=v?v.z*.25:0;
    for(let i=0;i<n;i++){const b=o+i/n*6.283+(Math.random()-.5)*.4,k=sp*(.7+Math.random()*.6),r=.15+Math.random()*.15;
      puff(p.x+Math.sin(b)*r,p.y+.12+Math.random()*.08,p.z+Math.cos(b)*r,Math.sin(b)*k+cx,Math.cos(b)*k+cz,a*(.75+Math.random()*.5),sz*.5,sz*(1.6+Math.random()*.6),.55+Math.random()*.35)}};
  const ground=g=>g>-1;
  // touching down (imp: the falling speed, m/s)
  const land=(imp,p,v,g)=>{if(imp<4.5)return;const k=Math.min(1,(imp-4.5)/15);dipV-=Math.min(4.5,(imp-3)*.3);if(ground(g))ring(p,Math.round(LITE?5+k*5:7+k*9),1.3+k*2.6,.32+k*.3,.45+k*.4,v)};
  // on foot, every step: a scuff of dust when you stop hard from a run or swing round sharply at speed
  const onFoot=(v,mv,im,hv,p,dt)=>{skidT-=dt;if(hv<5.6||skidT>0)return;const d=im?(mv.x*v.x+mv.z*v.z)/hv:-1;
    if(!im||d<-.35){skidT=.45;const bx=-v.x/hv,bz=-v.z/hv,g=gAt(p.x,p.z);if(!ground(g))return;
      for(let i=0;i<(LITE?3:5);i++){const s=(Math.random()-.5)*1.4;puff(p.x+bz*s*.25,g+.1,p.z-bx*s*.25,v.x*.35+bz*s+bx*.4,v.z*.35-bx*s+bz*.4,.26,.3,.95,.5)}}};
  // the camera's aim point: trails the hero (t: where it would be), springs on landings, snaps on a teleport
  const aim=(t,dt)=>{if(t.distanceToSquared(last)>36)tg.copy(t);last.copy(t);
    const fly=walk.fly,kh=fly?20:9,kv=fly?20:walk.onG?10:5.5,eh=1-Math.exp(-dt*kh),ev=1-Math.exp(-dt*kv);
    tg.x+=(t.x-tg.x)*eh;tg.z+=(t.z-tg.z)*eh;tg.y+=(t.y-tg.y)*ev;
    const mh=fly?.3:.5,dx=tg.x-t.x,dz=tg.z-t.z,d=Math.hypot(dx,dz);if(d>mh){tg.x=t.x+dx/d*mh;tg.z=t.z+dz/d*mh}tg.y=Math.max(t.y-.7,Math.min(t.y+.7,tg.y));
    dipV+=(-130*dipY-2*.8*Math.sqrt(130)*dipV)*Math.min(dt,.05);dipY+=dipV*Math.min(dt,.05);dipY=Math.max(-.35,Math.min(.2,dipY));
    t.set(tg.x,tg.y+dipY,tg.z)};
  // the hit shake: smooth noise, plus a quick pinch of the view when a new hit lands (called after the camera is placed)
  const shake=(c,dt,s)=>{if(s>shP+.1)c.fov-=1.6+s*2.2;shP=s;if(!(s>0))return;ph+=dt;const a=s*s;
    c.translateX((Math.sin(ph*31)*.6+Math.sin(ph*53+1.3)*.4)*a*.09);c.translateY((Math.sin(ph*37+2.1)*.6+Math.sin(ph*59+.4)*.4)*a*.07);c.rotateZ((Math.sin(ph*27+.7)*.6+Math.sin(ph*43+2.9)*.4)*a*.028)};
  // every frame: the dust, and the lean that follows speeding up and braking
  const step=dt=>{if(dt<=0)return;const v=walk.v,hv=Math.hypot(v.x,v.z),m=MOVES.state.m,on=walk.onG&&!walk.fly&&!walk.swing&&!walk.drive&&!walk.ride&&!walk.boat&&!m&&!PK.on();
    acc+=((on?(hv-hvP)/dt:0)-acc)*Math.min(1,dt*8);hvP=hv;tilt=Math.max(-.08,Math.min(.06,acc*.011))*(on?1:0);
    let n=0;const A=iP.array,B=iA.array;for(const q of P){if(q.t>=q.L)continue;q.t+=dt;if(q.t>=q.L)continue;const u=q.t/q.L,f=Math.exp(-dt*3.2);
      q.v.x*=f;q.v.z*=f;q.v.y*=Math.exp(-dt*1.5);q.p.addScaledVector(q.v,dt);
      A[n*4]=q.p.x;A[n*4+1]=q.p.y;A[n*4+2]=q.p.z;A[n*4+3]=q.s0+(q.s1-q.s0)*(1-(1-u)*(1-u));B[n]=q.a*Math.min(1,q.t/.06)*Math.pow(1-u,1.6);n++}
    geo.instanceCount=n;dust.visible=n>0;if(n){iP.needsUpdate=true;iA.needsUpdate=true}};
  return{land,onFoot,aim,shake,step,tilt:()=>tilt}})();
