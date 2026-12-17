var PCL=[0xeeece6,0x1f2127,0x31405f,0xb9563c,0x6f7a63,0x8fa6c4,0xc7a23c,0x7e6aa0,0x9fc0c4,0x7d3f5a,0xc9b79c,0x2f6f6a,0xa8383a,0x4f7fb5,0xd98a5a,0x55604a,0xd7a6b0,0x8a8d92,0x5a3a2c,0xbfd0a8,0x243a35,0xd8d2c4];
// People: skeletons from a texture, and what the crowd on the Marine Drive promenade does. Clip order as in real_people.py
const CLP={idle:0,walk:1,sit:2,run:3,stroll:4,walkchat:5,walktext:6,walkphone:7,look:8,talk:9,talk2:10,listen:11,laugh:12,text:13,phone:14,wave:15,sitlook:16,sittalk:17};
const PPK=Array.from({length:14},(_,i)=>'P'+i),PPF=PPK.map(k=>k+'Far'),PPM={},PPU={tV:{value:null},nb:{value:1},uCl:{value:Array.from({length:18},()=>new THREE.Vector3(0,1,1))}};let PPD=null,PPJ=null;
const pplLoad=()=>Promise.all([fetch('assets/real/people/people.json?v=3').then(r=>r.json()),fetch('assets/real/people/people.bin?v=3').then(r=>r.arrayBuffer())]).then(([J,B])=>{PPJ=J;let o=0;const n=J.w*J.h*4,v=new Int16Array(B,0,n);o=n*2;
 const t=new THREE.DataTexture(v,J.w,J.h,THREE.RGBAIntegerFormat,THREE.ShortType);t.internalFormat='RGBA16I';t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.needsUpdate=true;PPU.tV.value=t;PPU.nb.value=J.nb;Object.values(J.clips).forEach((c,i)=>PPU.uCl.value[i].set(c[0],c[1],c[2]));
 const rd=(T,k)=>{const a=new T(B.slice(o,o+J.nv*k*T.BYTES_PER_ELEMENT));o+=J.nv*k*T.BYTES_PER_ELEMENT;return a},rp=rd(Int16Array,3),uv=rd(Uint16Array,2),bi=rd(Uint16Array,4),nr=rd(Int8Array,4),bw=rd(Uint8Array,4),ix=new Uint16Array(B.slice(o));let io=0;
 J.parts.forEach(q=>{const g=new THREE.BufferGeometry(),P=new Float32Array(q.nv*3),cut=(A,k)=>A.slice(k*q.base,k*(q.base+q.nv));for(let i=0;i<P.length;i++)P[i]=rp[3*q.base+i]/32767*4;
  g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('uv',new THREE.BufferAttribute(cut(uv,2),2,true));g.setAttribute('aB',new THREE.BufferAttribute(cut(bi,4),4));g.setAttribute('aN',new THREE.BufferAttribute(cut(nr,4),4,true));g.setAttribute('aW',new THREE.BufferAttribute(cut(bw,4),4,true));g.setIndex(new THREE.BufferAttribute(ix.slice(io,io+q.ni),1));io+=q.ni;g.name=q.n;PROPS[q.n]=g})});
