p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
R("?v=4'","?v=5'",s.count("?v=4'"))
# solids for the new buildings
R("  const KEEP=[[18.9400","""  {const sol=(h,g)=>LMX.set(polys.push([h,3,g])-1,null),rect=(cx,cz,w,d,a,h)=>{const c=Math.cos(a),q=Math.sin(a),g=[];for(const[x,y]of[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]])g.push(cx+x*c-y*q,cz-(x*q+y*c));sol(h,g)},a0=-Math.atan2(43,54);
   if(LM3.Trident){const[x,z]=LM3.Trident.at;rect(x,z,66,19,a0,118)}if(LM3.Oberoi){const[x,z]=LM3.Oberoi.at;rect(x,z,58,26,a0+Math.PI/2,53)}
   if(LM3.Wankhede){const[x,z]=LM3.Wankhede.at;for(let k=0;k<36;k++){const a=k*Math.PI/18,b=(k+1)*Math.PI/18,f=(r,t)=>[x+Math.cos(t)*r*.97,z-Math.sin(t)*r*1.03];for(const[r0,r1,h]of[[78,86,9],[86,95,20],[95,103,26]])sol(h,[...f(r0,a),...f(r1,a),...f(r1,b),...f(r0,b)])}}}
  const KEEP=[[18.9400""")
R("void main(){vec4 w=modelMatrix*vec4(position*.01,1.);vW=w.xyz;vC=aC;","""void main(){vec4 p=vec4(position*.01,1.);
    #ifdef USE_INSTANCING
    p=instanceMatrix*p;
    #endif
    vec4 w=modelMatrix*p;vW=w.xyz;vC=aC;""")
