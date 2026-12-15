p='blender/props.py';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,('count',s.count(a),a[:90]);s=s.replace(a,b)
R("lambda p,n:(lin(0x2a1a18) if n.y<-.6 and abs(p.z-1.585-h)<.012 and .015<abs(p.x)<.05 else skin),14)","skin,14)\n    for x in (1,-1): loft([((.03*x,-.088,1.60+h),.016,.006),((.03*x,-.092,1.592+h),.017,.008),((.03*x,-.088,1.584+h),.012,.005)],lin(0x1c1214),6)")
R("P=[(.165,0,1.385),(.205,0,1.31)","P=[(.135,0,1.375),(.185,0,1.335)"); R("r=[.05,.052,.042","r=[.03,.05,.044")
open(p,'w').write(s)
p='index.html';s=open(p).read()
# people
a=s.index("   const merge=parts=>{const Pp=[]");b=s.index("   const P=[];for(let i=0;i<NP;i++){P.push(",a)
s=s[:a]+r"""   const walkMat=()=>{const m=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});m.onBeforeCompile=q=>{
     q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 aP;')
      .replace('#include <begin_vertex>',`#include <begin_vertex>
       float sd=sign(position.x),sw=sin(aP.x)*aP.y,lg=max(0.,.86-position.y),ar=step(.172,abs(position.x))*max(0.,1.34-position.y)*step(.74,position.y);
       transformed.z+=sw*sd*(lg*.42*(1.-step(.172,abs(position.x))*step(.74,position.y))-ar*.45);transformed.y+=max(0.,cos(aP.x)*sd)*aP.y*lg*.12;`)
      .replace('#include <color_vertex>',`vColor.xyz=color.xyz;
       #ifdef USE_INSTANCING_COLOR
       vColor.xyz=mix(color.xyz,instanceColor.xyz,step(.97,min(color.r,min(color.g,color.b))));
       #endif`)};return m};
   const PM=['Man','Kurta','Saree'].map(k=>{const g=PROPS[k].clone(),m=new THREE.InstancedMesh(g,walkMat(),Math.ceil(NP/3));g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(Math.ceil(NP/3)*2),2));return m});
"""+s[b:]
R("     pc.setColorAt(i,tmp.set(CL[rnd()*CL.length|0]));ps.setColorAt(i,tmp.setHSL(.07,.45,.22+rnd()*.12))}\n   [pc,ps].forEach(","     PM[i%3].setColorAt(i/3|0,tmp.set(CL[rnd()*CL.length|0]))}\n   PM.forEach((m,i)=>{m.count=Math.ceil((NP-i)/3)});PM.forEach(")
R("peds=dt=>{if(!pc.visible)return;","peds=dt=>{if(!PM[0].visible)return;")
R("po.rotation.set(0,Math.atan2(dx*a.dir,dz*a.dir),Math.sin(a.ph)*.03);po.scale.set(a.sc,a.sit?.62*a.sc:a.sc,a.sc);po.updateMatrix();pc.setMatrixAt(k,po.matrix);ps.setMatrixAt(k,po.matrix)}\n     pc.instanceMatrix.needsUpdate=ps.instanceMatrix.needsUpdate=true}}",
"po.rotation.set(0,a.sit?Math.atan2(-dz,dx):Math.atan2(dx*a.dir,dz*a.dir),0);po.scale.setScalar(a.sc);po.updateMatrix();const m=PM[k%3],j=k/3|0;m.setMatrixAt(j,po.matrix);m.geometry.attributes.aP.setXY(j,a.ph,a.sit?0:1)}\n     PM.forEach(m=>{m.instanceMatrix.needsUpdate=m.geometry.attributes.aP.needsUpdate=true})}}")
R("CL=[0xd94f4f,0xf2b134,0x3a7d44,0x2f5d9e,0xe8e2d0,0x8e44ad,0xff7f50,0x1abc9c,0xf5f5f5,0x333333,0xc0392b,0xf39c12];","CL=[0xa8434a,0xc9943c,0x4d7a5c,0x3f5f8f,0xc9c0ae,0x7a4a7e,0xb8684a,0x3f8a86,0xd0ccc4,0x4a4a56,0x8f3a3a,0x6f86a8];")
# trees: modelled near the camera, simple shapes beyond
a=s.index("  for(let i=0;i<nt;i++){const x=trees[3*i]");b=s.index("  [trunkM,canM].forEach(m=>{m.frustumCulled=false;scene.add(m)});",a);e=b+len("  [trunkM,canM].forEach(m=>{m.frustumCulled=false;scene.add(m)});")
s=s[:a]+r"""  const T=[];for(let i=0;i<nt;i++){const x=trees[3*i],z=trees[3*i+1],r=trees[3*i+2],pm=rnd()<.06||!isLand(x-130,z)||!isLand(x,z+130);
    T.push({x,z,r,y:hgt(x,z)+.5,pm,a:rnd()*6.28,s:pm?.75+rnd()*.4:r/3.6});canM.setColorAt(i,tmp.setHSL(.25+rnd()*.05,.3+rnd()*.12,.17+rnd()*.07))}
  [trunkM,canM].forEach(m=>{m.frustumCulled=false;scene.add(m)});
  const TM=['Rain','Palm'].map(k=>{const m=new THREE.InstancedMesh(PROPS[k],new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),700);m.frustumCulled=false;scene.add(m);return m});
  let tx0=1e9,tz0=1e9;treeLOD=()=>{const c=cam.position;if((c.x-tx0)**2+(c.z-tz0)**2<900)return;tx0=c.x;tz0=c.z;const cn=[0,0],R=c.y<250?230*230:0;
    for(let i=0;i<nt;i++){const t=T[i],k=t.pm?1:0,near=(t.x-tx0)**2+(t.z-tz0)**2<R&&cn[k]<700,q=near?1e-4:1;
      if(near){o.position.set(t.x,t.y,t.z);o.rotation.set(0,t.a,0);o.scale.setScalar(t.s);o.updateMatrix();TM[k].setMatrixAt(cn[k]++,o.matrix)}
      const r=t.pm?1.8:t.r,th=t.pm?8*t.s:2.5+r*.5;o.rotation.set(0,t.a,0);o.position.set(t.x,t.y,t.z);o.scale.set(q,(th+r*.3)*q,q);o.updateMatrix();trunkM.setMatrixAt(i,o.matrix);
      o.position.y=t.y+th+r*.3;o.scale.set(r*1.2*q,r*.55*q,r*1.2*q);o.updateMatrix();canM.setMatrixAt(i,o.matrix)}
    TM.forEach((m,k)=>{m.count=cn[k];m.instanceMatrix.needsUpdate=true});trunkM.instanceMatrix.needsUpdate=canM.instanceMatrix.needsUpdate=true};"""+s[e:]
R("const details=[];let cars=[]","const details=[],PROPS={};let treeLOD=null,cars=[]")
R("const vehLoad=G=>{","const propLoad=G=>['Man','Kurta','Saree','Palm','Rain'].forEach(n=>{PROPS[n]=toDisplay(G.scene.getObjectByName(n).geometry)});\nconst vehLoad=G=>{")
R("getGLB('models/vehicles.glb')]).then(([C,img,HG,VG])=>{","getGLB('models/vehicles.glb'),getGLB('models/props.glb')]).then(([C,img,HG,VG,PG])=>{")
R("vehLoad(VG);build","vehLoad(VG);propLoad(PG);build")
R("  {const nr=walk.on||cam.position.y<600;","  if(treeLOD)treeLOD();\n  {const nr=walk.on||cam.position.y<600;")
# calmer hero highlights so coat and saffron keep their own colour
R("gradientMap:grad,side:THREE.DoubleSide});HA.meshes.push(o)}","gradientMap:grad,side:THREE.DoubleSide,color:0xa8a8b4});HA.meshes.push(o)}")
open(p,'w').write(s)
