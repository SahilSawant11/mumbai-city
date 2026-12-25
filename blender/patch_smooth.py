# marine-drive.html: a loading screen that never freezes, and less work per frame. Runs last in md.sh. Nothing here changes how the game looks.
# 1. Shaders: three.js asked for each shader's result straight after sending it, so all 80-odd compiled one at a time on the page's
#    own thread (about 4 s on a first visit on an Apple M4, several times that on a phone, and the page was frozen for all of it).
#    Now they are all sent first, the browser compiles them side by side, and the page asks for the results once they are done.
#    Browsers without KHR_parallel_shader_compile get the results one at a time with a breath in between.
# 2. The city is built in steps, with a breath between them, so the loading screen keeps moving and no browser says the page hangs.
# 3. Pictures go to the graphics chip under the loading screen, a few at a time, instead of stuttering through the first seconds of play.
#    Nothing is drawn until all of that is done, so the automatic quality no longer steps down because of loading.
# 4. Leaves on the wind looked up the ground under them up to four times a frame each, and twice that when the frame rate was low
#    (slow devices got the most work). One look-up is kept per leaf and reused while it still holds.
# 5. The park test for street trees checks a park's outer box before walking round its whole edge.
# 6. three.js r128 comes from our own site with one fix (blender/three_fast.py): instanced batches no longer rebuild their vertex layout on every
#    draw. No outside site is needed to start the game any more.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_smooth: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)

