// ---- outfits (blender/real_fit.js, put in front of heroSkin by blender/patch_style.py)
// Nearly every outfit is a body pack (blender/bodies_build.py): a whole body on the hero skeleton with its own clothes, head and hair.
// The basics (blender/basics_build.py) are a pack with its clothes repainted plain: only their body picture is their own.
// Noir Quilt recolours one pack in the shader: the hoodie's main colour, light panels, dark trim, trousers and shoes each get a colour,
// keeping the folds and weave; regions come from the picture's layout and colours. Each body material has its own uniforms.
// Wings (blender/real_wings.js) are a separate thing to wear, with any outfit. The creator's own look is a pair of wings (creator-wings,
// blender/real_afterglow.js) over any outfit; the room server (server/worker.js) says who the creator is and drops creator- ids for anyone
// else. (Icarus, the old creator outfit with a robe and curls, blender/icarus_build.py, is no longer worn.)
const FIT=(()=>{
  // id, name, label, premium, [hoodie, panels, trim, trousers, shoes], pattern (0 none, 1 pinstripe, 2 quilted), pattern on trousers, jacket roughness (0 keeps)
  const L=[
    ['noirquilt','Noir Quilt','Maison Kaali',1,['#151518','#202024','#a8853c','#141416','#121214'],2,0,.5]];
  const list=L.map(([id,name,label,premium,c,pt,pp,ro])=>({id,name,label,premium:!!premium,creator:false,c,pt:pt||0,pp:pp||0,ro:ro||0,pack:'him-hood',skin:'him-hood',sc:1})),by=new Map(list.map(f=>[f.id,f]));
  // body packs (blender/bodies_build.py -> assets/real/bodies/<id>/): a whole body on the hero skeleton with its own clothes, head and
  // hair (Rocketbox, MIT). One face for her and one for him. The two tees are free, what everyone starts in; the rest are sold.
  // sc: the body's scale (the packs are fitted to the hero's 1.84 m skeleton, she stands about 1.71 m)
  // the last entry: the pack a basic takes its shape, face and hair from
  [['her-tee','Her: Black Tee',0],['her-white','Her: White Tee',1,'her-tee'],['her-shorts','Her: Shorts',1,'her'],['her-tracks','Her: Tracks',1,'her-sport'],
   ['her','Her: Hoodie',1],['her-shirt','Her: Pink Shirt',1],['her-jacket','Her: Jacket',1],['her-dress','Her: Dress',1],['her-sport','Her: Tank',1],['her-suit','Her: Suit',1],
   ['him-tee','Him: Black Tee',0],['him-white','Him: White Tee',1,'him-tee'],['him-shorts','Him: Shorts',1,'him-track'],['him-tracks','Him: Tracks',1,'him-hood'],
   ['him-smart','Him: Blazer',1],['him-denim','Him: Denim',1],['him-track','Him: Football Kit',1],['him-suit','Him: Black Suit',1]]
    .forEach(([id,name,sold,from])=>{const cr=id==='creator-icarus',f={id,name,label:cr?'Creator':'the store',premium:!!sold,creator:cr,c:null,pt:0,pp:0,ro:0,pack:from||id,skin:cr?'icarus':id,sc:id.startsWith('her')?.93:1};list.push(f);by.set(id,f)});
  // anything unknown (an outfit that has gone, or none said) is the starter tee
  const pick=id=>by.get(id)||by.get(String(id||'').startsWith('her')?'her-tee':'him-tee'); // the room server has already dropped a creator id from anyone else
  const U=new WeakMap();
  const u=m=>{let x=U.get(m);if(!x){x={uFA:{value:new THREE.Color()},uFB:{value:new THREE.Color()},uFC:{value:new THREE.Color()},uFP:{value:new THREE.Color()},uFS:{value:new THREE.Color()},uFX:{value:new THREE.Vector4()}};U.set(m,x)}return x};
  // put an outfit on one body material (unknown or Original: the texture as it is)
  const set=(m,id)=>{const x=u(m),f=by.get(id);if(!f||!f.c){x.uFX.value.set(0,0,0,0);return}
    ['uFA','uFB','uFC','uFP','uFS'].forEach((k,i)=>x[k].value.set(f.c[i]));x.uFX.value.set(1,f.pt,f.pp,f.ro)};
  const bone=(root,n)=>{let b=null,sm=null;root.traverse(o=>{if(o.name===n&&o.isBone)b=o;if(o.isSkinnedMesh&&!sm)sm=o});return b&&sm?{b,sm,i:sm.skeleton.bones.indexOf(b)}:null};
  // bind-pose point in bone space: boneInverse x bindMatrix (both from the skinned mesh), so the piece moves exactly like the skin under it
  const local=x=>new THREE.Matrix4().multiplyMatrices(x.sm.skeleton.boneInverses[x.i],x.sm.bindMatrix);
  // put an outfit on a whole model: yours (col null) or another player's (col: their colour; with Original they keep a touch of it
  // on the suit, as before). root: the skinned model, for the visor; with a suit the cap becomes hair.
  const part=m=>m.userData.fitPart||(m.userData.fitPart=m.roughness>.7?'body':'head');
  const keep=m=>m.userData.fit0||(m.userData.fit0={map:m.map,normalMap:m.normalMap,ns:m.normalScale.clone(),r:m.roughness,c:m.color.getHex()});
  // ---- body packs: loaded the first time anyone wears one; the body and head take its geometry and maps, and a hair mesh is added
  const PK={},PT={};
  const pkGeo=id=>PK[id]||(PK[id]=new Promise((ok,no)=>new THREE.GLTFLoader().load('assets/real/bodies/'+id+'/hero.glb?v=2',g=>{const G={};g.scene.traverse(o=>{if(o.isSkinnedMesh)G[o.material.name]=o.geometry});ok(G)},undefined,no)));
  const pkTex=(id,n)=>PT[id+n]||(PT[id+n]=(()=>{const t=new THREE.TextureLoader().load('assets/real/bodies/'+id+'/'+n+(typeof LITE!=='undefined'&&LITE?'-phone':'')+'.webp?v=2');t.flipY=false;t.anisotropy=8;return t})());
  // what a pack has beyond a body and a head: hair (cut out of a picture), Icarus's robe and curls (plain cloth and hair, modelled)
  const plain=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1,THREE.RGBAFormat);plain.needsUpdate=true; // the shared shader wants a picture
  const EX={hair:{r:.42},curls:{r:.38,c:0x15110f},robe:{r:.82,c:0x1c1712}};
  const extra=(root,ms,G,id)=>{const X=root.userData.fitX||(root.userData.fitX={}),bm=ms.find(o=>part(o.material)==='body');
    for(const k in EX){let h=X[k];if(!G||!G[k]||!bm){if(h)h.visible=false;continue}
      if(!h){const e=EX[k],hm=new THREE.MeshStandardMaterial({alphaTest:e.c?0:.4,side:THREE.DoubleSide,roughness:e.r,metalness:0,skinning:true,color:e.c||0xffffff,map:e.c?plain:null});hm.onBeforeCompile=bm.material.onBeforeCompile;h=new THREE.SkinnedMesh(G[k],hm);h.userData.fitX=1;h.frustumCulled=false;h.castShadow=true;bm.parent.add(h);h.bind(bm.skeleton,bm.bindMatrix);X[k]=h}
      h.geometry=G[k];if(k==='hair'){h.material.map=pkTex(id,'hair_c');h.material.needsUpdate=true}h.visible=true}};
  const hero=(root,f)=>{const ms=[];root.userData.fitHero=f.id;root.traverse(o=>{if(o.isSkinnedMesh&&!o.material.isMeshBasicMaterial&&!o.userData.fitX)ms.push(o)});root.scale.setScalar(f.sc);
    const see=v=>ms.forEach(o=>o.visible=v);if(!root.userData.fitSeen)see(false);
    pkGeo(f.pack).then(G=>{if(root.userData.fitHero!==f.id)return;for(const o of ms){const m=o.material,pt=part(m);if(!G[pt])continue;o.geometry=G[pt];
        m.map=pkTex(pt==='body'?f.skin:f.pack,pt+'_c');m.normalMap=pkTex(f.pack,pt+'_n');m.color.setHex(0xffffff);m.needsUpdate=true}
      extra(root,ms,G,f.pack);root.userData.fitSeen=true;see(true)}).catch(e=>{console.warn('body pack',e);see(true)})};
  // wings: hung from the chest bone
  const wing=(root,id)=>{const ch=bone(root,'chest');WINGS.wear(root,id||'',ch&&ch.b,ch&&local(ch))};
  const wear=(root,mats,id)=>{const f=pick(id);for(const m of mats)if(!m.isMeshBasicMaterial)set(m,part(m)==='body'&&f.c?id:'');if(root)hero(root,f)};
  const dress=(mats,id,root,w)=>{wear(root,mats,id);if(root)wing(root,w)};
  // the shader: decl goes after #include <common>, body after #include <map_fragment>, rough after #include <roughnessmap_fragment>
  const decl='uniform vec3 uFA,uFB,uFC,uFP,uFS;uniform vec4 uFX;float fJ=0.;';
  const body=`
  if(uFX.x>.5){vec3 t=texelColor.rgb;vec2 uv=vUv;float lum=dot(t,vec3(.3,.59,.11)),mx=max(t.r,max(t.g,t.b)),mn=min(t.r,min(t.g,t.b)),sat=(mx-mn)/(mx+1e-4);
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
  // a copy of a body material (the arms in the driver's seat) takes the outfit's colours too
  const look=(m,from)=>{const a=u(m),b=u(from);for(const k in b)a[k].value.copy(b[k].value)};
  return{look,list,get:id=>by.get(id),u,set,dress,wear,wing,glsl}})();
