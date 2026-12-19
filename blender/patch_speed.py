# marine-drive.html: smoother on weak phones, and no dark patch when you zoom out. Run last (blender/md.sh does).
# 1. Shadows: the big shadow map covered a fixed 760 m square round you, so from high up a shaded patch sat in a sunlit city.
#    It now grows with the camera's height (760 m, 1.5 km, 3 km, 4.8 km across, with a little lag so it doesn't flicker)
#    and the small sharp map near you is skipped while you're up high, since you can't see its detail from there.
# 2. Smaller download: md_dist.sh also writes gzipped copies of the trees, crowd, fight, car, prop and hero files
#    (about 26 MB down to about 13 MB). The page fetches the .gz and unpacks it in the browser; with no DecompressionStream
#    (older browsers) or no .gz it fetches the plain file as before.
# 3. Weak-phone mode: on a touch screen with 3 GB of memory or less, 4 cores or less, or an older Mali, Adreno or PowerVR GPU,
#    the game starts light instead of waiting for the frame rate to fall: pixel ratio 1, no glow, the low-quality screen pass,
#    60% of the people and cars, near shadows every other frame and the big shadow map redrawn half as often.
#    ?low forces it, ?high turns it off. The console says which one is on.
# 5. Phones (the medium level, between weak-phone mode and a computer's full level), second pass:
#    - 120 Hz and faster screens are held to 60 frames a second (90 Hz is left alone), and the idle wallpaper
#      view runs at about 30, so phones heat up and slow down less
#    - texture sharpening at slanted angles capped at 4x (2x in weak-phone mode); computers keep 8-16x
#    - near shadows every other frame (they are snapped, so they don't swim)
#    - one glow blur pass at the quarter size instead of two
#    - the automatic quality steps start 3.5 s in instead of 6 s
#    - no new vector every frame in the shadow pass; ?fps also shows the quality level
# 4. Less hidden drawing: plain (not instanced) meshes that were drawn every frame, even behind the camera and in both shadow
#    passes, get a padded bounding sphere so three.js skips them when they're out of view. Meshes whose vertex shader moves
#    them (time, camera or swell), skinned and instanced meshes, and anything over 900 m across are left as they were.
#    Landmarks are stored in centimetres and scaled in their shader, so their spheres are scaled to match.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_speed: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

# ---- 2. gzipped copies, unpacked in the browser
R("NH=LITE?50:70;",
  "NH=LITE?50:70;\n"
  "const gzBuf=u=>{const[a,b]=u.split('?'),raw=()=>fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.arrayBuffer()});if(typeof DecompressionStream==='undefined')return raw();"
  "return fetch(a+'.gz'+(b?'?'+b:'')).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(z=>{const v=new Uint8Array(z,0,2);"
  "return v[0]===31&&v[1]===139?new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():z}).catch(raw)};")
R("fetch('assets/real/plants.bin').then(r=>r.arrayBuffer())","gzBuf('assets/real/plants.bin')")
R("fetch('assets/real/people/people.bin?v=3').then(r=>r.arrayBuffer())","gzBuf('assets/real/people/people.bin?v=3')")
R("fetch('assets/real/people/fight.bin?v=1').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)","gzBuf('assets/real/people/fight.bin?v=1').catch(()=>null)")
R("const getGLB=u=>fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.arrayBuffer()})",
  "const getGLB=u=>(/\\.glb\\b/.test(u)?gzBuf(u):fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.arrayBuffer()}))")

# ---- 3. weak-phone mode from the start
R("ren.setPixelRatio(LITE?Math.min(devicePixelRatio,1.5):Math.min(devicePixelRatio,2));let noGlow=0;",
  "const LOWQ=(()=>{const q=location.search;if(/[?&]high\\b/.test(q))return false;if(/[?&]low\\b/.test(q))return true;if(!LITE)return false;"
  "const m=navigator.deviceMemory,c=navigator.hardwareConcurrency;if(m&&m<=3||c&&c<=4)return true;"
  "try{const g=ren.getContext(),e=g.getExtension('WEBGL_debug_renderer_info'),r=e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'';"
  "if(/Mali-(4|T|G31|G51|G52|G57|G71|G72|G76)|Adreno \\(TM\\) ([2-5]\\d\\d|6[0-1]\\d)\\b|PowerVR/i.test(r))return true}catch(_){}return false})();\n"
  "console.log('Quality:',LOWQ?'weak-phone mode':LITE?'phone':'full');\n"
  "ren.setPixelRatio(LOWQ?1:LITE?Math.min(devicePixelRatio,1.5):Math.min(devicePixelRatio,2));let noGlow=LOWQ?1:0;")
R("const LQ={on:0,set(v){LQ.on=v;mFinal.uniforms.uLq.value=v}};",
  "const LQ={on:0,set(v){LQ.on=v;mFinal.uniforms.uLq.value=v}};if(LOWQ)LQ.set(1);")
R("U.uLit.value=LIFE.win};","if(LOWQ){LIFE.p*=.6;LIFE.w*=.6;LIFE.c*=.6;LIFE.jog*=.6}U.uLit.value=LIFE.win};")

