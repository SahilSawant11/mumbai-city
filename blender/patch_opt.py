# marine-drive.html: draw only what can be seen. Runs last in md.sh. Nothing here changes how the city looks.
# 1. Cells: lamps, wall boxes, trees and other repeated things were one big batch each, drawn whole every frame (all 335 twin lamps at full
#    detail, even behind you). After the city is built each fixed batch is cut into map squares, and three.js skips the squares out of view,
#    in the shadow maps too. The original batch stays as the source: if its places or colours change the squares are refreshed, and if its
#    count ever changes it goes back to being drawn whole.
# 2. Lamp squares further off use a lamp post with fewer sides (from 110 m, 60 m on phones). Birds use their light shape from 35 m.
#    Median hedges drop their leaf sprigs from 110 m (70 m on phones) and round tree tops halve from 480 m (320 m). Batches that are refilled as
#    you move draw only what is in view (shadows still use all of it).
# 3. The ground is cut into tiles, and squares that are all sea (they were drawn and then thrown away pixel by pixel) are left out.
# 4. Outfits and the get-up motion come gzipped too.
# ?whole in the link turns 1 and 2 off, to compare.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_opt: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
# ---- 1 and 2
R("const perfCull=()=>{",r"""const CELLS=(()=>{const L=[],B=[],m4=new THREE.Matrix4(),v=new THREE.Vector3(),V=[],fru=new THREE.Frustum(),sp=new THREE.Sphere();let fr=0;
  const share=(g,far)=>{const o=new THREE.BufferGeometry();for(const k in g.attributes)o.setAttribute(k,g.attributes[k]);if(g.index)o.setIndex(g.index);o.boundingSphere=far||new THREE.Sphere();return o};
  // copy places and colours from the source, and find how far the square reaches
  const fill=(e,c)=>{const A=e.src.instanceMatrix.array,C=e.src.instanceColor,M=c.m.instanceMatrix.array,S=e.src.geometry.boundingSphere,I=c.I;let a=1e9,b=1e9,d=1e9,p=-1e9,q=-1e9,r=-1e9,R=0;
    for(let j=0;j<I.length;j++){const i=I[j]*16;for(let k=0;k<16;k++)M[j*16+k]=A[i+k];m4.fromArray(A,i);v.copy(S.center).applyMatrix4(m4);const t=S.radius*m4.getMaxScaleOnAxis();
      a=Math.min(a,v.x-t);b=Math.min(b,v.y-t);d=Math.min(d,v.z-t);p=Math.max(p,v.x+t);q=Math.max(q,v.y+t);r=Math.max(r,v.z+t);if(C)for(let k=0;k<3;k++)c.m.instanceColor.array[j*3+k]=C.array[I[j]*3+k]}
    c.s.center.set((a+p)/2,(b+q)/2,(d+r)/2);c.s.radius=Math.hypot(p-a,q-b,r-d)/2+1;c.m.instanceMatrix.needsUpdate=true;if(C)c.m.instanceColor.needsUpdate=true};
  const cut=(src,size,far)=>{const n=src.count,A=src.instanceMatrix.array,H=new Map();for(let i=0;i<n;i++){const k=Math.floor(A[i*16+12]/size)+','+Math.floor(A[i*16+14]/size);let q=H.get(k);if(!q)H.set(k,q=[]);q.push(i)}if(H.size<2)return 0;
    if(!src.geometry.boundingSphere)src.geometry.computeBoundingSphere();const e={src,n,v:src.instanceMatrix.version,cv:src.instanceColor?src.instanceColor.version:0,C:[],far:far?far.d:0};
    for(const I of H.values()){const s=new THREE.Sphere(),g=share(src.geometry,s),m=new THREE.InstancedMesh(g,src.material,I.length);if(src.instanceColor)m.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(I.length*3),3);
      m.renderOrder=src.renderOrder;m.frustumCulled=true;/* off by default for instanced meshes */m.matrixAutoUpdate=false;const c={m,I,s,g,f:far?share(far.g,s):null};fill(e,c);e.C.push(c);src.add(m)}
    src.layers.set(31);L.push(e);return H.size};
  const init=()=>{if(/[?&]whole\b/.test(location.search))return;let a=0,b=0;const K=PROPS.KIT;K.twin.userData.far={g:K.twinFar,d:LITE?60:110};K.one.userData.far={g:K.oneFar,d:LITE?60:110};
    for(const o of scene.children.slice()){if(!o.isInstancedMesh)continue;const g=o.geometry,M=o.material;
      if(g===PROPS.Pigeon&&PROPS.PigeonFar||g===PROPS.Crow&&PROPS.CrowFar){B.push({m:o,n:g,f:g===PROPS.Crow?PROPS.CrowFar:PROPS.PigeonFar});continue}
      if(o.frustumCulled||o.instanceMatrix.usage!==THREE.StaticDrawUsage||o.count!==o.instanceMatrix.count||o.count<24||o.userData.cm||o.hasOwnProperty('onBeforeRender')||Array.isArray(M)||M.ppl)continue;
      if(Object.values(g.attributes).some(q=>q.isInstancedBufferAttribute||q.isInterleavedBufferAttribute))continue;const t=(g.index?g.index.count:g.attributes.position.count)/3;if(t*o.count<1e5&&!g.userData.far)continue;/* small batches cost less whole than as many draws */
      const k=cut(o,t>1000?180:t>100?700:1200,g.userData.far);if(k){a++;b+=k}}
    console.log('Map squares:',b,'from',a,'batches')};
  let on=false;const step=()=>{if(!on){if(!K.go)return;on=true;init()}/* on the first frame of the built city: the trees are only placed by then */const c=cam.position;
    for(let i=L.length;i--;){const e=L[i],o=e.src;if(o.count!==e.n){for(const q of e.C){o.remove(q.m);q.g.dispose();if(q.f)q.f.dispose()}o.layers.set(0);L.splice(i,1);continue}
      const w=o.instanceMatrix.version,u=o.instanceColor?o.instanceColor.version:0;if(w!==e.v||u!==e.cv){e.v=w;e.cv=u;for(const q of e.C)fill(e,q)}
      if(e.far)for(const q of e.C)q.m.geometry=q.s.center.distanceTo(c)-q.s.radius>e.far?q.f:q.g}
    for(const m of V){m.instanceMatrix.updateRange.count=m.count*16;if(m.instanceColor)m.instanceColor.updateRange.count=m.count*3}
    if(!(fr++%12))for(const b of B){const A=b.m.instanceMatrix.array;let d=1e18;for(let i=0;i<b.m.count;i++){const j=i*16;d=Math.min(d,(A[j+12]-c.x)**2+(A[j+13]-c.y)**2+(A[j+14]-c.z)**2)}b.m.geometry=d>(b.m.geometry===b.f?1100:1300)?b.f:b.n}};
  // batches refilled as you move (trees near you, parked things, hedge leaves; userData.vf): just before the main picture the ones in view go to the
  // front of the list and only those are drawn; afterwards the full count is back, so the shadow maps still get the ones behind you
  // (the near shadow map does the same with its own light's view)
  const view=(cm=cam)=>{if(!on||!V.length&&!pickV())return;cm.updateMatrixWorld();fru.setFromProjectionMatrix(m4.multiplyMatrices(cm.projectionMatrix,cm.matrixWorldInverse));
    for(const m of V){const n=m.userData.n0=m.count,A=m.instanceMatrix.array,C=m.instanceColor&&m.instanceColor.array,g=m.geometry;if(!n||!m.visible)continue;if(!g.boundingSphere)g.computeBoundingSphere();
      const see=i=>{m4.fromArray(A,i*16);sp.center.copy(g.boundingSphere.center).applyMatrix4(m4);sp.radius=g.boundingSphere.radius*m4.getMaxScaleOnAxis()+.6;return fru.intersectsSphere(sp)};
      let a=0,b=n-1,ch=false;for(;;){while(a<=b&&see(a))a++;while(b>a&&!see(b))b--;if(a>=b)break;for(let k=0;k<16;k++){const t=A[a*16+k];A[a*16+k]=A[b*16+k];A[b*16+k]=t}if(C)for(let k=0;k<3;k++){const t=C[a*3+k];C[a*3+k]=C[b*3+k];C[b*3+k]=t}ch=true;a++;b--}
      m.count=a;if(ch){m.instanceMatrix.needsUpdate=true;m.instanceMatrix.updateRange.count=n*16;if(C){m.instanceColor.needsUpdate=true;m.instanceColor.updateRange.count=n*3}}}};
  const full=()=>{for(const m of V)if(m.userData.n0!=null){m.count=m.userData.n0;m.userData.n0=null}};
  const pickV=()=>{if(/[?&]whole\b/.test(location.search))return 0;for(const o of scene.children)if(o.userData.vf&&!Object.values(o.geometry.attributes).some(q=>q.isInstancedBufferAttribute))V.push(o);return V.length};
const K={go:false,step,L,V,view,full};return K})();
const perfCull=()=>{""")
R("slim();perfCull();msg.remove();","slim();perfCull();CELLS.go=true;msg.remove();")
R("mdLOD();hedgeLOD();if(U.uNight","mdLOD();hedgeLOD();CELLS.step();if(U.uNight")
R("if(U.uNight.value<.85)shadowPass();ren.setRenderTarget(rtS);ren.render(scene,cam);","if(U.uNight.value<.85)shadowPass();ren.setRenderTarget(rtS);CELLS.view();ren.render(scene,cam);CELLS.full();")
R("scene.overrideMaterial=dMat;ren.setRenderTarget(rt);ren.render(scene,cm);","scene.overrideMaterial=dMat;ren.setRenderTarget(rt);if(small)CELLS.view(cm);ren.render(scene,cm);if(small)CELLS.full();")
# the refilled batches
R("TC[i]);m.frustumCulled=false;m.count=0;","TC[i]);m.userData.vf=1;m.frustumCulled=false;m.count=0;")
R("Math.min(cap,items.length));m.frustumCulled=false;","Math.min(cap,items.length));m.userData.vf=1;m.frustumCulled=false;")
R("m.userData.noCast=true;m.userData.n=n;","m.userData.noCast=true;m.userData.vf=1;m.userData.n=n;")
# median hedge: 900 leaf sprigs a piece near you, the plain clipped shape further off (its leaves are under a pixel there)
R("gh.deleteAttribute('uv');gh.setIndex(I2)}","gh.deleteAttribute('uv');gh.setIndex(I2);const f=new THREE.BoxGeometry(1,.8,6.1,4,3,12),b=f.attributes.position;for(let i=0;i<b.count;i++){const x=b.getX(i)*2,y=b.getY(i)/.4,z=b.getZ(i),t=Math.max(0,y),r=Math.max(0,1-.42*t*t*x*x),e=.90+.10*Math.sin(z*2.1)+.06*Math.sin(z*5.3+1);b.setXYZ(i,x*.52*(1-.16*t*t),(y>0?y*r*e*1.04:y)*.40,z)}f.computeVertexNormals();f.deleteAttribute('uv');gh.userData.far={g:f,d:LITE?70:110}}")
# round tree tops: 180 triangles, 80 once they are a few pixels wide
R("canM=new THREE.InstancedMesh((()=>{const g0=new THREE.IcosahedronGeometry(1,2)","canM=new THREE.InstancedMesh((()=>{const mk=D=>{const g0=new THREE.IcosahedronGeometry(1,D)")
R("N.setXYZ(i,x,y*1.5+.25,z)}return g})(),","N.setXYZ(i,x,y*1.5+.25,z)}return g},g=mk(2);g.userData.far={g:mk(1),d:LITE?320:480};return g})(),")
R("lamp=(h,arms,c,rise=.9)=>{const M=new Geo(),","lamp=(h,arms,c,rise=.9,lo)=>{const M=new Geo(),")
R("[0,h,0,.03]],14,k);for(","[0,h,0,.03]],lo?5:14,k);if(!lo)for(")
R("for(let i=0;i<=8;i++){const t=i/8;P.push([dx*l*t,h-rise","const nA=lo?4:8;for(let i=0;i<=nA;i++){const t=i/nA;P.push([dx*l*t,h-rise")
R(".046-.014*t])}M.tube(P,9,k);",".046-.014*t])}M.tube(P,lo?4:9,k);")
R("road:lamp(7.85,","twinFar:lamp(11.5,[[1,0,2.2],[-1,0,2.2]],'#8f9395',.9,1),oneFar:lamp(10,[[1,0,1.6]],'#4e565c',.9,1),road:lamp(7.85,")
# ---- 3
R("ground.frustumCulled=false;ground.userData.noCast=true;scene.add(ground);",r"""{const nx=gX.length-1,nz=gZ.length-1,T=72,W=M.gw+1,A=new Uint32Array(W*(M.gh+1)),I=gg.index.array,Q=gg.attributes.position.array,G=new THREE.Group();
    for(let j=0;j<M.gh;j++)for(let i=0,r=0;i<M.gw;i++){r+=md[(j*M.gw+i)*4]>12?1:0;A[(j+1)*W+i+1]=A[j*W+i+1]+r}
    // any land within 60 m of this square of the map (beyond the map's edge counts as land, so nothing is lost there)
    const land=(x0,z0,x1,z1)=>{const a=Math.floor((x0-60-M.x0)/MG),b=Math.floor((z0-60-M.z0)/MG),c=Math.ceil((x1+60-M.x0)/MG),d=Math.ceil((z1+60-M.z0)/MG);if(a<0||b<0||c>M.gw||d>M.gh)return true;return A[d*W+c]-A[b*W+c]-A[d*W+a]+A[b*W+a]>0};
    let kept=0;for(let tz=0;tz<nz;tz+=T)for(let tx=0;tx<nx;tx+=T){const O=[];let a=1e9,b=1e9,c=1e9,d=-1e9,e=-1e9,f=-1e9;
      for(let z=tz;z<Math.min(nz,tz+T);z++)for(let x=tx;x<Math.min(nx,tx+T);x++){if(!land(gX[x],gZ[z],gX[x+1],gZ[z+1]))continue;const k=(z*nx+x)*6;for(let q=0;q<6;q++){const i=I[k+q],p=i*3;O.push(i);a=Math.min(a,Q[p]);d=Math.max(d,Q[p]);b=Math.min(b,Q[p+1]);e=Math.max(e,Q[p+1]);c=Math.min(c,Q[p+2]);f=Math.max(f,Q[p+2])}}
      if(!O.length)continue;kept+=O.length/3;const g=new THREE.BufferGeometry();for(const k in gg.attributes)g.setAttribute(k,gg.attributes[k]);g.setIndex(new THREE.BufferAttribute(new Uint32Array(O),1));g.boundingSphere=new THREE.Sphere(new THREE.Vector3((a+d)/2,(b+e)/2,(c+f)/2),Math.hypot(d-a,e-b,f-c)/2+1);G.add(new THREE.Mesh(g,ground.material))}
    console.log('Ground tiles:',G.children.length,'triangles',kept,'of',I.length/3);G.userData.noCast=true;scene.add(G)}""")
# ---- 4
R("fetch('assets/real/people/getup.bin?v=1').then(r=>r.ok?r.arrayBuffer():null)","gzBuf('assets/real/people/getup.bin?v=1')")
R("new THREE.GLTFLoader().load('assets/real/bodies/'+id+'/hero.glb?v=1',g=>{","gzBuf('assets/real/bodies/'+id+'/hero.glb?v=1').then(b=>new THREE.GLTFLoader().parse(b,'',g=>{")
i=s.index("gzBuf('assets/real/bodies/'+id");j=s.index("ok(G)},undefined,no)));",i);s=s[:j]+"ok(G)},no)).catch(no)));"+s[j+len("ok(G)},undefined,no)));"):]
R("new THREE.GLTFLoader().load('assets/real/creator/hero.glb?v=1',g=>{","gzBuf('assets/real/creator/hero.glb?v=1').then(b=>new THREE.GLTFLoader().parse(b,'',g=>{")
i=s.index("gzBuf('assets/real/creator/hero.glb");j=s.index("ok(G)},undefined,no)));",i);s=s[:j]+"ok(G)},no)).catch(no)));"+s[j+len("ok(G)},undefined,no)));"):]
open(P,'w').write(s);print('patch_opt ok',len(s))