// aP: x phase, y clip (-1 sit, 0 stand, 1 walk, then CLP), z head turn (0 none, else hundredths of yaw and a fraction of pitch), w 1 or -(old clip+1+mix)
const PPV=`precision highp isampler2D;uniform isampler2D tV;uniform int nb;uniform float uT;uniform vec3 uCl[18];uniform vec4 uHd;attribute vec4 aN,aB,aW,aP;
 vec4 bT(int f,float b,int k){int i=(f*nb+int(b+.5))*2+k;return vec4(texelFetch(tV,ivec2(i%2048,i/2048),0))/32767.;}
 vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
 void bone(int a,int b,float f,float j,float w,vec3 r,inout vec3 p,inout vec3 n){vec4 q=bT(a,j,0),q2=bT(b,j,0);q=normalize(mix(q,dot(q,q2)<0.?-q2:q2,f));p+=w*(qr(q,r)+4.*mix(bT(a,j,1).xyz,bT(b,j,1).xyz,f));n+=w*qr(q,aN.xyz);}
 void clip(int c,out vec3 p,out vec3 n,out vec3 hp){vec3 k=uCl[c];float m=k.y,t;int a,b,s=int(k.x);if(k.z==0.){t=fract(aP.x/(c==5?12.5663706:6.2831853))*m;a=int(t);b=(a+1)%int(m);}else{m-=1.;t=m-abs(mod(uT*k.z+aP.x*7.,2.*m)-m);a=min(int(t),int(m)-1);b=a+1;}
  float f=t-float(a);a+=s;b+=s;p=n=vec3(0.);bone(a,b,f,aB.x,aW.x,position,p,n);if(aW.y>0.)bone(a,b,f,aB.y,aW.y,position,p,n);if(aW.z>0.)bone(a,b,f,aB.z,aW.z,position,p,n);if(aW.w>0.)bone(a,b,f,aB.w,aW.w,position,p,n);
  hp=vec3(0.);if(aP.z>0.&&aN.w>0.&&uHd.w>0.)hp=qr(bT(a,uHd.w-1.,0),uHd.xyz)+4.*bT(a,uHd.w-1.,1).xyz;}
 void pose(out vec3 p,out vec3 n){int c=aP.y<-.5?2:int(aP.y+.5);vec3 h;clip(c,p,n,h);if(aP.w<0.){float v=-aP.w-1.;vec3 p2,n2,h2;clip(int(v),p2,n2,h2);float m=smoothstep(0.,1.,fract(v)/.98);p=mix(p2,p,m);n=mix(n2,n,m);h=mix(h2,h,m);}
  if(aP.z>0.&&aN.w>0.&&uHd.w>0.){float y=(floor(aP.z)/100.-1.5)*aN.w,x=-(fract(aP.z)*1.6-.8)*aN.w,cy=cos(y),sy=sin(y),cx=cos(x),sx=sin(x);p-=h;p=vec3(p.x,p.y*cx-p.z*sx,p.y*sx+p.z*cx);p=vec3(p.x*cy+p.z*sy,p.y,p.z*cy-p.x*sy)+h;n=vec3(n.x,n.y*cx-n.z*sx,n.y*sx+n.z*cx);n=vec3(n.x*cy+n.z*sy,n.y,n.z*cy-n.x*sy);}
  if(uv.x>.9997&&c!=6&&c!=7&&c!=13&&c!=14)p=vec3(0.,.9,0.);n=normalize(n);}`;
//@@
let mdPeople=null;const STALL={cart:[],bench:[]};
// head turn packed for the shader; yaw and pitch in radians, relative to the body
const headP=(y,p)=>Math.round((Math.max(-1.3,Math.min(1.3,y))+1.5)*100)+Math.max(.01,Math.min(.97,(Math.max(-.75,Math.min(.75,p))+.8)/1.6)),angD=(a,b)=>{let d=(a-b)%6.2831853;return d>3.1415927?d-6.2831853:d<-3.1415927?d+6.2831853:d};
// should this person turn the head to the player? Used by every crowd: a.ly, a.lp are the smoothed angles, want/wp what the person would look at otherwise
const heedHero=(a,x,y,z,yaw,dt,want=0,wp=0)=>{const h=hero.position,dx=h.x-x,dz=h.z-z,d2=dx*dx+dz*dz;a.lt=(a.lt||0)-dt;if(walk.on){const up=mdShow(),r=up?55:7.5,rel=angD(Math.atan2(dx,dz),yaw);
    if(d2<r*r&&Math.abs(rel)<(up?2.2:1.75)){if(a.lt<-(a.cd||0)){a.cd=5+Math.random()*9;a.lt=Math.random()<(up?.9:.55)?1.2+Math.random()*(up?5:2.2):0}if(a.lt>0){want=rel;wp=Math.atan2(h.y-y,Math.sqrt(d2)+.3);a.see=true}else a.see=false}else a.see=false}
  const k=Math.min(1,dt*5.5);a.ly=(a.ly||0)+(Math.max(-1.25,Math.min(1.25,want))-(a.ly||0))*k;a.lp=(a.lp||0)+(wp-(a.lp||0))*k;return headP(a.ly,a.lp)};
