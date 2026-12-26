# marine-drive.html: the sea's stripes on phones, and less drawing of things too small to see. Runs last in md.sh.
# 1. Noise: the shaders' random numbers came from fract(sin(x)*43758.5) with x in the hundreds of thousands out on the sea.
#    Many phone GPUs (Adreno, Mali) work out sin() of big numbers roughly, so whole rows of the noise came out the same:
#    horizontal stripes on the water. It is now a hash with no sin() (Dave Hoskins' hash12), which stays even at any size
#    and is a little cheaper too. Same kind of noise everywhere, so the look is the same; the random pattern itself differs.
# 2. The far sea was one 120 km square of two triangles, so its world position was spread across tens of kilometres per
#    triangle, which phones interpolate with less care. It is now a 40 x 40 grid (3 km squares), 3,200 triangles.
# 3. Map squares of repeated things (patch_opt.py) are skipped when even the biggest piece in the square would be under
#    2 pixels tall at the current resolution. Nothing you can make out goes; far squares stop costing triangles.
#    ?whole turns the map squares off, as before.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_peak: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# 1
R("const NOISE=`float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}",
  "const NOISE=`float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}")
# 2
R("const seaBig=new THREE.Mesh(new THREE.PlaneGeometry(120000,120000).rotateX(","const seaBig=new THREE.Mesh(new THREE.PlaneGeometry(120000,120000,40,40).rotateX(")
# 3
R("const t=S.radius*m4.getMaxScaleOnAxis();\n      a=Math.min(a,v.x-t);","const t=S.radius*m4.getMaxScaleOnAxis();R=Math.max(R,t);\n      a=Math.min(a,v.x-t);")
R("c.s.center.set((a+p)/2,(b+q)/2,(d+r)/2);c.s.radius=Math.hypot(p-a,q-b,r-d)/2+1;","c.s.center.set((a+p)/2,(b+q)/2,(d+r)/2);c.s.radius=Math.hypot(p-a,q-b,r-d)/2+1;c.r=R;")
R("      if(e.far)for(const q of e.C)q.m.geometry=q.s.center.distanceTo(c)-q.s.radius>e.far?q.f:q.g}",
  "      for(const q of e.C){const dq=q.s.center.distanceTo(c)-q.s.radius;q.m.visible=dq<q.r*KD;if(e.far)q.m.geometry=dq>e.far?q.f:q.g}}")
# how far a piece of radius 1 stays at least 2 pixels tall: view height in pixels / (2 * tan(fov / 2) * 2 px), radius doubled for its height
R("    for(let i=L.length;i--;){const e=L[i],o=e.src;if(o.count!==e.n)",
  "    const KD=Math.max(200,(typeof rtS!=='undefined'?rtS.height:innerHeight)/(2*Math.tan(cam.fov*Math.PI/360)));\n    for(let i=L.length;i--;){const e=L[i],o=e.src;if(o.count!==e.n)")

# 4. The big sun shadow map (the whole city in view of the sun) was redrawn in one go every 1.5 s, whenever the sun moved
#    a little (about every 2 s in the fast day) and every 20 m you moved: one frame in every 90 drew the city a second time,
#    a regular stutter on phones and slower laptops. It is now drawn over 4 frames into a spare map (the heaviest pieces
#    spread evenly between them) and swapped in when complete, so no single frame carries it. Same shadows, up to 4 frames later.
R("const SHL=[380,760,1520,2400],SHU=[260,520,1100];let shI=0;",
r"""// the big sun shadow map, drawn over 4 frames into a spare map and swapped in when complete (blender/patch_peak.py)
const FAR=(()=>{const B=new THREE.WebGLRenderTarget(SHR,SHR,{depthBuffer:true,depthTexture:new THREE.DepthTexture(SHR,SHR,THREE.UnsignedIntType)}),M=new THREE.Matrix4(),W=new WeakMap(),v=new THREE.Vector3(),F={on:false,k:0,K:1,G:null,front:sRT,back:B,first:true};
  const tc=o=>{let n=W.get(o);if(n!=null)return n;n=0;o.traverse(m=>{const g=m.geometry;if(g&&g.attributes&&g.attributes.position)n+=((g.index?g.index.count:g.attributes.position.count)/3)*(m.isInstancedMesh?Math.max(1,m.count):1)});W.set(o,n=Math.max(n,1));return n};
  const skip=o=>o.isPoints||o.userData.noCast||o===hero||(o.material&&o.material.ppl);
  F.start=(half,c)=>{const cm=sCam,t=2*half/SHR;cm.position.set(0,0,0).addScaledVector(U.uSun.value,cm.userData.D||2000);cm.lookAt(0,0,0);cm.updateMatrixWorld();v.set(c.x,0,c.z).applyMatrix4(cm.matrixWorldInverse);v.x=Math.round(v.x/t)*t;v.y=Math.round(v.y/t)*t;v.z=0;
    v.applyMatrix4(cm.matrixWorld);cm.position.copy(v);cm.updateMatrixWorld();M.multiplyMatrices(cm.projectionMatrix,cm.matrixWorldInverse);
    const K=F.first?1:4,bins=[];for(let i=0;i<K;i++)bins.push({n:0,s:new Set()});
    for(const[n,o]of scene.children.filter(o=>o.visible&&!skip(o)).map(o=>[tc(o),o]).sort((a,b)=>b[0]-a[0])){let b=bins[0];for(const q of bins)if(q.n<b.n)b=q;b.n+=n;b.s.add(o)}
    F.G=bins;F.K=K;F.k=0;F.on=true;F.first=false};
  F.step=()=>{if(!F.on)return;const G=F.G[F.k].s,hid=[],cms=[];for(const o of scene.children)if(o.visible&&!G.has(o)){o.visible=false;hid.push(o)}
    for(const o of G)if(o.userData.cm){o.scale.setScalar(.01);o.updateMatrixWorld();cms.push(o)}
    const ac=ren.autoClear;ren.autoClear=F.k===0;scene.overrideMaterial=dMat;ren.setRenderTarget(F.back);ren.render(scene,sCam);scene.overrideMaterial=null;ren.autoClear=ac;
    for(const o of cms){o.scale.setScalar(1);o.updateMatrixWorld()}for(const o of hid)o.visible=true;
    if(++F.k>=F.K){F.on=false;const f=F.front;F.front=F.back;F.back=f;U.uSh.value=F.front.depthTexture;U.uSM.value.copy(M)}};
  return F})();
const SHL=[380,760,1520,2400],SHU=[260,520,1100];let shI=0;""")
R("const HB=SHL[shI];if(HB!==sCam.userData.H){","const HB=SHL[shI];if(HB!==sCam.userData.H&&!FAR.on){")
R("if(sunMoved||(c.x-sf.x)**2+(c.z-sf.z)**2>400*(HB/380)**2*(LOWQ?4:1)||sf.n++>(LOWQ?180:90)){sunMoved=false;sf={x:c.x,z:c.z,n:0};shRender(sCam,sRT,U.uSM.value,HB,c,false)}",
  "if(!FAR.on&&(sunMoved||(c.x-sf.x)**2+(c.z-sf.z)**2>400*(HB/380)**2*(LOWQ?4:1)||sf.n++>(LOWQ?180:90))){sunMoved=false;sf={x:c.x,z:c.z,n:0};FAR.start(HB,c)}FAR.step();")
open(P,'w').write(s);print('patch_peak ok',len(s))
