// ---- outfits (blender/real_fit.js, put in front of heroSkin by blender/patch_style.py)
// Every outfit recolours the one hero texture (assets/real/hero/body_c.webp) in the shader: the hoodie's main colour, its light
// panels, its dark trim, the jeans and the sneakers each get a colour of their own, keeping the cloth's folds and weave from the
// texture. Skin, face and cap are untouched. Some outfits add a pattern: pinstripe or quilting. Nothing new to download.
// Regions come from the texture's layout and colours (side columns = sleeves and legs, legs in the top 43%, saturated blue = hoodie,
// near black = trim, light grey = panels). blender/fit_shots.js draws the outfits with this same shader for the pictures in docs/store.
// Each body material (yours and every other player's) gets its own uniforms, so everyone can wear something different.
// Free outfits: anyone. Premium outfits (made-up labels, no real brands): shown and tried on in the store, not worn yet; see docs/store-plan.md.
// Creator outfits (ids starting creator-): all black with a long cape and a deep hood, an original design. Only the game's creator can
// wear them: the room server (server/worker.js) says who that is and drops the id for anyone else, so others never see it on a pretender.
// The cape and hood are plain meshes riding the chest and head bones; the cape swings back as you speed up. The cap's brim hides under the hood.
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
    // creator only: [body colours], cape [outside, lining, edge]
    ['creator-regent','Night Regent','Creator',2,['#121214','#1b1b1f','#6b7078','#0e0e10','#0e0e10'],0,0,.6,['#0d0d0f','#25272c','#6b7078']],
    ['creator-ember','Ember Sovereign','Creator',2,['#121214','#1b1b1f','#8e1b12','#0e0e10','#0e0e10'],0,0,.6,['#0d0d0f','#4a0d08','#a3241a']],
    ['creator-gold','Black Throne','Creator',2,['#121214','#1b1b1f','#9a7a34','#0e0e10','#0e0e10'],0,0,.6,['#0d0d0f','#2b2416','#9a7a34']]];
  const list=L.map(([id,name,label,premium,c,pt,pp,ro,cape])=>({id,name,label,premium:premium===1,creator:premium===2,c,pt:pt||0,pp:pp||0,ro:ro||0,cape:cape||null})),by=new Map(list.map(f=>[f.id,f]));
  const U=new WeakMap();
  const u=m=>{let x=U.get(m);if(!x){x={uFA:{value:new THREE.Color()},uFB:{value:new THREE.Color()},uFC:{value:new THREE.Color()},uFP:{value:new THREE.Color()},uFS:{value:new THREE.Color()},uFX:{value:new THREE.Vector4()}};U.set(m,x)}return x};
  // put an outfit on one body material (unknown or Original: the texture as it is)
  const set=(m,id)=>{const x=u(m),f=by.get(id);if(!f||!f.c){x.uFX.value.set(0,0,0,0);return}
    ['uFA','uFB','uFC','uFP','uFS'].forEach((k,i)=>x[k].value.set(f.c[i]));x.uFX.value.set(1,f.pt,f.pp,f.ro)};
  // ---- cape and hood: built once in the model's bind pose, then hung on each skeleton's chest and head bones
  const G={};let gm=null;const capes=new Set();
  const grid=(nu,nv,f)=>{const p=[],uv=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const u=i/nu,v=j/nv;p.push(...f(u,v));uv.push(u,v)}
    for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;ix.push(a,c,b,b,c,d)}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g};
  // the cape, measured from its top at the shoulders (the pivot it swings on): round the back, wider and further back as it falls, in soft folds
  const CP=[0,1.52,-.1];
  G.cape=()=>grid(22,24,(u,v)=>{const a=(u-.5)*Math.PI*.8,fo=Math.sin(a*9)*.022*v*v,rx=.2+v*.24+fo,rz=.165+v*.14+fo;
    return[Math.sin(a)*rx-CP[0],1.52-v*1.42-CP[1],-Math.cos(a)*rz-v*.06-CP[2]]});
  // the hood: closed over the top and forehead, open round the face, down to the neck
  G.hood=()=>grid(26,16,(u,v)=>{const ph=v*2.3,w=Math.PI*.42*Math.min(1,Math.max(0,(ph-.3)/.9)),th=(u-.5)*2*(Math.PI-w),r=.172+Math.max(0,ph-1.6)*.05;
    return[Math.sin(ph)*Math.sin(th)*r,1.69+Math.cos(ph)*r*1.1,-Math.sin(ph)*Math.cos(th)*r*1.06+.012]});
  const capeMat=f=>{const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.72,metalness:0,color:0xffffff}),c=f.cape.map(x=>new THREE.Color(x));
    m.onBeforeCompile=q=>{q.uniforms.cO={value:c[0]};q.uniforms.cL={value:c[1]};q.uniforms.cE={value:c[2]};
      q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 cO,cL,cE;').replace('#include <color_fragment>',
      `#include <color_fragment>
      {vec2 e=min(vUv,1.-vUv);float ed=1.-smoothstep(.012,.03,min(e.x,1.-vUv.y));vec3 k=gl_FrontFacing?cL:cO;diffuseColor.rgb*=mix(k,cE,ed*step(.001,vUv.y));}`)};
    m.defines={USE_UV:''};m.customProgramCacheKey=()=>'fitcape';return m};
  const bone=(root,n)=>{let b=null,sm=null;root.traverse(o=>{if(o.name===n&&o.isBone)b=o;if(o.isSkinnedMesh&&!sm)sm=o});return b&&sm?{b,sm,i:sm.skeleton.bones.indexOf(b)}:null};
  // bind-pose point in bone space: boneInverse x bindMatrix (both from the skinned mesh), so the piece moves exactly like the skin under it
  const local=x=>new THREE.Matrix4().multiplyMatrices(x.sm.skeleton.boneInverses[x.i],x.sm.bindMatrix);
  const gear=(root,f)=>{const old=root.userData.fitGear;if(old){old.forEach(o=>{o.parent&&o.parent.remove(o);capes.delete(o);if(o.userData.mat)o.userData.mat.dispose()});root.userData.fitGear=null}
    if(!f||!f.cape)return;const ch=bone(root,'chest'),hd=bone(root,'head');if(!ch||!hd)return;const m=capeMat(f),out=[];
    G.c=G.c||G.cape();G.h=G.h||G.hood();
    const pv=new THREE.Group(),cm=new THREE.Mesh(G.c,m);pv.matrixAutoUpdate=false;pv.add(cm);pv.userData={mat:m,L:local(ch).multiply(new THREE.Matrix4().makeTranslation(...CP)),ph:Math.random()*6,sw:0,last:null};
    cm.frustumCulled=false;ch.b.add(pv);capes.add(pv);out.push(pv);
    const hm=new THREE.Mesh(G.h,m),L=local(hd);hm.matrixAutoUpdate=false;hm.matrix.copy(L);hm.frustumCulled=false;hd.b.add(hm);out.push(hm);
    root.userData.fitGear=out;swing(pv,0)};
  // the cape swings back with speed, and breathes a little standing still
  const wp=new THREE.Vector3(),RX=new THREE.Matrix4();let lt=0;
  const swing=(pv,dt)=>{const d=pv.userData;pv.getWorldPosition(wp);let sp=0;if(d.last&&dt>0)sp=Math.hypot(wp.x-d.last.x,wp.z-d.last.z,(wp.y-d.last.y)*.5)/dt;d.last=d.last||new THREE.Vector3();d.last.copy(wp);
    d.sw+=(Math.min(1.05,sp*.075)-d.sw)*Math.min(1,dt*4);const a=d.sw+.04+Math.sin(performance.now()/1000*1.6+d.ph)*(.025+d.sw*.05);pv.matrix.copy(d.L).multiply(RX.makeRotationX(a))};
  const tick=t=>{const dt=lt?Math.min(.1,(t-lt)/1000):0;lt=t;for(const pv of capes){let o=pv;while(o.parent)o=o.parent;if(!o.isScene){capes.delete(pv);continue}swing(pv,dt)}requestAnimationFrame(tick)};requestAnimationFrame(tick);
  // put an outfit on a whole model: yours (col null) or another player's (col: their colour; with Original they keep a touch of it
  // on the suit, as before). root: the skinned model, for the cape and hood; head: the cap's brim hides under the hood.
  const wear=(root,mats,id,col)=>{const f=by.get(id);for(const m of mats){if(m.isMeshBasicMaterial)continue;
      if(m.roughness>.7){if(col){m.color.setHex(0xe6e6ea);if(!f||!f.c)m.color.lerp(col,.35)}set(m,f&&f.c?id:'')}else u(m).uFX.value.set(f&&f.cape?2:0,0,0,0)}
    if(root)gear(root,f)};
  const dress=(mats,id,col,root)=>wear(root,mats,id,col);
  // the shader: decl goes after #include <common>, body after #include <map_fragment>, rough after #include <roughnessmap_fragment>
  const decl='uniform vec3 uFA,uFB,uFC,uFP,uFS;uniform vec4 uFX;float fJ=0.;';
  const body=`
  if(uFX.x>1.5&&vBp.y>1.79&&vBp.z>.09)discard;
  if(uFX.x>.5&&uFX.x<1.5){vec3 t=texelColor.rgb;vec2 uv=vUv;float lum=dot(t,vec3(.3,.59,.11)),mx=max(t.r,max(t.g,t.b)),mn=min(t.r,min(t.g,t.b)),sat=(mx-mn)/(mx+1e-4);
   float side=min(1.,step(uv.x,.32)+step(.68,uv.x)),pants=side*step(uv.y,.43),skin=step(t.b*1.25,t.r)*step(.36,t.r),
    shoe=(1.-skin)*side*step(.72,uv.y)*step(abs(uv.x-.5),.26)*step(.35,lum)*step(sat,.3),rest=(1.-pants)*(1.-skin)*(1.-shoe),
    blu=rest*smoothstep(1.2,1.8,t.b/(t.r+.03))*smoothstep(.3,.5,sat),dk=rest*(1.-blu)*(1.-smoothstep(.1,.2,mx)),lt=rest*(1.-blu)*(1.-dk)*smoothstep(.3,.45,lum);
   vec3 a=clamp(t.b/.39,0.,1.8)*uFA,pc=(1.+(clamp(lum/.163,0.,2.2)-1.)*.45)*uFP,dc=clamp(lum/.04,.6,1.5)*uFC,lc=clamp(lum/.68,0.,1.4)*uFB,sc=clamp(lum/.58,0.,1.5)*uFS;
   if(uFX.y>.5&&uFX.y<1.5){float g=uv.x*80.,ln=(1.-smoothstep(.38,.46,abs(fract(g)-.5)))*(1.-smoothstep(.25,.6,fwidth(g)));a+=(uFC-uFA)*ln*.55;pc+=(uFC-uFP)*ln*.55*uFX.z;}
   if(uFX.y>1.5){vec2 g=vec2(uv.x+uv.y,uv.x-uv.y)*26.;vec2 f=fract(g);float se=min(min(f.x,1.-f.x),min(f.y,1.-f.y)),fw=1.-smoothstep(.15,.45,fwidth(g.x)),
     ln=(1.-smoothstep(0.,.07,se))*fw,pf=mix(1.,(.75+.35*smoothstep(.05,.25,se)),fw)*(1.-.6*ln);a=a*pf+uFC*ln*.35;lc*=pf;}
   vec3 o=t;o=mix(o,pc,pants);o=mix(o,sc,shoe);o=mix(o,a,blu);o=mix(o,dc,dk);o=mix(o,lc,lt);diffuseColor.rgb=diffuse*o;fJ=(blu+lt)*step(.01,uFX.w);}`;
  const rough='\nroughnessFactor=mix(roughnessFactor,uFX.w,fJ);';
  const glsl=s=>s.replace('#include <common>','#include <common>\n'+decl).replace('#include <map_fragment>','#include <map_fragment>\n'+body).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>'+rough);
  return{list,get:id=>by.get(id),u,set,dress,wear,glsl}})();
