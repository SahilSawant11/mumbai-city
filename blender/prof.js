setTimeout(()=>{ren.setAnimationLoop(null);ren.setPixelRatio(2);rs=1;fit();
const g=ren.getContext(),px=new Uint8Array(4),sync=()=>{ren.setRenderTarget(null);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)};
const tm=f=>{f();sync();const a=performance.now();for(let i=0;i<10;i++){f();sync()}return(performance.now()-a)/10};
const scn=()=>{ren.setRenderTarget(rtS);ren.render(scene,cam)};
const R={cars:tm(()=>moveCars(.016)),crowd:tm(()=>crowd(.016)),step:tm(()=>stepWalk(.016)),shadow:tm(shadowPass),scene:tm(scn),all:tm(post)};
const D=[],t0=R.scene;scene.children.slice().forEach((o,i)=>{if(!o.visible)return;o.visible=false;const t=tm(scn);o.visible=true;if(t0-t>.6)D.push((t0-t).toFixed(1)+':#'+i+(o.isInstancedMesh?'x'+o.count:o.type))});
console.log('TRI '+rtS.width+'x'+rtS.height+' '+Object.entries(R).map(([k,v])=>k+'='+v.toFixed(1)).join(' ')+' | '+D.join(' '))},6000)