# ---- 1 and 3: warm-up under the loading screen
R("const getGLB=u=>",r"""// a breath for the browser: paint, input, then carry on (not a timer, those are slowed to 1 s in background tabs)
const BREATH=(()=>{const c=new MessageChannel(),Q=[];c.port1.onmessage=()=>{const f=Q.shift();if(f)f()};return()=>new Promise(r=>{Q.push(r);c.port2.postMessage(0)})})();
const WARM=async()=>{const gl=ren.getContext(),AU=gl.ACTIVE_UNIFORMS,PX=gl.getExtension('KHR_parallel_shader_compile'),had=new Set(ren.info.programs),mats=new Set(),wait=ms=>new Promise(r=>setTimeout(r,ms));
  // people, trees and street things that are only made on the first tick of the city
  moveCars(0);if(peds)peds(0);if(trains)trains(0);if(treeLOD)treeLOD();if(streetLOD)streetLOD();if(crowd)crowd(0);if(mdPeople)mdPeople(0);if(birds)birds(0,performance.now()/1e3);
  // send every shader without asking for anything back: three.js reads each one's inputs at once, so it is told there are none for now
  const own=Object.prototype.hasOwnProperty.call(gl,'getProgramParameter'),gp=gl.getProgramParameter,chk=ren.debug.checkShaderErrors,q0=quad.material,see=o=>{for(const m of Array.isArray(o.material)?o.material:[o.material])if(m)mats.add(m)};
  ren.debug.checkShaderErrors=false;gl.getProgramParameter=function(p,k){return k===AU?0:gp.call(gl,p,k)};
  try{ren.compile(scene,cam);scene.traverse(see);for(const m of[mBright,mBlur,mFinal]){quad.material=m;ren.compile(qs,qc);mats.add(m)}
    const ms=HA.meshes.map(m=>m.material);HA.meshes.forEach(m=>{m.material=dMatS});try{ren.compile(hero,cam)}finally{HA.meshes.forEach((m,i)=>{m.material=ms[i]})}mats.add(dMatS)
    // the shadow pass draws the same things with its own plain shader: one stand-in for each kind of thing
    const kinds=new Map();let pp=null;scene.traverse(o=>{if(!o.isMesh||o.isSkinnedMesh||o.userData.noCast)return;if(o.material&&o.material.ppl){pp=pp||o;return}const k=[!!o.isInstancedMesh,!!o.instanceColor]+'';if(!kinds.has(k))kinds.set(k,Object.create(o,{material:{value:dMat}}))});
    ren.compile(Object.create(scene,{traverse:{value:f=>kinds.forEach(f)}}),cam);mats.add(dMat);
    if(pp){const m=pp.material;pp.material=pplDep();try{ren.compile(pp,cam)}finally{pp.material=m}mats.add(pplDep())}
  }finally{quad.material=q0;if(own)gl.getProgramParameter=gp;else delete gl.getProgramParameter;ren.debug.checkShaderErrors=chk}
  const L=ren.info.programs.filter(p=>!had.has(p)),t0=performance.now();
  if(PX)while(performance.now()-t0<3e4&&L.some(p=>!gl.getProgramParameter(p.program,PX.COMPLETION_STATUS_KHR)))await wait(30);
  // now fill in the real inputs
  for(const p of L){const u=p.getUniforms(),n=new u.constructor(gl,p.program);if(!gl.getProgramParameter(p.program,gl.LINK_STATUS))console.error('shader',p.name,gl.getProgramInfoLog(p.program));u.seq=n.seq;u.map=n.map;if(!PX)await BREATH()}
  for(const m of mats){const q=ren.properties.get(m);if(q.currentProgram&&q.uniforms){const u=q.currentProgram.getUniforms();q.uniformsList=u.constructor.seqWithValue(u.seq,q.uniforms)}}
  // pictures still on their way get a moment, then everything here goes to the graphics chip in small helpings
  const M=THREE.DefaultLoadingManager,T=new Set(),t1=performance.now(),add=t=>{if(t&&t.isTexture&&t.version>0&&t.image&&!t.isCubeTexture&&!t.isDataTexture3D&&!t.isDataTexture2DArray&&!t.isDepthTexture)T.add(t)};
  while(MLOAD.n>0&&performance.now()-t1<2500)await wait(30);
  for(const m of mats){for(const k in m)if(m[k]&&m[k].isTexture)add(m[k]);const u=ren.properties.get(m).uniforms||m.uniforms;if(u)for(const k in u){const v=u[k]&&u[k].value;if(Array.isArray(v))v.forEach(add);else add(v)}}
  let t=performance.now();for(const x of T){ren.initTexture(x);if(performance.now()-t>10){await BREATH();t=performance.now()}}
  // the chip finishes a shader only when something is first drawn with it: draw the smallest thing of each material once, a few at a time, letting the
  // chip catch up in between, so neither the first frame nor the first look round a corner waits for it (not the whole city: phones lack the memory)
  const settle=async()=>{const f=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0),t=performance.now();gl.flush();if(!f){await BREATH();return}do await wait(4);while(performance.now()-t<4e3&&gl.getSyncParameter(f,gl.SYNC_STATUS)!==gl.SIGNALED);gl.deleteSync(f)};
  const one=new Map(),lights=scene.children.filter(o=>o.isLight),size=o=>{const g=o.geometry,q=g.index||g.attributes.position;return(q?q.count:1e9)*(o.isInstancedMesh?Math.max(1,o.count):1)},t2=performance.now();
  scene.traverse(o=>{if(!(o.isMesh||o.isPoints||o.isLine)||!o.geometry||Array.isArray(o.material)||!o.material||!o.material.visible||o.isInstancedMesh&&!o.count)return;const k=o.material.uuid+!!o.isInstancedMesh+!!o.instanceColor+!!o.isSkinnedMesh,n=size(o),q=one.get(k);if(!q||n<q.n)one.set(k,{o,n})});
  await settle();ren.setRenderTarget(rtS);let i=0;
  for(const{o}of one.values()){const v=o.visible,c=o.frustumCulled;o.visible=true;o.frustumCulled=false;
    try{ren.setRenderTarget(rtS);ren.render(Object.create(scene,{children:{value:lights.concat(o)}}),cam)}finally{o.visible=v;o.frustumCulled=c}
    if(!(++i%6))await settle()}
  ren.setRenderTarget(null);await settle();
  console.log('Warm-up:',L.length,'shaders',Math.round(t1-t0),'ms,',T.size,'pictures',Math.round(t2-t1),'ms,',one.size,'first draws',Math.round(performance.now()-t2),'ms',PX?'':'(one at a time)')};
const getGLB=u=>""")
# pictures on their way (three.js keeps no public count)
R("const LITE=TOUCH||QT<2,","const MLOAD={n:0};{const M=THREE.DefaultLoadingManager,a=M.itemStart,b=M.itemEnd;M.itemStart=u=>{MLOAD.n++;a.call(M,u)};M.itemEnd=u=>{MLOAD.n--;b.call(M,u)}}\nconst LITE=TOUCH||QT<2,")
R("  setTimeout(()=>{try{heroLoad(HG);vehLoad(VG);streetLoad(SG);streetLoad(RG);leafInit();streetKit();build(C,img);scene.traverse(",
  "  setTimeout(async()=>{try{heroLoad(HG);vehLoad(VG);await BREATH();streetLoad(SG);streetLoad(RG);await BREATH();leafInit();await BREATH();streetKit();await BREATH();await build(C,img);BUILT();await BREATH();scene.traverse(")
R("slim();perfCull();CELLS.go=true;try{ren.compile(scene,cam)}catch(e){console.warn('shader warm-up',e)}msg.remove();",
  "slim();perfCull();await BREATH();try{await WARM()}catch(e){console.warn('shader warm-up',e)}CELLS.go=true;await new Promise(r=>{const t=setTimeout(r,1500);requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>{clearTimeout(t);r()})))});msg.remove();")
# nothing is drawn, and nobody can start walking, before the city is ready
R("ren.setAnimationLoop(()=>{if(fSkip())return;const dt=","ren.setAnimationLoop(()=>{if(!CELLS.go||fSkip())return;const dt=")
R("const enterWalk=()=>{if(!world)return;","const enterWalk=()=>{if(!world||!CELLS.go)return;")

