# marine-drive.html: draw less of the city, and the sea's lines on phones (round 3). Runs last in md.sh.
# Sahil's Android (Mali-G68) on 26 Dec: 28 fps, 5.1 million triangles a frame, 445 draws, script 19.5 ms, already at the
# lowest resolution step. Resolution was not the limit: the number of triangles and the processor were.
# 1. Big city meshes (all the buildings in one mesh, the Art Deco kit, roads, landmark blocks) were marked to be drawn whole
#    every time: in the picture, in the near shadow map (every frame or every other frame) and in the big shadow map, even
#    the parts behind you or kilometres outside the shadow's few hundred metres. Each is now cut into about two dozen map
#    tiles sharing the same vertex data (no extra memory for vertices), and only tiles in view are drawn. The near shadow map
#    covers ~100 m, so it now draws a few tiles instead of the whole city. The original mesh stays as the parent: hide it or
#    change its material and the tiles follow; if its geometry is replaced, the tiles go and it is drawn whole as before.
#    Tiles are given 40 m of slack round their bounds, for anything a shader moves.
# 2. Sea lines: the comic ink outlines are found from the depth picture, and the near wave patch is a grid whose rows get
#    metres wide towards its edge (72 rows on phones). The ink saw the creases between rows as edges and drew them: lines
#    across the water. The sea now opts out of ink (alpha 2 in the HDR picture, which the ink already reads as "no outline").
#    Objects in the sea keep their own outlines.
# 3. Stars (also reflected in the sea at night) used fract(sin(x)*43758.5) on values in the tens of thousands, which some
#    phone GPUs get wrong in rows. Now a sin-free hash, same density.
# 4. Automatic quality: the processor counts as the limit sooner (script over half the frame and over 12 ms), so crowd and
#    traffic thin before the resolution drops further.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_geo: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)

# ---- 1
R("const CELLS=(()=>{",r"""// big single meshes cut into map tiles, so the parts out of view are skipped (blender/patch_geo.py). ?whole turns it off.
const TILES=(()=>{const L=[];
  const cut=o=>{const g=o.geometry,I=g.index,P=g.attributes.position;if(!I||!P||P.isInterleavedBufferAttribute)return 0;const n=I.count/3|0,A=I.array,Q=P.array;
    let x0=1e9,z0=1e9,x1=-1e9,z1=-1e9;for(let i=0;i<P.count;i++){const x=Q[i*3],z=Q[i*3+2];if(x<x0)x0=x;if(x>x1)x1=x;if(z<z0)z0=z;if(z>z1)z1=z}
    const sz=Math.max(300,Math.sqrt(Math.max(1,(x1-x0)*(z1-z0))/24)),nx=Math.max(1,Math.ceil((x1-x0)/sz)),H=new Map();
    for(let t=0;t<n;t++){const a=A[t*3]*3,b=A[t*3+1]*3,c=A[t*3+2]*3,k=Math.min(nx-1,Math.floor(((Q[a]+Q[b]+Q[c])/3-x0)/sz))+nx*Math.floor(((Q[a+2]+Q[b+2]+Q[c+2])/3-z0)/sz);let q=H.get(k);if(!q)H.set(k,q=[]);q.push(t)}
    if(H.size<3)return 0;const e={o,g,I,P,C:[],dr:g.drawRange.count};
    for(const T of H.values()){const ix=new(P.count>65535?Uint32Array:Uint16Array)(T.length*3);let a=1e9,b=1e9,c=1e9,d=-1e9,f=-1e9,h=-1e9;
      for(let j=0;j<T.length;j++)for(let k=0;k<3;k++){const v=A[T[j]*3+k],p=v*3;ix[j*3+k]=v;if(Q[p]<a)a=Q[p];if(Q[p]>d)d=Q[p];if(Q[p+1]<b)b=Q[p+1];if(Q[p+1]>f)f=Q[p+1];if(Q[p+2]<c)c=Q[p+2];if(Q[p+2]>h)h=Q[p+2]}
      const tg=new THREE.BufferGeometry();for(const k in g.attributes)tg.setAttribute(k,g.attributes[k]);tg.setIndex(new THREE.BufferAttribute(ix,1));
      tg.boundingSphere=new THREE.Sphere(new THREE.Vector3((a+d)/2,(b+f)/2,(c+h)/2),Math.hypot(d-a,f-b,h-c)/2+40);
      const m=new THREE.Mesh(tg,o.material);m.renderOrder=o.renderOrder;m.frustumCulled=true;m.matrixAutoUpdate=false;m.userData.tile=1;o.add(m);e.C.push(m)}
    o.layers.set(31);o.updateMatrixWorld(true);L.push(e);return H.size};
  const init=()=>{if(/[?&]whole\b/.test(location.search))return;let a=0,b=0;
    for(const o of scene.children.slice()){if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||o.userData.tile||Array.isArray(o.material)||o.hasOwnProperty('onBeforeRender'))continue;const g=o.geometry;
      if(!g||!g.index||g.groups.length||g.morphAttributes&&Object.keys(g.morphAttributes).length||g.drawRange.start||g.drawRange.count!==Infinity&&g.drawRange.count<g.index.count)continue;
      if(g.index.count/3<50000)continue;if(!g.boundingSphere)g.computeBoundingSphere();if(g.boundingSphere.radius<600)continue;
      const vs=o.material&&o.material.vertexShader||'';if(/uSeaC|cameraPosition/.test(vs))continue;const k=cut(o);if(k){a++;b+=k}}
    console.log('City tiles:',b,'from',a,'meshes')};
  // the parent changed what it draws: drop the tiles and draw it whole again
  const step=()=>{for(let i=L.length;i--;){const e=L[i],o=e.o;if(o.geometry!==e.g||e.g.index!==e.I||e.g.attributes.position!==e.P||e.g.drawRange.count!==e.dr||Array.isArray(o.material)){for(const m of e.C){o.remove(m);m.geometry.dispose()}o.layers.set(0);L.splice(i,1);continue}
    for(const m of e.C)if(m.material!==o.material){m.material=o.material}}};
  return{init,step,L}})();
const CELLS=(()=>{""")
R("  let on=false;const step=()=>{if(!on){if(!K.go)return;on=true;init()}",
  "  let on=false;const step=()=>{if(!on){if(!K.go)return;on=true;init();try{TILES.init()}catch(e){console.warn('city tiles',e)}}TILES.step();")

# ---- 2
R("gl_FragColor=vec4(LIN(c),1.);}`;\nconst seaBig","gl_FragColor=vec4(LIN(c),2.);}`;\nconst seaBig")

# ---- 3
R("vec3 skyB(vec3 d,vec3 sun,float n){","float hq3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}\nvec3 skyB(vec3 d,vec3 sun,float n){")
R("fract(sin(dot(q,vec3(12.9,78.2,37.7)))*43758.5)","hq3(q)")

# ---- 4
R("cpuB=S.cpu>Math.max(10,f*.75)","cpuB=S.cpu>Math.max(12,f*.5)")
open(P,'w').write(s);print('patch_geo ok',len(s))
