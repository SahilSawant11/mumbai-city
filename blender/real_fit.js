// ---- outfits (blender/real_fit.js, put in front of heroSkin by blender/patch_style.py)
// Every outfit recolours the one hero texture (assets/real/hero/body_c.webp) in the shader: the hoodie's main colour, its light
// panels, its dark trim, the jeans and the sneakers each get a colour of their own, keeping the cloth's folds and weave from the
// texture. Skin, face and cap are untouched. Some outfits add a pattern: pinstripe or quilting. Nothing new to download.
// Regions come from the texture's layout and colours (side columns = sleeves and legs, legs in the top 43%, saturated blue = hoodie,
// near black = trim, light grey = panels). blender/fit_shots.js draws the outfits with this same shader for the pictures in docs/store.
// Each body material (yours and every other player's) gets its own uniforms, so everyone can wear something different.
// Free outfits: anyone. Premium outfits (made-up labels, no real brands): shown and tried on in the store, not worn yet; see docs/store-plan.md.
// Creator outfits (ids starting creator-): a tailored suit with a glowing visor across the eyes, an original design. Only the game's creator
// can wear them: the room server (server/worker.js) says who that is and drops the id for anyone else, so others never see it on a pretender.
// The suit is painted over the hoodie by body position (vBp, the bind pose): one-colour jacket, peaked lapels, shirt and collar, tie, two
// buttons, breast pocket and square, plain trousers. The cap goes: its brim is cut and its crown is drawn as slicked-back hair. The visor is a
// mesh riding the head bone: a wraparound band with a glowing lens between a dark metal frame. The cape rides the chest bone: full and
// floor-long, wrapping over the shoulders, a stand-up collar behind the neck, metal clasps on both shoulders, twill weave, an embroidered
// border, a coloured lining; it ripples in the wind and swings back as you speed up.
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
    // creator only, pattern 3 = suit: [jacket, shirt, tie and pocket square, trousers, shoes], jacket roughness, visor glow
    // cape: [outside, lining, embroidery and clasps]
    ['creator-regent','Night Regent','Creator',2,['#1a1d26','#ece9e2','#23252c','#15171d','#0a0a0c'],3,0,.74,'#ff2418',['#111319','#5c0b10','#9aa0a8']],
    ['creator-ember','Ember Sovereign','Creator',2,['#101012','#1c1c20','#b3241a','#101012','#0a0a0c'],3,0,.74,'#ff2418',['#0d0d0f','#6e100b','#c8361f']],
    ['creator-gold','Black Throne','Creator',2,['#121214','#ece9e2','#b8913c','#121214','#0a0a0c'],3,0,.74,'#ffb02a',['#101012','#2a2110','#c9a24a']]];
  const list=L.map(([id,name,label,premium,c,pt,pp,ro,visor,cape])=>({id,name,label,premium:premium===1,creator:premium===2,c,pt:pt||0,pp:pp||0,ro:ro||0,suit:pt===3,visor:visor||null,cape:cape||null})),by=new Map(list.map(f=>[f.id,f]));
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
  const visorGeo=()=>grid(48,8,(u,v)=>{const a=(u-.5)*2*1.95,c=Math.cos(a),h=.0115+.0105*Math.max(0,c),bend=(v-.5)*2;
    const r=1+.012*(1-bend*bend);return[Math.sin(a)*.109*r,1.737-.006*(1-c)+bend*h,.016+c*.141*r]});
  const visorMat=f=>{const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,color:0x101114,roughness:.22,metalness:.55,emissive:new THREE.Color(f.visor)});
    m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <emissivemap_fragment>',
      `#include <emissivemap_fragment>
      {float y=abs(vUv.y-.5)*2.,lens=1.-smoothstep(.5,.62,y),core=1.-smoothstep(0.,.42,y),ends=smoothstep(0.,.06,vUv.x)*smoothstep(1.,.94,vUv.x);
       float scan=.86+.14*sin(vUv.y*60.);totalEmissiveRadiance*=lens*ends*(.55+1.6*core)*scan;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.3+emissive*.25,lens);}`)};
    m.defines={USE_UV:''};m.customProgramCacheKey=()=>'fitvisor';return m};
  // ---- the cape, measured from its top at the shoulders (the pivot it swings on, CP). Wider round the back as it falls, its top corners
  // wrapping forward over the shoulders to the clasps, layered folds that deepen towards the hem, longest at the centre back
  const CP=[0,1.52,-.1];let GC=null,GK=null,GQ=null;
  const capeGeo=()=>grid(44,48,(u,v)=>{const top=1-Math.min(1,v/.12),sp=Math.PI*(.8+.26*top*top),a=(u-.5)*sp,
      fo=(Math.sin(a*9)*.024+Math.sin(a*17+1.3)*.008+Math.sin(a*4.5+.6)*.012)*Math.pow(v,1.4),rx=.205+v*.25+fo,rz=.178+v*.15+fo,len=1.38+.06*Math.cos(a);
    return[Math.sin(a)*rx-CP[0],1.52-v*len-CP[1],-Math.cos(a)*rz-v*.07-CP[2]]});
  // stand-up collar: a half ring behind the neck, flaring out as it rises
  const collarGeo=()=>grid(28,6,(u,v)=>{const a=(u-.5)*Math.PI*1.05,w=1-v,r=.178+w*.04;return[Math.sin(a)*r*1.05-CP[0],1.505+w*.1-CP[1],-Math.cos(a)*r-.004-CP[2]]});
  const capeMat=f=>{const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.62,metalness:0,color:0xffffff}),c=f.cape.map(x=>new THREE.Color(x)),U2={cO:{value:c[0]},cL:{value:c[1]},cE:{value:c[2]},uT:{value:0},uA:{value:0}};
    m.onBeforeCompile=q=>{Object.assign(q.uniforms,U2);
      q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nuniform float uT,uA;').replace('#include <begin_vertex>',
      `#include <begin_vertex>
      {float v=uv.y*uv.y,w=sin(uT*2.6+uv.x*7.5+uv.y*6.)*.6+sin(uT*4.1-uv.x*13.+uv.y*9.)*.4;transformed.z-=v*w*(.012+uA*.05);transformed.x+=v*sin(uT*1.7+uv.y*5.)*(.004+uA*.012);}`);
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
  const capes=new Set();
  const gear=(root,f)=>{const old=root.userData.fitGear;if(old){old.forEach(o=>{o.parent&&o.parent.remove(o);capes.delete(o);o.traverse(q=>{if(q.material)q.material.dispose()})});root.userData.fitGear=null}
    if(!f)return;const out=[];
    if(f.visor){const hd=bone(root,'head');if(hd){GV=GV||visorGeo();const vm=new THREE.Mesh(GV,visorMat(f));vm.matrixAutoUpdate=false;vm.matrix.copy(local(hd));vm.frustumCulled=false;hd.b.add(vm);out.push(vm)}}
    if(f.cape){const ch=bone(root,'chest');if(ch){GC=GC||capeGeo();const GL=collarGeo(),m=capeMat(f),L=local(ch);
      const pv=new THREE.Group(),cm=new THREE.Mesh(GC,m);pv.matrixAutoUpdate=false;pv.add(cm);cm.frustumCulled=false;
      pv.userData={mat:m,L:L.clone().multiply(new THREE.Matrix4().makeTranslation(...CP)),ph:Math.random()*6,sw:0,last:null};ch.b.add(pv);capes.add(pv);out.push(pv);
      // collar and clasps sit still on the chest; only the cape swings
      const st=new THREE.Group();st.matrixAutoUpdate=false;st.matrix.copy(L).multiply(new THREE.Matrix4().makeTranslation(...CP));
      const cl=new THREE.Mesh(GL,m);cl.frustumCulled=false;st.add(cl);const[gk,gq]=claspGeo(),km=claspMat(f);
      for(const sx of[-1,1]){const g=new THREE.Group();g.position.set(sx*.168-CP[0],1.497-CP[1],.03-CP[2]);g.rotation.set(-.35,sx*.95,0);
        const d=new THREE.Mesh(gk,km),r=new THREE.Mesh(gq,km);r.position.z=.006;g.add(d,r);st.add(g)}
      ch.b.add(st);out.push(st);swing(pv,0)}}
    root.userData.fitGear=out.length?out:null};
  // the cape swings back with speed, breathes a little standing still, and ripples more the faster you go
  const wp=new THREE.Vector3(),RX=new THREE.Matrix4();let lt=0;
  const swing=(pv,dt)=>{const d=pv.userData;pv.getWorldPosition(wp);let sp=0;if(d.last&&dt>0)sp=Math.hypot(wp.x-d.last.x,wp.z-d.last.z,(wp.y-d.last.y)*.5)/dt;d.last=d.last||new THREE.Vector3();d.last.copy(wp);
    d.sw+=(Math.min(1.1,sp*.075)-d.sw)*Math.min(1,dt*3.5);const a=d.sw+.05+Math.sin(performance.now()/1000*1.4+d.ph)*(.02+d.sw*.05);pv.matrix.copy(d.L).multiply(RX.makeRotationX(a));
    const U2=d.mat.userData.U;if(U2){U2.uT.value=performance.now()/1000+d.ph;U2.uA.value=d.sw}};
  const tick=t=>{const dt=lt?Math.min(.1,(t-lt)/1000):0;lt=t;for(const pv of capes){let o=pv;while(o.parent)o=o.parent;if(!o.isScene){capes.delete(pv);continue}swing(pv,dt)}requestAnimationFrame(tick)};requestAnimationFrame(tick);
  // put an outfit on a whole model: yours (col null) or another player's (col: their colour; with Original they keep a touch of it
  // on the suit, as before). root: the skinned model, for the visor; with a suit the cap becomes hair.
  const wear=(root,mats,id,col)=>{const f=by.get(id);for(const m of mats){if(m.isMeshBasicMaterial)continue;
      if(m.roughness>.7){if(col){m.color.setHex(0xe6e6ea);if(!f||!f.c)m.color.lerp(col,.35)}set(m,f&&f.c?id:'')}else u(m).uFX.value.set(f&&f.suit?3:0,0,0,0)}
    if(root)gear(root,f)};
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
