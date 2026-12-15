import re
p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
# true carriageway widths: side-by-side ways are separate directions with a median
R("  const paint=(bx,bz,bW,bH,TW)=>{","""  {const RW0=[['tertiary',7,6],['secondary',10,7],['primary',14,10.5],['trunk',18,10.5],['motorway',22,11]],H=new Map(),key=(x,z)=>Math.floor(x/30)+','+Math.floor(z/30);
   const smp=(l,f)=>along(l,10,(x,z,dx,dz)=>f(x,z,dx,dz));
   RW0.forEach(([k,w])=>(C.roads[k]||[]).forEach(l=>{l.w=w;l.one=false;smp(l,(x,z,dx,dz)=>{const q=key(x,z);let A=H.get(q);if(!A)H.set(q,A=[]);A.push([x,z,dx,dz,l])})}));
   RW0.forEach(([k,w,w1])=>(C.roads[k]||[]).forEach(l=>{const g=[];let n=0;smp(l,(x,z,dx,dz)=>{n++;let b=1e9;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(const[X,Z,DX,DZ,m]of H.get(key(x+i*30,z+j*30))||[]){if(m===l||Math.abs(dx*DX+dz*DZ)<.94)continue;const ex=X-x,ez=Z-z,al=Math.abs(ex*dx+ez*dz),lt=Math.abs(ex*dz-ez*dx);if(al<7&&lt>3&&lt<b)b=lt}if(b<w+9)g.push(b)});
     if(n&&g.length/n>.5){g.sort((a,b)=>a-b);l.one=true;l.w=Math.max(5.5,Math.min(w1,g[Math.floor(g.length*.3)]-1.6))}}))}
  const paint=(bx,bz,bW,bH,TW)=>{""")