// the player is doing something worth stopping for
const mdShow=()=>walk.on&&(walk.fly||!!walk.swing||hero.position.y>7);
const mdCrowd=({promP,promW0,objTop,onRoad})=>{
  const I=[];for(let i=promW0;i<promP.length/5;i++)I.push(i);if(I.length<8)return null;I.sort((a,b)=>promP[5*a+1]-promP[5*b+1]);
  const T=[];let S=0;I.forEach((i,k)=>{const b=5*i,q={x:promP[b],z:promP[b+1],lx:promP[b+3],lz:-promP[b+2],w:promP[b+4]};if(k){const p=T[T.length-1],d=Math.hypot(q.x-p.x,q.z-p.z);if(d<2||d>60)return;S+=d}q.S=S;T.push(q)});const LEN=S;
  const R=Math.random,pick=A=>A[R()*A.length|0],P={};
  // place on the promenade: S metres along, o metres towards the sea
  const at=(s,o)=>{let a=0,b=T.length-1;while(b-a>1){const m=(a+b)>>1;if(T[m].S<=s)a=m;else b=m}const p=T[a],q=T[b],f=Math.max(0,Math.min(1,(s-p.S)/(q.S-p.S||1))),lx=p.lx+(q.lx-p.lx)*f,lz=p.lz+(q.lz-p.lz)*f;P.w=p.w+(q.w-p.w)*f;P.lx=lx;P.lz=lz;P.x=p.x+(q.x-p.x)*f+lx*o;P.z=p.z+(q.z-p.z)*f+lz*o;P.tx=(q.x-p.x)/(q.S-p.S||1);P.tz=(q.z-p.z)/(q.S-p.S||1);return P};
  const inv=(x,z)=>{let b=1e9,k=0;for(let i=0;i<T.length;i++){const d=(T[i].x-x)**2+(T[i].z-z)**2;if(d<b){b=d;k=i}}const p=T[k],q=T[k+1]||T[k-1],l=q.S-p.S||1,tx=(q.x-p.x)/l,tz=(q.z-p.z)/l;return[p.S+(x-p.x)*tx+(z-p.z)*tz,(x-p.x)*p.lx+(z-p.z)*p.lz,Math.sqrt(b)]};
  const CLS=PCL.map(c=>new THREE.Color(c)),SP=PPJ.stride,RUN=[0,1,2,3,4,8,10,11];
  // dealt like cards, so neighbours are different people in different clothes
  const KB=[],CB=[],deal=(b,n)=>{if(!b.length){for(let i=0;i<n;i++)b.push(i);for(let i=n-1;i>0;i--){const j=R()*(i+1)|0,t=b[i];b[i]=b[j];b[j]=t}}return b.pop()};
  const mk=(g,kind)=>({g,k:kind==null?deal(KB,14):kind,c:CLS[deal(CB,CLS.length)],sc:.90+R()*.17,ph:R()*6.28,clip:0,prev:0,bl:1,s:0,o:0,off:0,dg:0,yaw:0,v:0,y:.53,t:R()*3,ct:0,ly:0,lp:0,hs:R()});
  const set=(a,c)=>{if(a.clip!==c&&a.bl>=1){a.prev=a.clip;a.clip=c;a.bl=0}};
  // ---- groups: everybody belongs to one, even alone
  const G=[],ROLE=[['walk',.31],['pair',.22],['jog',.08],['ring',.06],['gaze',.07],['photo',.05],['wall',.21]],A=[];
  const carts=STALL.cart.map(t=>{const[s,o,d]=inv(t.x,t.z),L=[1,-1].map(q=>[t.x+Math.cos(t.a)*1.45*q,t.z-Math.sin(t.a)*1.45*q]),q=d<45&&Math.abs(o)<9?(onRoad(L[0][0],L[0][1],.9)||!onRoad(L[1][0],L[1][1],.9)&&inv(...L[1])[1]>inv(...L[0])[1]?-1:1):onRoad(L[0][0],L[0][1],1.2)?-1:1;return{t,s,o,d,q,on:d<45&&Math.abs(o)<9,use:[0,0,0]}});
  const spot=(c,i)=>{const a=c.t.a,q=c.q,u=(i-1)*.72;return[c.t.x+Math.cos(a)*1.38*q+Math.sin(a)*u,c.t.z-Math.sin(a)*1.38*q+Math.cos(a)*u]};
  const free=(s,o,r=.45)=>{at(s,o);return objTop(P.x,P.z,r)<.9};
  const fixed=(a,x,z,y,yaw)=>{a.x=x;a.z=z;a.y=y;a.yaw=a.fy=yaw;a.fix=true;const q=inv(x,z);a.s=q[0];a.o=q[1]};
  const make=(role,s)=>{const g={role,s,o:0,dir:R()<.5?1:-1,v:1.05+R()*.4,A:[],t:8+R()*30,st:0,sp:0},n=role==='pair'?(R()<.72?2:3):role==='ring'?2+(R()*2.6|0):role==='photo'?2:role==='wall'?1+(R()*R()*4.5|0):1;at(s,0);const w=P.w;
    if(role==='walk'||role==='pair'||role==='jog'){g.o=(R()*2-1)*(w-1);if(role==='jog')g.v=2.5+R()*.7;if(role==='pair')g.v=.95+R()*.25}
    for(let i=0;i<n;i++)g.A.push(mk(g,role==='jog'?pick(RUN):null));
    if(role==='walk'){const a=g.A[0],r=R();a.wk=r<.1?CLP.walktext:r<.2?CLP.walkphone:g.v<1.2?CLP.stroll:CLP.walk;if(a.wk===CLP.walktext)g.v=.85}
    g.A.forEach((a,i)=>{a.s=s;a.off=n>1?(i-(n-1)/2)*.68:0;a.o=g.o+a.off;a.sb=(R()-.5)*.35;if(role==='jog')a.wk=CLP.run;if(role==='pair')a.wk=CLP.walk});
    if(role==='ring'||role==='photo'||role==='gaze'){for(let q=0;q<8;q++){g.o=role==='gaze'?w-.2-R()*.5:role==='photo'?w-3.2:(R()*2-1)*(w-1.4);if(free(s,g.o,1)&&!G.some(q=>Math.abs(q.s-s)<2.6&&Math.abs(q.o-g.o)<2.2))break;g.s=s=s+2.5}
      if(role==='ring'){const r=n===2?.46:.5+n*.07,a0=R()*6.3;g.A.forEach((a,i)=>{const q=a0+i/n*6.283+(R()-.5)*.25;at(s+Math.cos(q)*r,g.o+Math.sin(q)*r);const x=P.x,z=P.z;at(s,g.o);fixed(a,x,z,.53,Math.atan2(P.x-x,P.z-z))})}
      else if(role==='photo'){at(s,w-.15);const x=P.x,z=P.z;at(s+(R()-.5)*1.5,w-2.7-R()*.8);fixed(g.A[1],x,z,.53,Math.atan2(P.x-x,P.z-z));fixed(g.A[0],P.x,P.z,.53,Math.atan2(x-P.x,z-P.z))}
      else{at(s,g.o);fixed(g.A[0],P.x,P.z,.53,Math.atan2(P.lx,P.lz)+(R()-.5)*.8)}}
    if(role==='wall'){const inn=R()<.3;g.inn=inn;g.A.forEach((a,i)=>{at(s+i*.66+(R()-.5)*.1,w+(inn?.78:2.9));fixed(a,P.x,P.z,inn?.53:.47,Math.atan2(P.lx,P.lz)+(inn?Math.PI:0)+(R()-.5)*.16);a.sit=true;a.clip=a.prev=2})}
    g.A.forEach(a=>{if(!a.fix){for(let q=0;q<6&&!free(a.s,a.o,.3);q++)a.o=g.o=(R()*2-1)*(w-1);at(a.s,a.o);a.x=P.x;a.z=P.z;a.yaw=Math.atan2(P.tx*g.dir,P.tz*g.dir)}});return g};
  const roll=()=>{let r=R();for(const[k,p]of ROLE)if((r-=p)<0)return k;return'walk'};
  // the stalls' vendors with their customers, and people on the benches, are always there
  const ST=[];carts.forEach(c=>{const g={role:'vendor',c,s:c.s,o:c.o,A:[mk(null,pick([4,5,6,1])) ],st:0,t:3,stay:true},a=g.A[0],t=c.t;a.g=g;fixed(a,t.x-Math.cos(t.a)*1.22*c.q,t.z+Math.sin(t.a)*1.22*c.q,hgt(t.x,t.z)+.53,t.a+(c.q>0?Math.PI/2:-Math.PI/2));if(onRoad(a.x,a.z,.1))fixed(a,t.x-Math.sin(t.a)*1.5,t.z-Math.cos(t.a)*1.5,a.y,t.a);ST.push(g);
    const n=c.on?R()*2.4|0:1+(R()*2|0);for(let i=0;i<n;i++)buyer(c)});
  function buyer(c){const i=[0,1,2].find(i=>!c.use[i]);if(i==null)return;const[x,z]=spot(c,i);if(onRoad(x,z,.1))return;c.use[i]=1;const g={role:'buyer',c,i,s:c.s,o:c.o,A:[],st:0,t:10+R()*25,stay:!c.on},a=mk(g);g.A.push(a);fixed(a,x,z,hgt(x,z)+.53,Math.atan2(c.t.x-x,c.t.z-z));ST.push(g)}
  STALL.bench.forEach(t=>{if(R()<.66)return;const n=R()<.55?1:2,[s,o]=inv(t.x,t.z),g={role:'bench',s,o,A:[],st:0,t:5,stay:true};for(let i=0;i<n;i++){const a=mk(g),u=n>1?(i?.42:-.42):(R()-.5)*.8;a.sit=true;a.clip=a.prev=2;fixed(a,t.x+Math.cos(t.a)*u+Math.sin(t.a)*.05,t.z-Math.sin(t.a)*u+Math.cos(t.a)*.05,t.y-.32,t.a);g.A.push(a)}ST.push(g)});
  // ---- drawing
  const CF=46,CN=9,mI=(k,n)=>{const g=PROPS[k].clone(),m=new THREE.InstancedMesh(g,pplMat(g),n);g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(n*4),4));m.setColorAt(0,CLS[0]);m.frustumCulled=false;m.count=0;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(m);details.push(m);contact(m,.95,.85,.62,.03);return m},MF=PPF.map(k=>mI(k,CF)),MN=PPK.map(k=>mI(k,CN)),o=new THREE.Object3D(),fw=new THREE.Vector3();
  const RAD=125,NG=38;let hs0=-1e9,mode=true;
  const talkers=(g,dt,seat)=>{g.t2=(g.t2||0)-dt;if(g.t2<0){g.t2=2.5+R()*4.5;g.sp=R()*g.A.length|0;g.fun=R()<.16;g.A.forEach((a,i)=>{a.cl=seat?(i===g.sp?CLP.sittalk:R()<.3?CLP.sitlook:2):i===g.sp?(R()<.5?CLP.talk:CLP.talk2):g.fun?CLP.laugh:R()<.6?CLP.listen:CLP.idle})}};
  const hp=hero.position;
  // one person walking: keeps to a line, steps round people, the player and things in the way
  const stroll=(a,g,dt,vt)=>{const me=a;let push=0,slow=1;a.n=(a.n||0)+1;if(a.n%3===a.k%3||!a.dn){for(const b of near){if(b===me||b.g===g)continue;const ds=(b.s-a.s)*g.dir;if(ds<-.35||ds>2.6+a.v)continue;const d0=a.o-b.o,ad=Math.abs(d0);if(ad>.85)continue;const opp=b.v>.2&&b.g.dir!==g.dir;push+=(d0===0?g.dir:Math.sign(d0))*(.85-ad)*(opp?1.5:1)*(ds<1.2?1.4:1);if(ds<.75&&ds>0&&ad<.4&&!opp)slow=.25;if(Math.abs(ds)<.55&&ad<.5)a.o+=(d0===0?g.dir:Math.sign(d0))*.03}
      if(walk.on&&hp.y<3){const ds=(hS-a.s)*g.dir,d0=a.o-hO,hv=Math.hypot(walk.v.x,walk.v.z),rg=2.6+hv*.5;if(ds>-1-hv*.12&&ds<rg&&Math.abs(d0)<1.05){push+=(Math.abs(d0)<.05?g.dir:Math.sign(d0))*(1.15-Math.abs(d0))*2.2;if(ds<1&&Math.abs(d0)<.5)slow=.3;if(a.lt<0&&R()<.5)a.lt=1.5;if(hv>7&&ds<4)a.st2=1.6}}
      const ah=1+a.v*.75;at(a.s+g.dir*ah,a.o);const w=P.w;if(objTop(P.x,P.z,.22)>.75){const l=free(a.s+g.dir*ah,a.o+1.1,.2)&&a.o+1.1<w,r=free(a.s+g.dir*ah,a.o-1.1,.2)&&a.o-1.1>-w;push+=l&&(!r||a.o<g.o+a.off||R()<.3&&!a.sd)?(a.sd=1,2.6):r?-2.6:0}a.pu=push;a.sl=slow;a.dn=1}
    const tgt=Math.max(-P.w+.3||-3,Math.min((P.w||3)-.1,g.o+a.off)),lv=a.pu?Math.max(-1.3,Math.min(1.3,a.pu*1.3)):Math.max(-.5,Math.min(.5,(tgt-a.o)*.7));a.lv=(a.lv||0)+(lv*(vt>2?1.6:1)-(a.lv||0))*Math.min(1,dt*4);let v=vt*(a.sl==null?1:a.sl);if(a.st2>0){a.st2-=dt;v=0}
    // stay level with the others in the group
    if(g.A.length>1&&vt>0){let m=0;for(const b of g.A)m+=b.s-b.sb*g.dir;m/=g.A.length;v+=Math.max(-.35,Math.min(.35,((m+a.sb*g.dir)-a.s)*g.dir*.8))}
    a.v+=(Math.max(0,v)-a.v)*Math.min(1,dt*4);const mv=a.v>.12||Math.abs(a.lv)>.3&&vt>0;const s0=a.s,o0=a.o;a.s+=a.v*g.dir*dt;a.o+=a.lv*dt*(mv?1:.4);at(a.s,a.o);const bl=(s,o)=>{at(s,o);return objTop(P.x,P.z,.16)>.75};if(bl(a.s,a.o)&&!bl(s0,o0)){if(!bl(a.s,o0))a.o=o0;else{a.s=s0;if(!a.sg||!((a.sgt=(a.sgt||0)-dt)>0)){a.sg=free(s0+g.dir*.9,o0+1.3,.2)?1:free(s0+g.dir*.9,o0-1.3,.2)?-1:R()<.5?1:-1;a.sgt=2.5}a.o=o0+a.sg*Math.max(.8,a.v)*dt;if(bl(a.s,a.o)){a.o=o0;a.sg*=-1}}}a.o=Math.max(-P.w-.2,Math.min(P.w+.15,a.o));at(a.s,a.o);const dx=P.x-a.x,dz=P.z-a.z,dd=Math.hypot(dx,dz);a.x=P.x;a.z=P.z;
    if(mv){a.fy=Math.atan2(P.tx*g.dir*Math.max(a.v,.5)+P.lx*a.lv*.8,P.tz*g.dir*Math.max(a.v,.5)+P.lz*a.lv*.8);const c=a.v>1.9?CLP.run:a.wk===CLP.run?CLP.walk:a.wk;set(a,c);a.ph+=Math.min(dd,.4)*6.2832/((SP[a.k][a.clip]||1.4)*a.sc)}return mv};
  const turn=(a,dt,r=3.6)=>{const d=angD(a.fy,a.yaw);a.yaw+=Math.max(-r*dt,Math.min(r*dt,d*Math.min(1,dt*7)))};
  let near=[],hS=0,hO=0,scan=0;
  const think=(g,dt,show)=>{const n=g.A.length,act=g.st;
    // ---- something to see: stop, turn, maybe film it
    if(show&&!g.seen&&!g.stay0){const a=g.A[0],d=Math.hypot(a.x-hp.x,a.z-hp.z);if(d<48){g.seen=true;g.back=g.st;if(g.role!=='vendor'&&R()<(g.role==='jog'?.15:.72)){g.st=9;g.t=3+R()*6;g.A.forEach(a=>{a.rt=.15+R()*1.1;a.film=R()<.34;a.pt=R()<.12})}}}
    if(!show)g.seen=false;
    if(g.st===9){g.t-=dt;if(show&&Math.hypot(g.A[0].x-hp.x,g.A[0].z-hp.z)<70)g.t=Math.max(g.t,1.2);for(const a of g.A){a.rt-=dt;a.v=0;a.look=1;if(a.rt<0){if(!a.sit){a.fy=Math.atan2(hp.x-a.x,hp.z-a.z);set(a,a.film?CLP.text:a.pt&&!a.sit?CLP.wave:CLP.idle)}else set(a,2)}turn(a,dt)}if(g.t<0){g.st=g.back;if(g.st===9)g.st=0;g.t=10+R()*20;g.A.forEach(a=>{a.look=0;if(a.fix)a.fy=a.home})}return}
    const r=g.role;
    if(r==='walk'||r==='pair'||r==='jog'){
      if(g.s0==null)g.s0=0;g.t-=dt;
      if(g.st===0){if(r==='pair'){talkers(g,dt);g.A.forEach((a,i)=>{a.wk=i===g.sp?CLP.walkchat:CLP.walk;const b=g.A[i===g.sp?(i?0:1):g.sp];a.want=angD(Math.atan2(b.x-a.x,b.z-a.z),a.yaw)*.75})}
        let any=false;for(const a of g.A){if(!stroll(a,g,dt,g.v)){if(a.v<.1)set(a,CLP.idle)}else any=true;turn(a,dt)}
        const a=g.A[0];if(a.s<4||a.s>LEN-4){g.dir*=-1;g.A.forEach(a=>{a.s=Math.max(5,Math.min(LEN-5,a.s))})}
        if(g.t<0){g.t=14+R()*30;if(r==='pair'&&R()<.45){g.st=1;g.t=8+R()*14}else if(r==='walk'){const c=carts.find(c=>c.on&&Math.abs(c.s-a.s)<9&&c.use.includes(0));if(c&&R()<.6){const i=c.use.indexOf(0);c.use[i]=1;g.c=c;g.i=i;g.st=3}else if(R()<.4){g.st=2;g.t=5+R()*9}}}}
      else if(g.st===1){talkers(g,dt);let cx=0,cz=0;g.A.forEach(a=>{cx+=a.x/n;cz+=a.z/n;a.v=0});g.A.forEach((a,i)=>{a.fy=Math.atan2(cx-a.x,cz-a.z);set(a,a.cl||0);const b=g.A[i===g.sp?(i?0:1):g.sp];a.want=angD(Math.atan2(b.x-a.x,b.z-a.z),a.yaw)*.8;turn(a,dt,2.6)});if(g.t<0){g.st=0;g.t=20+R()*30}}
      else if(g.st===2){const a=g.A[0];a.v=0;at(a.s,a.o);a.fy=Math.atan2(P.lx,P.lz);a.cl=a.cl0||(a.cl0=pick([CLP.look,CLP.look,CLP.idle,CLP.phone,CLP.text]));set(a,a.cl);turn(a,dt,2.4);if(g.t<0){a.cl0=0;g.st=0;g.t=20+R()*30}}
      else if(g.st===3||g.st===4){const a=g.A[0],[x,z]=spot(g.c,g.i);if(g.st===3){const dx=x-a.x,dz=z-a.z,d=Math.hypot(dx,dz);if(d<.12||(g.gt=(g.gt||0)+dt)>14){g.gt=0;g.st=4;g.t=12+R()*20;a.v=0}else{a.v+=(Math.min(1.1,d*1.6+.25)-a.v)*Math.min(1,dt*4);let ux=dx/d,uz=dz/d;if(d>1.5&&objTop(a.x+ux*.7,a.z+uz*.7,.2)>.75){const q=ux;ux=uz;uz=-q}a.x+=ux*a.v*dt;a.z+=uz*a.v*dt;{const q=inv(a.x,a.z);a.s=q[0];a.o=q[1]}a.fy=Math.atan2(ux,uz);set(a,CLP.walk);a.ph+=a.v*dt*6.2832/((SP[a.k][1]||1.5)*a.sc)}}
        else{a.fy=Math.atan2(g.c.t.x-a.x,g.c.t.z-a.z);a.t-=dt;if(a.t<0){a.t=3+R()*5;a.cl=pick([CLP.idle,CLP.look,CLP.talk,CLP.listen,CLP.text])}set(a,a.cl||0);if(g.t<0){g.c.use[g.i]=0;g.st=0;g.t=25+R()*30;const q=inv(a.x,a.z);a.s=q[0];a.o=q[1];g.o=Math.max(-2,Math.min(2,a.o+1))}}turn(a,dt)}
      return}
    // ---- people who stay where they are
    for(const a of g.A)if(a.home==null)a.home=a.fy;
    if(r==='ring'){talkers(g,dt);g.A.forEach((a,i)=>{set(a,a.cl||0);const b=g.A[i===g.sp?(i+1+(g.t2|0)%Math.max(1,n-1))%n:g.sp];a.want=b===a?0:angD(Math.atan2(b.x-a.x,b.z-a.z),a.yaw)*.85;turn(a,dt)})}
    else if(r==='wall'||r==='bench'){if(n>1){talkers(g,dt,true);g.A.forEach((a,i)=>{set(a,a.cl||2);const b=g.A[i===g.sp?(i?i-1:1):g.sp];a.want=b===a?0:Math.max(-.95,Math.min(.95,angD(Math.atan2(b.x-a.x,b.z-a.z),a.yaw)*.7))})}else{const a=g.A[0];a.t-=dt;if(a.t<0){a.t=5+R()*9;set(a,R()<.4?CLP.sitlook:2);a.want=(R()-.5)*1.1}}}
    else if(r==='photo'){const[a,b]=g.A;set(a,CLP.text);a.want=0;b.t-=dt;if(b.t<0){b.t=3+R()*4;b.cl=pick([CLP.wave,CLP.idle,CLP.laugh,CLP.idle])}set(b,b.cl||0);b.want=0}
    else{const a=g.A[0];a.t-=dt;if(a.t<0){a.t=4+R()*7;a.cl=r==='gaze'?pick([CLP.idle,CLP.look,CLP.look,CLP.phone,CLP.text]):r==='vendor'?pick([CLP.talk,CLP.idle,CLP.look,CLP.listen]):pick([CLP.idle,CLP.look,CLP.talk,CLP.listen,CLP.text]);a.want=r==='gaze'?(R()-.5)*1.2:0}set(a,a.cl||0);turn(a,dt);
      if(r==='buyer'&&g.c.on&&!g.stay){g.t-=dt;if(g.t<0){g.c.use[g.i]=0;const q=inv(a.x,a.z);g.role='walk';g.st=0;g.t=20+R()*20;g.v=1.15;g.dir=R()<.5?1:-1;a.fix=false;a.wk=CLP.walk;a.s=q[0];a.o=q[1];g.s=q[0];g.o=Math.max(-2,Math.min(2,a.o+1.2));G.push(g);ST.splice(ST.indexOf(g),1)}}}};
  // the waving passer-by: you stand still and face somebody close
  const greet=(a,g,dt)=>{if(a.hi>0){a.hi-=dt;a.fy=Math.atan2(hp.x-a.x,hp.z-a.z);turn(a,dt,5);set(a,a.hi>.5?CLP.wave:CLP.idle);a.v=0;return true}return false};
  const want=()=>Math.round(NG*(.62+.38*Math.sin(Math.min(1,(1-U.uNight.value*.45))*1.57)));
  const step=(dt)=>{const c=cam.position,on=c.y<200;MF.concat(MN).forEach(m=>{m.visible=on;m.count=0});if(!on)return;dt=Math.min(dt,.06);const q=inv(walk.on?hp.x:c.x,walk.on?hp.z:c.z);hS=q[0];hO=q[1];const jump=Math.abs(hS-hs0)>60;hs0=hS;const show=mdShow();
    for(let i=G.length-1;i>=0;i--){const g=G[i],d=Math.abs(g.A[0].s-hS);if(d>RAD+12){if(g.c)g.c.use[g.i]=0;G.splice(i,1)}}
    const N=want();let guard=0;while(G.length<N&&guard++<(jump||mode?400:3)){const s=jump||mode?hS+(R()*2-1)*RAD:hS+(R()<.5?-1:1)*(RAD-R()*16);if(s<6||s>LEN-6){if(!(jump||mode))continue;else continue}const role=roll();if(!(jump||mode)||Math.abs(s-hS)>4)G.push(make(role,s))}mode=false;
    // who is close enough to matter for stepping aside
    near=[];for(const L of[G,ST])for(const g of L)for(const a of g.A)if(!a.sit&&Math.abs(a.s-hS)<70)near.push(a);
    cam.getWorldDirection(fw);const fl=Math.hypot(fw.x,fw.z)||1,fx=fw.x/fl,fz=fw.z/fl,still=walk.on&&Math.hypot(walk.v.x,walk.v.z)<.4&&hp.y<3;
    for(const L of[G,ST])for(let gi=L.length-1;gi>=0;gi--){const g=L[gi],d0=Math.hypot(g.A[0].x-c.x,g.A[0].z-c.z);if(d0>165)continue;g.lod=(g.lod||0)+dt;if(d0>60&&(gi+scan)%3){}else{const w=g.A[0];let hi=false;for(const a of g.A)if(a.hi>0)hi=true;
          if(hi){for(const a of g.A)if(!greet(a,g,dt)){a.v=0;if(!a.sit)set(a,CLP.idle);a.look=1}}else think(g,Math.min(g.lod,.2),show);g.lod=0}
      for(const a of g.A){if(a.bl<1)a.bl=Math.min(1,a.bl+dt*2.8);const X=a.x-c.x,Z=a.z-c.z,d2=X*X+Z*Z;if(d2>150*150||(X*fx+Z*fz<-9&&d2>144))continue;
        const z=d2<60*60?heedHero(a,a.x,a.y,a.z,a.yaw,dt,a.want||0,0):0;if(a.look&&walk.on&&z){a.lt=Math.max(a.lt,.3)}
        if(still&&a.see&&!a.sit&&!(a.hi>0)&&(a.hc||0)<scan&&(a.x-hp.x)**2+(a.z-hp.z)**2<20&&g.role!=='jog'&&g.st!==9){a.hc=scan+900;if(R()<.22)a.hi=2.9}
        if(walk.on&&!a.sit)shove(a.x,a.z,a.y);
        const nr=d2<23*23&&MN[a.k].count<CN,m=nr?MN[a.k]:MF[a.k];if(m.count>=(nr?CN:CF))continue;const i=m.count++;o.position.set(a.x,a.y,a.z);o.rotation.set(0,a.yaw,0);o.scale.setScalar(a.sc);o.updateMatrix();m.setMatrixAt(i,o.matrix);m.setColorAt(i,a.c);m.geometry.attributes.aP.setXYZW(i,a.ph,a.clip===1?1:a.clip,z,a.bl<1?-(a.prev+1+a.bl*.98):1)}}
    scan++;MF.concat(MN).forEach(m=>{if(m.count){m.instanceMatrix.needsUpdate=m.geometry.attributes.aP.needsUpdate=m.instanceColor.needsUpdate=true}})};
  step.G=G;step.ST=ST;step.at=at;step.P=P;step.carts=carts;step.LEN=LEN;return step};
