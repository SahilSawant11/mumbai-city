p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
# ---- load
R("getGLB('models/street.gltf.json'),getJSON(","getGLB('models/street.gltf.json'),getGLB('models/roof.gltf.json'),getJSON(")
R("then(([C,img,HG,VG,PG,SG,LJ])","then(([C,img,HG,VG,PG,SG,RG,LJ])")
R("streetLoad(SG);build(","streetLoad(SG);streetLoad(RG);build(")
# ---- remember every flat roof
R("const tanks=[],topY=[]","const flatR=[],tanks=[],topY=[]")
R("topY[pi]=y0+H;return}}","topY[pi]=y0+H;flatR.push([pi,Math.atan2(ax,az),h,aA/2,f]);return}}")
R("    else{const r0=v;for(let i=0;i<n;i++)V(q[2*i],y1-.9","    else{if(f!==3&&ok)flatR.push([pi,la,h,aA/2,f]);const r0=v;for(let i=0;i<n;i++)V(q[2*i],y1-.9")
R("    if(ok&&!pitched&&h>10&&aA>600&&rnd()<.6)rooms.push(","    if(ok&&!pitched&&h>10&&aA>600&&rnd()<.6)[].push(")
a=s.index("  // Black water tanks on the roofs");b=s.index("  // AC units, balconies");s=s[:a]+s[b:]
# ---- weathered roof surfaces
R("  vec3 col=base*(uAmb*(1.05+.2*vN.y)","""  if(roof>.5&&vN.y>.97){float rk=h(vec2(sd,3.7));vec3 rc=rk<.28?vec3(.60,.54,.48):rk<.50?vec3(.76,.73,.68):rk<.68?vec3(.56,.37,.29):rk<.84?vec3(.40,.43,.47):vec3(.50,.57,.53);float nr=1.-smoothstep(160.,520.,length(vW-cameraPosition));
    vec2 rp=vW.xz;float b1=vn(rp*.16+sd),b2=vn(rp*.55+sd*2.),b3=vn(rp*2.3);rc=mix(rc,rc*vec3(.62,.60,.62),smoothstep(.50,.72,b1*.65+b2*.35));rc=mix(rc,vec3(.80,.77,.72),.45*smoothstep(.70,.78,vn(rp*.21+sd*5.)));rc*=.92+.16*b3*nr;
    float cs=cos(sd),sn=sin(sd);vec2 sp=abs(fract(mat2(cs,-sn,sn,cs)*rp/3.4)-.5);rc*=1.-.22*nr*step(.485,max(sp.x,sp.y));rc=mix(rc,vec3(.22,.24,.30),.5*smoothstep(.74,.80,vn(rp*.3+sd*9.)));base=mix(vC,rc,.86);}
  vec3 col=base*(uAmb*(1.05+.2*vN.y)""")
