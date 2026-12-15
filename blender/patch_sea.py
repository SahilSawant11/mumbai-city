R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-calm.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---- sky: one soft dusk gradient, thin cloud
cut("vec3 lo=mix(vec3(.56,.33,.56)","vec3 c=mix(lo,mi,","vec3 lo=mix(vec3(.70,.52,.56),vec3(1.20,.72,.40),w),mi=mix(vec3(.50,.44,.60),vec3(.96,.56,.46),w),hi=mix(vec3(.24,.32,.52),vec3(.42,.40,.54),w*.7),tp=vec3(.10,.20,.38);\n")
cut("float b0=vn(vec2(cp.x*1.4","float sd=smoothstep(.9986","""vec3 c=skyB(d,uSun,uNight);
vec2 cq=vec2(cp.x*.86+cp.y*.5,cp.y*.86-cp.x*.5);float c1=fbm(cq*vec2(.55,1.5)+vec2(0.,3.)),c2=fbm(cq*vec2(.9,3.4)+11.);
float hz=smoothstep(.02,.16,y),cv=smoothstep(.50,.78,c1*.72+c2*.34)*hz,lt=clamp((c1-fbm(cq*vec2(.55,1.5)+vec2(.10,3.22)))*3.+.5,0.,1.);
vec3 cs=mix(vec3(.46,.40,.56),vec3(.80,.46,.46),w),cl=mix(vec3(.86,.66,.68),vec3(1.32,.88,.62),w);cs=mix(vec3(.030,.034,.075),cs,dk);cl=mix(vec3(.075,.07,.13),cl,dk);
c=mix(c,mix(cs,cl,lt),cv*.55*(1.-.35*smoothstep(.5,.95,y)));
""")
cut("// one layer of long dry-brushed strokes","void main(){vec3 d=normalize(vD)","")
R("float cov=max(A.x,max(B.x,C.x));","float cov=cv;")
# ---- sea: small quiet ripples, sunlit path, no painted patches
cut("float dist=length(vW-cameraPosition);vec2 a=vW.xz*.045","gl_FragColor=vec4(c,1.);}`})));","""float dist=length(vW-cameraPosition);vec2 a=vW.xz*.06+vec2(uT*.06,uT*.04),b=vec2(vW.x*.34+vW.z*.12,vW.z*.62-vW.x*.2)+vec2(uT*.16,-uT*.24);float n1=vn(a)+.5*vn(a*2.3+7.),n2=vn(b)+.5*vn(b*2.3+3.),n3=vn(b*3.7+vec2(uT*.3,0.)),fa=1.-smoothstep(40.,520.,dist),fb=1.-smoothstep(300.,4000.,dist);
vec3 N=normalize(vec3((n1-.75)*.42*fb+(n2-.75)*.62*fa+(n3-.5)*.34*fa*fa,7.,(n2-.75)*.75*fa+(vn(a+31.)-.5)*.46*fb));
vec3 Rf=reflect(V,N);Rf.y=abs(Rf.y);float fr=.05+.95*pow(1.-max(dot(-V,N),0.),4.2),s=max(dot(Rf,uSun),0.);
vec3 deep=mix(vec3(.055,.135,.165),vec3(.008,.015,.04),uNight),c=mix(deep+vec3(.02,.035,.035)*smoothstep(.8,1.2,n2)*fa,skyB(Rf,uSun,uNight)*.92,fr);
vec3 rs=reflect(V,normalize(N*vec3(2.6,1.,2.6)));float gs=max(dot(rs,uSun),0.);c+=vec3(1.9,1.10,.55)*(pow(s,300.)*.8+pow(gs,160.)*smoothstep(.55,.95,n3)*.9)*(1.-smoothstep(.1,.8,uNight));
""")
# ---- finish: a light touch of paint
R("smoothstep(5.,26.,d)*.85","smoothstep(14.,90.,d)*.50")
R("c*=1.+b*.34*nr;c+=b*nr*.05*","c*=1.+b*.15*nr;c+=b*nr*.018*")
R("vec3(.95,.88,1.12),vec3(.88,.93,1.15),uNight)+vec3(.008,.004,.020)","vec3(.98,.95,1.05),vec3(.90,.94,1.12),uNight)+vec3(.005,.004,.012)")
R("fog:0xa77fae","fog:0xae929e");R("amb:0x5a5c9c","amb:0x67719a")
# ---- modelled buildings and their solids
cut("   if(LM3.Trident){const[x,z]=LM3.Trident.at;","   if(LM3.Wankhede){","   const PH={3916:11,3146:9,4735:10,4734:10,1010:43};(C.hide||[]).forEach(i=>{if(PH[i])polys[i][0]=PH[i];LMX.set(i,null)});for(const k in LM3)(LM3[k].sol||[]).forEach(([w,d,a,h])=>rect(LM3[k].at[0],LM3[k].at[1],w,d,a,h));\n")
R(",a0=-Math.atan2(43,54);\n",";\n")
R("['Trident','Oberoi','Wankhede'].forEach","['AirIndia','Express','Trident','Oberoi','NCPA','Ambassador','Soona','Wankhede'].forEach")
# ---- seafront
R("C.marine.forEach(l=>along(l,14,(x,z,dx,dz)=>{\n","const WL=[];{const w=C.wall||[];for(let i=0;i<w.length;i+=2)WL.push({x:w[i],z:w[i+1]})}\n  const nearW=(x,z)=>WL.some(p=>(p.x-x)**2+(p.z-z)**2<4900);\n  C.marine.forEach(l=>along(l,14,(x,z,dx,dz)=>{if(nearW(x,z))return;\n")
R("  const sod=new THREE.Color(1,.72,.35);","""  // The real seafront: wall line from the mapped promenade, paving back to the kerb, hedged median with twin-arm lamps
  const promW0=promP.length/5,twin=[],hedge=[],almond=[],seaT=[];
  if(WL.length){const n=WL.length;WL.forEach((p,i)=>{const a=WL[Math.max(0,i-1)],b=WL[Math.min(n-1,i+1)],dx=b.x-a.x,dz=b.z-a.z,L2=Math.hypot(dx,dz)||1;let nx=dz/L2,nz=-dx/L2;if(nx>0){nx=-nx;nz=-nz}p.nx=nx;p.nz=nz;p.dx=-nz;p.dz=nx;p.a=Math.atan2(p.dx,p.dz);
      let k=3;while(k<46&&!onRoad(p.x-nx*k,p.z-nz*k,.5))k+=.5;p.w=k<46?k:14;p.road=k<46;if(p.road){let e=k+1;while(e<k+26&&onRoad(p.x-nx*e,p.z-nz*e,0))e+=.25;let f=e;while(f<e+9&&!onRoad(p.x-nx*f,p.z-nz*f,0))f+=.25;if(f<e+9&&f-e>.7){p.m=(e+f)/2;p.mw=f-e}}});
    for(let t=0;t<3;t++){const w=WL.map((p,i)=>Math.min(p.w,(WL[Math.max(0,i-1)].w+p.w+WL[Math.min(n-1,i+1)].w)/3));WL.forEach((p,i)=>p.w=w[i])}
    const at2=(p,k)=>[p.x-p.nx*k,p.z-p.nz*k];
    WL.forEach((p,i)=>{const[x1,z1]=at2(p,1.8),[x2,z2]=at2(p,p.w+.2),y=hgt(p.x,p.z)+.535;PR.p.push(x1,y,z1,x2,y,z2);PR.a.push(0,0,1,0,0,0,1,0);if(i)PR.i.push(PR.v-2,PR.v-1,PR.v,PR.v-1,PR.v+1,PR.v);PR.v+=2;
      spawnC.push([...at2(p,6),p.a]);solid(p.x-p.nx*.1,p.z-p.nz*.1,p.a,1.25,3.2,y+.77);
      if(i%2===0&&i<n-1){const hw=(p.w-2.4)/2;promP.push(...at2(p,2+hw),p.dx,p.dz,hw)}
      if(i%3===0)refl.push(p.x+p.nx*26,.3,p.z+p.nz*26);
      const h=[p.x*7.13%1,p.z*3.77%1].map(Math.abs);if(p.w>7)for(const u of i%2?[0]:[0,1.2])if(i%2===0||h[0]<.5){const k=u?p.w*.48:p.w-2.4;if(u&&(p.w<12||h[1]<.55))continue;almond.push(...at2(p,k),3.1+h[0]*1.5)}
      if(p.m&&p.mw<8){const[mx,mz]=at2(p,p.m);if(!onRoad(mx,mz,-.2)){hedge.push([mx,mz,p.a,Math.max(.7,Math.min(2.4,p.mw-.7))]);if(i%5===2)twin.push([mx,mz,p.a])}}else if(i%5===2)twin.push([...at2(p,p.w-.9),p.a])});
    // sitting wall: step, broad flat top, sea face
    {const Pf=[[1.95,.50],[1.95,.86],[1.35,.86],[1.35,1.30],[-1.15,1.30],[-1.15,-1.6]],Cc=[.50,.80,.60,.98,.62],P=[],N=[],C2=[],I=[];let v=0;for(let i=0;i<n-1;i++){const a=WL[i],b=WL[i+1],t=.93+.07*Math.abs(Math.sin(i*12.9898)*43758.5%1);for(let q=0;q<5;q++){const[o0,y0]=Pf[q],[o1,y1]=Pf[q+1],up=q%2,g=Cc[q]*t;for(const[p,o,y]of[[a,o0,y0],[a,o1,y1],[b,o0,y0],[b,o1,y1]]){P.push(p.x-p.nx*o,hgt(p.x,p.z)*.0+y,p.z-p.nz*o);const s2=q===4?1:-1;N.push(up?0:p.nx*s2,up?1:0,up?0:p.nz*s2);C2.push(.70*g,.665*g,.62*g)}I.push(v,v+1,v+2,v+1,v+3,v+2);v+=4}}
     const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C2,3));g.setIndex(I);const m=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});m.onBeforeCompile=q=>shRecv(q);const w=new THREE.Mesh(g,m);w.frustumCulled=false;scene.add(w)}
    // tetrapods: four blunt legs each, heaped from the wall down into the water
    {const D=[[0,1,0],[.943,-.333,0],[-.471,-.333,.816],[-.471,-.333,-.816]],P=[],I=[];let v=0;D.forEach(d=>{const z=new THREE.Vector3(...d),x=new THREE.Vector3(.31,.2,.93).cross(z).normalize(),y=z.clone().cross(x);for(const[r,h]of[[.46,.1],[.33,1.02],[.22,1.12]])for(let k=0;k<6;k++){const a=k*Math.PI/3,c=Math.cos(a)*r,q=Math.sin(a)*r;P.push(z.x*h+x.x*c+y.x*q,z.y*h+x.y*c+y.y*q,z.z*h+x.z*c+y.z*q)}for(let l=0;l<2;l++)for(let k=0;k<6;k++){const a=v+l*6+k,b=v+l*6+(k+1)%6;I.push(a,b,a+6,b,b+6,a+6)}for(let k=1;k<5;k++)I.push(v+12,v+12+k,v+13+k);v+=18});
     const M0=new THREE.MeshLambertMaterial({color:0xffffff});M0.onBeforeCompile=q=>shRecv(q);let sd=77;const rr=()=>(sd=(sd*16807)%2147483647)/2147483647,o=new THREE.Object3D(),CH=32;
     for(let c=0;c<n-1;c+=CH){const A=[];for(let i=c;i<Math.min(n-1,c+CH);i++){const p=WL[i],b=WL[i+1];for(let u=0;u<3;u++)for(let r=0;r<7;r++){const t=(u+rr()*.8+(r%2)*.4)/3,k=2.1+r*1.75+rr()*.7,x=p.x+(b.x-p.x)*t+p.nx*k,z=p.z+(b.z-p.z)*t+p.nz*k;A.push([x,.95-r*.21+rr()*.35,z,1.0+rr()*.28,r])}}
      const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();const mid=WL[Math.min(n-1,c+CH/2)];g.boundingSphere=new THREE.Sphere(new THREE.Vector3(mid.x,0,mid.z),CH*3.4+20);
      const m=new THREE.InstancedMesh(g,M0,A.length);A.forEach(([x,y,z,s2,r],i)=>{o.position.set(x,y,z);o.rotation.set(rr()*6.3,rr()*6.3,rr()*6.3);o.scale.setScalar(s2);o.updateMatrix();m.setMatrixAt(i,o.matrix);const g=(.20+rr()*.12)*(r>4?.62:r>3?.8:1);m.setColorAt(i,tmp.setRGB(g*1.06,g,g*.93));if(r<6)solid(x,z,0,.75,.75,y+.75)});m.userData.noCast=true;scene.add(m)}}
    // median: painted kerb, clipped hedge, tall twin-arm lamps
    {const o=new THREE.Object3D(),lm=c=>{const m=new THREE.MeshLambertMaterial({color:c});m.onBeforeCompile=q=>shRecv(q);return m},gk=new THREE.BoxGeometry(1,.34,1.5),gh=new THREE.BoxGeometry(1,.8,6.1,3,2,9);{const a=gh.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i),z=a.getZ(i),h=Math.sin(x*91+y*47+z*13.7)*43758.5,j=(h-Math.floor(h)-.5);a.setXYZ(i,x*(1+j*.16),y+(y>0?j*.16:0),z)}gh.computeVertexNormals()}
     const K1=new THREE.InstancedMesh(gk,lm(0xffffff),hedge.length*4),H1=new THREE.InstancedMesh(gh,lm(0xffffff),hedge.length);hedge.forEach(([x,z,a,w],i)=>{const dx=Math.sin(a),dz=Math.cos(a);for(let q=0;q<4;q++){const t=(q-1.5)*1.5;o.position.set(x+dx*t,.70,z+dz*t);o.rotation.set(0,a,0);o.scale.set(w+.5,1,1.02);o.updateMatrix();K1.setMatrixAt(i*4+q,o.matrix);K1.setColorAt(i*4+q,tmp.set(q%2?0x26262a:0xd9b23a))}o.position.set(x,1.2,z);o.scale.set(w,1,1);o.updateMatrix();H1.setMatrixAt(i,o.matrix);H1.setColorAt(i,tmp.setHSL(.25+(i%5)*.008,.38,.19+(i%7)*.012));solid(x,z,a,w/2+.2,3.05,1.5)});
     const gp=[new THREE.CylinderGeometry(.09,.17,11.5,7).translate(0,5.75,0),new THREE.BoxGeometry(4.8,.10,.10).translate(0,11.4,0),new THREE.BoxGeometry(.9,.14,.30).translate(2.5,11.42,0),new THREE.BoxGeometry(.9,.14,.30).translate(-2.5,11.42,0)].map(g=>{const m=new THREE.InstancedMesh(g,lm(0x8c8f94),twin.length);twin.forEach(([x,z,a],i)=>{o.position.set(x,.5,z);o.rotation.set(0,a,0);o.scale.set(1,1,1);o.updateMatrix();m.setMatrixAt(i,o.matrix)});return m});
     [K1,H1,...gp].forEach(m=>{m.frustumCulled=false;scene.add(m);details.push(m)});twin.forEach(([x,z,a])=>{for(const q of[-2.5,2.5])lamps.push(x+Math.cos(a)*q,11.8,z-Math.sin(a)*q)})}}
  const sod=new THREE.Color(1,.72,.35);""")
