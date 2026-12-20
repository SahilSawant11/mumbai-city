// ---- minimap and map marker (blender/real_map.js, added by blender/patch_map.py)
// A small north-up map in the top right: you (yellow arrow, pointing where the camera looks), other players (dots in their tag colour)
// and your marker. Tap it, or press M, for the big map: drag to move, pinch or scroll to zoom, tap to drop a marker, tap the marker to clear it.
// With a marker set, a red pin floats over the spot with the distance, and turns into an arrow at the screen edge when the spot is out of view.
// The map is drawn from the same city data as the ground (land mask, parks, roads, rail, building footprints), once, as a few batched paths.
// Hidden on the title screen, in the pause menu and standby. If the map can't be made, the box still shows the players on plain sea and a short reason.
const MAPCORE=(()=>{
// the part of the city you can reach, with a margin (metres; +x east, +z south). The big map pans inside it
const X0=-760,X1=960,Z0=2760,Z1=5400,LS=5,CELL=200,
  DX0=-900,DX1=1300; // the map is drawn a little wider than that, so a wide screen doesn't end in a hard edge
const C_={ink:'#111014',paper:'#fff6e0',yel:'#ffd21f',red:'#e8262a',sea:'#2b2933',land:'#ede0bd',bld:'#d3bf93',grn:'#b7c07a',pit:'#a2bd68',sand:'#efd28b',pond:'#3a3844',road:'#fffaf0',dim:'rgba(17,16,20,.5)'};
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
const inB=(f,m)=>{const X0=DX0,X1=DX1;let a=1e9,b=-1e9,c=1e9,d=-1e9;for(let i=0;i+1<f.length;i+=2){const x=f[i],z=f[i+1];if(x<a)a=x;if(x>b)b=x;if(z<c)c=z;if(z>d)d=z}return b>X0-m&&a<X1+m&&d>Z0-m&&c<Z1+m};
// C: the city data, roads: world.roads (with widths), isLand(x,z), labels: [{n,x,z}], edgeX: the game's sea-wall line (or null),
// mk(w,h): a new canvas, P2: Path2D
const make=(C,roads,isLand,labels,edgeX,mk,P2)=>{
  // land and sea: the 5 m land mask, softened and drawn at 2.5 m so the coast is a smooth line rather than steps
  const lw=Math.ceil((DX1-DX0)/LS),lh=Math.ceil((Z1-Z0)/LS),m=new Float32Array(lw*lh),t=new Float32Array(lw*lh);
  for(let j=0;j<lh;j++)for(let i=0;i<lw;i++){let k=false;try{k=isLand(DX0+(i+.5)*LS,Z0+(j+.5)*LS)}catch(_){}m[j*lw+i]=k?1:0}
  for(let r=0;r<2;r++){for(let j=0;j<lh;j++)for(let i=0;i<lw;i++){const o=j*lw+i;t[o]=(m[o]*2+m[i?o-1:o]+m[i<lw-1?o+1:o])/4}
    for(let j=0;j<lh;j++)for(let i=0;i<lw;i++){const o=j*lw+i;m[o]=(t[o]*2+t[j?o-lw:o]+t[j<lh-1?o+lw:o])/4}}
  const ow=lw*2,oh=lh*2,land=mk(ow,oh),lg=land.getContext('2d'),im=lg.createImageData(ow,oh),L=hex(C_.land),S=hex(C_.sea);
  for(let j=0;j<oh;j++){const v=Math.max(0,Math.min(lh-1.001,(j+.5)/2-.5)),j0=v|0,fv=v-j0;
    for(let i=0;i<ow;i++){const u=Math.max(0,Math.min(lw-1.001,(i+.5)/2-.5)),i0=u|0,fu=u-i0,o0=j0*lw+i0,
      a=m[o0]*(1-fu)+m[o0+1]*fu,b=m[o0+lw]*(1-fu)+m[o0+lw+1]*fu;let k=((a*(1-fv)+b*fv)-.4)/.2;k=k<0?0:k>1?1:k*k*(3-2*k);
      const o=(j*ow+i)*4;im.data[o]=S[0]+(L[0]-S[0])*k;im.data[o+1]=S[1]+(L[1]-S[1])*k;im.data[o+2]=S[2]+(L[2]-S[2])*k;im.data[o+3]=255}}
  lg.putImageData(im,0,0);
  const poly=(p,f)=>{for(let i=0;i+1<f.length;i+=2)i?p.lineTo(f[i],f[i+1]):p.moveTo(f[i],f[i+1]);p.closePath()};
  const line=(p,f)=>{for(let i=0;i+1<f.length;i+=2)i?p.lineTo(f[i],f[i+1]):p.moveTo(f[i],f[i+1])};
  const A=C.areas||{},areas=[['sand',C_.sand],['green',C_.grn],['pitch',C_.pit],['water',C_.pond]].map(([k,c])=>{const p=new P2();(A[k]||[]).forEach(f=>{if(inB(f,0))poly(p,f)});return[p,c]});
  {const p=new P2();(C.stadiums||[]).forEach(o=>{if(o&&o.p&&inB(o.p,0))poly(p,o.p)});areas.push([p,C_.pit])}
  // buildings, batched per 200 m cell
  const cells=new Map();(C.b||[]).forEach(b=>{const f=b.slice(2);if(f.length<6||!inB(f,0))return;const k=Math.floor(f[0]/CELL)+','+Math.floor(f[1]/CELL);let p=cells.get(k);if(!p)cells.set(k,p=new P2());poly(p,f)});
  // roads, batched by width
  const RW=new Map();(roads||[]).forEach(l=>{if(!l||l.length<4||!inB(l,40))return;const w=Math.round(l.w||7);let p=RW.get(w);if(!p)RW.set(w,p=new P2());line(p,l)});
  const RWs=[...RW.entries()].sort((a,b)=>a[0]-b[0]);
  const rail=new P2();(C.rail||[]).forEach(l=>{if(inB(l,40))line(rail,l)});
  // where the game lets you go: the sea wall line, 260 m into the sea and 215 m inland (at least to x 470), z 2900 to 5250
  let reach=null;if(edgeX){reach=new P2();reach.rect(X0-2000,Z0-2000,X1-X0+4000,Z1-Z0+4000);const pts=[];for(let z=2900;z<=5250;z+=50)pts.push([edgeX(z)-260,z]);for(let z=5250;z>=2900;z-=50)pts.push([Math.max(edgeX(z)+215,470),z]);pts.forEach(([x,z],i)=>i?reach.lineTo(x,z):reach.moveTo(x,z));reach.closePath()}
  const LB=(labels||[]).filter(o=>o.x>X0&&o.x<X1&&o.z>Z0&&o.z<Z1);
  // draw the map into g (already scaled to CSS pixels): view centred on (cx,cz), s pixels per metre, w x h pixels
  const draw=(g,cx,cz,s,w,h,big)=>{
    g.fillStyle=C_.sea;g.fillRect(0,0,w,h);
    g.save();g.translate(w/2,h/2);g.scale(s,s);g.translate(-cx,-cz);
    g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(land,DX0,Z0,lw*LS,lh*LS);
    for(const[p,c]of areas){g.fillStyle=c;g.fill(p)}
    if(s>=.2){const vx0=cx-w/2/s,vx1=cx+w/2/s,vz0=cz-h/2/s,vz1=cz+h/2/s;g.fillStyle=C_.bld;
      for(let i=Math.floor(vx0/CELL)-1;i<=Math.floor(vx1/CELL);i++)for(let j=Math.floor(vz0/CELL)-1;j<=Math.floor(vz1/CELL);j++){const p=cells.get(i+','+j);if(p)g.fill(p)}}
    g.lineCap=g.lineJoin='round';
    g.strokeStyle=C_.ink;g.lineWidth=Math.max(1.4/s,2);g.globalAlpha=.55;g.stroke(rail);g.globalAlpha=1;
    for(const[wd,p]of RWs){g.lineWidth=Math.max(wd,1.6/s)+2.4/s;g.stroke(p)}
    g.strokeStyle=C_.road;for(const[wd,p]of RWs){g.lineWidth=Math.max(wd,1.6/s);g.stroke(p)}
    if(big&&reach){g.fillStyle=C_.dim;g.fill(reach,'evenodd')}
    g.restore();
    if(big&&s<1.6){const used=[];g.font='600 '+(s>.6?19:16)+'px Teko,Mukta,system-ui,sans-serif';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
      for(const o of LB){let x=(o.x-cx)*s+w/2;const y=(o.z-cz)*s+h/2;if(x<30||x>w-30||y<20||y>h-20)continue;const tw=g.measureText(o.n.toUpperCase()).width;x=Math.max(tw/2+8,Math.min(w-tw/2-8,x));if(used.some(u=>Math.abs(u[0]-x)<(u[2]+tw)/2+8&&Math.abs(u[1]-y)<20))continue;used.push([x,y,tw]);
        g.lineWidth=4;g.strokeStyle=C_.ink;g.strokeText(o.n.toUpperCase(),x,y);g.fillStyle=C_.paper;g.fillText(o.n.toUpperCase(),x,y)}}};
  return{draw};
};
// markers, drawn in screen pixels
const pin=(g,x,y,r)=>{const cy=y-2.2*r,t=Math.acos(r/(2.2*r));g.beginPath();g.moveTo(x,y);g.arc(x,cy,r,Math.PI/2+t,Math.PI/2-t);g.closePath();
  g.fillStyle=C_.red;g.strokeStyle=C_.ink;g.lineWidth=2.5;g.lineJoin='round';g.fill();g.stroke();g.beginPath();g.arc(x,cy,r*.38,0,7);g.fillStyle=C_.paper;g.fill()};
const arrow=(g,x,y,a,r,col)=>{g.save();g.translate(x,y);g.rotate(a);g.beginPath();g.moveTo(r,0);g.lineTo(-r*.6,-r*.72);g.lineTo(-r*.25,0);g.lineTo(-r*.6,r*.72);g.closePath();
  g.fillStyle=col;g.strokeStyle=C_.ink;g.lineWidth=2.5;g.lineJoin='round';g.fill();g.stroke();g.restore()};
const dot=(g,x,y,r,col)=>{g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=col;g.fill();g.lineWidth=2;g.strokeStyle=C_.ink;g.stroke()};
return{make,pin,arrow,dot,C:C_,B:{X0,X1,Z0,Z1},R:{x0:-470,x1:640,z0:2900,z1:5250}};
})();
if(typeof document!=='undefined')(()=>{
const D=document,B=D.body,fine=matchMedia('(pointer:fine)').matches,K=MAPCORE,col=c=>'#'+(c>>>0).toString(16).padStart(6,'0'),
  dpr=()=>Math.min(2,devicePixelRatio||1),tc=c=>B.classList.contains(c),v3=new THREE.Vector3();
self.MINIMAP=true;
const get=f=>{try{return f()}catch(_){return null}};
// the game's parts: through self.MDMAP (set by blender/patch_map.py inside the game's script, which may be one closed block), else by name
const BARE={world:()=>world,hero:()=>hero,cam:()=>cam,walk:()=>walk,HERE:()=>HERE,edgeX:()=>edgeX,gAt:()=>gAt,cv:()=>cv,SOCIAL:()=>SOCIAL};
const G=k=>{const m=self.MDMAP;let v=null;if(m)try{v=m[k]}catch(_){}if(v!=null)return v;return get(BARE[k])};
// ---- the map itself, made once the city is built
let core=null,coreT=0,coreErr='';
const ensure=()=>{if(core)return true;if(coreT)return false;const W=G('world');if(!W||!W.isLand)return false;const C=self.MAPSRC||{};coreT=1;
  const go=()=>{try{const lab=new Map();(G('HERE')||[]).forEach(h=>{const v=h[2];if(!v||v.x==null)return;const a=lab.get(h[1])||{n:h[1],x:0,z:0,k:0};a.x+=v.x;a.z+=v.z;a.k++;lab.set(h[1],a)});
      const L=[...lab.values()].map(a=>({n:a.n,x:a.x/a.k,z:a.z/a.k}));(C.stadiums||[]).forEach(o=>{if(!o||!o.p||!o.n)return;let x=0,z=0,n=0;for(let i=0;i+1<o.p.length;i+=2){x+=o.p[i];z+=o.p[i+1];n++}L.push({n:o.n.replace(/ Stadium$/,''),x:x/n,z:z/n})});
      core=K.make(C,W.roads,W.isLand,L,G('edgeX'),(w,h)=>{const c=D.createElement('canvas');c.width=w;c.height=h;return c},Path2D);delete self.MAPSRC}
    catch(e){core=null;coreErr=String(e&&e.message||e).slice(0,60);console.warn('map',e);setTimeout(()=>{coreT=0},5000)}};
  setTimeout(go,30);return false};
const others=()=>{const S=G('SOCIAL')||self.SOCIAL,l=get(()=>S.hooks.list())||[],out=[];
  for(const p of l){let q=null;if(p.av&&p.av.root&&p.av.root.visible)q=p.av.root.position;else if(p.snaps&&p.snaps.length)q=p.snaps[p.snaps.length-1];if(q&&Number.isFinite(q.x+q.z))out.push({x:q.x,z:q.z,c:col(p.col||0xffffff),n:p.name||''})}return out};
const facing=()=>{const c=G('cam');if(!c)return 0;c.getWorldDirection(v3);return Math.atan2(v3.z,v3.x)};
// ---- marker
let mk=null;
const setMark=(x,z)=>{const R=K.B;x=Math.max(R.X0,Math.min(R.X1,x));z=Math.max(R.Z0,Math.min(R.Z1,z));const y=get(()=>G('gAt')(x,z));mk={x,z,y:Number.isFinite(y)?y:(get(()=>G('hero').position.y)||0)};cap();loop()};
const clearMark=()=>{mk=null;cap();pinEl.hidden=true};
const dist=()=>{const h=get(()=>G('hero').position);return mk&&h?Math.hypot(mk.x-h.x,mk.z-h.z):0};
const fmt=d=>d>=1000?(d/1000).toFixed(1)+' KM':Math.round(d)+' M';
// ---- minimap
const mini=D.createElement('button');mini.id='mini';mini.type='button';mini.setAttribute('aria-label','Open the map');mini.innerHTML='<canvas></canvas>'+(fine?'<kbd>M</kbd>':'');B.append(mini);
const mc=mini.querySelector('canvas'),mg=mc.getContext('2d');
const live=()=>tc('walking')&&!tc('paused')&&!tc('idle')&&!D.hidden&&!(self.IDLE&&self.IDLE.on);
const drawMini=M=>{const w=mini.clientWidth-6,h=mini.clientHeight-6;if(w<10)return;const r=dpr();if(mc.width!==Math.round(w*r)){mc.width=Math.round(w*r);mc.height=Math.round(h*r)}
  const hp=get(()=>G('hero').position);if(!hp)return;const fly=get(()=>G('walk').fly),s=w/(fine?300:250)/(fly?1.7:1);
  mg.setTransform(r,0,0,r,0,0);M.draw(mg,hp.x,hp.z,s,w,h,false);
  const sx=x=>(x-hp.x)*s+w/2,sy=z=>(z-hp.z)*s+h/2;
  for(const o of others()){const x=sx(o.x),y=sy(o.z);if(x>3&&x<w-3&&y>3&&y<h-3)K.dot(mg,x,y,fine?5:4.5,o.c)}
  if(mk){let x=sx(mk.x),y=sy(mk.z);const m=10,inside=x>m&&x<w-m&&y>m+16&&y<h-m;let cx=x,cy=y;
    if(!inside){const dx=x-w/2,dy=y-h/2,k=Math.min((w/2-m)/Math.abs(dx||1e-6),(h/2-m)/Math.abs(dy||1e-6));cx=w/2+dx*k;cy=h/2+dy*k}
    mg.save();mg.setLineDash([5,4]);mg.strokeStyle=K.C.red;mg.lineWidth=2.5;mg.beginPath();mg.moveTo(w/2,h/2);mg.lineTo(cx,cy);mg.stroke();mg.restore();
    if(inside)K.pin(mg,x,y,fine?7:6);else K.arrow(mg,cx,cy,Math.atan2(y-h/2,x-w/2),8,K.C.red)}
  K.arrow(mg,w/2,h/2,facing(),fine?11:10,K.C.yel)};
// until the map is ready (or if it couldn't be made) the box still shows you and the others on plain sea, so it never sits empty
const bare={draw:(g,cx,cz,s,w,h)=>{g.fillStyle=K.C.sea;g.fillRect(0,0,w,h);if(coreErr){g.font='700 10px Nunito,system-ui,sans-serif';g.fillStyle=K.C.paper;g.textAlign='left';g.textBaseline='top';g.fillText('Map: '+coreErr,4,4)}}};
let tickErr=0;
setInterval(()=>{if(!live()||tc('mapopen'))return;try{const ok=ensure();drawMini(ok?core:bare)}catch(e){if(!tickErr++)console.warn('minimap',e)}},140);
mini.addEventListener('click',e=>{e.stopPropagation();open()});
// ---- big map
const big=D.createElement('div');big.id='bigmap';big.setAttribute('role','dialog');big.setAttribute('aria-label','Map');
big.innerHTML='<div class="fr"><canvas></canvas><button class="x" type="button" aria-label="Close the map"><i></i></button><div class="cap"><span></span><button class="clr" type="button" hidden>Clear</button></div></div>';B.append(big);
const fr=big.querySelector('.fr'),bc=big.querySelector('canvas'),bg=bc.getContext('2d'),capS=big.querySelector('.cap span'),clr=big.querySelector('.clr');
const V={cx:0,cz:0,s:.3,min:.1,max:3};let dirty=true,wasLock=false;
const size=()=>[fr.clientWidth-6,fr.clientHeight-6];
const fit=()=>{const[w,h]=size(),R=K.R;V.min=Math.min(w/(R.x1-R.x0),h/(R.z1-R.z0))*.94;V.max=3.2};
const clampV=()=>{const[w,h]=size(),R=K.B;V.s=Math.max(V.min,Math.min(V.max,V.s));const hw=w/2/V.s,hh=h/2/V.s;
  V.cx=(R.X1-R.X0)<2*hw?(R.X0+R.X1)/2:Math.max(R.X0+hw,Math.min(R.X1-hw,V.cx));V.cz=(R.Z1-R.Z0)<2*hh?(R.Z0+R.Z1)/2:Math.max(R.Z0+hh,Math.min(R.Z1-hh,V.cz));dirty=true};
const toW=(x,y)=>{const[w,h]=size();return[(x-w/2)/V.s+V.cx,(y-h/2)/V.s+V.cz]};
const toS=(x,z)=>{const[w,h]=size();return[(x-V.cx)*V.s+w/2,(z-V.cz)*V.s+h/2]};
const drawBig=()=>{const[w,h]=size(),r=dpr();if(w<10)return;if(bc.width!==Math.round(w*r)||bc.height!==Math.round(h*r)){bc.width=Math.round(w*r);bc.height=Math.round(h*r)}
  bg.setTransform(r,0,0,r,0,0);core.draw(bg,V.cx,V.cz,V.s,w,h,true);
  const hp=get(()=>G('hero').position);
  bg.font='800 12px Nunito,Mukta,system-ui,sans-serif';bg.textAlign='center';bg.textBaseline='top';bg.lineJoin='round';
  for(const o of others()){const[x,y]=toS(o.x,o.z);K.dot(bg,x,y,6,o.c);if(o.n){bg.lineWidth=3;bg.strokeStyle=K.C.ink;bg.strokeText(o.n,x,y+9);bg.fillStyle=K.C.paper;bg.fillText(o.n,x,y+9)}}
  if(mk){const[x,y]=toS(mk.x,mk.z);if(hp){const[a,b]=toS(hp.x,hp.z);bg.save();bg.setLineDash([7,6]);bg.strokeStyle=K.C.red;bg.lineWidth=3;bg.beginPath();bg.moveTo(a,b);bg.lineTo(x,y);bg.stroke();bg.restore()}K.pin(bg,x,y,10)}
  if(hp){const[x,y]=toS(hp.x,hp.z);K.arrow(bg,x,y,facing(),13,K.C.yel)}
  dirty=false};
const cap=()=>{const has=!!mk;clr.hidden=!has;capS.textContent=has?'Marker '+fmt(dist()):(fine?'Click':'Tap')+' to drop a marker'};
let bigT=0;
const open=()=>{if(tc('mapopen')||!tc('walking')||tc('paused'))return;if(!ensure()){setTimeout(()=>{if(core)open()},500);return}
  self.MAPOPEN=true;wasLock=!!D.pointerLockElement;if(wasLock)try{D.exitPointerLock()}catch(_){}
  B.classList.add('mapopen');fit();const hp=get(()=>G('hero').position)||{x:(K.R.x0+K.R.x1)/2,z:(K.R.z0+K.R.z1)/2};V.s=fine?Math.max(V.min,.42):V.min;V.cx=hp.x;V.cz=hp.z;clampV();cap();drawBig();
  clearInterval(bigT);bigT=setInterval(()=>{if(!tc('walking')||tc('paused')){close();return}cap();dirty=true},250);frame()};
const close=key=>{if(!tc('mapopen'))return;B.classList.remove('mapopen');clearInterval(bigT);pts.clear();
  if(key&&wasLock&&fine){const c=G('cv');try{c&&c.requestPointerLock()}catch(_){}}setTimeout(()=>{self.MAPOPEN=false},200)};
const frame=()=>{if(!tc('mapopen'))return;if(dirty&&core)drawBig();requestAnimationFrame(frame)};
big.querySelector('.x').addEventListener('click',()=>close());
clr.addEventListener('click',e=>{e.stopPropagation();clearMark();dirty=true});
addEventListener('resize',()=>{if(tc('mapopen')){fit();clampV()}});
// drag to move, pinch or scroll to zoom, tap to drop (or clear) the marker
const pts=new Map();let moved=0,pinched=false,last=null;
const zoomAt=(f,x,y)=>{const[a,b]=toW(x,y);V.s*=f;clampV();const[c,d]=toW(x,y);V.cx+=a-c;V.cz+=b-d;clampV()};
const xy=e=>{const r=bc.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
bc.addEventListener('pointerdown',e=>{e.preventDefault();try{bc.setPointerCapture(e.pointerId)}catch(_){}pts.set(e.pointerId,xy(e));if(pts.size===1){moved=0;pinched=false}else pinched=true;last=null});
bc.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return;const p=xy(e),q=pts.get(e.pointerId);pts.set(e.pointerId,p);
  if(pts.size===1){const dx=p[0]-q[0],dy=p[1]-q[1];moved+=Math.abs(dx)+Math.abs(dy);if(moved>6){V.cx-=dx/V.s;V.cz-=dy/V.s;clampV()}}
  else if(pts.size===2){const[a,b]=[...pts.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]),m=[(a[0]+b[0])/2,(a[1]+b[1])/2];
    if(last){zoomAt(d/(last.d||d),m[0],m[1]);V.cx-=(m[0]-last.m[0])/V.s;V.cz-=(m[1]-last.m[1])/V.s;clampV()}last={d,m}}});
