// ---- ragdolls for the crowd (blender/real_rag.js, added to marine-drive.html by blender/patch_moves.py, before the moves code).
// When someone in the crowd is knocked down they go limp: 15 points (pelvis, neck, head top, shoulders, elbows, wrists, hips,
// knees, ankles) held together by sticks, thrown the way the hit went, falling under gravity onto the ground (kerbs and
// steps included) with friction, knees and elbows only bending the way they bend. The body's parts (pelvis, chest, head,
// upper and lower arms and legs) follow the points, and each of the person's 52 bones follows its part. The bones go into a
// small float texture (tR, one row per ragdoll) that the crowd shader reads instead of the recorded motions when a person's
// clip number is 100 + their row. After a couple of seconds the body has settled; the crowd code then puts the person where
// the body lies, lying on their back or front, and fades from the ragdoll into the lying-down motion (and later gets them
// up). At most NS ragdolls at once; with none free a knockdown falls back to the old tip-over.
// Rest joints per person come from blender/people_rag.py (RAGJ, put in by patch_moves.py).
const RAG=(()=>{
  const NS=6,NBP=52,TW=NBP*2,data=new Float32Array(TW*NS*4),tex=new THREE.DataTexture(data,TW,NS,THREE.RGBAFormat,THREE.FloatType);
  tex.magFilter=tex.minFilter=THREE.NearestFilter;tex.generateMipmaps=false;tex.needsUpdate=true;
  // points: 0 pelvis, 1 neck, 2 head top, 3-5 left shoulder, elbow, wrist, 6-8 right, 9-11 left hip, knee, ankle, 12-14 right,
  // 15 the front of the chest (it gives the trunk depth, so it can't turn inside out when it lies flat)
  // RAGJ order: neck, shoulder L, elbow L, wrist L, shoulder R, elbow R, wrist R, hip L, knee L, ankle L, hip R, knee R, ankle R
  const PB=[[44,48],5,5,7,8,9,26,27,28,44,45,46,48,49,50],PJ=[[7,10],0,0,1,2,3,4,5,6,7,8,9,10,11,12];
  // the parts: [bones, origin point, axis-from, axis-to]; each bone rides one part
  const PART=[[[0,1],0,0,1],[[2,3,4,6,25],1,0,1],[[5],1,1,2],[[7],3,3,4],[[8,9,...Array.from({length:15},(_,i)=>10+i)],4,4,5],
    [[26],6,6,7],[[27,28,...Array.from({length:15},(_,i)=>29+i)],7,7,8],[[44],9,9,10],[[45,46,47],10,10,11],[[48],12,12,13],[[49,50,51],13,13,14]];
  const BP=new Int8Array(NBP).fill(1);PART.forEach((p,i)=>p[0].forEach(b=>{BP[b]=i}));
  // sticks: pairs of points held at their starting distance (w how firmly), and limits (at least a share of the start distance)
  const ST=[[0,1,1],[1,2,1],[1,3,1],[1,6,1],[3,6,1],[3,4,1],[4,5,1],[6,7,1],[7,8,1],[0,9,1],[0,12,1],[9,12,1],[9,10,1],[10,11,1],[12,13,1],[13,14,1],
    [3,9,1],[6,12,1],[3,12,1],[6,9,1],[1,9,1],[1,12,1],[0,3,1],[0,6,1],[15,0,1],[15,1,1],[15,3,1],[15,6,1],[15,9,1],[15,12,1],[2,3,.5],[2,6,.5],[2,0,.6]];
  const MIN=[[9,11,.55],[12,14,.55],[3,5,.3],[6,8,.3],[2,0,.85],[5,11,.35],[8,14,.35],[11,14,.12],[5,8,.1]];
  const RADIUS=[.11,.09,.11,.08,.06,.05,.08,.06,.05,.09,.07,.06,.09,.07,.06,.1];
  // how much of a hit each point takes (the top of the body more, so they tip back), and how much of the ground's grip
  const TAKE=[.55,.95,1,.85,.75,.65,.85,.75,.65,.45,.28,.15,.45,.28,.15,.8];
  const S=Array.from({length:NS},(_,i)=>({i,on:false,a:null,p:new Float32Array(48),q:new Float32Array(48),L:new Float32Array(ST.length),M:new Float32Array(MIN.length),
    C:Array.from({length:NBP},()=>new THREE.Matrix4()),y0:0,g0:0,x0:0,z0:0,t:0,gy:new Float32Array(16)}));
  const v1=new THREE.Vector3(),v2=new THREE.Vector3(),v3=new THREE.Vector3(),m1=new THREE.Matrix4(),m2=new THREE.Matrix4(),q1=new THREE.Quaternion(),s1=new THREE.Vector3(),G=PART.map(()=>new THREE.Matrix4());
  const P=(s,k,v)=>v.set(s.p[k*3],s.p[k*3+1],s.p[k*3+2]);
  // a part's frame from the points: origin, the axis along it, and a side taken from the body (left, else forward)
  const frame=(s,pt,out)=>{const[,o,a,b]=pt;P(s,b,v1).sub(P(s,a,v2)).normalize();
    const lx=s.p[9]-s.p[18],ly=s.p[10]-s.p[19],lz=s.p[11]-s.p[20];v2.set(lx,ly,lz);if(pt===PART[0]||pt===PART[1])v2.set(s.p[27]-s.p[36],s.p[28]-s.p[37],s.p[29]-s.p[38]).add(v3.set(lx,ly,lz));
    v2.normalize();if(Math.abs(v2.dot(v1))>.92){const ux=s.p[3]-s.p[0],uy=s.p[4]-s.p[1],uz=s.p[5]-s.p[2];v2.set(ly*uz-lz*uy,lz*ux-lx*uz,lx*uy-ly*ux).normalize()}
    v2.addScaledVector(v1,-v2.dot(v1)).normalize();v3.crossVectors(v2,v1);out.makeBasis(v2,v1,v3);P(s,o,v1);out.setPosition(v1);return out};
  // the recorded motion frames, read on the page's side (pplLoad keeps them): bone b of person k in frame f as a matrix
  let FR=null;const boneM=(f,gb,out)=>{const{A,nb,f0}=FR,i=((f-f0)*nb+gb)*2*4;q1.set(A[i]/32767,A[i+1]/32767,A[i+2]/32767,A[i+3]/32767).normalize();
    return out.compose(v1.set(A[i+4]/32767*4,A[i+5]/32767*4,A[i+6]/32767*4),q1,s1.set(1,1,1))};
  const ground=(s,x,z)=>{let g=0;try{g=gAt(x,z)-s.g0}catch(_){g=0}return s.y0+Math.max(-.8,Math.min(.8,g))};
  // start: who (a), which person model (k, 0-13), the frame they're in (f), their instance matrix (M), the push (dx, dz, f)
  const start=(a,k,f,M,dx,dz,force)=>{if(!FR||!(RAGJ&&RAGJ.joints[k]))return-1;const s=S.find(q=>!q.on)||null;if(!s)return-1;const J=RAGJ.joints[k],o=k*NBP;
    for(let i=0;i<15;i++){const b=PB[i],j=PJ[i];if(Array.isArray(b)){v3.set(0,0,0);for(let n=0;n<2;n++){boneM(f,o+b[n],m1);v3.add(v2.fromArray(J[j[n]]).applyMatrix4(m1))}v3.multiplyScalar(.5)}
      else{boneM(f,o+b,m1);v3.fromArray(J[j]);if(i===2)v3.y+=.24;v3.applyMatrix4(m1)}v3.applyMatrix4(M);s.p[i*3]=v3.x;s.p[i*3+1]=v3.y;s.p[i*3+2]=v3.z}
    {const p=s.p,lx=p[9]-p[18]+p[27]-p[36],ly=p[10]-p[19]+p[28]-p[37],lz=p[11]-p[20]+p[29]-p[38],ux=p[3]-p[0],uy=p[4]-p[1],uz=p[5]-p[2];v1.set(ly*uz-lz*uy,lz*ux-lx*uz,lx*uy-ly*ux).normalize();for(let c=0;c<3;c++)p[45+c]=p[3+c]*.6+p[c]*.4+v1.getComponent(c)*.14}
    const h=1/60,up=force*.25;for(let i=0;i<16;i++){const w=TAKE[i]*force;s.q[i*3]=s.p[i*3]-dx*w*h;s.q[i*3+1]=s.p[i*3+1]-up*TAKE[i]*h;s.q[i*3+2]=s.p[i*3+2]-dz*w*h}
    // knees buckle (forward), the hips drop and the arms fly loose, so they crumple rather than tip like a plank
    {const p=s.p,lx=p[9]-p[18]+p[27]-p[36],ly=p[10]-p[19]+p[28]-p[37],lz=p[11]-p[20]+p[29]-p[38],ux=p[3]-p[0],uy=p[4]-p[1],uz=p[5]-p[2];let fx=ly*uz-lz*uy,fz=lx*uy-ly*ux;const fl=Math.hypot(fx,fz)||1;fx/=fl;fz/=fl;
      const kick=(k,vx,vy,vz)=>{s.q[k*3]-=vx*h;s.q[k*3+1]-=vy*h;s.q[k*3+2]-=vz*h};
      for(const k of[10,13])kick(k,fx*1.6,.2,fz*1.6);kick(0,fx*.3,-1.1,fz*.3);for(const k of[9,12])kick(k,0,-.8,0);
      const sx=-fz,sz=fx;for(const[k,sg]of[[5,1],[8,-1],[4,1],[7,-1]]){const r=(.6+Math.random()*1.2)*sg;kick(k,sx*r,1+Math.random(),sz*r)}}
    const d=(A,B)=>Math.hypot(s.p[A*3]-s.p[B*3],s.p[A*3+1]-s.p[B*3+1],s.p[A*3+2]-s.p[B*3+2]);ST.forEach(([A,B],n)=>{s.L[n]=d(A,B)});MIN.forEach(([A,B,r],n)=>{s.M[n]=d(A,B)*r});
    // each bone, kept as it sits on its part: C = part frame at the start, undone, times where the bone was
    PART.forEach((pt,n)=>{frame(s,pt,G[n]).invert()});for(let b=0;b<NBP;b++){boneM(f,o+b,m1);s.C[b].multiplyMatrices(G[BP[b]],m2.multiplyMatrices(M,m1))}
    s.x0=s.p[0];s.z0=s.p[2];s.y0=new THREE.Vector3().setFromMatrixPosition(M).y;s.g0=0;try{s.g0=gAt(s.x0,s.z0)}catch(_){}
    for(let i=0;i<16;i++)s.gy[i]=ground(s,s.p[i*3],s.p[i*3+2]);s.on=true;s.a=a;s.t=0;return s.i};
  // a hit while they're limp: shove the points
  const push=(i,dx,dz,force)=>{const s=S[i];if(!s||!s.on)return;const h=1/60;for(let k=0;k<16;k++){const w=TAKE[k]*force*h;s.q[k*3]-=dx*w;s.q[k*3+1]-=force*.15*TAKE[k]*h;s.q[k*3+2]-=dz*w}};
  const free=i=>{const s=S[i];if(s){s.on=false;s.a=null}};
  // one sixtieth of a second for one ragdoll
  const sub=(s,h)=>{const p=s.p,q=s.q;
    for(let i=0;i<16;i++){const k=i*3;for(let c=0;c<3;c++){const x=p[k+c],v=(x-q[k+c])*.993;q[k+c]=x;p[k+c]=x+v+(c===1?-9.8*h*h:0)}
      // the ground where the point is now; a step up of more than 20 cm in the way is a wall: the point stays where it was
      let g=ground(s,p[k],p[k+2]);if(g>p[k+1]-RADIUS[i]+.2&&g>q[k+1]-RADIUS[i]+.2){p[k]=q[k];p[k+2]=q[k+2];g=ground(s,p[k],p[k+2])}s.gy[i]=g}
    for(let it=0;it<8;it++){
      ST.forEach(([A,B,w],n)=>{const a=A*3,b=B*3,dx=p[b]-p[a],dy=p[b+1]-p[a+1],dz=p[b+2]-p[a+2],d=Math.hypot(dx,dy,dz)||1e-6,e=(d-s.L[n])/d*.5*w;p[a]+=dx*e;p[a+1]+=dy*e;p[a+2]+=dz*e;p[b]-=dx*e;p[b+1]-=dy*e;p[b+2]-=dz*e});
      MIN.forEach(([A,B],n)=>{const a=A*3,b=B*3,dx=p[b]-p[a],dy=p[b+1]-p[a+1],dz=p[b+2]-p[a+2],d=Math.hypot(dx,dy,dz)||1e-6;if(d>=s.M[n])return;const e=(d-s.M[n])/d*.5;p[a]+=dx*e;p[a+1]+=dy*e;p[a+2]+=dz*e;p[b]-=dx*e;p[b+1]-=dy*e;p[b+2]-=dz*e});
      // knees bend forwards (the body's forward is left x up); elbows are only kept from folding shut
      const lx=p[9]-p[18]+p[27]-p[36],ly=p[10]-p[19]+p[28]-p[37],lz=p[11]-p[20]+p[29]-p[38],ux=p[3]-p[0],uy=p[4]-p[1],uz=p[5]-p[2];
      let fx=ly*uz-lz*uy,fy=lz*ux-lx*uz,fz=lx*uy-ly*ux;const fl=Math.hypot(fx,fy,fz)||1;fx/=fl;fy/=fl;fz/=fl;
      for(const[A,K,B,sg]of[[9,10,11,1],[12,13,14,1]]){const k=K*3,mx=(p[A*3]+p[B*3])/2,my=(p[A*3+1]+p[B*3+1])/2,mz=(p[A*3+2]+p[B*3+2])/2,e=((p[k]-mx)*fx+(p[k+1]-my)*fy+(p[k+2]-mz)*fz)*sg;
        if(e<0){p[k]-=fx*e*sg;p[k+1]-=fy*e*sg;p[k+2]-=fz*e*sg}}
      // the ground: kept above it, and gripping where it touches
      for(let i=0;i<16;i++){const k=i*3,g=s.gy[i]+RADIUS[i];if(p[k+1]<g){p[k+1]=g;q[k]+=(p[k]-q[k])*.35;q[k+2]+=(p[k+2]-q[k+2])*.35;if(q[k+1]<g)q[k+1]=g}}}};
  let acc=0;
  const step=dt=>{if(!S.some(s=>s.on))return;acc=Math.min(acc+dt,1/20);
    for(const s of S)if(s.on&&s.t>7){const a=s.a;free(s.i);if(a){a.rgs=a.rgt=null;if(a.clip>=100){a.clip=a.prev=22;a.bl=1}}}
    for(const s of S)if(s.on)s.t+=dt;
    while(acc>=1/60){acc-=1/60;for(const s of S)if(s.on)sub(s,1/60)}};
  // the crowd code says where the person is drawn this frame (their instance matrix); the bones are put in that frame
  const draw=(i,M)=>{const s=S[i];if(!s||!s.on)return;m1.copy(M).invert();PART.forEach((pt,n)=>{G[n].multiplyMatrices(m1,frame(s,pt,m2))});
    for(let b=0;b<NBP;b++){m2.multiplyMatrices(G[BP[b]],s.C[b]);m2.decompose(v1,q1,s1);const o=(i*TW+b*2)*4;data[o]=q1.x;data[o+1]=q1.y;data[o+2]=q1.z;data[o+3]=q1.w;data[o+4]=v1.x;data[o+5]=v1.y;data[o+6]=v1.z;data[o+7]=0}
    tex.needsUpdate=true};
  // where the body lies, to stand them up from: feet between the ankles, the way the body points, back or front up
  const lie=i=>{const s=S[i],p=s.p,fx=(p[33]+p[42])/2,fz=(p[35]+p[44])/2,hx=p[6],hz=p[8];
    const lx=p[9]-p[18]+p[27]-p[36],ly=p[10]-p[19]+p[28]-p[37],lz=p[11]-p[20]+p[29]-p[38],ux=p[3]-p[0],uy=p[4]-p[1],uz=p[5]-p[2],back=p[46]>(p[1]+p[4])/2;
    const yaw=back?Math.atan2(fx-hx,fz-hz):Math.atan2(hx-fx,hz-fz);return{x:fx,z:fz,yaw,back}};
  const head=(i,v)=>{const s=S[i];return s&&s.on?v.set(s.p[6],s.p[7],s.p[8]):null};
  // the instance matrix the crowd code draws someone with
  const MM=new THREE.Matrix4(),EE=new THREE.Euler(),QQ=new THREE.Quaternion(),VV=new THREE.Vector3(),SS=new THREE.Vector3();
  const mat=(x,y,z,tl,yaw,rl,sc)=>MM.compose(VV.set(x,y,z),QQ.setFromEuler(EE.set(-tl,yaw,rl,'YXZ')),SS.setScalar(sc));
  if(typeof PPU!=='undefined'&&PPU.tR)PPU.tR.value=tex;
  const HV=new THREE.Vector3();
  return{HV,mat,tex,start,push,free,step,draw,lie,head,set frames(v){FR=v},get frames(){return FR},S,NS}})();
