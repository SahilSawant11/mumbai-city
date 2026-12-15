p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,('count',s.count(a),a[:90]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1 and s.count(b)>=1,(s.count(a),s.count(b),a[:60]); i=s.index(a);j=s.index(b,i)+len(b);s=s[:i]+new+s[j:]
R('controls/OrbitControls.js"></script>','controls/OrbitControls.js"></script>\n<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>')
# hero model
cut("const hero=new THREE.Group(),rig=","scarfUp(0,0);\n",r"""const hero=new THREE.Group();
const grad=new THREE.DataTexture(new Uint8Array([95,165,255]),3,1,THREE.LuminanceFormat);grad.minFilter=grad.magFilter=THREE.NearestFilter;grad.needsUpdate=true;
// Models are authored in linear colour; the page shades in display space
const toDisplay=g=>{const c=g.attributes.color;if(!c)return g;const n=c.count,k=c.itemSize,m=c.normalized?(c.array instanceof Uint8Array?255:65535):1,o=new Float32Array(n*3);
  for(let i=0;i<n;i++)for(let j=0;j<3;j++)o[i*3+j]=Math.pow(c.array[i*k+j]/m,1/2.2);g.setAttribute('color',new THREE.BufferAttribute(o,3));return g};
const HA={m:null,a:{},hand:null,meshes:[]},dMatS=new THREE.MeshDepthMaterial({side:THREE.DoubleSide,skinning:true});
const heroLoad=G=>{G.scene.traverse(o=>{if(o.isSkinnedMesh){toDisplay(o.geometry);o.frustumCulled=false;const glow=/Visor/i.test(o.material.name);
    o.material=glow?new THREE.MeshBasicMaterial({color:0xffd27a,skinning:true,side:THREE.DoubleSide}):new THREE.MeshToonMaterial({vertexColors:true,skinning:true,gradientMap:grad,side:THREE.DoubleSide});HA.meshes.push(o)}
    if(o.name==='handR')HA.hand=o});
  hero.add(G.scene);HA.m=new THREE.AnimationMixer(G.scene);G.animations.forEach(c=>{const a=HA.m.clipAction(c);a.play();a.setEffectiveWeight(c.name==='Idle'?1:0);HA.a[c.name]=a})};
const heroPose=(dt,hs,run)=>{if(!HA.m)return;const A=HA.a,T={Idle:0,Walk:0,Run:0,Jump:0,Swing:0};walk.climb=Math.max(0,(walk.climb||0)-dt);
  if(walk.swing||walk.climb>0)T.Swing=1;else if(!walk.onG)T.Jump=1;else{const r=Math.max(0,Math.min(1,(hs-2.5)/2.5)),m=Math.min(1,hs/1);T.Run=r*m;T.Walk=(1-r)*m;T.Idle=1-m}
  for(const k in T)if(A[k])A[k].setEffectiveWeight(A[k].getEffectiveWeight()+(T[k]-A[k].getEffectiveWeight())*Math.min(1,dt*10));
  if(A.Walk)A.Walk.timeScale=Math.max(.5,hs/1.7);if(A.Run)A.Run.timeScale=Math.max(.7,Math.min(1.9,hs/6.3));HA.m.update(dt);
  hero.rotation.x+=((walk.swing?-Math.max(-.5,Math.min(.5,walk.v.y*.03)):0)-hero.rotation.x)*Math.min(1,dt*6)};
""")
cut("  if(walk.onG){walk.ph+=dt*hs","rig.position.y=0}\n","  heroPose(dt,hs,run);\n")
R("hand.set(0,-.27,0);armR.b.localToWorld(hand);","hero.updateMatrixWorld(true);HA.hand?HA.hand.getWorldPosition(hand):hand.copy(p).setY(p.y+2.1);")
R("scarfUp(v.length(),performance.now()/1000);","")
# skinned hero needs its own depth material in the shadow pass
R("scene.overrideMaterial=null;for(const o of hid)o.visible=true};","""scene.overrideMaterial=null;for(const o of hid)o.visible=true;
  if(walk.on&&HA.meshes.length){const ms=HA.meshes.map(m=>m.material),ac=ren.autoClear;HA.meshes.forEach(m=>{m.material=dMatS});ren.autoClear=false;ren.render(hero,sCam);ren.autoClear=ac;HA.meshes.forEach((m,i)=>{m.material=ms[i]})}};""")
R("for(const o of scene.children)if((o.isPoints||o.userData.noCast)&&o.visible)","for(const o of scene.children)if((o.isPoints||o.userData.noCast||o===hero)&&o.visible)")
# vehicles: detailed near the camera, boxes far away
R("SZ=[[1.75,.85,4.1,1.6,.6,2.2],[1.6,.8,3.7,1.5,.6,1.9],[2.6,2.9,11,0,0,0]];","SZ=[[1.62,.8,3.85,1.4,.6,2.1],[1.5,.8,3.95,1.3,.6,1.6],[2.5,3,10.4,0,0,0]],VM=[null,null,null],VCAP=140,vN=[0,0,0],vc=new THREE.Color();")
R("const build=(C,img)=>{\n","""const vehLoad=G=>{['Car','Taxi','Bus'].forEach((n,i)=>{const o=G.scene.getObjectByName(n);if(!o)return;
  const m=new THREE.InstancedMesh(toDisplay(o.geometry),new THREE.MeshPhongMaterial({vertexColors:true,shininess:70,specular:0x554a5c}),VCAP);
  for(let j=0;j<VCAP;j++)m.setColorAt(j,vc.set(0xffffff));m.count=0;m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);scene.add(m);VM[i]=m})};
const build=(C,img)=>{
""")
R("cars.forEach((k,i)=>{carBody.setColorAt(i,tmp.set(k.ty===1?0x141414:k.ty===2?0xb8262b:CP[rnd()*CP.length|0]));","cars.forEach((k,i)=>{k.col=CP[rnd()*CP.length|0];carBody.setColorAt(i,tmp.set(k.ty===1?0x141414:k.ty===2?0xb8262b:k.col));")
R("isLand=carPts.userData.isLand;\n","isLand=carPts.userData.isLand;vN[0]=vN[1]=vN[2]=0;\n")
R("    co.position.set(x,yb,z);co.rotation.set(0,Math.atan2(dx,dz),0);co.scale.set(S[0],S[1],S[2]);co.updateMatrix();carBody.setMatrixAt(n,co.matrix);\n    co.position.set(x-dx*.2,yb+S[1],z-dz*.2);co.scale.set(S[3]||1e-4,S[4]||1e-4,S[5]||1e-4);",
"""    const V=VM[k.ty],near=V&&vN[k.ty]<VCAP&&(x-cam.position.x)**2+(z-cam.position.z)**2+(yb-cam.position.y)**2<260*260,q=near?1e-4:1;
    co.position.set(x,yb,z);co.rotation.set(0,Math.atan2(dx,dz),0);
    if(near){const j=vN[k.ty]++;co.scale.set(1,1,1);co.updateMatrix();V.setMatrixAt(j,co.matrix);if(k.ty===0)V.setColorAt(j,vc.set(k.col))}
    co.scale.set(S[0]*q,S[1]*q,S[2]*q);co.updateMatrix();carBody.setMatrixAt(n,co.matrix);
    co.position.set(x-dx*.2,yb+S[1],z-dz*.2);co.scale.set(S[3]*q||1e-4,S[4]*q||1e-4,S[5]*q||1e-4);""")
R("  a.needsUpdate=true;carBody.instanceMatrix","  VM.forEach((m,i)=>{if(m){m.count=vN[i];m.instanceMatrix.needsUpdate=true;if(i===0)m.instanceColor.needsUpdate=true}});\n  a.needsUpdate=true;carBody.instanceMatrix")
# loading
R("Promise.all([getJSON('data/city.json'),getImg('data/land.png')]).then(([C,img])=>{","const getGLB=u=>fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.arrayBuffer()}).then(b=>new Promise((ok,no)=>new THREE.GLTFLoader().parse(b,'',ok,no)));\nPromise.all([getJSON('data/city.json'),getImg('data/land.png'),getGLB('models/hero.glb'),getGLB('models/vehicles.glb')]).then(([C,img,HG,VG])=>{")
R("try{build(C,img);","try{heroLoad(HG);vehLoad(VG);build(C,img);")
R("10,500 mapped buildings","7,000 mapped buildings")
open(p,'w').write(s)