const up=e=>{if(!pts.has(e.pointerId))return;const p=xy(e);pts.delete(e.pointerId);last=null;
  if(!pts.size&&!pinched&&moved<=6){if(mk){const[x,y]=toS(mk.x,mk.z);if(Math.hypot(p[0]-x,p[1]-(y-20))<26){clearMark();dirty=true;return}}const[x,z]=toW(p[0],p[1]);setMark(x,z);dirty=true}};
bc.addEventListener('pointerup',up);bc.addEventListener('pointercancel',e=>{pts.delete(e.pointerId);last=null;pinched=true});
bc.addEventListener('wheel',e=>{e.preventDefault();const p=xy(e);zoomAt(Math.exp(-e.deltaY*.0015),p[0],p[1])},{passive:false});
// M opens and closes the map, Esc closes it (before the pause menu sees the key)
addEventListener('keydown',e=>{const t=e.target,typing=t&&(/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)||t.isContentEditable);if(typing||e.ctrlKey||e.metaKey||e.altKey)return;
  if(tc('mapopen')){if(e.code==='Escape'||e.code==='KeyM'){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)close(true)}}
  else if(e.code==='KeyM'&&!e.repeat&&tc('walking')&&!tc('paused')){e.preventDefault();open()}},true);
// ---- the pin over the marker, or an arrow at the screen edge pointing to it
const pinEl=D.createElement('div');pinEl.id='wpin';pinEl.hidden=true;pinEl.setAttribute('aria-hidden','true');
pinEl.innerHTML='<b></b><svg class="p" viewBox="0 0 26 34" width="26" height="34"><path d="M13 32C13 32 3 19.5 3 12a10 10 0 0 1 20 0c0 7.5-10 20-10 20z" fill="#e8262a" stroke="#111014" stroke-width="2.5" stroke-linejoin="round"/><circle cx="13" cy="12" r="3.8" fill="#fff6e0"/></svg><svg class="a" viewBox="0 0 30 30" width="30" height="30"><path d="M27 15L5 4l5 11-5 11z" fill="#e8262a" stroke="#111014" stroke-width="2.5" stroke-linejoin="round"/></svg>';
B.append(pinEl);const pinB=pinEl.querySelector('b'),pinA=pinEl.querySelector('.a');
const pop=D.createElement('div');pop.id='wpop';pop.textContent='You\'re there';B.append(pop);
let looping=false;
const loop=()=>{if(looping)return;looping=true;requestAnimationFrame(tick)};
const tick=()=>{if(!mk){looping=false;pinEl.hidden=true;return}requestAnimationFrame(tick);
  const c=G('cam'),d=dist();if(!c||!live()){pinEl.hidden=true;return}
  if(d<12&&tc('walking')){clearMark();pop.classList.remove('on');void pop.offsetWidth;pop.classList.add('on');return}
  pinEl.hidden=false;pinB.textContent=fmt(d);
  const W=innerWidth,H=innerHeight;v3.set(mk.x,mk.y,mk.z).project(c);let bx=v3.x,by=v3.y;const behind=v3.z>1;if(behind){bx=-bx;by=-by}
  const x=(bx+1)/2*W,y=(1-by)/2*H,L=34,R=W-34,T=fine?84:110,Bt=H-(fine?70:60);
  if(!behind&&x>L&&x<R&&y>T&&y<Bt){pinEl.className='';pinEl.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`}
  else{let dx=x-W/2,dy=y-H/2;if(behind&&Math.abs(dx)+Math.abs(dy)<1)dy=1;const cx=(L+R)/2,cy=(T+Bt)/2,k=Math.min((R-L)/2/Math.abs(dx||1e-6),(Bt-T)/2/Math.abs(dy||1e-6));
    pinEl.className='edge';pinEl.style.transform=`translate(${cx+dx*k}px,${cy+dy*k}px) translate(-50%,-50%)`;pinA.style.transform=`rotate(${Math.atan2(dy,dx)}rad)`}};
})();
