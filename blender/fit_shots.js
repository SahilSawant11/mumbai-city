// Pictures of the outfits on the real hero model, drawn with three r128 (the game's version) and the game's own outfit shader
// (blender/real_fit.js), no browser needed: npm i gl three@0.128.0 pngjs, then
//   xvfb-run -a node blender/fit_shots.js            (IDS=orig,monsoon,... RY=turn W= H= Z=camera distance OUT=file.png)
// Lighting is plain studio light, not the city's dusk, so colours read a little brighter than in the game.
const ROOT=require('path').resolve(__dirname,'..');
const fs=require('fs');global.THREE=require('three');global.self=global;global.window=global;global.requestAnimationFrame=()=>0;
require('three/examples/js/loaders/GLTFLoader.js');require('three/examples/js/utils/SkeletonUtils.js');
const W=+process.env.W||1600,H=+process.env.H||560;const gl=require('gl')(W,H,{preserveDrawingBuffer:true,antialias:true});
const src=fs.readFileSync(ROOT+'/blender/real_fit.js','utf8');const FIT=new Function('THREE',src+';return FIT')(THREE);
gl.canvas=undefined;const canvas={width:W,height:H,style:{},addEventListener(){},removeEventListener(){},getContext:()=>gl};
Object.defineProperty(gl,'canvas',{value:canvas,configurable:true});const ren=new THREE.WebGLRenderer({canvas,context:gl});ren.setSize(W,H,false);ren.setClearColor(0xfff6e0,1);
const tex=(n,s)=>{const t=new THREE.DataTexture(new Uint8Array(raw(n)),s,s,THREE.RGBAFormat);t.flipY=false;t.needsUpdate=true;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;return t};
const raw=n=>require('child_process').execFileSync('python3',['-I','-c','import sys;from PIL import Image;sys.stdout.buffer.write(Image.open(sys.argv[1]).convert("RGBA").tobytes())',ROOT+'/assets/real/hero/'+n+'.webp'],{maxBuffer:1<<26});
const TB=tex('body_c',1536),TH=tex('head_c',1024);
const buf=fs.readFileSync(ROOT+'/assets/real/hero/hero.glb');
new THREE.GLTFLoader().parse(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.length),'',G=>{
  const scene=new THREE.Scene();scene.add(new THREE.HemisphereLight(0xffffff,0x887766,.9));const d=new THREE.DirectionalLight(0xffffff,1.1);d.position.set(-3,5,6);scene.add(d);
  const ids=(process.env.IDS||'orig,monsoon,chowpatty,nightshift,marigold,seaface').split(',');
  ids.forEach((id,i)=>{const sc=THREE.SkeletonUtils.clone(G.scene),mats=[];sc.traverse(o=>{if(!o.isSkinnedMesh)return;o.frustumCulled=false;const head=o.material.name==='head';
      const m=new THREE.MeshStandardMaterial({map:head?TH:TB,skinning:true,roughness:head?.62:.86,color:0xe6e6ea});
      m.onBeforeCompile=function(q){Object.assign(q.uniforms,FIT.u(this));q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vBp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvBp=position;');q.fragmentShader=FIT.glsl(q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vBp;'))};m.customProgramCacheKey=()=>head?'h':'b';o.material=m;mats.push(m)});
    FIT.wear(sc,mats,id,null);
    const mx=new THREE.AnimationMixer(sc);const c=G.animations.find(a=>a.name==='Idle');mx.clipAction(c).play();mx.update(.3);
    sc.position.x=(i-(ids.length-1)/2)*1.25;sc.rotation.y=+(process.env.RY||.45);scene.add(sc);sc.updateMatrixWorld(true)});
  const cam=new THREE.PerspectiveCamera(22,W/H,.1,100);cam.position.set(0,1.0,+(process.env.Z||8.4));cam.lookAt(0,.95,0);
  ren.render(scene,cam);const px=new Uint8Array(W*H*4);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,px);
  const {PNG}=require('pngjs');const p=new PNG({width:W,height:H});for(let y=0;y<H;y++)for(let x=0;x<W*4;x++)p.data[y*W*4+x]=px[(H-1-y)*W*4+x];
  fs.writeFileSync(process.env.OUT||'out.png',PNG.sync.write(p));console.log('ok',ren.info.programs.length)},e=>console.log('ERR',e));