# ---- lay the kit out
R("  // people on the pavements, recycled around the camera","""  // Rooftops: every flat roof gets its own mix, set out square to the building
  {let sd=20251;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647,pk=A=>A[rr()*A.length|0];
   const X={Tank:[1,1],Tower:[1.75,1.35],Tarp:[2.3,1.85],Shed:[2.1,1.75],Line:[2.45,.75],Dish:[.5,.5],Solar:[1.15,1.1],Pots:[1.8,.3],Cot:[1.2,1.1],Hut:[1.6,2.1],Junk:[1.1,1.15],Man:[.4,.4],Kurta:[.4,.4],Saree:[.4,.4]},Rf={};for(const k in X)Rf[k]=[];
   const TC=[0x2f63a6,0x2f63a6,0x3a78bd,0x2a558c,0x3a78bd,0xd9772e,0x4f8f6a,0xc9c4b8],WC=[0xd9c7a2,0xc98f72,0x9dbfae,0xe3ddd0,0xb9b0a4,0xd6a95c,0x8fa9bf],KC=[0x1d1e23,0x1d1e23,0x1d1e23,0x24262c,0xd9d6cc,0x2f5f9a],CC=[0xb8434a,0x3f6f9a,0xd9a03a,0xe9e2d2,0x5a8f6a,0x8a4a7e];
   const col=k=>k==='Tarp'?pk(TC):k==='Tank'?pk(KC):k==='Shed'||k==='Hut'||k==='Tower'?pk(WC):pk(CC);
   flatR.forEach(([pi,la,h,ar,f])=>{if(h<5||ar<45)return;const q=polys[pi][2],y=topY[pi],ux=Math.sin(la),uz=Math.cos(la),cx0=q[0],cz0=q[1];let a0=1e9,a1=-1e9,b0=1e9,b1=-1e9;
     for(let i=0;i<q.length;i+=2){const X1=q[i]-cx0,Z1=q[i+1]-cz0,a=X1*ux+Z1*uz,b=X1*uz-Z1*ux;a0=Math.min(a0,a);a1=Math.max(a1,a);b0=Math.min(b0,b);b1=Math.max(b1,b)}
     const cells=[],SA=5.6,SB=5.0,na=Math.max(1,Math.floor((a1-a0-1)/SA)),nb=Math.max(1,Math.floor((b1-b0-1)/SB));if(na*nb>900)return;
     for(let i=0;i<na;i++)for(let j=0;j<nb;j++)cells.push([a0+(a1-a0)*(i+.5)/na,b0+(b1-b0)*(j+.5)/nb]);
     for(let i=cells.length-1;i>0;i--){const j=rr()*(i+1)|0,t=cells[i];cells[i]=cells[j];cells[j]=t}
     const fit=(k,a,b,turn)=>{const[hx,hz]=X[k],ha=(turn?hx:hz)+.5,hb=(turn?hz:hx)+.5;for(const[m,n]of[[1,1],[1,-1],[-1,1],[-1,-1],[0,1],[0,-1],[1,0],[-1,0]]){const p=a+m*ha,r=b+n*hb;if(!pip(q,cx0+p*ux+r*uz,cz0+p*uz-r*ux))return false}return true};
     const low=h<32,want=['Hut',ar>260&&rr()<.4?'Tower':'Tank'];if(ar>500)want.push('Tank','Tank');if(ar>1400)want.push('Hut','Tower','Tank');
     const bag=h>75?['Tank','Dish','Solar','Solar']:low?['Tarp','Tarp','Tarp','Shed','Shed','Line','Line','Tank','Junk','Cot','Pots','Dish','Dish']:['Line','Line','Solar','Solar','Tank','Dish','Pots','Pots','Cot','Tarp','Junk'],dn=f===4?.34:low?.30+rr()*.42:.2+rr()*.3,mx=Math.min(30,Math.ceil(cells.length*dn)+want.length);let n=0;
     for(const[a,b]of cells){if(n>=mx)break;let k=n<want.length?want[n]:pk(bag),turn=rr()<.5;if(!fit(k,a,b,turn)){turn=!turn;if(!fit(k,a,b,turn)){k=pk(['Tank','Dish','Junk']);if(!fit(k,a,b,turn))continue}}n++;
       const ja=a+(rr()-.5)*.7,jb=b+(rr()-.5)*.6,ok2=fit(k,ja,jb,turn),A=ok2?ja:a,B=ok2?jb:b,x=cx0+A*ux+B*uz,z=cz0+A*uz-B*ux,an=la+(turn?Math.PI/2:0)+(rr()<.5?Math.PI:0);
       Rf[k].push({x,y,z,a:k==='Dish'?rr()*.5-2.4:an,c:col(k),s:k==='Tank'?.85+rr()*.3:1});
       if(low&&rr()<.10){const a2=A+(rr()-.5)*5,b2=B+(rr()-.5)*5,px=cx0+a2*ux+b2*uz,pz=cz0+a2*uz-b2*ux;if(fit('Man',a2,b2,false)&&Math.hypot(a2-A,b2-B)>1.9)Rf[pk(['Man','Kurta','Saree'])].push({x:px,y,z:pz,a:rr()*6.3,c:pk(CC),s:1})}}});
   const SO={Tank:[.95,.95,2.15],Tower:[1.6,1.2,3.95],Shed:[1.9,1.5,2.4],Hut:[1.5,1.95,2.76]};for(const k in SO)Rf[k].forEach(t=>solid(t.x,t.z,t.a,SO[k][0]*t.s,SO[k][1]*t.s,t.y+SO[k][2]*t.s));
   const RR={Tank:300,Tower:340,Tarp:320,Shed:320,Line:260,Dish:200,Solar:240,Pots:150,Cot:170,Hut:340,Junk:170,Man:170,Kurta:170,Saree:170};
   for(const k in Rf)if(Rf[k].length&&PROPS[k]){stream(PROPS[k],Rf[k],RR[k],1400);near[near.length-1].hi=RR[k]+60}
   // far stand-ins keep the skyline busy beyond the detailed range
   const fb=[];const bx=(L,w,h,d,y,c)=>L.forEach(t=>fb.push([t,w,h,d,y,c?c(t):t.c]));bx(Rf.Tarp,4.2,.06,3.3,1.98);bx(Rf.Shed,3.4,2.2,2.3,0);bx(Rf.Hut,2.6,2.5,3.4,0);bx(Rf.Tower,3,1.4,2.2,2.36);bx(Rf.Solar,1.7,.3,1.2,.3,()=>0x24375c);
   const fo=new THREE.Object3D(),fm=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),new THREE.MeshLambertMaterial({color:0xffffff}),fb.length);
   fb.forEach(([t,w,h,d,y,c],i)=>{fo.position.set(t.x,t.y+y,t.z);fo.rotation.set(0,t.a,0);fo.scale.set(w,h,d);fo.updateMatrix();fm.setMatrixAt(i,fo.matrix);fm.setColorAt(i,tmp.set(c))});
   const tm=new THREE.InstancedMesh(new THREE.CylinderGeometry(.78,.78,1.45,8).translate(0,1.25,0),new THREE.MeshLambertMaterial({color:0xffffff}),Rf.Tank.length);
   Rf.Tank.forEach((t,i)=>{fo.position.set(t.x,t.y,t.z);fo.rotation.set(0,t.a,0);fo.scale.setScalar(t.s);fo.updateMatrix();tm.setMatrixAt(i,fo.matrix);tm.setColorAt(i,tmp.set(t.c))});
   [fm,tm].forEach(m=>{m.frustumCulled=false;scene.add(m);details.push(m)});
   if(location.hash==='#walk')window.roofStats=()=>Object.entries(Rf).map(([k,v])=>k+':'+v.length).join(' ')+' roofs:'+flatR.length;}
  // Black kites and pigeons wheeling over the city, always somewhere near the camera
  {const g=new THREE.BufferGeometry(),P=[-.0,.05,.62, .09,.02,.1, -.09,.02,.1,  .09,.02,.1, 0,0,-.55, -.09,.02,.1,  0,0,-.35, .2,0,-.78, -.2,0,-.78],W=[[.05,.22,.95,.06],[.95,.06,1.5,-.18]];
   for(const sx of[1,-1])W.forEach(([x1,zf,x2,zb2],i)=>{const tb=i?-.14:-.16,te=i?-.22:-.14;P.push(sx*x1,.03,zf,sx*x2,.03,zb2,sx*x1,.03,tb, sx*x2,.03,zb2,sx*x2,.03,te,sx*x1,.03,tb)});
   g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));const N=90,K=new Float32Array(N*4),H=new Float32Array(N*2);let q=77;const r=()=>(q=(q*16807)%2147483647)/2147483647;
   for(let i=0;i<N;i++){const kite=i<54;K.set([r()*1400,r()*1400,kite?22+r()*55:9+r()*14,r()*6.28],i*4);H.set([kite?55+r()*120:24+r()*26,kite?1.15:.42],i*2)}
   const ig=new THREE.InstancedBufferGeometry();ig.setAttribute('position',g.attributes.position);ig.setAttribute('aK',new THREE.InstancedBufferAttribute(K,4));ig.setAttribute('aH',new THREE.InstancedBufferAttribute(H,2));ig.instanceCount=N;
   const m=new THREE.Mesh(ig,new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,vertexShader:`attribute vec4 aK;attribute vec2 aH;uniform float uT;varying vec3 vW;varying float vS;void main(){float sm=step(aH.y,.8),w=mix(9.,11.,sm)/aK.z,t=uT*w+aK.w;vec2 c=cameraPosition.xz+mod(aK.xy-cameraPosition.xz+700.,1400.)-700.;
     float fl=mix(smoothstep(.55,1.,sin(uT*.6+aK.w*5.))*sin(uT*9.+aK.w)*.35+.14,sin(uT*22.+aK.w*9.)*.75,sm);vec3 p=position*aH.y;p.y+=abs(position.x)*fl*aH.y;float bk=mix(.42,.15,sm);p=vec3(p.x*cos(bk)-p.y*sin(bk),p.x*sin(bk)+p.y*cos(bk),p.z);
     vec2 f=vec2(-sin(t),cos(t));vec3 o=vec3(c.x+cos(t)*aK.z,aH.x+sin(uT*.23+aK.w)*5.,c.y+sin(t)*aK.z);vW=o+vec3(f.y*p.x+f.x*p.z,p.y,-f.x*p.x+f.y*p.z);vS=sm;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
     fragmentShader:`uniform vec3 uAmb,uFog,uSunCol;uniform float uNight,uFogD;varying vec3 vW;varying float vS;${FOG}void main(){vec3 c=mix(vec3(.20,.14,.11),vec3(.46,.47,.52),vS)*(uAmb+uSunCol*.35);gl_FragColor=vec4(mix(c,uFog,fogF(vW)),1.);}`}));
   m.frustumCulled=false;m.userData.noCast=true;scene.add(m)}
  // people on the pavements, recycled around the camera""")
