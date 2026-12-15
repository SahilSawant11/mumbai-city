p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:100]);s=s.replace(a,b)
# compounds: paving, worn earth and grass instead of one flat brown
R("varying vec2 vUv;${FOG}${SHF}\n  void main(){vec2 cu=","varying vec2 vUv;${FOG}${NOISE}${SHF}\n  void main(){vec2 cu=")
R("if(t.a<.5)discard;\n","""if(t.a<.5)discard;
  float dC=length(vW-cameraPosition),nG=1.-smoothstep(40.,160.,dC),bare=1.-smoothstep(.03,.09,distance(t.rgb,vec3(.439,.392,.369))),gn=smoothstep(.02,.07,t.g-max(t.r,t.b));
  {vec2 gp=vW.xz;float z1=vn(gp*.028+3.),z2=vn(gp*.11+40.),z3=vn(gp*.6),z=z1*.62+z2*.3+z3*.08;
   vec2 tl=fract(gp/1.6);float jt=max(step(tl.x,.04),step(tl.y,.04))*nG;
   vec3 pv=vec3(.50,.475,.46)*(.88+.22*z3)*(1.-.2*jt)*(1.+.12*(hs(floor(gp/1.6))-.5)*nG),er=mix(vec3(.50,.39,.30),vec3(.42,.33,.27),z3)*(.9+.2*vn(gp*3.)),gr=mix(vec3(.27,.36,.19),vec3(.36,.42,.22),vn(gp*1.3))*(.86+.28*vn(gp*5.));
   vec3 cg=mix(pv,er,smoothstep(.50,.56,z));cg=mix(cg,gr,smoothstep(.60,.66,z));cg*=1.-.16*smoothstep(.62,.74,vn(gp*.33+11.));t.rgb=mix(t.rgb,cg,bare);
   t.rgb=mix(t.rgb,t.rgb*(.80+.42*vn(gp*.5))*(.9+.2*vn(gp*4.)),gn);}
""")
R("vec3 c=t.rgb*(.88+.24*fract(sin(dot(floor(vW.xz*.5),vec2(12.9,78.2)))*43758.5)*(1.-smoothstep(30.,200.,length(vW-cameraPosition))))*","vec3 c=t.rgb*")
R("c+=smoothstep(.38,.5,lum)*","c+=(1.-bare)*smoothstep(.38,.5,lum)*")
# shade trees, cars and scooters in the compounds between buildings
R("  const nt=trees.length/3,trunkM=","""  const yard=[];{let sd=4242;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647,K=M.core;
   if(K)polys.forEach(([h,f,q])=>{if(f===3||yard.length>14000||q[0]<K[0]||q[0]>K[0]+K[2]||q[1]<K[1]||q[1]>K[1]+K[3])return;const n=q.length/2;let A=0;for(let i=0;i<n;i++){const j=(i+1)%n;A+=q[2*i]*q[2*j+1]-q[2*j]*q[2*i+1]}const sg=A>0?1:-1;
    for(let i=0;i<n;i++){const j=(i+1)%n,dx=q[2*j]-q[2*i],dz=q[2*j+1]-q[2*i+1],len=Math.hypot(dx,dz);if(len<9)continue;const nx=sg*dz/len,nz=-sg*dx/len;
     for(let u=4;u<len-3;u+=8){const r=rr(),of=r<.34?4.6+rr()*5:2.1,x=q[2*i]+dx*u/len+nx*of,z=q[2*i+1]+dz*u/len+nz*of,m=r<.34?2.2:1.3;
      if(r>.66||!isLand(x,z)||onRoad(x,z,r<.34?3:5.5)||inB(x,z)||inB(x+m,z)||inB(x-m,z)||inB(x,z+m)||inB(x,z-m)||(inB(x+nx*4,z+nz*4)&&r>=.34))continue;
      const ky=Math.round(x/6)+','+Math.round(z/6);if(seenR.has(ky))continue;seenR.add(ky);if(r<.34)trees.push(x,z,2+rr()*2.6);else yard.push([x,z,r<.54?0:1,Math.atan2(dx,dz),Math.atan2(nx,nz),rr()])}}})}
  const nt=trees.length/3,trunkM=""")
R("  for(const k in It)stream(PROPS[k]","  yard.forEach(([x,z,k,al,a,r])=>{if(!inC(x,z))return;const y=hgt(x,z)+.5;if(k===0)parked.push({x,y,z,a:al+(r<.5?Math.PI:0),c:PV[r*PV.length|0],s:1});else{const dx=Math.sin(al),dz=Math.cos(al);for(let i=0;i<2+(r*3|0);i++){const X=x+dx*i*.95,Z=z+dz*i*.95;if(!inB(X,Z))It.Scooter.push({x:X,y,z:Z,a:a+.2,c:PV[(r*97+i*5|0)%PV.length],s:1})}}});\n  for(const k in It)stream(PROPS[k]")
# trees: only touch the ones that changed state, so fast flight stays smooth
R("near=(t.x-tx0)**2+(t.z-tz0)**2<R&&cn[k]<700,q=near?1e-4:1;","near=(t.x-tx0)**2+(t.z-tz0)**2<R&&cn[k]<700,q=near?1e-4:1;if(!near&&t.n===0)continue;")
R("TM[k].setMatrixAt(cn[k]++,o.matrix)}\n","TM[k].setMatrixAt(cn[k]++,o.matrix);if(t.n===1)continue}\n      t.n=near?1:0;ch=true;\n")
R("const cn=[0,0],R=c.y<250?230*230:0;","const cn=[0,0],R=c.y<250?230*230:0;let ch=false;")
R("trunkM.instanceMatrix.needsUpdate=canM.instanceMatrix.needsUpdate=true};","if(ch)trunkM.instanceMatrix.needsUpdate=canM.instanceMatrix.needsUpdate=true};\n  if(location.hash==='#walk')window.yardStats=()=>'trees '+nt+' yard '+yard.length;")
open(p,'w').write(s)
