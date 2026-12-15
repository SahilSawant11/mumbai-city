import re
p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
R("?v=2'","?v=3'",6)
# vehicles
R("[2.5,3,10.4,0,0,0]],VM=[null,null,null],VCAP=140,vN=[0,0,0]","[2.5,3,10.4,0,0,0],[1.7,.8,4.35,1.4,.6,2.1],[1.78,.95,4.15,1.5,.65,2.6]],VK=['Car','Taxi','Bus','Sedan','Suv'],VM=[],VH=[],VCAP=140,VHC=36,vN=[0,0,0,0,0],vH=[0,0,0,0,0]")
i=s.index("const vehLoad=G=>");j=s.index("const shove=")
s=s[:i]+r"""// Painted metal and glass: sky in the windows, a clear-coat glint, lamps that come on at dusk
const carMat=()=>{const m=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});m.onBeforeCompile=q=>{shRecv(q);for(const k of['uNight','uZen','uHor','uSun','uSunCol'])q.uniforms[k]=U[k];
  q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vNw;varying float vWh;').replace('#include <color_vertex>',`vColor.xyz=color.xyz;vWh=step(.97,min(color.r,min(color.g,color.b)));
    #ifdef USE_INSTANCING_COLOR
    vColor.xyz=mix(color.xyz,instanceColor.xyz,vWh);
    #endif`).replace('#include <begin_vertex>',`#include <begin_vertex>
    {vec3 nn=normal;
    #ifdef USE_INSTANCING
    nn=mat3(instanceMatrix)*nn;
    #endif
    vNw=mat3(modelMatrix)*nn;}`);
  q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vNw;varying float vWh;uniform float uNight;uniform vec3 uZen,uHor,uSun,uSunCol;').replace('#include <emissivemap_fragment>',`{vec3 N=normalize(vNw),V=normalize(cameraPosition-vWs);if(dot(N,V)<0.)N=-N;vec3 r=reflect(-V,N),k=vColor;
    float gl=(1.-vWh)*step(abs(k.r-.395),.07)*step(k.r*1.12,k.b)*step(k.b,.52),lm=(1.-vWh)*step(.93,k.r)*step(.85,k.g)*step(k.b,.90),tl=(1.-vWh)*step(.72,k.r)*step(k.g,.42)*step(k.b,.30)*step(.17,k.g),fr=pow(1.-max(0.,dot(N,V)),4.);
    vec3 sky=mix(uHor,uZen,smoothstep(.0,.65,r.y));sky=mix(vec3(.10,.09,.12)*(uHor+.3),sky,smoothstep(-.06,.10,r.y));
    totalEmissiveRadiance+=sky*(gl*(.22+.6*fr)+(1.-gl)*(.035+.30*fr))+uSunCol*pow(max(0.,dot(r,normalize(uSun))),90.)*(.35+gl*.5)*shF(vWs+vec3(0.,.05,0.));
    totalEmissiveRadiance+=vec3(1.,.85,.6)*lm*(.15+1.1*uNight)+vec3(1.,.12,.06)*tl*(.10+.8*uNight);}`)};return m};
const vehLoad=G=>{G.scene.children.slice().forEach(o=>{if(o.geometry)PROPS[o.name]=toDisplay(o.geometry)});const M=carMat();
  VK.forEach((n,i)=>{[[VM,n+'Far',VCAP],[VH,n,VHC]].forEach(([A,k,cp])=>{const m=new THREE.InstancedMesh(PROPS[k],M,cp);for(let j=0;j<cp;j++)m.setColorAt(j,vc.set(0xffffff));m.count=0;m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(m);A[i]=m})})};
"""+s[j:]
R("ty=r<.04?2:r<.22?1:0;","ty=r<.04?2:r<.32?1:r<.56?0:r<.80?3:4;")
R("vN[0]=vN[1]=vN[2]=0;","vN.fill(0);vH.fill(0);")
R("const V=VM[k.ty],near=V&&vN[k.ty]<VCAP&&(x-cam.position.x)**2+(z-cam.position.z)**2+(yb-cam.position.y)**2<260*260,","const d2=(x-cam.position.x)**2+(z-cam.position.z)**2+(yb-cam.position.y)**2,hi=d2<38*38&&vH[k.ty]<VHC,V=(hi?VH:VM)[k.ty],near=V&&(hi||vN[k.ty]<VCAP)&&d2<260*260,")
R("const j=vN[k.ty]++;","const j=(hi?vH:vN)[k.ty]++;"); R("if(k.ty===0)V.setColorAt(j,vc.set(k.col))","if(k.ty!==1&&k.ty!==2)V.setColorAt(j,vc.set(k.col))")
R("VM.forEach((m,i)=>{if(m){m.count=vN[i];m.instanceMatrix.needsUpdate=true;if(i===0)m.instanceColor.needsUpdate=true}});","[[VM,vN],[VH,vH]].forEach(([A,n])=>A.forEach((m,i)=>{m.count=n[i];m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true}));")
R("stream(PROPS.Car,parked,190,160);","{const pk=[[],[],[],[]];parked.forEach(t=>{const q=Math.abs(Math.floor(t.x*7.3+t.z*3.1))%10;pk[q<4?0:q<7?1:q<9?2:3].push(t)});const PM2=carMat();['Car','Sedan','Suv','Taxi'].forEach((k,i)=>{if(!pk[i].length)return;stream(PROPS[k+'Far'],pk[i],190,90,PM2);near[near.length-1].min2=34*34;stream(PROPS[k],pk[i],34,16,PM2)})}")
# trees
i=s.index("  const TM=['Rain','Palm'].map(");j=s.index("  let tx0=1e9,tz0=1e9;treeLOD=")
s=s[:i]+r"""  const treeM=()=>{const m=new THREE.MeshLambertMaterial({color:0xa3a08c,emissive:0x0b0c0a,vertexColors:true,side:THREE.DoubleSide});m.onBeforeCompile=q=>{shRecv(q);q.uniforms.uT=U.uT;q.uniforms.uSun=U.uSun;q.uniforms.uSunCol=U.uSunCol;
    q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nuniform float uT;varying float vLf;').replace('#include <begin_vertex>',`#include <begin_vertex>
      {float h=smoothstep(2.6,5.5,position.y),a=instanceMatrix[3][0]*.13+instanceMatrix[3][2]*.11;vLf=step(color.r*1.06,color.g);transformed.x+=h*(sin(uT*.9+a)*.07+sin(uT*2.7+position.z*2.3+position.y*1.7+a)*.035);transformed.z+=h*(cos(uT*.8+a)*.05+sin(uT*3.1+position.x*2.1+a)*.03);}`);
    q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying float vLf;uniform vec3 uSun,uSunCol;').replace('#include <emissivemap_fragment>',`{vec3 V=normalize(vWs-cameraPosition);totalEmissiveRadiance+=diffuseColor.rgb*uSunCol*vLf*(.10+.55*pow(max(0.,dot(V,normalize(uSun))),3.))*shF(vWs+normalize(uSun)*.6);}`)};return m};
  const tMat=treeM(),TM=['RainFar','Palm','GulFar','Rain','Gul'].map((k,i)=>{const m=new THREE.InstancedMesh(PROPS[k],tMat,i<3?700:60);m.frustumCulled=false;m.count=0;scene.add(m);return m});
"""+s[j:]
R("(c.x-tx0)**2+(c.z-tz0)**2<900)return;","(c.x-tx0)**2+(c.z-tz0)**2<100)return;")
R("const cn=[0,0],R=c.y<250?230*230:0;","const cn=[0,0,0,0,0],R=c.y<250?230*230:0,H2=c.y<60?42*42:0;")
R("const t=T[i],k=t.pm?1:0,near=(t.x-tx0)**2+(t.z-tz0)**2<R&&cn[k]<700,","const t=T[i],d2=(t.x-tx0)**2+(t.z-tz0)**2,gu=i%7===3;let k=t.pm?1:gu?2:0;if(!t.pm&&d2<H2&&cn[gu?4:3]<60)k=gu?4:3;const near=d2<R&&cn[k]<(k<3?700:60),")
open(p,'w').write(s)