R("near.forEach(S=>{let n=0;if(!hi)for","near.forEach(S=>{let n=0;if(S.hi?c.y<S.hi+60:!hi)for")
# ---- crossings people really use
R("crossings.push([x0,z0]);","crossings.push([x0,z0,dx,dz,w]);")
R("const NC2=330,per=NC2/3;","const NC2=366,NW=330,per=NC2/3,XG=crossings.filter(c=>{for(const e of[-1,1]){const o=e*(c[4]/2+1.3),x=c[0]+c[2]*1.5+c[3]*o,z=c[1]+c[3]*1.5-c[2]*o;if(!isLand(x,z)||inB(x,z)||onRoad(x,z,0))return false}return true});")
R("for(let i=0;i<per;i++){m.getMatrixAt(i,mm)","for(let i=0;i<NW/3;i++){m.getMatrixAt(i,mm)")
R("   const spawn=(a,R0)=>{","""   const carNear=(x,z)=>{const p=carPts&&carPts.geometry.attributes.position.array;if(!p)return false;for(let i=0;i<cars.length;i++)if(cars[i].g>.25&&(p[3*i]-x)**2+(p[3*i+2]-z)**2<17*17)return true;return false};
   // waits at the kerb, crosses when it is clear, then crosses back or moves on
   const cross=(a,dt,first)=>{const c=cam.position;if(!a.x||(a.x[0]-c.x)**2+(a.x[1]-c.z)**2>150*150){a.x=null;for(let t=0;t<14;t++){const x=XG[Math.random()*XG.length|0];if(x&&(x[0]-c.x)**2+(x[1]-c.z)**2<140*140){a.x=x;break}}if(!a.x){const N=XG.filter(x=>(x[0]-c.x)**2+(x[1]-c.z)**2<140*140);if(N.length&&Math.random()<(first?1:.02))a.x=N[Math.random()*N.length|0]}if(!a.x)return 0;
       a.e=Math.random()<.5?1:-1;a.t=0;a.go=false;a.wt=Math.random()*5;a.l=Math.random()*2.2+.4;a.amp=0}
     const[x0,z0,dx,dz,w]=a.x,h=w/2+1.3;if(!a.go){a.wt-=dt;a.amp=0;if(a.wt<0){if(carNear(x0,z0))a.wt=.4+Math.random()*.5;else a.go=true}}else{a.t+=dt*a.v*1.15;a.ph+=dt*a.v*6;a.amp=1;if(a.t>2*h){a.e*=-1;a.t=0;a.go=false;a.wt=4+Math.random()*9}}
     const o=a.e*(h-a.t),x=x0+dx*a.l+dz*o,z=z0+dz*a.l-dx*o;if(a.go)XP.push(x,z);const y=hgt(x,z)+(Math.abs(o)>w/2?.54:.66);if(walk.on)shove(x,z,y);co.position.set(x,y,z);co.rotation.set(0,Math.atan2(-a.e*dz,a.e*dx),0);return a.sc};
   const spawn=(a,R0)=>{""")
