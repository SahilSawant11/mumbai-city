// ---- car showroom (added by blender/patch_cars.py): pick a car in the pause menu and it is parked beside you.
// Free cars come in a few colours; premium ones show as coming soon (no payments yet, the store will handle them).
// The spawned car is a plain Group from LUX.car: body plus four wheel meshes in userData.wheels, nose to +z, so the
// driving code can take it over through MD_CARS.mine(). Only you see it for now; it isn't sent to other players.
const CARSHOP=[
  {id:'vayu',k:'Vayu',line:'Low, quick sports coupe',free:true,cols:[0xc8141e,0xf2c200,0xe9e8e4,0x15161a,0x2a63b8,0xe0662a]},
  {id:'sahyadri',k:'Sahyadri',line:'Boxy go-anywhere 4x4',free:true,cols:[0x4a5a48,0xe9e8e4,0x15161a,0x8a6a42,0x7d8a94]},
  {id:'shahi',k:'Shahi',line:'Tall, quiet luxury saloon',free:false,cols:[0x1b2436,0x15161a,0xe9e8e4,0x5a1a24]},
  {id:'vayu-gold',k:'Vayu',name:'Vayu GT Kala Sona',line:'Black, with gold wheels',free:false,cols:[0x0c0c0e],v:'gold'},
  {id:'sahyadri-raat',k:'Sahyadri',name:'Sahyadri X4 Raat',line:'Night edition, all black',free:false,cols:[0x111214],v:'night'}];
