p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
# ---- landmark models
R("  const polys=C.b.map(b=>[b[0],b[1],b.slice(2)]);","""  const polys=C.b.map(b=>[b[0],b[1],b.slice(2)]);
  const LMX=new Map();for(const k in LM3)if(C.lm&&C.lm[k]!=null){const i=C.lm[k],q=polys[i][2];let x=0,z=0;for(let a=0;a<q.length;a+=2){x+=q[a];z+=q[a+1]}x/=q.length/2;z/=q.length/2;LMX.set(i,[k,x,z]);
    const sl=LM3[k].solid;if(sl)sl.forEach((r,n)=>{const g=r.slice(1).map((v,a)=>v+(a%2?z:x));if(n)LMX.set(polys.push([r[0],3,g])-1,null);else polys[i]=[r[0],3,g]})}""")
R("    topY[pi]=y1-.9;\n","    topY[pi]=y1-.9;if(LMX.has(pi)){topY[pi]=y1;return}\n")
import re
for k in ('CST','BMC','Taj','Museum','Gateway'):
    R("  if(LMK.%s!=null){"%k,"  if(LMK.%s!=null&&!LM3.%s){"%(k,k))
R("  // ---- Landmarks: domes, towers","""  // ---- Modelled landmarks (Blender), flat-shaded in the page's own light
  const b64=(t,T)=>{const b=atob(t),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new T(u.buffer)},lmSolid=[];
  const lmMat=new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,extensions:{derivatives:true},vertexShader:`attribute vec3 aC;varying vec3 vW,vC;void main(){vec4 w=modelMatrix*vec4(position*.01,1.);vW=w.xyz;vC=aC;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,uFog;uniform float uNight,uFogD;varying vec3 vW,vC;${FOG}${NOISE}${SHF}
    void main(){vec3 n=normalize(cross(dFdx(vW),dFdy(vW)));if(dot(n,cameraPosition-vW)<0.)n=-n;float gl=step(.96,vC.r)*step(vC.b,.6),nr=1.-smoothstep(60.,220.,length(vW-cameraPosition));
    vec3 c=vC*(.86+.28*vn(vec2((vW.x+vW.z)*.9,vW.y*.25)))*(1.-.10*nr*step(fract(vW.y/.62),.06)*step(abs(n.y),.4));
    vec3 col=c*(uAmb*(1.0+.25*n.y)+vec3(.10,.07,.12)*(1.-uNight*.5)+uSunCol*max(dot(n,uSun),0.)*1.35*shF(vW+n*.6))+c*vec3(1.,.72,.42)*uNight*.34*(1.-smoothstep(0.,34.,vW.y));
    col=mix(col,vec3(1.,.70,.36)*(.62+.75*uNight),gl);gl_FragColor=vec4(mix(col,uFog,fogF(vW)),1.);}`});
  LMX.forEach(v=>{if(!v)return;const[k,x,z]=v,D=LM3[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(b64(D.p,Int16Array),3));g.setAttribute('aC',new THREE.BufferAttribute(b64(D.c,Uint8Array),3,true));g.setIndex(new THREE.BufferAttribute(b64(D.i,Uint32Array),1));
    const m=new THREE.Mesh(g,[lmMat][0]);m.position.set(x,hgt(x,z)+.5,z);m.frustumCulled=false;m.scale.setScalar(1);scene.add(m);m.userData.cm=true;
    const r={CST:[6.8,30],Taj:[9,24],BMC:[5,43],Museum:[10,20]}[k];if(r)lmSolid.push([x+D.core[0],z+D.core[1],r[0],m.position.y+C.b[LMK[k]][0]+r[1]])});

  // ---- Landmarks: domes, towers""")
# positions are stored in centimetres: give the shadow pass a matching depth material
R("  scene.overrideMaterial=dMat;ren.setRenderTarget(sRT);ren.render(scene,sCam);","  const cms=scene.children.filter(o=>o.userData.cm);for(const m of cms){m.scale.setScalar(.01);m.updateMatrixWorld()}\n  scene.overrideMaterial=dMat;ren.setRenderTarget(sRT);ren.render(scene,sCam);for(const m of cms){m.scale.setScalar(1);m.updateMatrixWorld()}")
R("const details=[],PROPS={};","const details=[],PROPS={};let LM3={},walkMat=null,crowd=null;")
R("   const walkMat=()=>{","   walkMat=()=>{")
# ---- solid street objects
R("  const hitAt=(x,z,y)=>{for(const[ox,oz]of[[0,0],[.35,0],[-.35,0],[0,.35],[0,-.35]])if(topAt(x+ox,z+oz)>y+.45)return true;return false};",
"""  const OB=new Map(),solid=(x,z,a,hx,hz,top)=>{const e=[x,z,Math.cos(a),Math.sin(a),hx,hz,top],r=Math.hypot(hx,hz)+.5;for(let i=Math.floor((x-r)/8);i<=Math.floor((x+r)/8);i++)for(let j=Math.floor((z-r)/8);j<=Math.floor((z+r)/8);j++){const k=i+','+j;let A=OB.get(k);if(!A)OB.set(k,A=[]);A.push(e)}};
  const objTop=(x,z,m=0)=>{let t=-9;for(const[ox,oz,c,s,hx,hz,h]of OB.get(Math.floor(x/8)+','+Math.floor(z/8))||[]){const dx=x-ox,dz=z-oz;if(h>t&&Math.abs(dx*c-dz*s)<hx+m&&Math.abs(dx*s+dz*c)<hz+m)t=h}return t};
  // 2 = building, 1 = something small enough to vault
  const hitAt=(x,z,y)=>{for(const[ox,oz]of[[0,0],[.35,0],[-.35,0],[0,.35],[0,-.35]])if(topAt(x+ox,z+oz)>y+.45)return 2;return objTop(x,z,.3)>y+.45?1:0};
  lmSolid.forEach(([x,z,r,t])=>solid(x,z,0,r*.85,r*.85,t));""")
