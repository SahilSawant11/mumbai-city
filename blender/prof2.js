setTimeout(()=>{ren.setAnimationLoop(null);ren.setPixelRatio(2);
const g=ren.getContext(),px=new Uint8Array(4),sync=()=>{ren.setRenderTarget(null);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)};
const tm=f=>{f();sync();const a=performance.now();for(let i=0;i<12;i++){f();sync()}return((performance.now()-a)/12).toFixed(1)};
const O=[];for(const r of[1,.8,.65,.2]){rs=r;fit();O.push('rs'+r+'='+tm(post))}
const sp=U.uNight.value;U.uNight.value=.9;rs=1;fit();O.push('noShadow='+tm(post));rs=.2;fit();O.push('noShadow.2='+tm(post));U.uNight.value=sp;
const L2=[];scene.traverse(o=>{if(o.isMesh&&o.visible){const q=o.geometry,t=(q.index?q.index.count:q.attributes.position.count)/3*(o.isInstancedMesh?o.count:1);L2.push([t|0,o.isInstancedMesh?o.count:1,o.userData.noCast?'n':'c'])}});L2.sort((a,b)=>b[0]-a[0]);
console.log('TRI '+O.join(' ')+' | total '+(L2.reduce((s,x)=>s+x[0],0)/1e6).toFixed(2)+'M '+L2.slice(0,12).map(x=>x.join(':')).join(' '))},6000)