const MD_CARS=(()=>{let mine=null,ob=[],pick={};
  const unsolid=()=>{for(const e of ob)for(const A of world.OB.values()){const i=A.indexOf(e);if(i>=0)A.splice(i,1)}ob=[]};
  // a box the hero can't walk through but can climb onto, like the parked cars
  const solid=(x,z,a,hx,hz,top)=>{const e=[x,z,Math.cos(a),Math.sin(a),hx,hz,top],r=Math.hypot(hx,hz)+.5;for(let i=Math.floor((x-r)/8);i<=Math.floor((x+r)/8);i++)for(let j=Math.floor((z-r)/8);j<=Math.floor((z+r)/8);j++){const k=i+','+j;let A=world.OB.get(k);if(!A)world.OB.set(k,A=[]);A.push(e)}ob.push(e)};
  const spawn=(it,col)=>{if(!world||typeof LUX==='undefined')return null;remove();const d=LUX.D[it.k],W=d.W*2+.2,Ln=d.L,H=Math.max(...d.roof.map(q=>q[1])),h=hero.position,y0=walk.yaw;
    // beside you if there is room, else in front
    let at=null;for(const[f,r]of[[1.2,3.4],[1.2,-3.4],[5.5,0],[-5,0]]){const x=h.x+Math.sin(y0)*f+Math.cos(y0)*r,z=h.z+Math.cos(y0)*f-Math.sin(y0)*r;let ok=!world.blocked(x,z);
      for(const q of[[-.5,-1],[.5,-1],[-.5,1],[.5,1]])ok=ok&&!world.blocked(x+Math.cos(y0)*q[0]*W+Math.sin(y0)*q[1]*Ln/2,z-Math.sin(y0)*q[0]*W+Math.cos(y0)*q[1]*Ln/2);if(ok){at=[x,z];break}}
    if(!at)at=[h.x+Math.cos(y0)*3.4,h.z-Math.sin(y0)*3.4];
    try{localStorage.setItem('mdCar',JSON.stringify({id:it.id,col}))}catch(_){}
    // with driving in the game, the car is parked through it, so you can get in
    const DR=window.DRIVE;if(DR&&DR.park&&it.free&&!it.v){const c=DR.park(it.k,{x:at[0],z:at[1],a:y0,col});if(c){c.shop=it.id;mine=c;return c}}
    const g=LUX.car(it.k,col,vehMat('Car'),it.v),y=Math.max(world.isLand(at[0],at[1])?hgt(at[0],at[1])+.5:-3,world.topAt(at[0],at[1]),Math.min(h.y,world.objTop(at[0],at[1])));
    g.position.set(at[0],y,at[1]);g.rotation.y=y0;g.userData.item=it.id;g.userData.color=col;g.traverse(o=>{o.frustumCulled=false});scene.add(g);mine=g;solid(at[0],at[1],y0,W/2,Ln/2,y+H*.82);return g};
  const remove=()=>{const DR=window.DRIVE;if(mine&&mine.isObject3D)scene.remove(mine);else if(mine&&DR&&DR.parked){const i=DR.parked.indexOf(mine);if(i>=0&&DR.car!==mine)DR.parked.splice(i,1)}mine=null;unsolid()};
  // the panel
  const el=document.createElement('div');el.id='cshop';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-labelledby','csh');
  el.innerHTML='<div class="cs-sheet"><header><h2 id="csh">Car showroom</h2><button type="button" class="cs-x" aria-label="Close">Close</button></header><p class="cs-sub">Pick a car and it will be parked next to you.</p><div class="cs-list"></div></div>';
  document.body.appendChild(el);const list=el.querySelector('.cs-list'),hex=c=>'#'+c.toString(16).padStart(6,'0');
  const draw=()=>{list.innerHTML='';for(const it of CARSHOP){const nm=it.name||LUX.D[it.k].name,c=pick[it.id]!=null?pick[it.id]:it.cols[0],card=document.createElement('div');card.className='cs-card'+(it.free?'':' cs-prem');
      card.innerHTML=`<div class="cs-pic">${LUX.side(it.k,c,it.v)}</div><div class="cs-info"><h3>${nm}</h3><span class="cs-tag">${it.free?'Free':'Premium'}</span><p>${it.line}</p>`+
        (it.cols.length>1?`<div class="cs-cols" role="group" aria-label="Colour">${it.cols.map(q=>`<button type="button" class="cs-dot" style="background:${hex(q)}" aria-label="Colour ${hex(q)}" aria-pressed="${q===c}" data-c="${q}"></button>`).join('')}</div>`:'')+
        (it.free?`<button type="button" class="cs-get">${mine&&(mine.shop||mine.userData&&mine.userData.item)===it.id?'Park it again':'Get it'}</button>`:'<button type="button" class="cs-get" disabled>Coming soon</button>')+'</div>';
      card.querySelectorAll('.cs-dot').forEach(b=>b.addEventListener('click',()=>{pick[it.id]=+b.dataset.c;draw()}));
      const g=card.querySelector('.cs-get');if(it.free)g.addEventListener('click',()=>{close();pause(false);spawn(it,c)});list.appendChild(card)}};
  const open=()=>{draw();el.classList.add('on');el.querySelector('.cs-x').focus()},close=()=>el.classList.remove('on');
  el.querySelector('.cs-x').addEventListener('click',()=>{close();$('#resume').focus()});el.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();close()}});
  const b=$('#carsBtn');if(b)b.addEventListener('click',open);
  const st=document.createElement('style');st.textContent=`#cshop{display:none;position:fixed;inset:0;z-index:30;background:rgba(10,8,16,.55);align-items:center;justify-content:center;padding:max(12px,env(safe-area-inset-top)) 12px 12px}
#cshop.on{display:flex}#cshop .cs-sheet{background:var(--paper,#fff6e0);color:var(--ink,#111014);border:3px solid var(--ink,#111014);box-shadow:6px 6px 0 var(--ink,#111014);border-radius:6px;width:min(720px,100%);max-height:100%;overflow:auto;padding:16px 18px 18px}
#cshop header{display:flex;align-items:center;justify-content:space-between;gap:12px}#cshop h2{margin:0;font:600 30px/1 var(--fh,inherit);text-transform:uppercase;letter-spacing:.03em}#cshop .cs-sub{margin:6px 0 12px;font-size:15px}
#cshop .cs-x,#cshop .cs-get{font:600 18px/1 var(--fh,inherit);text-transform:uppercase;letter-spacing:.04em;background:#ffd21f;color:var(--ink,#111014);border:3px solid var(--ink,#111014);box-shadow:3px 3px 0 var(--ink,#111014);border-radius:4px;padding:9px 14px;cursor:pointer}
#cshop .cs-x{background:var(--paper,#fff)}#cshop .cs-get:disabled{background:#d9d2c0;color:#5c574d;box-shadow:none;cursor:default}
#cshop .cs-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}#cshop .cs-card{display:flex;flex-direction:column;border:3px solid var(--ink,#111014);border-radius:5px;background:#fff;padding:10px}
#cshop .cs-prem{background:repeating-linear-gradient(135deg,#fff 0 8px,#fbf3dc 8px 16px)}#cshop .cs-pic svg{width:100%;height:auto;display:block}#cshop .cs-info{display:grid;grid-template-columns:1fr auto;gap:4px 8px;align-items:center}
#cshop h3{margin:6px 0 0;font:600 22px/1.05 var(--fh,inherit);text-transform:uppercase}#cshop .cs-tag{font:700 13px/1 Nunito,system-ui,sans-serif;padding:4px 7px;border:2px solid var(--ink,#111014);border-radius:3px;background:#ffd21f;margin-top:6px}
#cshop .cs-prem .cs-tag{background:var(--ink,#111014);color:#ffd21f}#cshop p{grid-column:1/-1;margin:0;font-size:14px}#cshop .cs-cols{grid-column:1/-1;display:flex;gap:8px;margin:6px 0 2px}
#cshop .cs-dot{width:28px;height:28px;border-radius:50%;border:3px solid var(--ink,#111014);padding:0;cursor:pointer}#cshop .cs-dot[aria-pressed=true]{box-shadow:0 0 0 3px #ffd21f,0 0 0 5px var(--ink,#111014)}#cshop .cs-get{grid-column:1/-1;margin-top:8px}
@media(max-width:520px){#cshop .cs-list{grid-template-columns:1fr}#cshop h2{font-size:24px}}`;document.head.appendChild(st);
  // when the game has the store (blender/real_store.js), the cars go on its Cars tab instead and this panel's button goes:
  // a free car in each of its first colours, tap to have it parked by you; a premium one parks by you while you try it
  const pics={};let tries=0;const reg=()=>{const S=self.STORE;if(!S||!S.add||typeof S.open!=='function'||typeof LUX==='undefined'){if(S&&++tries<30)setTimeout(reg,1000);return}const btn=$('#carsBtn');if(btn)btn.remove();
    const card=(it,c)=>{const key=it.id+':'+c.toString(16);S.add({cat:'cars',id:key,name:it.name||LUX.D[it.k].name,label:it.line,premium:!it.free,colors:[hex(c)],
      draw:(g,w,h)=>{let im=pics[key];const go=()=>{const r=Math.min(w/im.width,h/im.height)*.96;g.drawImage(im,(w-im.width*r)/2,(h-im.height*r)/2,im.width*r,im.height*r)};
        if(!im){im=pics[key]=new Image();im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(LUX.side(it.k,c,it.v))}if(im.complete&&im.width)go();else im.addEventListener('load',go,{once:true})}});return key};
    const by={};for(const it of CARSHOP)for(const c of it.free?it.cols.slice(0,3):it.cols.slice(0,1))by[card(it,c)]=[it,c];
    S.on('cars',(id,trying)=>{const q=by[id];if(!q){if(mine&&mine.userData&&mine.userData.preview)remove();return}const[it,c]=q;
      if(trying&&!it.free){const g=spawn({...it,free:false,v:it.v||'',k:it.k},c);if(g&&g.userData)g.userData.preview=true;return}
      if(!(mine&&(mine.shop||mine.userData&&mine.userData.item)===it.id&&(mine.col===c||mine.userData&&mine.userData.color===c)))spawn(it,c)})};
  setTimeout(reg,0);
  return{catalog:CARSHOP,spawn,remove,mine:()=>mine,open,close,find:id=>CARSHOP.find(q=>q.id===id)}})();
window.MD_CARS=MD_CARS;