R("world={blocked,","world={objTop,blocked,")
R("hgt(x,z)+.5:-3,world.topAt(x,z));","hgt(x,z)+.5:-3,world.topAt(x,z),world.objTop(x,z));")
R("  if(world.hitAt(nx,p.z,ny)){nx=p.x;v.x=0;hitW=true}else if","  const in1=world.hitAt(p.x,p.z,p.y)===1,bump=h=>{if(h===2){hitW=true;return true}if(h!==1||in1)return false;const t=world.objTop(p.x+(nx-p.x)*4,p.z+(nz-p.z)*4,.5)-p.y;if(run&&im>0&&walk.onG&&t<1.7){v.y=6.6;walk.onG=false}return true};\n  if(bump(world.hitAt(nx,p.z,ny))){nx=p.x;if(hitW||walk.onG)v.x=0}else if")
R("  if(world.hitAt(nx,nz,ny)){nz=p.z;v.z=0;hitW=true}else if","  if(bump(world.hitAt(nx,nz,ny))){nz=p.z;if(hitW||walk.onG)v.z=0}else if")
# ---- traffic brakes for the hero and shoves him aside rather than passing through
R("cars.forEach((k,n)=>{k.s+=k.dir*k.v*dt;","cars.forEach((k,n)=>{k.g=k.g==null?1:k.g+((k.stop?0:1)-k.g)*Math.min(1,dt*(k.stop?6:1.5));k.s+=k.dir*k.v*k.g*dt;")
R("S=SZ[k.ty];\n","""S=SZ[k.ty];k.stop=false;
    if(walk.on){const hp=hero.position,hx=hp.x-x,hz=hp.z-z,lf=hx*dx+hz*dz,ls=hx*dz-hz*dx,hw=S[0]/2+.3,hl=S[2]/2+.3;if(Math.abs(lf)<hl+9&&Math.abs(ls)<hw+.7&&hp.y<yb+S[1]+.6&&hp.y>yb-2){if(lf>0)k.stop=true;
      if(Math.abs(lf)<hl&&Math.abs(ls)<hw){const q=(ls<0?-1:1)*(hw-Math.abs(ls)),px=hp.x+dz*q,pz=hp.z-dx*q;if(!world.blocked(px,pz)){hp.x=px;hp.z=pz}}}}
""")
# ---- promenade walkers: nudge apart
R("po.position.set(x,y,z);po.rotation.set(0,a.sit","if(walk.on)shove(x,z,y);po.position.set(x,y,z);po.rotation.set(0,a.sit")
R("const build=(C,img)=>{\n","const shove=(x,z,y)=>{const h=hero.position,dx=h.x-x,dz=h.z-z,d=Math.hypot(dx,dz);if(d<.55&&d>.01&&Math.abs(h.y-y)<1.5){const q=(.55-d)/d,nx=h.x+dx*q,nz=h.z+dz*q;if(world&&!world.blocked(nx,nz)){h.x=nx;h.z=nz}}};\nconst build=(C,img)=>{\n")
# ---- register solids and add street crowds
R("  // invented shop names, painted on boards","""  {const SD={Shop:[1.8,.42,.4,3.8],Shutter:[1.8,.42,.4,3.8],Cart:[.6,1,0,1.3],Tea:[.95,.5,0,1.1],Scooter:[.28,.9,0,1.0],Bench:[1,.28,0,.5],Bin:[.3,.3,0,.95],Rail:[1.2,.08,0,1.0]};
   for(const k in SD)It[k].forEach(t=>{const[a,b,f,h]=SD[k];solid(t.x+Math.sin(t.a)*f,t.z+Math.cos(t.a)*f,t.a,a,b,t.y+h)});parked.forEach(t=>solid(t.x,t.z,t.a,.8,1.9,t.y+1.46))}
  // people on the pavements, recycled around the camera
  {const W=[],G=new Map(),GS=50;[['tertiary',7],['secondary',10],['primary',14]].forEach(([k,w])=>(C.roads[k]||[]).forEach(l=>{const cum=[0];for(let i=2;i<l.length;i+=2)cum.push(cum[cum.length-1]+Math.hypot(l[i]-l[i-2],l[i+1]-l[i-1]));const len=cum[cum.length-1];if(len<25)return;const id=W.push({l,cum,len,w})-1;
     for(let s=4;s<len;s+=10){let i=1;while(i<cum.length-1&&cum[i]<s)i++;const t=(s-cum[i-1])/(cum[i]-cum[i-1]||1),x=l[2*i-2]+(l[2*i]-l[2*i-2])*t,z=l[2*i-1]+(l[2*i+1]-l[2*i-1])*t;if(!isLand(x,z))continue;const ky=Math.floor(x/GS)+','+Math.floor(z/GS);let A=G.get(ky);if(!A)G.set(ky,A=[]);A.push(id,s)}}));
   const NC2=330,per=NC2/3,CL=[0xa8434a,0xc9943c,0x4d7a5c,0x3f5f8f,0xc9c0ae,0x7a4a7e,0xb8684a,0x3f8a86,0xd0ccc4,0x4a4a56,0x8f3a3a,0x6f86a8];
   const M3=['Man','Kurta','Saree'].map(k=>{const g=PROPS[k].clone(),m=new THREE.InstancedMesh(g,walkMat(),per);g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(per*2),2));m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(m);return m});
   const Q=[];for(let i=0;i<NC2;i++){Q.push({w:-1,ph:rnd()*6,v:.8+rnd()*.7,sc:.9+rnd()*.2});M3[i%3].setColorAt(i/3|0,tmp.set(CL[rnd()*CL.length|0]))}
   const spawn=(a,R0)=>{const c=cam.position;for(let t=0;t<8;t++){const r=R0+Math.random()*(140-R0),q=Math.random()*6.283,A=G.get(Math.floor((c.x+Math.cos(q)*r)/GS)+','+Math.floor((c.z+Math.sin(q)*r)/GS));if(!A)continue;const j=(Math.random()*A.length/2|0)*2;a.w=A[j];a.s=A[j+1];a.side=Math.random()<.5?1:-1;a.dir=Math.random()<.5?1:-1;a.o=a.to=.7+Math.random()*1.6;a.bad=0;return}a.w=-1};
   crowd=(dt,first)=>{const c=cam.position,on=c.y<230;M3.forEach(m=>{m.visible=on});if(!on)return;
     for(let k=0;k<NC2;k++){const a=Q[k],m=M3[k%3],j=k/3|0;if(a.w<0)spawn(a,first?5:60);let sc=0;
       if(a.w>=0){const w=W[a.w];a.s+=a.dir*a.v*dt;a.ph+=dt*a.v*5;if(a.s<0||a.s>w.len){a.dir*=-1;a.s=Math.max(0,Math.min(w.len,a.s))}
         let i=1;while(i<w.cum.length-1&&w.cum[i]<a.s)i++;const l=w.l,L2=w.cum[i]-w.cum[i-1]||1,t=(a.s-w.cum[i-1])/L2,dx=(l[2*i]-l[2*i-2])/L2,dz=(l[2*i+1]-l[2*i-1])/L2;
         a.o+=(a.to-a.o)*Math.min(1,dt*2);const of=(w.w/2+a.o)*a.side,x=l[2*i-2]+dx*L2*t+dz*of,z=l[2*i-1]+dz*L2*t-dx*of;
         // look one stride ahead and step round whatever is there
         const ax=x+dx*a.dir*1.2,az=z+dz*a.dir*1.2;if(objTop(ax,az,.3)>0)a.to=a.o>1.6?.35:2.9;
         if(inB(x,z)||!isLand(x,z))a.bad+=1;if(a.bad>2||(x-c.x)**2+(z-c.z)**2>155*155)a.w=-1;
         else{const y=hgt(x,z)+.54+Math.abs(Math.sin(a.ph))*.04;if(walk.on)shove(x,z,y);co.position.set(x,y,z);co.rotation.set(0,Math.atan2(dx*a.dir,dz*a.dir),0);sc=a.sc}}
       co.scale.setScalar(sc||1e-4);co.updateMatrix();m.setMatrixAt(j,co.matrix);m.geometry.attributes.aP.setXY(j,a.ph,1)}
     M3.forEach(m=>{m.instanceMatrix.needsUpdate=m.geometry.attributes.aP.needsUpdate=true})}}
  // invented shop names, painted on boards""")
R("if(streetLOD)streetLOD();","if(streetLOD)streetLOD();if(crowd)crowd(dt);")
R("getGLB('models/street.gltf.json')]).then(([C,img,HG,VG,PG,SG])=>{","getGLB('models/street.gltf.json'),getJSON('models/landmarks.json')]).then(([C,img,HG,VG,PG,SG,LJ])=>{LM3=LJ;")
open(p,'w').write(s)