R("(C.roads[k]||[]).forEach(l=>{path(l);g.stroke()})});","(C.roads[k]||[]).forEach(l=>{g.lineWidth=Math.max(1,(l.w||w)*sx);path(l);g.stroke()})});")
s,n=re.subn(r"\(\[k,w(,kd)?\]\)=>\(C\.roads\[k\]\|\|\[\]\)\.forEach\(l=>(?!\{l\.w=w)",lambda m:"([k%s])=>(C.roads[k]||[]).forEach((l,_i,_a,w=l.w)=>"%(',,kd' if m.group(1) else ''),s); print('width sites',n)
R("addRib(rd,l,w,.555+kd*.014+j,kd)","addRib(rd,l,w,.555+kd*.014+j,l.one?6:kd)")
# asphalt and markings
a=s.index("  else if(k>4.5){float st=");b=s.index("    pool=pow(max(0.,cos(u/35.",a)
s=s[:a]+"""  else if(k>4.5&&k<5.5){float st=step(fract(v*w*.5/1.1),.5),wr=smoothstep(.15,.5,vn(vW.xz*2.4));c=mix(vec3(.25,.245,.265),vec3(.84,.82,.78),st*(.6+.4*wr));}
  else{float nr=1.-smoothstep(25.,90.,length(vW-cameraPosition));c=vec3(.255,.25,.268)*(.93+.14*vn(vW.xz*.13))*(1.+.13*nr*(vn(vW.xz*7.)-.5));
    c*=1.-.28*nr*smoothstep(.006,.001,abs(vn(vW.xz*.8+3.*vn(vW.xz*.5))-.5))*step(.62,vn(vW.xz*.11));
    if(k<6.5){float ax=abs(v)*w*.5,one=step(5.5,k),nl=mix(2.*max(1.,floor(w/6.8+.5)),max(1.,floor(w/3.3+.5)),one),lw=w/nl,q=(v*.5+.5)*nl,dl=abs(q-floor(q+.5))*lw,inr=step(.5,q)*step(q,nl-.5),fa=1.-smoothstep(.12,.5,fwidth(v*w*.5)),dash=step(fract(u/9.),.42);
      c*=1.-.11*smoothstep(.42,.12,abs(abs(fract(q)-.5)*lw-.85));
      float cen=(1.-one)*step(ax,lw*.5),mk=max(inr*step(dl,.065)*dash*(1.-cen),(1.-one)*(w>9.?step(abs(ax-.13),.05):step(ax,.065)*dash));
      mk=max(mk,step(abs(ax-(w*.5-.38)),.06)*.8);c=mix(c,vec3(.80,.78,.72),mk*fa*(.65+.35*vn(vW.xz*3.)));}
"""+s[b:]
# plain asphalt over junctions hides crossing lane lines
R("  const crossings=[];nodes.forEach(N=>{if(N.a.length<3)return;const mw=Math.max(...N.a.map(a=>a[2]));","  const crossings=[];nodes.forEach(N=>{if(N.a.length<3)return;const mw=Math.max(...N.a.map(a=>a[2]));\n    if(isLand(N.x,N.z)){const r=mw/2+1.2,y=hgt(N.x,N.z)+.638,v0=zb.v;zb.p.push(N.x,y,N.z);zb.a.push(0,0,9,7);for(let i=0;i<14;i++){const t=i/14*6.2832;zb.p.push(N.x+Math.cos(t)*r,hgt(N.x+Math.cos(t)*r,N.z+Math.sin(t)*r)+.638,N.z+Math.sin(t)*r);zb.a.push(0,0,9,7);zb.i.push(v0,v0+1+i,v0+1+(i+1)%14)}zb.v+=15}")
# promenade: only the strip between the sea wall and the nearest kerb
R("            if(k>10){const x1=x+s*dz*(k-1),z1=z-s*dx*(k-1),x2=x+s*dz*8,z2=z-s*dx*8,","            let kin=k-2;while(kin>1&&!onRoad(x+s*dz*kin,z-s*dx*kin,.5))kin--;kin++;\n            if(k-1-kin>3){const x1=x+s*dz*(k-1),z1=z-s*dx*(k-1),x2=x+s*dz*kin,z2=z-s*dx*kin,")
R("dx,dz,(k-9)/2);for(let q=0","dx,dz,(k-1-kin)/2);for(let q=0")
# street lamps on real poles at the kerb
a=s.index("  const st=[];['primary','trunk'");b=s.index("\n",s.index("mkPts(st,()=>sod",a))
s=s[:a]+"""  {const st=[],LP=[];let sd=1;['primary','trunk','secondary','motorway'].forEach(k=>(C.roads[k]||[]).forEach(l=>along(l,32,(x,z,dx,dz)=>{sd=-sd;const ld=isLand(x,z);for(const s of[sd,-sd]){const of=l.w/2+.8,px=x+s*dz*of,pz=z-s*dx*of;if(ld&&(!isLand(px,pz)||inB(px,pz)||onRoad(px,pz,.3)))continue;
     const y=ld?hgt(px,pz)+.5:17,a=Math.atan2(-s*dz,s*dx);LP.push({x:px,y,z:pz,a,c:0xffffff,s:1});st.push(px+Math.sin(a)*1.9,y+7.75,pz+Math.cos(a)*1.9);break}})));
   const P=[],Nn=[],Cc=[],ad=(g,x,y,z,rx=0)=>{g=g.toNonIndexed();g.rotateX(rx);g.translate(x,y,z);P.push(...g.attributes.position.array);Nn.push(...g.attributes.normal.array);for(let i=0;i<g.attributes.position.count;i++)Cc.push(.23,.25,.29)};
   ad(new THREE.CylinderGeometry(.07,.12,7.8,7),0,3.9,0);ad(new THREE.CylinderGeometry(.2,.24,.7,8),0,.35,0);ad(new THREE.CylinderGeometry(.045,.06,2,6),0,7.85,.95,Math.PI/2);ad(new THREE.BoxGeometry(.28,.13,.6),0,7.86,1.9);
   const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(Nn,3));g.setAttribute('color',new THREE.Float32BufferAttribute(Cc,3));stream(g,LP,330,500);
   mkPts(st,()=>sod,ptsMat(3.2,0,.9))}"""+s[b:]