# ---- 2: the city in steps. The one callback inside build that can come back early (wall pictures) waits for the end of it
R("const build=(C,img)=>{","let BUILT;const builtP=new Promise(r=>{BUILT=r});\nconst build=async(C,img)=>{")
R("Promise.all(['wall_col','wall_aux','wall_msk'].map(im)).then(A=>{","Promise.all([...['wall_col','wall_aux','wall_msk'].map(im),builtP]).then(A=>{A.pop();")
for a in ["  const OVALS=[];","  const RB=()=>({p:[],a:[],i:[],v:0}),","  polys.forEach((b,i)=>{const q=b[2];let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let k=0;k<q.length;k+=2){x0=Math.min(x0,q[k])",
          "  const KB={P:[],N:[],U:[],B:[],C:[],I:[],v:0};","  const pos=new Float32Array(nv*3),nor=","  const lmMat=new THREE.ShaderMaterial(","  {// vertices go into compact buckets",
          "  const OM=c=>new THREE.MeshLambertMaterial({color:c}),","  const cellsB=new Map(),CS=50;","  const sod=new THREE.Color(1,.72,.35);","  const T=[];for(let i=0;i<nt;i++){","  const tintM=()=>{",
          "  mdPeople=mdCrowd({","  const CP=[0xe9e9e6,"]:
    R("\n"+a,"\n  await BREATH();\n"+a)

# ---- 4
R("  const step=dt=>{T+=dt;\n    for(const l of L){","  const gL=(l,x,z)=>{if(l.gx!==x||l.gz!==z){l.g=gAt(x,z);l.gx=x;l.gz=z}return l.g};\n  const step=dt=>{T+=dt;\n    for(const l of L){")
R("wind(p.x,p.z,T,w);const g=gAt(p.x,p.z),h=p.y-g;","wind(p.x,p.z,T,w);const g=gL(l,p.x,p.z),h=p.y-g;")
R("if(gAt(nx,nz)>p.y+.5){v.x*=-.3;v.z*=-.3}else{p.x=nx;p.z=nz}p.y+=v.y*dt;const g2=gAt(p.x,p.z);","if(gL(l,nx,nz)>p.y+.5){v.x*=-.3;v.z*=-.3}else{p.x=nx;p.z=nz}p.y+=v.y*dt;const g2=gL(l,p.x,p.z);")
R("if(l.p.y-.02<=gAt(l.p.x,l.p.z))o.rotation.set(0,l.b,0);","if(l.p.y-.02<=gL(l,l.p.x,l.p.z))o.rotation.set(0,l.b,0);")
R("if(low){const n=dt>.022?2:1;","if(low){const n=dt>.04?2:1;")

# ---- 5
R("    const op=new Uint8Array(N*N);","    const GB=green.map(g=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(let i=0;i<g.length;i+=2){a=Math.min(a,g[i]);c=Math.max(c,g[i]);b=Math.min(b,g[i+1]);d=Math.max(d,g[i+1])}return[g,a,b,c,d]});\n    const op=new Uint8Array(N*N);")
R("||green.some(g=>ptIn(g,x,z)))continue;op[j*N+i]=1","||GB.some(([g,a,b,c,d])=>x>=a&&x<=c&&z>=b&&z<=d&&ptIn(g,x,z)))continue;op[j*N+i]=1")

# ---- one of the hero's meshes was drawn into the shadow map with a material that reads that same map: the browser refused it, every frame
R("HA.meshes.forEach(m=>{m.material=dMatS});ren.autoClear=false;ren.render(hero,cm);ren.autoClear=ac;",
  "HA.meshes.forEach(m=>{m.material=dMatS});const no=[];hero.traverseVisible(o=>{if(o.isMesh&&o.material&&!Array.isArray(o.material)){const l=ren.properties.get(o.material).uniformsList;if(l&&l.some(u=>u.id==='uSh'||u.id==='uSh2'))no.push(o)}});for(const o of no)o.visible=false;ren.autoClear=false;ren.render(hero,cm);ren.autoClear=ac;for(const o of no)o.visible=true;")

# ---- a sitting group had nobody picked to speak until its timer went below zero; on a first frame with no time passed that stopped the game
R("g.t2=(g.t2||0)-dt;if(g.t2<0){","g.t2=(g.t2||0)-dt;if(g.t2<0||g.sp==null){")

# ---- 6
i=s.index('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js">');e='loaders/RGBELoader.js"></script>';j=s.index(e,i)+len(e)
if s[i:j].count('<script')!=5: raise SystemExit('patch_smooth: three.js tags changed')
s=s[:i]+'<script src="assets/lib/three-r128-fast.js?v=1"></script>'+s[j:]

open(P,'w').write(s);print('patch_smooth ok',len(s))
