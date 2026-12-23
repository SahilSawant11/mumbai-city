// ---- outfits (blender/real_fit.js, put in front of heroSkin by blender/patch_style.py)
// Every outfit recolours the one hero texture (assets/real/hero/body_c.webp) in the shader: the hoodie's main colour, its light
// panels, its dark trim, the jeans and the sneakers each get a colour of their own, keeping the cloth's folds and weave from the
// texture. Skin, face and cap are untouched. Some outfits add a pattern: pinstripe or quilting. Nothing new to download.
// Regions come from the texture's layout and colours (side columns = sleeves and legs, legs in the top 43%, saturated blue = hoodie,
// near black = trim, light grey = panels). blender/fit_shots.js draws the outfits with this same shader for the pictures in docs/store.
// Each body material (yours and every other player's) gets its own uniforms, so everyone can wear something different.
// Free outfits: anyone. Premium outfits (made-up labels, no real brands): shown and tried on in the store, not worn yet; see docs/store-plan.md.
// Creator outfits (ids starting creator-): a hero suit on a body of its own. Only the game's creator can wear them: the room server
// (server/worker.js) says who that is and drops the id for anyone else, so others never see it on a pretender.
// The body is Rocketbox's Sports_Male_01 (MIT; fair, clean-shaven, short hair) moved onto the hero skeleton by blender/real_hero.py, so
// every move plays on it; blender/creator_bake.py paints the suit into its textures (armour plates, weave, gloves, boots, belt, collar,
// a made-up chest emblem, glowing seams) and paints out the beard. assets/real/creator: hero.glb (no clips) and the maps, loaded the
// first time anyone wears a creator look; the body and head swap their geometry and maps and swap back when the look comes off.
// A slim visor across the eyes rides the head bone. The cape is cloth: a grid of points pinned along the shoulders, pulled by gravity
// and the air as you move, kept off the body (torso, arms, legs, head), and solved every frame (blender/real_fit.js, cloth below);
// a stand-up collar and two clasps sit on the chest.
const FIT=(()=>{
  // id, name, label, premium, [hoodie, panels, trim, trousers, shoes], pattern (0 none, 1 pinstripe, 2 quilted), pattern on trousers, jacket roughness (0 keeps)
  const L=[
    ['orig','Original','Dusk Basics',0,null],
    ['monsoon','Monsoon','Dusk Basics',0,['#56603a','#ebe3cc','#26261f','#1d1d20','#f2efe6'],0,0,0],
    ['chowpatty','Chowpatty','Dusk Basics',0,['#b0502a','#f0dcc0','#2b1a14','#c4b08a','#f4f0e8'],0,0,0],
    ['nightshift','Night Shift','Dusk Basics',0,['#1d1d21','#3b3b41','#0c0c0e','#19191c','#26262a'],0,0,0],
    ['marigold','Marigold','Dusk Basics',0,['#dfa226','#fbf6ea','#1a1814','#55575c','#f5f2ea'],0,0,0],
    ['seaface','Sea Face','Dusk Basics',0,['#ece4d4','#d2c0a0','#7c5c3e','#efeae0','#b07e52'],0,0,0],
    ['noirquilt','Noir Quilt','Maison Kaali',1,['#151518','#202024','#a8853c','#141416','#121214'],2,0,.5],
    ['velvettide','Velvet Tide','Velour Saagar',1,['#5c1426','#2a0c12','#a8853c','#1a1a1c','#f4efe6'],0,0,.95],
    ['ivorypin','Ivory Pinstripe','Noor Atelier',1,['#eee5d0','#e0d2b6','#4a3a2a','#b99d74','#5a3a22'],1,1,0],
    ['emerald','Emerald Hour','Kajal & Co.',1,['#0f4a38','#0b2c22','#a8853c','#111113','#111113'],2,0,.55],
    // creator only: glow (visor and suit seams), cape [outside, lining, embroidery and clasps], the painted suit (assets/real/creator/*_<look>.webp)
    ['creator-regent','Night Regent','Creator',2,null,0,0,0,'#ff2418',['#111319','#5c0b10','#9aa0a8'],'regent'],
    ['creator-ember','Ember Sovereign','Creator',2,null,0,0,0,'#ff3a1a',['#0d0d0f','#6e100b','#c8361f'],'ember'],
    ['creator-gold','Black Throne','Creator',2,null,0,0,0,'#ffb02a',['#101012','#2a2110','#c9a24a'],'gold']];
  const list=L.map(([id,name,label,premium,c,pt,pp,ro,visor,cape,hero])=>({id,name,label,premium:premium===1,creator:premium===2,c,pt:pt||0,pp:pp||0,ro:ro||0,suit:pt===3,visor:visor||null,cape:cape||null,hero:hero||null})),by=new Map(list.map(f=>[f.id,f]));
  // body packs (blender/bodies_build.py -> assets/real/bodies/<id>/): a whole other body on the hero skeleton, with its own clothes,
  // head and hair. The female hero (Rocketbox Female_Adult_12's face and hair, MIT) in different clothes; free for everyone.
  // sw: the store card's colours; sc: the body's scale (the packs are fitted to the hero's 1.84 m skeleton, she stands about 1.71 m)
  [['her','Her: Hoodie','Her',['#17171b','#3a3a40','#7a2bd0','#24324a','#e8e8e8']],['her-shirt','Her: Pink Shirt','Her',['#e07aa0','#f3c4d4','#2a2a30','#3a5a8a','#2a2a2a']],
   ['her-jacket','Her: Jacket','Her',['#4a2c22','#2a1c18','#7c8aa0','#5a3a2a','#202020']],['her-dress','Her: Dress','Her',['#4a2e22','#2a1c16','#6a4a3a','#3a2418','#1a1a1a']],
   ['her-sport','Her: Tank','Her',['#a8aab0','#1c1e26','#e6e6e6','#40444e','#202020']],['her-suit','Her: Suit','Her',['#1a1c24','#f0f0f0','#2a2c36','#0e0e12','#3a3a40']],
   // him-*: the hero himself (his own face) in other clothes, full height
   ['him-suit','Him: Black Suit','Him',['#15161a','#f0f0f0','#c8202a','#15161a','#202020'],1],['him-blazer','Him: Grey Suit','Him',['#3a3c38','#e8e8e8','#9cc8c0','#3a3c38','#202020'],1],
   ['him-track','Him: Football Kit','Him',['#f0f0f0','#15161a','#e0662a','#15161a','#f0f0f0'],1],['him-a01','Him: Polo','Him',['#f0f0ea','#3a3a40','#c8a868','#c8a868','#5a4a3a'],1],
   ['him-a05','Him: Field Jacket','Him',['#d8a468','#4a6a3a','#5a3424','#5a3424','#2a2a2a'],1],['him-a08','Him: Oxford Shirt','Him',['#b8cce0','#e8eef4','#24304a','#24304a','#202020'],1],
   ['him-a11','Him: Work Shirt','Him',['#3a3024','#2a2418','#8aa0b8','#8aa0b8','#202020'],1]]
    .forEach(([id,name,label,sw,sc])=>{const f={id,name,label,premium:false,creator:false,c:null,pt:0,pp:0,ro:0,suit:false,visor:null,cape:null,hero:null,pack:id,sc:sc||.93,sw};list.push(f);by.set(id,f)});
  const U=new WeakMap();
  const u=m=>{let x=U.get(m);if(!x){x={uFA:{value:new THREE.Color()},uFB:{value:new THREE.Color()},uFC:{value:new THREE.Color()},uFP:{value:new THREE.Color()},uFS:{value:new THREE.Color()},uFX:{value:new THREE.Vector4()}};U.set(m,x)}return x};
  // put an outfit on one body material (unknown or Original: the texture as it is)
  const set=(m,id)=>{const x=u(m),f=by.get(id);if(!f||!f.c){x.uFX.value.set(0,0,0,0);return}
    ['uFA','uFB','uFC','uFP','uFS'].forEach((k,i)=>x[k].value.set(f.c[i]));x.uFX.value.set(1,f.pt,f.pp,f.ro)};
  // ---- the visor: built once in the model's bind pose (eyes at 1.735 m, face forward +z), then hung on each skeleton's head bone
  let GV=null;
  const grid=(nu,nv,f)=>{const p=[],uv=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const u=i/nu,v=j/nv;p.push(...f(u,v));uv.push(u,v)}
    for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;ix.push(a,c,b,b,c,d)}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g};
  // round the head from temple to temple, clear of the nose bridge; deepest at the front, narrowing and dipping a little towards the ears
  const visorGeo=()=>grid(48,8,(u,v)=>{const a=(u-.5)*2*1.85,c=Math.cos(a),h=.0068+.0052*Math.max(0,c),bend=(v-.5)*2;
    const r=1+.01*(1-bend*bend);return[Math.sin(a)*.107*r,1.735-.005*(1-c)+bend*h,.014+c*.139*r]});
  const visorMat=f=>{const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,color:0x101114,roughness:.22,metalness:.55,emissive:new THREE.Color(f.visor)});
    m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <emissivemap_fragment>',
      `#include <emissivemap_fragment>
      {float y=abs(vUv.y-.5)*2.,lens=1.-smoothstep(.5,.62,y),core=1.-smoothstep(0.,.42,y),ends=smoothstep(0.,.06,vUv.x)*smoothstep(1.,.94,vUv.x);
       float scan=.86+.14*sin(vUv.y*60.);totalEmissiveRadiance*=lens*ends*(.55+1.6*core)*scan;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.3+emissive*.25,lens);}`)};
    m.defines={USE_UV:''};m.customProgramCacheKey=()=>'fitvisor';return m};
  // ---- the cape's rest shape in the bind pose: its top row round the back of the neck, the corners wrapping forward over the shoulders,
  // widening as it falls, gentle folds deepening towards the hem. The cloth starts from it and keeps its seam lengths.
  const CP=[0,1.52,-.1],NU=17,NV=24,CL=1.24;let GK=null,GQ=null,GI=null;
  const capeRest=(u,v)=>{const top=1-Math.min(1,v/.1),sp=Math.PI*(.8+.26*top*top),a=(u-.5)*sp,fo=(Math.sin(a*9)*.018+Math.sin(a*4.5+.6)*.01)*Math.pow(v,1.4),
      rx=.205+v*.21+fo,rz=.178+v*.1+fo;return[Math.sin(a)*rx,1.52-v*CL,-Math.cos(a)*rz-v*.03]};
  // stand-up collar: a half ring behind the neck, flaring out as it rises
  const collarGeo=()=>grid(28,6,(u,v)=>{const a=(u-.5)*Math.PI*1.05,w=1-v,r=.178+w*.04;return[Math.sin(a)*r*1.05-CP[0],1.505+w*.1-CP[1],-Math.cos(a)*r-.004-CP[2]]});
  const capeMat=f=>{const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.62,metalness:0,color:0xffffff}),c=f.cape.map(x=>new THREE.Color(x)),U2={cO:{value:c[0]},cL:{value:c[1]},cE:{value:c[2]},uT:{value:0},uA:{value:0}};
    m.onBeforeCompile=q=>{Object.assign(q.uniforms,U2);
      q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nuniform float uT,uA;').replace('#include <begin_vertex>',
      `#include <begin_vertex>
      {float v=uv.y*uv.y,w=sin(uT*2.6+uv.x*7.5+uv.y*6.)*.6+sin(uT*4.1-uv.x*13.+uv.y*9.)*.4;transformed+=normal*v*w*(.002+uA*.006);}`);
      q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 cO,cL,cE;').replace('#include <color_fragment>',
      `#include <color_fragment>
      {vec2 p=vUv;float e=min(min(p.x,1.-p.x)*2.2,1.-p.y);
       // twill weave, a little sheen across the folds, the embroidered border: two fine lines with a run of diamonds between them
       float tw=.93+.07*sin((p.x*520.+p.y*560.)),bd=1.-smoothstep(.034,.04,e),l1=1.-smoothstep(.0,.0025,abs(e-.006)),l2=1.-smoothstep(.0,.0025,abs(e-.031));
       float t=fract(((p.x>.12&&p.x<.88)?p.x*56.:p.y*44.)),dm=1.-smoothstep(.0,.004,abs(t-.5)*.05+abs(e-.0185)-.008);
       vec3 k=gl_FrontFacing?cL:cO;k*=tw;float orn=bd*max(max(l1,l2),dm)*step(.001,p.y);
       diffuseColor.rgb*=mix(k,cE,orn);}`).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
      {vec2 p=vUv;float e=min(min(p.x,1.-p.x)*2.2,1.-p.y);roughnessFactor=mix(roughnessFactor,.32,1.-smoothstep(.034,.04,e));}`)};
    m.defines={USE_UV:''};m.customProgramCacheKey=()=>'fitcape2';m.userData.U=U2;return m};
  // the clasps: a polished disc with a raised ring, where the cape's corners meet the shoulders
  const claspMat=f=>new THREE.MeshStandardMaterial({color:new THREE.Color(f.cape[2]).lerp(new THREE.Color(0xffffff),.15),roughness:.22,metalness:.75});
  const claspGeo=()=>{GK=GK||new THREE.CylinderGeometry(.03,.03,.009,32).rotateX(Math.PI/2);GQ=GQ||new THREE.TorusGeometry(.021,.0032,10,32);return[GK,GQ]};
  const bone=(root,n)=>{let b=null,sm=null;root.traverse(o=>{if(o.name===n&&o.isBone)b=o;if(o.isSkinnedMesh&&!sm)sm=o});return b&&sm?{b,sm,i:sm.skeleton.bones.indexOf(b)}:null};
  // bind-pose point in bone space: boneInverse x bindMatrix (both from the skinned mesh), so the piece moves exactly like the skin under it
  const local=x=>new THREE.Matrix4().multiplyMatrices(x.sm.skeleton.boneInverses[x.i],x.sm.bindMatrix);
  const gear=(root,f)=>{const old=root.userData.fitGear;if(old){old.forEach(o=>{o.parent&&o.parent.remove(o);capes.delete(o);if(o.userData.cl)o.geometry.dispose();o.traverse(q=>{if(q.material)q.material.dispose()})});root.userData.fitGear=null}
    if(!f)return;const out=[];
    if(f.visor){const hd=bone(root,'head');if(hd){GV=GV||visorGeo();const vm=new THREE.Mesh(GV,visorMat(f));vm.matrixAutoUpdate=false;vm.matrix.copy(local(hd));vm.frustumCulled=false;hd.b.add(vm);out.push(vm)}}
    if(f.cape){const ch=bone(root,'chest');if(ch){const GL=collarGeo(),m=capeMat(f),L=local(ch);
      const cm=cloth(root,ch,m,L);out.push(cm);
      // collar and clasps sit still on the chest; the cape is cloth
      const st=new THREE.Group();st.matrixAutoUpdate=false;st.matrix.copy(L).multiply(new THREE.Matrix4().makeTranslation(...CP));
      const cl=new THREE.Mesh(GL,m);cl.frustumCulled=false;st.add(cl);const[gk,gq]=claspGeo(),km=claspMat(f);
      for(const sx of[-1,1]){const g=new THREE.Group();g.position.set(sx*.168-CP[0],1.497-CP[1],.03-CP[2]);g.rotation.set(-.35,sx*.95,0);
        const d=new THREE.Mesh(gk,km),r=new THREE.Mesh(gq,km);r.position.z=.006;g.add(d,r);st.add(g)}
      ch.b.add(st);out.push(st)}}
    root.userData.fitGear=out.length?out:null};
  // ---- the cape as cloth (position-based): NU x NV points, the top row pinned to the shoulders through the chest bone, the rest pulled
  // by gravity and by the air (drag grows with speed, so it streams out behind when you run or fly), held together by its seams (along,
  // across, diagonal, and every other point for stiffness: a heavy cloth), the hem heavier, a flutter at speed, and pushed off the body:
  // capsules on the torso, shoulders, neck and head, arms and legs, each riding its own bone. Solved in the world each frame, written into
  // the chest bone's space so the cape stays on the shoulders exactly as the body moves. A jump of more than 3 m (respawn) starts it afresh.
  const J0={arm:[.185,1.469,.005],fore:[.249,1.165,-.004],hand:[.291,.893,.042],thigh:[.094,.956,.005],shin:[.107,.511,-.009],foot:[.107,.113,-.059]};
  const mir=p=>[-p[0],p[1],p[2]];
  const BODY=[['spine',[0,1.0,-.02],[0,1.3,-.02],.15],['chest',[0,1.28,-.02],[0,1.42,-.03],.155],['chest',[-.16,1.43,-.02],[.16,1.43,-.02],.085],
    ['head',[0,1.56,-.01],[0,1.74,.01],.105],['hips',[-.1,.95,-.02],[.1,.95,-.02],.14],
    ['armL',J0.arm,J0.fore,.065],['foreL',J0.fore,J0.hand,.052],['armR',mir(J0.arm),mir(J0.fore),.065],['foreR',mir(J0.fore),mir(J0.hand),.052],
    ['thighL',J0.thigh,J0.shin,.09],['shinL',J0.shin,J0.foot,.068],['thighR',mir(J0.thigh),mir(J0.shin),.09],['shinR',mir(J0.shin),mir(J0.foot),.068]];
  const capeIdx=()=>{if(GI)return GI;const ix=[],uv=[];for(let j=0;j<NV;j++)for(let i=0;i<NU;i++)uv.push(i/(NU-1),j/(NV-1));
    for(let j=0;j<NV-1;j++)for(let i=0;i<NU-1;i++){const a=j*NU+i,b=a+1,c=a+NU,d=c+1;ix.push(a,c,b,b,c,d)}return GI={ix,uv}};
  const capes=new Set(),tv=new THREE.Vector3(),M4=new THREE.Matrix4(),IV=new THREE.Matrix4();
  const cloth=(root,ch,mat,L)=>{const n=NU*NV,B=[],C=[],W=new Float32Array(n);
    for(let j=0;j<NV;j++)for(let i=0;i<NU;i++){B.push(new THREE.Vector3(...capeRest(i/(NU-1),j/(NV-1))));W[j*NU+i]=j===0?0:1/(1+1.2*j/(NV-1))}
    const add=(a,b,k)=>C.push(a,b,B[a].distanceTo(B[b]),k);
    for(let j=0;j<NV;j++)for(let i=0;i<NU;i++){const k=j*NU+i;if(i<NU-1)add(k,k+1,1);if(j<NV-1)add(k,k+NU,1);
      if(i<NU-1&&j<NV-1){add(k,k+NU+1,.5);add(k+1,k+NU,.5)}if(i<NU-2)add(k,k+2,.1);if(j<NV-2)add(k,k+2*NU,.3)}
    // tethers: no point further from its column's pin than the cloth between them (holds its length at any speed)
    const T=new Float32Array(n);for(let i=0;i<NU;i++){let d=0;for(let j=1;j<NV;j++){d+=B[j*NU+i].distanceTo(B[(j-1)*NU+i]);T[j*NU+i]=d*1.02}}
    const g=new THREE.BufferGeometry(),I=capeIdx(),pa=new THREE.Float32BufferAttribute(new Float32Array(n*3),3);pa.setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('position',pa);g.setAttribute('uv',new THREE.Float32BufferAttribute(I.uv,2));g.setIndex(I.ix);
    const mesh=new THREE.Mesh(g,mat);mesh.frustumCulled=false;mesh.matrixAutoUpdate=false;ch.b.add(mesh);
    const col=BODY.map(([bn,a,b,r])=>{const x=bone(root,bn);return x?{x,L:local(x),a:new THREE.Vector3(...a),b:new THREE.Vector3(...b),r:r+.014,A:new THREE.Vector3(),B:new THREE.Vector3()}:null}).filter(Boolean);
    mesh.userData.cl={root,ch,L,X:new Float32Array(n*3),Q:new Float32Array(n*3),PP:new Float32Array(NU*3),PN:new Float32Array(NU*3),W,B,T,C:new Float32Array(C),col,mat,init:false,t:Math.random()*9,sp:0};
    capes.add(mesh);return mesh};
  const step=(mesh,dt,gap)=>{const c=mesh.userData.cl,X=c.X,Q=c.Q,W=c.W,PN=c.PN,PP=c.PP,n=NU*NV;
    M4.multiplyMatrices(c.ch.b.matrixWorld,c.L);
    for(let i=0;i<NU;i++){tv.copy(c.B[i]).applyMatrix4(M4);PN[i*3]=tv.x;PN[i*3+1]=tv.y;PN[i*3+2]=tv.z}
    const mx=NU>>1,e0=NU-1,jump=Math.hypot(PN[mx*3]-PP[mx*3],PN[mx*3+1]-PP[mx*3+1],PN[mx*3+2]-PP[mx*3+2]);
    const ax=PN[e0*3]-PN[0],az=PN[e0*3+2]-PN[2],bx=PP[e0*3]-PP[0],bz=PP[e0*3+2]-PP[2],turn=Math.abs(Math.atan2(ax*bz-az*bx,ax*bx+az*bz));
    if(!c.init||gap>.5||jump>3||turn>.7){for(let k=0;k<n;k++){tv.copy(c.B[k]).applyMatrix4(M4);X[k*3]=Q[k*3]=tv.x;X[k*3+1]=Q[k*3+1]=tv.y;X[k*3+2]=Q[k*3+2]=tv.z}PP.set(PN);c.init=true}
    else if(dt>0){const sp=jump/dt;c.sp+=(sp-c.sp)*Math.min(1,dt*4);c.t+=dt;
      for(const o of c.col){const m=new THREE.Matrix4().multiplyMatrices(o.x.b.matrixWorld,o.L);o.A.copy(o.a).applyMatrix4(m);o.B.copy(o.b).applyMatrix4(m)}
      const e=M4.elements,rl=Math.hypot(e[0],e[1],e[2])||1,rx=e[0]/rl,ry=e[1]/rl,rz=e[2]/rl,fl=Math.min(c.sp,30)*.9;
      const fl2=Math.hypot(e[8],e[9],e[10])||1,fx=e[8]/fl2,fy=e[9]/fl2,fz=e[10]/fl2,ox=e[12],oy=e[13],oz=e[14];
      const ns=Math.min(4,Math.max(1,Math.ceil(dt*90))),h=dt/ns,it=typeof LITE!=='undefined'&&LITE?4:6,C=c.C,nc=C.length;
      for(let s=0;s<ns;s++){const f=(s+1)/ns;
        for(let i=0;i<NU;i++)for(let q=0;q<3;q++){X[i*3+q]=PP[i*3+q]+(PN[i*3+q]-PP[i*3+q])*f;Q[i*3+q]=X[i*3+q]}
        // the air: a little drag along the cloth, strong drag across it (the faster the air hits its face, the harder), so it flies
        // like a flag; at speed it fans out from the middle and ripples
        for(let k=NU;k<n;k++){const j=(k/NU)|0,i=k-j*NU,o=k*3,il=i>0?o-3:o,ir=i<NU-1?o+3:o,ju=o-NU*3,jd=j<NV-1?o+NU*3:o;
          const ux=X[ir]-X[il],uy=X[ir+1]-X[il+1],uz=X[ir+2]-X[il+2],wx=X[jd]-X[ju],wy=X[jd+1]-X[ju+1],wz=X[jd+2]-X[ju+2];
          let nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx;const nl=Math.hypot(nx,ny,nz)||1;nx/=nl;ny/=nl;nz/=nl;
          let vx=(X[o]-Q[o])/h,vy=(X[o+1]-Q[o+1])/h,vz=(X[o+2]-Q[o+2])/h;const v=Math.hypot(vx,vy,vz),vn=vx*nx+vy*ny+vz*nz,dn=Math.sign(vn)*Math.min(Math.abs(vn),.9*vn*vn*h);
          vx-=nx*dn;vy-=ny*dn;vz-=nz*dn;const dr=Math.min(.5,(.2+.035*v)*h);vx*=1-dr;vy*=1-dr;vz*=1-dr;
          const jv=j/(NV-1),fw=Math.sin(c.t*14+j*.7+i*.5)*fl*jv*.8,fo=(i/(NU-1)-.5)*2*Math.min(c.sp,40)*1.1*jv,h2=h*h;
          Q[o]=X[o];Q[o+1]=X[o+1];Q[o+2]=X[o+2];
          X[o]+=vx*h+(nx*fw+rx*fo)*h2;X[o+1]+=vy*h+(ny*fw+ry*fo-9.8)*h2;X[o+2]+=vz*h+(nz*fw+rz*fo)*h2}
        for(let r=0;r<it;r++){for(let q=0;q<nc;q+=4){const a=C[q]*3,b=C[q+1]*3,wa=W[C[q]],wb=W[C[q+1]],ws=wa+wb;if(!ws)continue;
            const dx=X[b]-X[a],dy=X[b+1]-X[a+1],dz=X[b+2]-X[a+2],l=Math.hypot(dx,dy,dz)||1e-6,d=(l-C[q+2])/l*C[q+3]/ws;
            X[a]+=dx*d*wa;X[a+1]+=dy*d*wa;X[a+2]+=dz*d*wa;X[b]-=dx*d*wb;X[b+1]-=dy*d*wb;X[b+2]-=dz*d*wb}
          for(const o of c.col){const ax=o.A.x,ay=o.A.y,az=o.A.z,bx=o.B.x-ax,by=o.B.y-ay,bz=o.B.z-az,bb=bx*bx+by*by+bz*bz||1e-9,r2=o.r*o.r;
            for(let k=NU;k<n;k++){const p=k*3,px=X[p]-ax,py=X[p+1]-ay,pz=X[p+2]-az;let t=(px*bx+py*by+pz*bz)/bb;t=t<0?0:t>1?1:t;
              const dx=px-bx*t,dy=py-by*t,dz=pz-bz*t,d2=dx*dx+dy*dy+dz*dz;if(d2<r2&&d2>1e-10){const s2=o.r/Math.sqrt(d2);X[p]=ax+bx*t+dx*s2;X[p+1]=ay+by*t+dy*s2;X[p+2]=az+bz*t+dz*s2}}}
          for(let k=NU;k<n;k++){const i=k%NU,p=k*3,q=i*3,dx=X[p]-X[q],dy=X[p+1]-X[q+1],dz=X[p+2]-X[q+2],l=Math.hypot(dx,dy,dz),m=c.T[k];
            if(l>m){const f=m/l;X[p]=X[q]+dx*f;X[p+1]=X[q+1]+dy*f;X[p+2]=X[q+2]+dz*f}}
          // never in front of the chest: z (bind, forward) at most -.05, up to +.07 at the side edges, from the third row down
          for(let k=NU*3;k<n;k++){const i=k%NU,p=k*3,lim=-.05+.12*Math.abs(i/(NU-1)-.5)*2,z=(X[p]-ox)*fx+(X[p+1]-oy)*fy+(X[p+2]-oz)*fz-lim*fl2;
            if(z>0){X[p]-=fx*z;X[p+1]-=fy*z;X[p+2]-=fz*z}}}}
      PP.set(PN)}
    IV.copy(c.ch.b.matrixWorld).invert();const pa=mesh.geometry.attributes.position,A=pa.array;
    for(let k=0;k<n;k++){tv.set(X[k*3],X[k*3+1],X[k*3+2]).applyMatrix4(IV);A[k*3]=tv.x;A[k*3+1]=tv.y;A[k*3+2]=tv.z}
    pa.needsUpdate=true;mesh.geometry.computeVertexNormals();const U2=c.mat.userData.U;if(U2){U2.uT.value=c.t;U2.uA.value=Math.min(1,c.sp/20)}};
  let lt=0;
  const tick=t=>{const gap=lt?(t-lt)/1000:0,dt=Math.min(.05,gap);lt=t;for(const m of capes){let o=m;while(o.parent)o=o.parent;if(!o.isScene){capes.delete(m);continue}step(m,dt,gap)}requestAnimationFrame(tick)};requestAnimationFrame(tick);
  // put an outfit on a whole model: yours (col null) or another player's (col: their colour; with Original they keep a touch of it
  // on the suit, as before). root: the skinned model, for the visor; with a suit the cap becomes hair.
  // ---- the creator's body: loaded once, then each wearer's body and head meshes take its geometry and maps (same skeleton, same bind)
  const CR={p:null,tx:{}};
  const crGeo=()=>CR.p||(CR.p=new Promise((ok,no)=>new THREE.GLTFLoader().load('assets/real/creator/hero.glb?v=1',g=>{const G={};g.scene.traverse(o=>{if(o.isSkinnedMesh)G[o.material.name]=o.geometry});ok(G)},undefined,no)));
  const crTex=n=>CR.tx[n]||(CR.tx[n]=(()=>{const t=new THREE.TextureLoader().load('assets/real/creator/'+n+(typeof LITE!=='undefined'&&LITE?'-phone':'')+'.webp?v=1');t.flipY=false;t.anisotropy=8;return t})());
  const part=m=>m.userData.fitPart||(m.userData.fitPart=m.roughness>.7?'body':'head');
  const keep=m=>m.userData.fit0||(m.userData.fit0={map:m.map,normalMap:m.normalMap,ns:m.normalScale.clone(),r:m.roughness,c:m.color.getHex()});
  // ---- body packs: loaded the first time anyone wears one; the body and head take its geometry and maps, and a hair mesh is added
  const PK={},PT={};
  const pkGeo=id=>PK[id]||(PK[id]=new Promise((ok,no)=>new THREE.GLTFLoader().load('assets/real/bodies/'+id+'/hero.glb?v=1',g=>{const G={};g.scene.traverse(o=>{if(o.isSkinnedMesh)G[o.material.name]=o.geometry});ok(G)},undefined,no)));
  const pkTex=(id,n)=>PT[id+n]||(PT[id+n]=(()=>{const t=new THREE.TextureLoader().load('assets/real/bodies/'+id+'/'+n+(typeof LITE!=='undefined'&&LITE?'-phone':'')+'.webp?v=1');t.flipY=false;t.anisotropy=8;return t})());
  const hair=(root,ms,G,id)=>{let h=root.userData.fitHair;const bm=ms.find(o=>part(o.material)==='body');
    if(!G||!G.hair||!bm){if(h)h.visible=false;return}
    if(!h){h=new THREE.SkinnedMesh(G.hair,new THREE.MeshStandardMaterial({alphaTest:.45,side:THREE.DoubleSide,roughness:.55,metalness:0}));h.frustumCulled=false;h.castShadow=true;
      bm.parent.add(h);h.bind(bm.skeleton,bm.bindMatrix);root.userData.fitHair=h}
    h.geometry=G.hair;h.material.map=pkTex(id,'hair_c');h.material.needsUpdate=true;h.visible=true};
  const hero=(root,f)=>{const want=f&&(f.hero||f.pack)||null,ms=[];root.userData.fitHero=want;root.traverse(o=>{if(o.isSkinnedMesh&&!o.material.isMeshBasicMaterial&&o!==root.userData.fitHair)ms.push(o)});
    root.scale.setScalar(f&&f.sc||1);if(!(f&&f.pack))hair(root,ms,null);
    if(f&&f.pack){pkGeo(f.pack).then(G=>{if(root.userData.fitHero!==want)return;for(const o of ms){const m=o.material,pt=part(m);if(!G[pt])continue;const k=keep(m);if(!o.userData.fitG0)o.userData.fitG0=o.geometry;o.geometry=G[pt];
        Object.assign(m,{map:pkTex(f.pack,pt+'_c'),normalMap:pkTex(f.pack,pt+'_n'),roughness:k.r,roughnessMap:null,metalness:0,metalnessMap:null,emissiveMap:null});m.normalScale.copy(k.ns);m.emissive.setHex(0);m.color.setHex(0xffffff);m.needsUpdate=true}
      hair(root,ms,G,f.pack)}).catch(e=>console.warn('body pack',e));return}
    if(!want){for(const o of ms)if(o.userData.fitG0){o.geometry=o.userData.fitG0;o.userData.fitG0=null;const m=o.material,k=keep(m);
      Object.assign(m,{map:k.map,normalMap:k.normalMap,roughness:k.r,roughnessMap:null,metalness:0,metalnessMap:null,emissiveMap:null});m.normalScale.copy(k.ns);m.emissive.setHex(0);m.color.setHex(k.c);m.needsUpdate=true}return}
    crGeo().then(G=>{if(root.userData.fitHero!==want)return;for(const o of ms){const m=o.material,pt=part(m);if(!G[pt])continue;keep(m);if(!o.userData.fitG0)o.userData.fitG0=o.geometry;o.geometry=G[pt];
      Object.assign(m,{map:crTex(pt+'_'+want),normalMap:crTex(pt+'_n'),roughness:1,roughnessMap:crTex(pt+'_r'),metalness:1,metalnessMap:crTex(pt+'_r'),emissiveMap:crTex(pt+'_e'),emissiveIntensity:1.8});
      m.normalScale.set(1,-1);m.emissive.set(f.visor||'#ff2418');m.color.setHex(0xeeeef0);m.needsUpdate=true}}).catch(e=>console.warn('creator body',e))};
  const wear=(root,mats,id,col)=>{const f=by.get(id);for(const m of mats){if(m.isMeshBasicMaterial)continue;
      if(part(m)==='body'){if(col&&!(f&&(f.hero||f.pack))){m.color.setHex(0xe6e6ea);if(!f||!f.c)m.color.lerp(col,.35)}set(m,f&&f.c?id:'')}else u(m).uFX.value.set(f&&f.suit?3:0,0,0,0)}
    if(root){hero(root,f);gear(root,f)}};
  const dress=(mats,id,col,root)=>wear(root,mats,id,col);
  // the shader: decl goes after #include <common>, body after #include <map_fragment>, rough after #include <roughnessmap_fragment>
  const decl='uniform vec3 uFA,uFB,uFC,uFP,uFS;uniform vec4 uFX;float fJ=0.,fS=0.,fH=0.,fL=0.;\n#define HAIRY 1.766';
  const body=`
  if(uFX.x>1.5&&vBp.y>1.79&&vBp.z>.09)discard;
  if(uFX.x>2.5&&vBp.y>HAIRY-.012*smoothstep(.12,.0,vBp.z)-.05*smoothstep(-.02,-.07,vBp.z)){float st=.78+.22*sin(vBp.x*1100.+vBp.z*420.+sin(vBp.y*300.)*2.);diffuseColor.rgb=diffuse*vec3(.034,.027,.022)*st;fS=.95;fH=1.;}
  if(uFX.x>.5&&uFX.x<1.5&&uFX.y>2.5){vec3 t=texelColor.rgb,b=vBp;vec2 uv=vUv;float lum=dot(t,vec3(.3,.59,.11)),mx=max(t.r,max(t.g,t.b)),mn=min(t.r,min(t.g,t.b)),sat=(mx-mn)/(mx+1e-4);
   float side=min(1.,step(uv.x,.32)+step(.68,uv.x)),pants=side*step(uv.y,.43),skin=step(t.b*1.25,t.r)*step(.36,t.r),
    shoe=(1.-skin)*side*step(.72,uv.y)*step(abs(uv.x-.5),.26)*step(.35,lum)*step(sat,.3),body=(1.-side)*(1.-skin),fr=body*step(.0,b.z),y=b.y,ax=abs(b.x);
   // the V of the jacket: shirt and tie inside, peaked lapels round it, the shirt collar at the neck
   float w=clamp((y-1.19)/.31,0.,1.)*.074,inV=fr*step(ax,w)*step(1.19,y)*step(y,1.54),col=fr*step(1.49,y)*step(ax,.08),
    tw=y>1.452?.0165:mix(.0105,.0215,clamp((1.452-y)/.25,0.,1.)),tie=fr*step(ax,tw)*step(y,1.488)*step(1.2,y)*(1.-step(y,1.215)*step(.0,tw-ax-(1.215-y)*1.3)),
    lw=w+.046+.012*smoothstep(1.43,1.46,y)*(1.-smoothstep(1.46,1.49,y)),lap=fr*(1.-inV)*step(ax,lw)*step(1.21,y)*step(y,1.51),
    le=fr*step(1.21,y)*step(y,1.51)*(1.-smoothstep(.0015,.0035,abs(ax-lw))),
    bt=fr*(1.-smoothstep(.0075,.0095,length(vec2(b.x,y-1.162))))+fr*(1.-smoothstep(.0075,.0095,length(vec2(b.x,y-1.078)))),
    pk=fr*step(.082,b.x)*step(b.x,.128)*step(1.338,y)*step(y,1.352+.008*abs(sin(b.x*160.))),pw=fr*step(.078,b.x)*step(b.x,.132)*(1.-smoothstep(.001,.0022,abs(y-1.338)));
   vec3 jk=uFA*(.94+.12*smoothstep(.05,.6,lum)),o=jk;
   o=mix(o,uFB*(.92+.1*smoothstep(1.2,1.5,y)),max(inV,col));o=mix(o,uFC,tie);o=mix(o,uFA*1.32+.012,lap);o=mix(o,uFA*.45,max(le,pw));o=mix(o,vec3(.015),bt);o=mix(o,uFC*1.1,pk);
   o=mix(o,uFP*(.9+.2*smoothstep(.05,.5,lum)),pants);o=mix(o,uFS*clamp(lum/.4,.6,1.4),shoe);o=mix(o,t,skin);diffuseColor.rgb=diffuse*o;fJ=(1.-skin)*(1.-pants*.4)*step(.01,uFX.w);fS=(1.-skin)*mix(.72,.95,max(inV,col));fL=lap*(1.-le);}
  else if(uFX.x>.5&&uFX.x<1.5){vec3 t=texelColor.rgb;vec2 uv=vUv;float lum=dot(t,vec3(.3,.59,.11)),mx=max(t.r,max(t.g,t.b)),mn=min(t.r,min(t.g,t.b)),sat=(mx-mn)/(mx+1e-4);
   float side=min(1.,step(uv.x,.32)+step(.68,uv.x)),pants=side*step(uv.y,.43),skin=step(t.b*1.25,t.r)*step(.36,t.r),
    shoe=(1.-skin)*side*step(.72,uv.y)*step(abs(uv.x-.5),.26)*step(.35,lum)*step(sat,.3),rest=(1.-pants)*(1.-skin)*(1.-shoe),
    blu=rest*smoothstep(1.2,1.8,t.b/(t.r+.03))*smoothstep(.3,.5,sat),dk=rest*(1.-blu)*(1.-smoothstep(.1,.2,mx)),lt=rest*(1.-blu)*(1.-dk)*smoothstep(.3,.45,lum);
   vec3 a=clamp(t.b/.39,0.,1.8)*uFA,pc=(1.+(clamp(lum/.163,0.,2.2)-1.)*.45)*uFP,dc=clamp(lum/.04,.6,1.5)*uFC,lc=clamp(lum/.68,0.,1.4)*uFB,sc=clamp(lum/.58,0.,1.5)*uFS;
   if(uFX.y>.5&&uFX.y<1.5){float g=uv.x*80.,ln=(1.-smoothstep(.38,.46,abs(fract(g)-.5)))*(1.-smoothstep(.25,.6,fwidth(g)));a+=(uFC-uFA)*ln*.55;pc+=(uFC-uFP)*ln*.55*uFX.z;}
   if(uFX.y>1.5){vec2 g=vec2(uv.x+uv.y,uv.x-uv.y)*26.;vec2 f=fract(g);float se=min(min(f.x,1.-f.x),min(f.y,1.-f.y)),fw=1.-smoothstep(.15,.45,fwidth(g.x)),
     ln=(1.-smoothstep(0.,.07,se))*fw,pf=mix(1.,(.75+.35*smoothstep(.05,.25,se)),fw)*(1.-.6*ln);a=a*pf+uFC*ln*.35;lc*=pf;}
   vec3 o=t;o=mix(o,pc,pants);o=mix(o,sc,shoe);o=mix(o,a,blu);o=mix(o,dc,dk);o=mix(o,lc,lt);diffuseColor.rgb=diffuse*o;fJ=(blu+lt)*step(.01,uFX.w);}`;
  const rough='\nroughnessFactor=mix(roughnessFactor,uFX.w,fJ);roughnessFactor=mix(roughnessFactor,.82,fH);roughnessFactor=mix(roughnessFactor,.26,fL);';
  // the suit and hair smooth away most of the hoodie's and cap's relief (drawstrings, seams), keeping a little of the folds
  const flat='\nnormal=normalize(mix(normal,geometryNormal,fS));';
  // creator look, vertex side: the cap's shell is drawn in snug to the scalp and a little lower, so it reads as slicked-back hair, not a hat
  const vglsl=s=>s.replace('#include <common>','#include <common>\nuniform vec4 uFX;').replace('#include <begin_vertex>',`#include <begin_vertex>
  if(uFX.x>2.5&&position.y>1.742){float k=smoothstep(1.742,1.79,position.y);vec2 c=vec2(0.,.008);transformed.xz=c+(transformed.xz-c)*(1.-.12*k);transformed.y=1.742+(transformed.y-1.742)*mix(1.,.55,k);}`);
  const glsl=s=>s.replace('#include <common>','#include <common>\n'+decl).replace('#include <map_fragment>','#include <map_fragment>\n'+body).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>'+rough).replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>'+flat);
  return{list,get:id=>by.get(id),u,set,dress,wear,glsl,vglsl}})();