R("  LMX.forEach(v=>{if(!v)return;const[k,x,z]=v,D=LM3[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(b64(D.p,Int16Array),3));g.setAttribute('aC',new THREE.BufferAttribute(b64(D.c,Uint8Array),3,true));g.setIndex(new THREE.BufferAttribute(b64(D.i,Uint32Array),1));\n",
"""  const lmG=k=>{const D=LM3[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(b64(D.p,Int16Array),3));g.setAttribute('aC',new THREE.BufferAttribute(b64(D.c,Uint8Array),3,true));g.setIndex(new THREE.BufferAttribute(b64(D.i,Uint32Array),1));return g},
    lmPut=(k,x,y,z,a=0)=>{const m=new THREE.Mesh(lmG(k),lmMat);m.position.set(x,y,z);m.rotation.y=a;m.frustumCulled=false;m.userData.cm=true;scene.add(m);return m};
  ['Trident','Oberoi','Wankhede'].forEach(k=>{if(LM3[k]){const[x,z]=LM3[k].at;lmPut(k,x,hgt(x,z)+.5,z)}});
  // Mumbai locals: rakes run along the real tracks out of Churchgate and CSMT
  if(LM3.Coach){const V=new Map(),kk=(x,z)=>Math.round(x/2)+','+Math.round(z/2);C.rail.forEach((l,i)=>{for(let j=0;j<l.length;j+=2){const k=kk(l[j],l[j+1]);let A=V.get(k);if(!A)V.set(k,A=[]);A.push([i,j])}});
    const chain=(i,j,d,used)=>{const P=[];let len=0,g=0;while(len<9000&&g++<60){const l=C.rail[i];used.add(i);let n=0;for(;j>=0&&j<l.length;j+=2*d){const x=l[j],z=l[j+1],m=P.length;if(m){const q=Math.hypot(x-P[m-1][0],z-P[m-1][1]);if(q<.5)continue;len+=q}P.push([x,z,len]);n++}
        const m=P.length;if(m<2)break;const[x,z]=P[m-1],ux=x-P[m-2][0],uz=z-P[m-2][1],ul=Math.hypot(ux,uz);let b=null,bd=.9;for(let a=-1;a<2;a++)for(let c=-1;c<2;c++)for(const[ni,nj]of V.get(kk(x+a*2,z+c*2))||[]){if(used.has(ni))continue;const r=C.rail[ni];for(const nd of[1,-1]){const t=nj+2*nd;if(t<0||t>=r.length)continue;const vx=r[t]-r[nj],vz=r[t+1]-r[nj+1],dt=(ux*vx+uz*vz)/(ul*(Math.hypot(vx,vz)||1));if(dt>bd){bd=dt;b=[ni,nj,nd]}}}
        if(!b)break;[i,j,d]=b}return{P,len}};
    const lines=[];[[758,3848],[1800,3150]].forEach(([tx,tz])=>{const E=[];C.rail.forEach((l,i)=>{const n=l.length;[[0,1],[n-2,-1]].forEach(([j,d])=>{const D=Math.hypot(l[j]-tx,l[j+1]-tz);if(D<900)E.push([D,i,j,d])})});E.sort((a,b)=>a[0]-b[0]);const used=new Set();let n=0;for(const[,i,j,d]of E){if(n>3)break;if(used.has(i))continue;const u=new Set(used),c=chain(i,j,d,u);if(c.len>2500){u.forEach(q=>used.add(q));lines.push(c);n++}}});
    const NR=lines.length*2,NCc=12,tm=['Coach','CoachCab'].map(k=>{const m=new THREE.InstancedMesh(lmG(k),lmMat,Math.max(1,NR*NCc));m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.count=0;scene.add(m);return m}),q=new THREE.Object3D();let T0=0;
    const pos=(c,s)=>{const P=c.P;let a=0,b=P.length-1;while(b-a>1){const m=a+b>>1;P[m][2]<=s?a=m:b=m}const t=Math.max(0,Math.min(1,(s-P[a][2])/(P[b][2]-P[a][2]||1)));return[P[a][0]+(P[b][0]-P[a][0])*t,P[a][1]+(P[b][1]-P[a][1])*t]};
    trains=dt=>{T0+=dt;const n=[0,0],cx=cam.position.x,cz=cam.position.z;lines.forEach((c,li)=>{const out=li%2===0;for(let r=0;r<2;r++){const L2=c.len-260,s0=((T0*15+L2*(r*.5+li*.17))%L2+L2)%L2,h=out?s0+250:c.len-s0-250;
        for(let k=0;k<NCc;k++){const s=out?h-k*21.3:h+k*21.3,A=pos(c,s+7),B=pos(c,s-7),x=(A[0]+B[0])/2,z=(A[1]+B[1])/2;if((x-cx)**2+(z-cz)**2>1500*1500)continue;const e=k===0||k===NCc-1?1:0,fw=(out?1:-1)*(k===0?1:-1)*(e?1:k%2?1:-1);q.position.set(x,(isLand(x,z)?hgt(x,z):5)+.6,z);q.rotation.set(0,Math.atan2(A[0]-B[0],A[1]-B[1])+(fw>0?Math.PI:0),0);q.updateMatrix();tm[e].setMatrixAt(n[e]++,q.matrix)}}});
      tm.forEach((m,i)=>{m.count=n[i];m.instanceMatrix.needsUpdate=true})};
    const MS=[];lines.forEach((c,li)=>{if(li%2)return;for(let s=20;s<c.len;s+=55){const A=pos(c,s+3),B=pos(c,s-3),a=Math.atan2(A[0]-B[0],A[1]-B[1]),x=A[0]+Math.cos(a)*3.1,z=A[1]-Math.sin(a)*3.1;MS.push([x,z,a])}});
    const mg=[new THREE.BoxGeometry(.22,7.4,.22).translate(0,3.7,0),new THREE.BoxGeometry(4.2,.12,.12).translate(-2,6.9,0)].map(g=>{const m=new THREE.InstancedMesh(g,new THREE.MeshLambertMaterial({color:0x6a6672}),MS.length);MS.forEach(([x,z,a],i)=>{q.position.set(x,hgt(x,z)+.5,z);q.rotation.set(0,a,0);q.updateMatrix();m.setMatrixAt(i,q.matrix)});m.frustumCulled=false;scene.add(m)});
    if(location.hash==='#walk')window.trainInfo=()=>lines.map(c=>[c.len|0,c.P[0].slice(0,2).map(Math.round),c.P[c.P.length-1].slice(0,2).map(Math.round)]),window.trainPos=(li,s)=>pos(lines[li],s)}
  LMX.forEach(v=>{if(!v)return;const[k,x,z]=v,D=LM3[k],g=lmG(k);
""")
R("let treeLOD=null,","let trains=null,treeLOD=null,")
R("if(peds)peds(dt);if(walk.on)","if(peds)peds(dt);if(trains)trains(dt);if(walk.on)")
R("r={CST:[6.8,30]","r={CST:[9,46]")
# stadium: the modelled one replaces the old shell
R("const S0=PROF[n];if(!S0)return;","const S0=PROF[n];if(!S0||n==='Wankhede Stadium'&&LM3.Wankhede)return;")
# Sea Link: slim twin decks, no piers under the cable spans, real towers
R("C.seaLink.forEach(l=>deckOf(l,26,16,7));","C.seaLink.forEach(l=>deckOf(l,17.5,16,7));for(let i=piers.length-3;i>=0;i-=3){const z=piers[i+1],x=piers[i];if(x<-150&&(Math.abs(z+7290)<222||Math.abs(z+6026)<66))piers.splice(i,3)}")
i=s.index("  if(sl.length>4)[[.25,95],[.8,128]].forEach(");j=s.index("  scene.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(cab,3)),new THREE.LineBasicMaterial({color:0xe8dde0})));")
e=s.index("\n",j)
s=s[:i]+"""  {const A=C.seaLink[0],B=C.seaLink[1],at2=(l,z)=>{for(let i=0;i<l.length-2;i+=2)if((l[i+1]-z)*(l[i+3]-z)<=0)return l[i]+(l[i+2]-l[i])*(z-l[i+1])/(l[i+3]-l[i+1]||1);return null},mid=z=>(at2(A,z)+at2(B,z))/2;
   [['LinkBandra',-7290,130],['LinkWorli',-6026,60]].forEach(([k,z,h])=>{const x=mid(z),a=Math.atan2(mid(z-60)-mid(z+60),-120);lmPut(k,x,0,z,a+Math.PI);if(h>100)tops.push(x,h+1,z);else for(const t of[-75,75])tops.push(x+Math.sin(a)*t,h+1,z+Math.cos(a)*t)})}"""+s[e:]
open(p,'w').write(s)