# trees: leafy almonds on the promenade, palms the exception
R("const trees=[],seenR=new Set();","const trees=[],seenR=new Set();for(let i=0;i<almond.length;i+=3){trees.push(almond[i],almond[i+1],almond[i+2]+100);seenR.add(Math.round(almond[i]/7)+','+Math.round(almond[i+1]/7))}")
R("r=trees[3*i+2],pm=rnd()<.06||!isLand(x-130,z)||!isLand(x,z+130);","am=trees[3*i+2]>50,r=trees[3*i+2]-(am?100:0),pm=!am&&(rnd()<.06||(!isLand(x-130,z)||!isLand(x,z+130))&&rnd()<.3);")
# people sitting on the wall
R("float sd=sign(position.x),ph=aP.x,sw=sin(ph)*aP.y*sd,lf=max(0.,cos(ph)*sd)*aP.y,","float am=max(aP.y,0.),sd=sign(position.x),ph=aP.x,sw=sin(ph)*am*sd,lf=max(0.,cos(ph)*sd)*am,")
R("max(0.,1.08-position.y)*.22*aP.y;","max(0.,1.08-position.y)*.22*am;")
R("transformed.x+=sin(ph)*aP.y*.010*smoothstep(.6,1.4,position.y);`)","transformed.x+=sin(ph)*am*.010*smoothstep(.6,1.4,position.y);\n       if(aP.y<-.5&&isA<.5){float t=.90-position.y;if(t>0.){float th=min(t,.43);transformed.y=.90-(t-th)+(t<=.43?position.z*.9:0.);transformed.z=th+(t>.43?position.z*.8:0.);}}`)")
R("const NP=n?Math.min(700,n*3):0","const NP=n?Math.min(900,n*3):0")
R("sc:.9+rnd()*.2,sit:rnd()<.15});","sc:.9+rnd()*.2,sit:rnd()<.42});")
R("const b=5*a.i,dx=promP[b+2],dz=promP[b+3],hw=promP[b+4]*.85,x=promP[b]+dx*a.s+dz*a.o*hw,z=promP[b+1]+dz*a.s-dx*a.o*hw,y=hgt(x,z)+.53+(a.sit?0:Math.abs(Math.sin(a.ph))*.04);","const b=5*a.i,onW=a.sit&&a.i>=promW0,dx=promP[b+2],dz=promP[b+3],hw=onW?promP[b+4]+2.9:promP[b+4]*.85,oo=onW?1:a.o,x=promP[b]+dx*a.s+dz*oo*hw,z=promP[b+1]+dz*a.s-dx*oo*hw,y=onW?.47:hgt(x,z)+.53+(a.sit?0:Math.abs(Math.sin(a.ph))*.04);")
R("a.sit?Math.atan2(-dz,dx)","a.sit?(onW?Math.atan2(dz,-dx):Math.atan2(-dz,dx))")
R("setXY(j,a.ph,a.sit?0:1)","setXY(j,a.ph,onW?-1:a.sit?0:1)")
R("ix=x-sea*dz*hw*.45,iz=z+sea*dx*hw*.45;\n","ix=x-sea*dz*hw*.45,iz=z+sea*dx*hw*.45;if(i/5>=promW0){if(r<.05)put('Cart',ix,iz,a+Math.PI/2,AW[rnd()*AW.length|0]);else if(r<.16)put('Bin',ix,iz,a);continue}\n")
R("?v=6'","?v=7'",s.count("?v=6'"))
s=s.replace("'data/city.json'","'data/city.json?v=2'").replace("'data/land.png'","'data/land.png?v=2'")
open(R0+'index.html','w').write(s)
