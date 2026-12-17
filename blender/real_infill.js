  // ---- Nariman Point: the bare ground between the blocks becomes car parks, hedged gardens and shaded courts (invented, fitted to whatever is open)
  const infill=[];
  if(C.np){let sd=6173;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647;for(let i=0;i<5;i++)rr();
    const X0=292,X1=900,Z0=4380,Z1=5010,ux=.864,uz=.504,G=3,cx=(X0+X1)/2,cz=(Z0+Z1)/2,N=300,h=N/2,at=(i,j)=>{const u=(i-h)*G,v=(j-h)*G;return[cx+ux*u-uz*v,cz+uz*u+ux*v]};
    const inner=polys.filter(b=>{const q=b[2];return q&&q.length>5&&q[0]>X0-150&&q[0]<X1+150&&q[1]>Z0-150&&q[1]<Z1+150}),green=(C.areas.green||[]).concat(C.areas.pitch||[]);
    const op=new Uint8Array(N*N);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const[x,z]=at(i,j);if(x<X0||x>X1||z<Z0||z>Z1||!isLand(x,z)||!isLand(x+9,z)||!isLand(x-9,z)||onRoad(x,z,5)||inNP(x,z)||inMD(x,z,3)||inB(x,z)||inB(x+2.4,z)||inB(x-2.4,z)||inB(x,z+2.4)||inB(x,z-2.4)||green.some(g=>ptIn(g,x,z)))continue;op[j*N+i]=1}
    const A=U.uTex2.value,g=A.image.getContext('2d'),K=M.core,sx=A.image.width/K[2],sz=A.image.height/K[3];
    const quad=(i,j,w,d,m,c)=>{g.fillStyle=c;g.beginPath();[[i-m,j-m],[i+w-1+m,j-m],[i+w-1+m,j+d-1+m],[i-m,j+d-1+m]].forEach(([a,b],k)=>{const p=at(a,b),X=(p[0]-K[0])*sx,Y=(p[1]-K[1])*sz;k?g.lineTo(X,Y):g.moveTo(X,Y)});g.closePath();g.fill()};
    const au=Math.atan2(ux,uz),av=Math.atan2(-uz,ux),count=[0,0,0],spots=[],tree=(x,z,r)=>{const k=Math.round(x/7)+','+Math.round(z/7);if(seenR.has(k)||onRoad(x,z,1.5))return;seenR.add(k);trees.push(x,z,r)};
    const edge=(a,b,ang)=>{const l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.round(l);for(let k=0;k<n;k++){const t=(k+.5)/n;if(Math.abs(t-.5)*l<1.3)continue;const x=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t;hedgeL.push([x,hgt(x,z)+.48,z,ang,.62,.72])}
      for(const s of[.25,.75]){const x=a[0]+(b[0]-a[0])*s,z=a[1]+(b[1]-a[1])*s;solid(x,z,ang,.3,Math.max(.1,l/4-.7),hgt(x,z)+1.2)}};
    // floors in the street's own tar and paving, bay lines on top
    const fl=RB(),ln=RB(),slab=(T,a,b,c,e,w,l,k,y)=>{for(const[p,u,v]of[[a,0,-1],[b,l,-1],[c,l,1],[e,0,1]]){T.p.push(p[0],hgt(p[0],p[1])+y,p[1]);T.a.push(u,v,w,k)}T.i.push(T.v,T.v+2,T.v+1,T.v,T.v+3,T.v+2);T.v+=4};
    // biggest plots first; a free cell stays around each one to walk through
    for(const[w,d]of[[9,7],[7,9],[7,6],[6,5],[5,6],[4,4]])for(let j=1;j<N-d-1;j++)for(let i=1;i<N-w-1;i++){let ok=true;for(let b=0;b<d&&ok;b++)for(let a=0;a<w;a++)if(op[(j+b)*N+i+a]!==1){ok=false;break}if(!ok)continue;
      for(let b=-1;b<=d;b++)for(let a=-1;a<=w;a++){const k=(j+b)*N+i+a;if(op[k])op[k]=2}
      const r=rr(),kind=w*d>=30?(r<.42?0:r<.80?1:2):(r<.15?0:r<.55?1:2),W=(w-1)*G,D=(d-1)*G,P=(u,v)=>at(i+u/G,j+v/G);count[kind]++;if(w*d>=42)spots.push([kind,...P(-3,D/2).map(Math.round)]);
      const bx=(u0,v0,u1,v1)=>[P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)];if(kind===0){slab(fl,...bx(-1.3,-1.3,W+1.3,D+1.3),D+2.6,W+2.6,6.7,.53);for(const v of D>=13?[2.2,D-2.2]:[2.2])for(let u=-.17;u<W+.2;u+=2.75)slab(ln,...bx(u-.05,v-2.5,u+.05,v+2.5),1,1,0,.548);for(const v of D>=13?[2.2,D-2.2]:[2.2])for(let u=1.2;u<W-.6;u+=2.75)if(rr()<.80){const p=P(u,v);yard.push([p[0],p[1],0,av,av,rr()])}
        for(const u of[-.6,W+.6]){const p=P(u,D/2);tree(p[0],p[1],2.4+rr()*1.6)}}
      else if(kind===1){quad(i,j,w,d,.35,'#3f5a3a');quad(i+(w-1)/2-.2,j,1.4,d,.0,'#9a8d80');const a=P(-.6,-.6),b=P(W+.6,-.6),c=P(W+.6,D+.6),e=P(-.6,D+.6);edge(a,b,au);edge(e,c,au);edge(a,e,av);edge(b,c,av);
        for(const[u,v]of[[.2,.22],[.8,.24],[.2,.78],[.8,.76]])if(rr()<.8){const p=P(W*u,D*v);tree(p[0],p[1],2.6+rr()*2.4)}for(const s of[.36,.64]){const p=P(W*s,D*.5);infill.push(['Bench',p[0],p[1],s<.5?au:au+Math.PI])}}
      else{slab(fl,...bx(-1.2,-1.2,W+1.2,D+1.2),D+2.4,W+2.4,7,.53);const p=P(W*.5,D*.5);tree(p[0],p[1],3.4+rr()*2);if(W>13){const q=P(W*.12,D*.2);tree(q[0],q[1],2.6+rr()*1.8)}const t=P(W*.5+3.4,D*.5);if(rr()<.55)infill.push([rr()<.6?'Tea':'Cart',t[0],t[1],au]);const b=P(W*.5-3,D*.5);infill.push(['Bench',b[0],b[1],au]);const s=P(1,D-.8);yard.push([s[0],s[1],1,au,av,rr()])}}
    // what is left over gets a tree here and there
    for(let j=1;j<N-1;j+=2)for(let i=1;i<N-1;i+=2)if(op[j*N+i]===1&&rr()<.22){const p=at(i,j);tree(p[0],p[1],2.2+rr()*2)}
    for(const[T,m]of[[fl,mkRM(-1,-2)],[ln,(()=>{const m=new THREE.MeshLambertMaterial({color:0xc9c5ba,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-7});m.onBeforeCompile=q=>shRecv(q);return m})()]]){if(!T.v)continue;const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(T.p,3));q.setAttribute('normal',new THREE.Float32BufferAttribute(T.p.map((_,k)=>k%3===1?1:0),3));q.setAttribute('aR',new THREE.Float32BufferAttribute(T.a,4));q.setIndex(T.i);const o=new THREE.Mesh(q,m);o.frustumCulled=false;o.userData.noCast=true;scene.add(o);if(T===ln)details.push(o)}
    A.needsUpdate=true;if(location.hash==='#walk')window.infillSpots=spots;if(location.hash==='#walk')window.infillStats=()=>'car parks '+count[0]+' gardens '+count[1]+' courts '+count[2]+' hedge '+hedgeL.length}