# traffic keeps to its own side; paired carriageways run one way
R("cars.push({c,ty,s:rnd()*c.len,dir:rnd()<.5?1:-1,","cars.push({c,ty,s:rnd()*c.len,off:c.l.one?(rnd()<.5?-1:1)*c.l.w/4:c.l.w/4,dir:c.l.one||rnd()<.5?1:-1,")
R("+dz*3,z=az+(bz-az)*t-dx*3,","+dz*k.off,z=az+(bz-az)*t-dx*k.off,")
# pedestrians never step onto any carriageway
R("if(inB(x,z)||!isLand(x,z))a.bad+=1;","if(inB(x,z)||!isLand(x,z)||onRoad(x,z,.1))a.bad=9;else if(!(a.tn>0)&&(onRoad(ax,az,.25)||inB(ax,az))){a.dir*=-1;a.tn=1.5}a.tn=(a.tn||0)-dt;")
# flight: stronger climb, higher ceiling, E/Q as well, controls always on screen
R("const up=(k.Space?1:0)-(k.KeyC?1:0);","const up=(k.Space||walk.fly&&k.KeyE?1:0)-(k.KeyC||k.KeyQ?1:0);")
R("dv.y+=up*(run?34:17);","dv.y+=up*(run?62:28);"); R("if(p.y>520&&dv.y>0)dv.y=0;","if(p.y>1200&&dv.y>0)dv.y=0;")
R("hintEl.style.opacity=1;clearTimeout(hintT);hintT=setTimeout(()=>{hintEl.style.opacity=0},14000);","showKeys();")
R("hintEl.style.transition='opacity .8s';let hintT=0;","""let altEl=null;
const showKeys=()=>{const K=walk.fly?[['Space','Fly higher'],['C','Fly lower'],['W','Forward, where you look'],['A D','Turn'],['Shift','Go fast'],['F','Stop flying']]:[['F','Fly'],['W A S D','Move'],['Shift','Sprint'],['Space','Jump, twice to fly'],['E','Swing'],['Esc','Exit']];
  hintEl.textContent='';altEl=document.createElement('p');altEl.className='alt';altEl.hidden=!walk.fly;hintEl.append(altEl);const d=document.createElement('dl');K.forEach(([a,b])=>{const t=document.createElement('dt'),e=document.createElement('dd');t.textContent=a;e.textContent=b;d.append(t,e)});hintEl.append(d)};""")
R("  $('#swing').textContent=on?'Land':'Fly'};","  $('#swing').textContent=on?'Land':'Fly';$('#jump').textContent=on?'Up':'Jump';showKeys()};")
R("trails(dt);wind(v.length());","trails(dt);wind(v.length());if(altEl&&walk.fly){const t=Math.max(0,Math.round(p.y))+' m high, '+Math.round(v.length()*3.6)+' km/h';if(altEl.textContent!==t)altEl.textContent=t}")
i=s.index('<div id="hint" class="glass">');j=s.index('</div>',i); s=s[:i]+'<div id="hint" class="glass">'+s[j:]
R(".walking #hint{display:block}","#hint dl{display:grid;grid-template-columns:auto 1fr;gap:5px 12px;margin:0;align-items:center}#hint dt{font-weight:700;background:rgba(255,255,255,.16);border-radius:6px;padding:1px 8px;text-align:center}#hint dd{margin:0}#hint .alt{margin:0 0 8px;font-size:17px;font-weight:700;font-variant-numeric:tabular-nums}@media(pointer:coarse){#hint dl{display:none}}\n.walking #hint{display:block}")
open(p,'w').write(s)