# ---- 1. shadow area grows with the camera's height
R("cm.position.set(0,0,0).addScaledVector(U.uSun.value,2000);","cm.position.set(0,0,0).addScaledVector(U.uSun.value,cm.userData.D||2000);")
R("const shadowPass=()=>{const c=walk.on?hero.position:ctl.target;if(sunMoved||(c.x-sf.x)**2+(c.z-sf.z)**2>400||sf.n++>90){sunMoved=false;sf={x:c.x,z:c.z,n:0};shRender(sCam,sRT,U.uSM.value,380,c,false)}",
  "const SHL=[380,760,1520,2400],SHU=[260,520,1100];let shI=0;\n"
  "const shadowPass=()=>{const c=walk.on?hero.position:ctl.target,hh=walk.on?cam.position.y:cam.position.distanceTo(c);"
  "while(shI<3&&hh>SHU[shI])shI++;while(shI>0&&hh<SHU[shI-1]*.8)shI--;const HB=SHL[shI];"
  "if(HB!==sCam.userData.H){sCam.userData.H=HB;sCam.userData.D=2000+HB;sCam.left=sCam.bottom=-HB;sCam.right=sCam.top=HB;sCam.far=4000+2*HB;sCam.updateProjectionMatrix();sunMoved=true}"
  "if(sunMoved||(c.x-sf.x)**2+(c.z-sf.z)**2>400*(HB/380)**2*(LOWQ?4:1)||sf.n++>(LOWQ?180:90)){sunMoved=false;sf={x:c.x,z:c.z,n:0};shRender(sCam,sRT,U.uSM.value,HB,c,false)}")
R("if(ftA>17.6&&(sfN=!sfN))return;shRender(sCam2","if(shI>0){U.uSM2.value.makeTranslation(20,20,0);return}if((ftA>17.6||LITE)&&(sfN=!sfN))return;shRender(sCam2")

# ---- 4. let three.js skip plain meshes that are out of view
R("const getGLB=",
  "const perfCull=()=>{let n=0;const seen=new WeakSet();scene.traverse(o=>{if(o.frustumCulled||!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||!o.geometry||!o.geometry.attributes.position)return;"
  "const m=o.material;if(!m||Array.isArray(m)||m.vertexShader&&/cameraPosition|\\buT\\b|swell|uSw/.test(m.vertexShader))return;const g=o.geometry;"
  "if(!seen.has(g)){if(!g.boundingSphere)g.computeBoundingSphere();const b=g.boundingSphere,k=m.vertexShader&&m.vertexShader.includes('position*.01')?.01:1;if(!b||!isFinite(b.radius)||b.radius<0||b.radius*k>900)return;b.center.multiplyScalar(k);b.radius=b.radius*k*1.1+25;seen.add(g)}"
  "o.frustumCulled=true;n++});console.log('Out-of-view skipping on for',n,'meshes')};\n"
  "const getGLB=")
R("slim();msg.remove();","slim();perfCull();msg.remove();")


# ---- 5. phones: second pass
R("ren.setPixelRatio(LOWQ?1:","if(LITE){const ma=ren.capabilities.getMaxAnisotropy();ren.capabilities.getMaxAnisotropy=()=>Math.min(ma,LOWQ?2:4)}\nren.setPixelRatio(LOWQ?1:")
R("let bw=1,bh=1,rs=1,ftA=16,lastT=performance.now(),lastAdj=0;",
  "let bw=1,bh=1,rs=1,ftA=16,lastT=performance.now(),lastAdj=0;const fSkip=()=>LITE&&performance.now()-lastT<(self.IDLE&&self.IDLE.on?30:10.5);")
R("ren.setAnimationLoop(()=>{const dt=","ren.setAnimationLoop(()=>{if(fSkip())return;const dt=")
R("ren.setAnimationLoop=cb=>SL(cb&&((t,f)=>{ren.info.reset();","ren.setAnimationLoop=cb=>SL(cb&&((t,f)=>{if(fSkip())return;ren.info.reset();")
R("+'  low fx '+(LQ.on?'on':'off')+","+'  low fx '+(LQ.on?'on':'off')+'  '+(LOWQ?'weak-phone':LITE?'phone':'full')+")
R("if(nowT-lastAdj>2500&&nowT>6000)","if(nowT-lastAdj>2500&&nowT>(LITE?3500:6000))")
R("for(const k of[1,2]){mBlur","for(const k of LITE?[1.5]:[1,2]){mBlur")
R("const f=walk.on?new THREE.Vector3(Math.sin(look.yaw)*-38+c.x,c.y,Math.cos(look.yaw)*-38+c.z):c;",
  "const f=walk.on?(shadowPass.v||(shadowPass.v=new THREE.Vector3())).set(Math.sin(look.yaw)*-38+c.x,c.y,Math.cos(look.yaw)*-38+c.z):c;")

open(P,'w').write(s); print('patch_speed ok',len(s))