R("a.side=Math.random()<.5?1:-1;","a.side=Math.random()<.5?1:-1;if(Math.random()<.9){const w=W[a.w];let i=1;while(i<w.cum.length-1&&w.cum[i]<a.s)i++;const l=w.l,L2=w.cum[i]-w.cum[i-1]||1,t=(a.s-w.cum[i-1])/L2,dx=(l[2*i]-l[2*i-2])/L2,dz=(l[2*i+1]-l[2*i-1])/L2;let md=false;for(let q=2;q<=9&&!md;q+=1.7){const o=(w.w/2+q)*a.side;md=onRoad(l[2*i-2]+dx*L2*t+dz*o,l[2*i-1]+dz*L2*t-dx*o,.1,w.l)}if(md){a.w=-1;continue}}")
R("if(!on)return;cf++;","XP.length=0;if(!on)return;cf++;")
R("if(a.w<0)spawn(a,first?5:60);let sc=0;\n       if(a.w>=0){","let sc=0,amp=1;if(k>=NW){sc=cross(a,dt,first);amp=a.amp||0}else if(a.w<0)spawn(a,first?5:60);\n       if(k<NW&&a.w>=0){")
R("m.geometry.attributes.aP.setXY(j,a.ph,1)}\n     M3","m.geometry.attributes.aP.setXY(j,a.ph,amp)}\n     M3")
# ---- traffic gives way and queues instead of overlapping
R("let treeLOD=null,","const XP=[];let treeLOD=null,")
R("  carPts=mkPts(new Float32Array(NC*3)","  cars.forEach(k=>(k.c.q||(k.c.q=[])).push(k));\n  carPts=mkPts(new Float32Array(NC*3)")
R("S=SZ[k.ty];k.stop=false;","S=SZ[k.ty];k.stop=false;\n    for(const o of k.c.q)if(o!==k&&o.off===k.off&&o.dir===k.dir){const gp=(o.s-k.s)*k.dir;if(gp>0&&gp<(S[2]+SZ[o.ty][2])/2+3+k.v*.25){k.stop=true;break}}\n    if(!k.stop&&XP.length&&(x-cam.position.x)**2+(z-cam.position.z)**2<240*240)for(let m=0;m<XP.length;m+=2){const ex=XP[m]-x,ez=XP[m+1]-z,lf=ex*dx+ez*dz;if(lf>0&&lf<S[2]/2+10&&Math.abs(ex*dz-ez*dx)<S[0]/2+1.5){k.stop=true;break}}")
open(p,'w').write(s)
