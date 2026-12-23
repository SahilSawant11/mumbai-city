// ---- luxury-style cars, made in code (added by blender/patch_cars.py). Our own designs and names, no real makes, badges or logos.
// Each car is a lofted lower body, a glasshouse on top, lamps, trim and wheels. One small palette picture gives paint, glass, chrome,
// rubber and lamps, so the cars use the same paint-and-glass shader (vehMat) as the downloaded ones and take the traffic's colours.
// LUX.geo(k,far)  one geometry for traffic and parked cars (wheels merged in), nose towards +z, ground at y=0
// LUX.car(k,col)  a Group for the car shop and for driving: body plus four separate wheel meshes (userData.wheels, wheel spin about x)
const LUX=(()=>{
  // palette: colour, roughness, glass, paint
  const PAL=[[.74,.74,.74,.16,0,1],[.035,.04,.05,.04,1,0],[.82,.82,.84,.08,0,0],[.045,.045,.05,.65,0,0],[.03,.03,.03,.92,0,0],[.96,.95,.90,.04,0,0],[.72,.04,.03,.18,0,0],
    [.92,.48,.06,.2,0,0],[.02,.02,.025,.30,0,0],[.06,.06,.07,.14,0,0],[.55,.56,.58,.30,0,0],[.80,.66,.30,.12,0,0],
    // the cabin (Blender models only): leather, soft dash, gauge faces, cloth
    [.16,.085,.05,.55,0,0],[.028,.028,.032,.85,0,0],[.80,.92,1.0,.30,0,0],[.20,.19,.18,.95,0,0]];
  const C={paint:0,glass:1,chrome:2,trim:3,tyre:4,lamp:5,tail:6,amber:7,grille:8,gloss:9,rim:10,gold:11},N=16;
  const uvOf=c=>(c+.5)/N;
  // editions: gold wheels and trim, or everything bright blacked out
  const VAR={gold:{[C.rim]:[.80,.62,.24,.10,0,0],[C.chrome]:[.85,.66,.28,.08,0,0]},night:{[C.rim]:[.07,.07,.08,.25,0,0],[C.chrome]:[.05,.05,.06,.20,0,0],[C.lamp]:[.70,.72,.75,.04,0,0]}};
  const tex={};const textures=(v='')=>{if(tex[v])return tex[v];const d=new Uint8Array(N*4),m=new Uint8Array(N*4);PAL.map((p,i)=>VAR[v]&&VAR[v][i]||p).forEach((p,i)=>{d.set([p[0]*255,p[1]*255,p[2]*255,255],i*4);m.set([p[3]*255,p[4]*255,p[5]*255,255],i*4)});
    return tex[v]=[d,m].map(a=>{const t=new THREE.DataTexture(a,N,1,THREE.RGBAFormat);t.magFilter=t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.needsUpdate=true;return t})};
  // smooth curve through [t,value] keys
  const crv=K=>t=>{if(t<=K[0][0])return K[0][1];for(let i=1;i<K.length;i++)if(t<=K[i][0]){const a=K[i-1],b=K[i],f=(t-a[0])/(b[0]-a[0]),s=f*f*(3-2*f);return a[1]+(b[1]-a[1])*s}return K[K.length-1][1]};
  const se=(c,n)=>Math.sign(c)*Math.pow(Math.abs(c),2/n);
  // the designs. z runs rear (-L/2) to nose (+L/2); t is 0 at the tail, 1 at the nose
  const D={
   Vayu:{name:'X1',L:4.52,W:.94,n:3.6,pn:4,sill:.24,R:.335,tw:.80,ax:[1.24,-1.28],
     belt:[[0,.70],[.06,.86],[.22,.90],[.40,.86],[.62,.82],[.80,.70],[.94,.62],[1,.52]],bot:[[0,.36],[.05,.26],[.94,.26],[1,.30]],
     wid:[[0,.86],[.18,.95],[.32,.95],[.52,.90],[.72,.91],[.86,.92],[1,.84]],
     cab:[.07,.67],roof:[[.07,.90],[.18,1.05],[.34,1.20],[.47,1.29],[.52,1.28],[.67,.80]],taper:.72,rc:.12,ws:.525,rg:.30,pil:[],rearSide:'paint',
     lamps:[['f',.60,.62,.12,.085,C.lamp,.05,'lens'],['f',-.60,.62,.12,.085,C.lamp,.05,'lens'],['r',.58,.80,.24,.05,C.tail,.02],['r',-.58,.80,.24,.05,C.tail,.02],['f',0,.40,.44,.07,C.grille,.03],['r',0,.42,.30,.06,C.grille,.03]],
     extra:'wing'},
   Shahi:{name:'X2',L:5.60,W:.99,n:6.5,pn:9,sill:.30,R:.40,tw:.84,ax:[1.78,-1.58],
     belt:[[0,.98],[.08,1.03],[.30,1.06],[.62,1.06],[.85,1.04],[1,1.00]],bot:[[0,.42],[.04,.32],[.96,.32],[1,.42]],
     wid:[[0,.95],[.2,.99],[.8,.99],[1,.97]],
     cab:[.14,.60],roof:[[.14,1.06],[.20,1.44],[.26,1.58],[.50,1.60],[.55,1.56],[.60,1.06]],taper:.88,rc:.10,ws:.535,rg:.215,pil:[[.40,.012]],rearSide:'paint',roofCol:C.gloss,pilCol:C.gloss,
     lamps:[['f',0,.78,.30,.23,C.chrome,.07,'box'],['f',0,.78,.25,.19,C.grille,.075,'box'],['f',.70,.90,.20,.055,C.lamp,.03,'box'],['f',-.70,.90,.20,.055,C.lamp,.03,'box'],
       ['r',.80,.86,.09,.16,C.tail,.03,'box'],['r',-.80,.86,.09,.16,C.tail,.03,'box'],['f',0,.40,.86,.04,C.chrome,.03,'box'],['r',0,.45,.80,.03,C.chrome,.03,'box']],
     extra:'chromebelt'},
   Sahyadri:{name:'X3',L:4.62,W:.97,n:16,pn:16,sill:.50,R:.42,tw:.86,ax:[1.44,-1.40],
     belt:[[0,1.22],[.5,1.22],[.78,1.20],[1,1.16]],bot:[[0,.56],[.04,.50],[.96,.50],[1,.58]],
     wid:[[0,.96],[1,.96]],
     cab:[.02,.74],roof:[[.02,1.22],[.035,1.92],[.66,1.95],[.70,1.86],[.74,1.22]],taper:.95,rc:.05,ws:.672,rg:.03,pil:[[.45,.012],[.20,.014]],rearSide:'glass',
     lamps:[['f',.66,.98,.12,.12,C.lamp,.05,'round'],['f',-.66,.98,.12,.12,C.lamp,.05,'round'],['f',0,.98,.44,.17,C.grille,.03,'box'],
       ['r',.80,1.00,.07,.16,C.tail,.03,'box'],['r',-.80,1.00,.07,.16,C.tail,.03,'box'],['f',0,.58,.98,.11,C.trim,.10,'box'],['r',0,.62,.98,.10,C.trim,.10,'box']],
     extra:'offroad'}};
  // one geometry from many pieces, each with its own palette cell
  const parts=()=>{const P=[],Nn=[],U=[];return{P,Nn,U,
    add(g,c,mat){g=g.index?g.toNonIndexed():g;if(mat)g.applyMatrix4(mat);if(!g.attributes.normal)g.computeVertexNormals();if(c===undefined)c=null;const p=g.attributes.position.array,n=g.attributes.normal.array;for(let i=0;i<p.length;i+=3){P.push(p[i],p[i+1],p[i+2]);Nn.push(n[i],n[i+1],n[i+2]);U.push(typeof c==='function'||c===null?0:uvOf(c),.5)}
      if(c===null){const u=g.attributes.uv.array,k=U.length-u.length;for(let i=0;i<u.length;i++)U[k+i]=u[i]}
      if(typeof c==='function'){const k=U.length/2-p.length/3;for(let i=0;i<p.length;i+=9){const cx=(p[i]+p[i+3]+p[i+6])/3,cy=(p[i+1]+p[i+4]+p[i+7])/3,cz=(p[i+2]+p[i+5]+p[i+8])/3,nx=n[i]+n[i+3]+n[i+6],ny=n[i+1]+n[i+4]+n[i+7],nz=n[i+2]+n[i+5]+n[i+8],l=Math.hypot(nx,ny,nz)||1,u=uvOf(c(cx,cy,cz,nx/l,ny/l,nz/l));for(let j=0;j<3;j++)U[(k+i/3+j)*2]=u}}},
    geo(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(Nn,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.computeBoundingSphere();g.computeBoundingBox();return g}}};
  // a loft: rings of points along z, joined into a smooth surface; cell(i,j,y) picks each quad's palette cell, so edges follow the grid
  const loft=(rings,cell)=>{const nr=rings.length,na=rings[0].length,pos=[],idx=[];rings.forEach(r=>r.forEach(p=>pos.push(p[0],p[1],p[2])));
    for(let i=0;i<nr-1;i++)for(let j=0;j<na-1;j++){const a=i*na+j,b=a+1,c=a+na,d=c+1;idx.push(a,c,b,b,c,d)}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();
    const P=g.attributes.position.array,Nn=g.attributes.normal.array,o=new THREE.BufferGeometry(),op=[],on=[],ou=[];
    for(let i=0;i<nr-1;i++)for(let j=0;j<na-1;j++){const q=[i*na+j,i*na+j+1,(i+1)*na+j,(i+1)*na+j+1],y=(P[q[0]*3+1]+P[q[1]*3+1]+P[q[2]*3+1]+P[q[3]*3+1])/4,u=uvOf(cell(i,j,y));
      for(const v of[q[0],q[2],q[1],q[1],q[2],q[3]]){op.push(P[v*3],P[v*3+1],P[v*3+2]);on.push(Nn[v*3],Nn[v*3+1],Nn[v*3+2]);ou.push(u,.5)}}
    o.setAttribute('position',new THREE.Float32BufferAttribute(op,3));o.setAttribute('normal',new THREE.Float32BufferAttribute(on,3));o.setAttribute('uv',new THREE.Float32BufferAttribute(ou,2));return o};
  const shape=k=>{const d=D[k],L=d.L,belt=crv(d.belt),bot=crv(d.bot),wid=crv(d.wid),z=t=>(t-.5)*L;
    // plan rounding at both ends
    const pw=t=>{const e=Math.abs(2*t-1);return Math.pow(Math.max(0,1-Math.pow(e,d.pn*2)),1/(d.pn*2))};
    // the bottom rises over the wheels
    const arch=(t,yb)=>{let y=yb;for(const a of d.ax){const dz=z(t)-a,r=d.R+.07;if(Math.abs(dz)<r)y=Math.max(y,d.R+Math.sqrt(r*r-dz*dz)*.92)}return Math.min(y,belt(t)-.08)};
    return{d,L,belt,bot,wid,z,pw,arch}};
  const build=(k,far)=>{const S=shape(k),{d,L,belt,bot,wid,z,pw,arch}=S,B=parts(),NZ=far?14:48,NA=far?10:32,yl=d.sill+(k==='Shahi'?.03:.06);
    // lower body: superellipse sections
    const sec=(t,W,yb,yt,n,na)=>{const r=[],yc=(yb+yt)/2,H=(yt-yb)/2;for(let j=0;j<=na;j++){const th=-Math.PI/2+j/na*Math.PI*2;r.push([W*se(Math.cos(th),n),yc+H*se(Math.sin(th),n),z(t)])}return r};
    const rings=[];for(let i=0;i<=NZ;i++){const t=i/NZ,w=Math.max(.001,d.W*wid(t)*pw(t)),yt=belt(t),yb=arch(t,bot(t));rings.push(sec(t,w,yb,yt,d.n,NA))}
    const bodyMat=(x,y,zz,nx,ny,nz)=>y<yl+.02&&ny<.3?C.trim:C.paint;
    B.add(loft(rings,(i,j,y)=>y<yl?C.trim:C.paint),null);
    // glasshouse: an explicit section (side, rounded corner, roof), so windows, pillars and roof have straight edges
    const roof=crv(d.roof),[c0,c1]=d.cab,cr=[],NC=far?6:32,NS=far?2:6,NK=far?1:4,NR=far?2:6,rc=d.rc||.08;
    for(let i=0;i<=NC;i++){const t=c0+(c1-c0)*i/NC,yb=belt(t)-.01,yt=Math.max(yb+.004,roof(t)),wb=d.W*wid(t)*pw(t)*.965,wt=wb*d.taper,h=yt-yb,k2=Math.min(rc,h*.45),r=[];
      const side=[];for(let j=0;j<=NS;j++){const f=j/NS,yy=yb+(h-k2)*f;side.push([-(wb+(wt-wb)*(yy-yb)/(h||1)),yy])}
      for(let j=1;j<=NK;j++){const a=j/NK*Math.PI/2;side.push([-(wt-k2)-k2*Math.cos(a),yt-k2+k2*Math.sin(a)])}
      for(let j=1;j<=NR;j++){const x=-(wt-k2)+(wt-k2)*j/NR;side.push([x,yt])}
      const full=side.concat(side.slice(0,-1).reverse().map(p=>[-p[0],p[1]]));cr.push(full.map(p=>[p[0],p[1],z(t)]))}
    const NA2=cr[0].length-1,tOf=i=>c0+(c1-c0)*i/NC,ws=d.ws,rg=d.rg;
    B.add(loft(cr,(i,j)=>{const t=(tOf(i)+tOf(i+1))/2,jj=j<NA2/2?j:NA2-1-j,zone=t>ws?'w':t<rg?'r':'m';
      if(jj<NS){if(jj===0&&!far)return C.paint;if(zone==='r'&&d.rearSide==='paint')return C.paint;if(!far)for(const[pc,pw2]of d.pil)if(Math.abs(t-pc)<pw2)return d.pilCol!=null?d.pilCol:C.paint;return C.glass}
      if(jj<NS+NK)return far?C.glass:C.paint;
      return zone==='m'?(d.roofCol!=null?d.roofCol:C.paint):C.glass}),null);
    if(far){wheels(B,S,true);return B.geo()}
    // front and rear surface: how far the body reaches at (x,y)
    const reach=(x,y,end)=>{for(let i=0;i<=200;i++){const t=end==='f'?1-i/200*.3:i/200*.3,w=d.W*wid(t)*pw(t),yt=belt(t),yb=arch(t,bot(t)),yc=(yb+yt)/2,H=(yt-yb)/2;if(Math.pow(Math.abs(x/w),d.n)+Math.pow(Math.abs((y-yc)/H),d.n)<=1)return z(t)}return z(end==='f'?.7:.3)};
    if(k==='Vayu')for(let i=-7;i<=7;i++){const x=i*.065,zz=reach(x,.80,'r');B.add(new THREE.BoxGeometry(.068,.035,.04),C.tail,new THREE.Matrix4().makeTranslation(x,.80,zz+.005))}
    for(const[e,x,y,rx,ry,c,dep,sh]of d.lamps){const zz=reach(x,y,e),s=e==='f'?1:-1;let g;
      if(sh==='box'){g=new THREE.BoxGeometry(rx*2,ry*2,dep*2)}else if(sh==='lens'){g=new THREE.SphereGeometry(1,20,12).scale(rx,ry,dep*3)}else{g=new THREE.CylinderGeometry(1,1,dep*2,sh==='round'?20:16).rotateX(Math.PI/2).scale(rx,ry,1)}
      // lamps lean back with the hood on the sports car
      const m=new THREE.Matrix4().makeTranslation(x,y,zz-s*dep*(sh==='lens'?1.6:.35));B.add(g,c,m)}
    // mirrors
    {const t=d.cab[1]-.03,yb=belt(t);for(const s of[-1,1]){const g=new THREE.BoxGeometry(.16,.09,.12);B.add(g,k==='Shahi'?C.chrome:C.paint,new THREE.Matrix4().makeTranslation(s*(d.W*wid(t)+.06),yb+.12,z(t)-.05))}}
    // door handles and a line for the doors
    if(k!=='Vayu')for(const s of[-1,1])for(const t of k==='Shahi'?[.38,.55]:[.30,.55]){const zz=z(t),w=d.W*wid(t)*pw(t);B.add(new THREE.BoxGeometry(.02,.03,.18),C.chrome,new THREE.Matrix4().makeTranslation(s*(w+.005),belt(t)-.12,zz))}
    if(d.extra==='wing'){const t=.035,yy=belt(.06)+.03;B.add(new THREE.BoxGeometry(1.12,.025,.20),C.trim,new THREE.Matrix4().makeTranslation(0,yy+.06,z(.05)));for(const s of[-1,1])B.add(new THREE.BoxGeometry(.03,.07,.08),C.trim,new THREE.Matrix4().makeTranslation(s*.45,yy+.02,z(.06)));
      // side intakes ahead of the rear wheels
      for(const s of[-1,1])B.add(new THREE.BoxGeometry(.02,.10,.36),C.grille,new THREE.Matrix4().makeTranslation(s*(d.W*wid(.34)+.002),.62,z(.34)));
      for(const s of[-1,1])B.add(new THREE.CylinderGeometry(.045,.045,.12,12).rotateX(Math.PI/2),C.chrome,new THREE.Matrix4().makeTranslation(s*.38,.30,z(0)+.02))}
    if(d.extra==='chromebelt'){for(const s of[-1,1]){const g=[];for(let i=0;i<=40;i++){const t=.06+i/40*.88;g.push([s*(d.W*wid(t)*pw(t)+.004),belt(t)-.02,z(t)])}for(let i=0;i<40;i++){const a=g[i],b=g[i+1],l=Math.hypot(b[2]-a[2],b[1]-a[1]);const m=new THREE.Matrix4().makeTranslation((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2).multiply(new THREE.Matrix4().makeRotationX(-Math.atan2(b[1]-a[1],b[2]-a[2])));B.add(new THREE.BoxGeometry(.012,.025,l+.01),C.chrome,m)}}
      // a stand-up ornament block on the bonnet, plain (no figure), and a lower air dam
      B.add(new THREE.BoxGeometry(.05,.06,.05),C.chrome,new THREE.Matrix4().makeTranslation(0,belt(.97)+.03,z(.965)));
      for(const s of[-1,1])B.add(new THREE.CylinderGeometry(.04,.04,.1,12).rotateX(Math.PI/2),C.chrome,new THREE.Matrix4().makeTranslation(s*.55,.40,z(0)+.03))}
    if(d.extra==='offroad'){
      // spare wheel on the tail door, rails on the roof, black arch flares, a step
      const zr=z(0)-.13;B.add(new THREE.CylinderGeometry(.38,.38,.24,22).rotateX(Math.PI/2),C.tyre,new THREE.Matrix4().makeTranslation(.12,1.08,zr));B.add(new THREE.CylinderGeometry(.33,.33,.25,22).rotateX(Math.PI/2),C.paint,new THREE.Matrix4().makeTranslation(.12,1.08,zr-.006));
      for(const s of[-1,1]){B.add(new THREE.BoxGeometry(.05,.05,2.5),C.trim,new THREE.Matrix4().makeTranslation(s*.66,1.99,z(.40)));for(const t of[.1,.4,.66])B.add(new THREE.BoxGeometry(.05,.06,.05),C.trim,new THREE.Matrix4().makeTranslation(s*.66,1.96,z(t)))}
      for(const s of[-1,1])B.add(new THREE.BoxGeometry(.14,.04,1.5),C.trim,new THREE.Matrix4().makeTranslation(s*(d.W+.02),.44,(d.ax[0]+d.ax[1])/2));
      // a lamp bar on the roof's front edge
      B.add(new THREE.BoxGeometry(1.0,.07,.07),C.trim,new THREE.Matrix4().makeTranslation(0,1.99,z(.69)));for(let i=0;i<5;i++)B.add(new THREE.BoxGeometry(.13,.045,.02),C.lamp,new THREE.Matrix4().makeTranslation(-.4+i*.2,1.99,z(.69)+.04))}
    wheels(B,S,false);return B.geo()};
  // wheels: rubber, a bright rim with spokes, a dark hub
  const wheelGeo=(k,far)=>{const d=D[k],B=parts(),R=d.R,w=k==='Sahyadri'?.30:.26,seg=far?10:24;
    B.add(new THREE.CylinderGeometry(R,R,w,seg).rotateZ(Math.PI/2),C.tyre);
    if(!far){const ri=R*(k==='Sahyadri'?.58:.70);B.add(new THREE.CylinderGeometry(ri,ri,w+.012,seg).rotateZ(Math.PI/2),C.grille);
      const ns=k==='Vayu'?5:k==='Shahi'?7:6;for(const s of[-1,1]){B.add(new THREE.CylinderGeometry(ri*.98,ri*.98,.01,seg,1,true).rotateZ(Math.PI/2),C.rim,new THREE.Matrix4().makeTranslation(s*(w/2+.007),0,0));
        for(let i=0;i<ns;i++){const a=i/ns*Math.PI*2;B.add(new THREE.BoxGeometry(.012,ri*.95,k==='Shahi'?.05:.07),k==='Shahi'?C.chrome:C.rim,new THREE.Matrix4().makeTranslation(s*(w/2+.008),0,0).multiply(new THREE.Matrix4().makeRotationX(a)).multiply(new THREE.Matrix4().makeTranslation(0,ri*.47,0)))}
        B.add(new THREE.CylinderGeometry(ri*.22,ri*.22,.02,12).rotateZ(Math.PI/2),k==='Shahi'?C.chrome:C.grille,new THREE.Matrix4().makeTranslation(s*(w/2+.012),0,0))}}
    else B.add(new THREE.CylinderGeometry(R*.62,R*.62,w+.01,seg).rotateZ(Math.PI/2),C.rim);
    return{g:B,w}};
  // the Blender models carry their own wheel centres (<k>_wf, <k>_wr, front and rear left); until they arrive, the design's
  const GL={};
  const wheelAt=(k,i)=>{const f=GL[k+(i>>1?'_wr':'_wf')];if(f)return[(i&1?-1:1)*f.position.x,f.position.y,f.position.z];const d=D[k],w=k==='Sahyadri'?.30:.26,S=shape(k),t=d.ax[i>>1]/d.L+.5;return[(i&1?-1:1)*(d.W*S.wid(t)-w/2-.025),d.R,d.ax[i>>1]]};
  const wheels=(B,S,far)=>{const k=Object.keys(D).find(q=>D[q]===S.d),G=wheelGeo(k,far).g.geo();for(let i=0;i<4;i++){const[x,y,z]=wheelAt(k,i);B.add(G.clone(),null,new THREE.Matrix4().makeTranslation(x,y,z))}};
  const cache={};
  const geo=(k,far)=>cache[k+far]||(cache[k+far]=build(k,!!far));
  // material: the downloaded cars' shader with this palette in place of their pictures
  let mats={};const mat=(base,v='')=>{const k=base.uuid+v;if(mats[k])return mats[k];const[d,m]=textures(v);return mats[k]=new THREE.ShaderMaterial({uniforms:{...base.uniforms,vD:{value:d},vM:{value:m}},side:THREE.DoubleSide,vertexShader:base.vertexShader,fragmentShader:show(base.fragmentShader)})};
  // showroom finish on the same shader: clean, a deep clear coat over the paint, dark tinted glass, lamps that glow
  const show=f=>[['(1.-gs);d=mix(d,vec3(.40,.36,.31)','(1.-gs)*.12;d=mix(d,vec3(.014,.016,.02),gs);d=mix(d,vec3(.40,.36,.31)'],
    ['F=mix(F,max(F,.10),gs);','ro=mix(ro,.05,pt);g=mix(g,.95,pt);F=mix(F,.05+.75*pow(1.-nv,4.),pt);F=mix(F,.05+.6*pow(1.-nv,4.),gs);'],
    ['c=mix(c,envR(R,S,uNight)*mix(1.,.8,du),F*g);','{vec3 e=envR(R,S,uNight);e=mix(e,vec3(dot(e,vec3(.33))),.45*gs+.25*pt);c=mix(c,e,F*g);c+=d*LIN(uSunCol)*pt*pow(max(dot(R,S),0.),14.)*.5*sh;c+=vec3(1.,.93,.80)*(1.-step(.03,abs(vT.x-.34375)))*(1.-pt)*(1.-gs)*(.22+2.2*smoothstep(.25,.8,uNight));}']]
    .reduce((s,[a,b])=>{if(s.indexOf(a)<0)console.warn('car finish',a);return s.replace(a,b)},f);
  // a car of its own, for the shop and for driving: separate wheels, nose to +z
  const car=(k,col,base,v)=>{const M=mat(base,v),G=new THREE.Group(),b=new THREE.InstancedMesh(hiBody(k)||geoNoWheels(k),M,1);b.setMatrixAt(0,new THREE.Matrix4());b.setColorAt(0,new THREE.Color(col));G.add(b);const W=[],wg=glbWheel(k)||wheelGeo(k,false).g.geo();
    for(let i=0;i<4;i++){const P=wheelAt(k,i),w=new THREE.InstancedMesh(P[0]<0&&GL[k+'_wheel']?glbWheel(k,1):wg,M,1);w.setMatrixAt(0,new THREE.Matrix4());w.setColorAt(0,new THREE.Color(col));w.position.set(...P);G.add(w);W.push(w)}
    const d=D[k];G.userData={kind:k,name:d.name,wheels:W,radius:d.R,size:[d.W*2,Math.max(...d.roof.map(q=>q[1])),d.L],wheelbase:d.ax[0]-d.ax[1]};G.traverse(o=>{o.castShadow=true});if(!hiBody(k))want(k,()=>{const g=hiBody(k);if(g)b.geometry=g});return G};
  const nw={};const geoNoWheels=k=>nw[k]||(nw[k]=(()=>{const full=geo(k,false),wn=wheelGeo(k,false).g.geo().attributes.position.count*4,g=new THREE.BufferGeometry(),n=full.attributes.position.count-wn;
    ['position','normal','uv'].forEach(a=>{const A=full.attributes[a];g.setAttribute(a,new THREE.Float32BufferAttribute(A.array.slice(0,n*A.itemSize),A.itemSize))});g.computeBoundingSphere();return g})());
  // a flat side view for the shop: body, glass and wheels as SVG paths (x along the car, nose right)
  const side=(k,col,v)=>{const S=shape(k),{d,L,belt,bot,z}=S,roof=crv(d.roof),X=q=>(q+L/2)*40+8,Y=q=>(2.2-q)*40,f=n=>n.toFixed(1),hex='#'+col.toString(16).padStart(6,'0');
    let top=[],btm=[];for(let i=0;i<=60;i++){const t=i/60;top.push([X(z(t)),Y(belt(t))]);btm.push([X(z(t)),Y(S.arch(t,bot(t)))])}
    const body='M'+top.map(p=>f(p[0])+' '+f(p[1])).join('L')+'L'+btm.reverse().map(p=>f(p[0])+' '+f(p[1])).join('L')+'Z';
    const cab=[];for(let i=0;i<=40;i++){const t=d.cab[0]+(d.cab[1]-d.cab[0])*i/40;cab.push([X(z(t)),Y(Math.max(belt(t),roof(t)))])}
    const cabin='M'+cab.map(p=>f(p[0])+' '+f(p[1])).join('L')+'Z';
    const gl=[];for(let i=2;i<=38;i++){const t=d.cab[0]+(d.cab[1]-d.cab[0])*i/40,b=belt(t),r=roof(t),h=r-b;if(h<.12)continue;gl.push([X(z(t)),Y(b+.05)],[X(z(t)),Y(r-Math.min(.07,h*.2))])}
    const up=gl.filter((p,i)=>i%2),dn=gl.filter((p,i)=>!(i%2)).reverse(),glass=up.length?'M'+up.concat(dn).map(p=>f(p[0])+' '+f(p[1])).join('L')+'Z':'';
    const rim=v==='gold'?'#caa046':v==='night'?'#222':'#c8c9cc',w=d.ax.map(a=>`<circle cx="${f(X(a))}" cy="${f(Y(d.R))}" r="${f(d.R*40)}" fill="#111014"/><circle cx="${f(X(a))}" cy="${f(Y(d.R))}" r="${f(d.R*24)}" fill="${rim}" stroke="#111014" stroke-width="3"/>`).join('');
    return`<svg viewBox="0 0 ${f(L*40+16)} 92" xmlns="http://www.w3.org/2000/svg"><path d="${cabin}" fill="${d.roofCol===C.gloss?'#16171b':hex}" stroke="#111014" stroke-width="3" stroke-linejoin="round"/><path d="${glass}" fill="#2b3440"/><path d="${body}" fill="${hex}" stroke="#111014" stroke-width="3" stroke-linejoin="round"/>${w}</svg>`};
  // ---- the Blender-made models (blender/cars_build.py from vinish.dev's free models, CC BY 4.0; assets/real/cars/cars.glb), fetched once the city is up. Until they arrive
  // (or if they can't be fetched) the code-made ones above are used. In the file, per car: <k>_hi (body and cabin, no wheels),
  // <k>_mid (lighter body for traffic and parking), <k>_wheel (one wheel, outer face to +x), <k>_steer (the steering wheel, placed by
  // its node), <k>_eye (where the driver's eyes are), <k>_wf and <k>_wr (wheel centres); and Cockpit (a cabin on its own, for the inside view of the traffic cars).
  // When they arrive the traffic's own geometry (geo(k)) gets the new shape in place, so every car already on the road changes too.
  const ON=[];let asked=false;
  // one plain geometry from several, each moved by a matrix; a mirrored piece gets its triangles turned back round
  const join=L=>{const P=[],N=[],U=[];for(const[g0,m]of L){const g=(g0.index?g0.toNonIndexed():g0.clone()).applyMatrix4(m||new THREE.Matrix4()),p=g.attributes.position.array,n=g.attributes.normal.array,u=g.attributes.uv.array,flip=m&&m.determinant()<0;
      for(let i=0;i<p.length/3;i+=3)for(const j of flip?[0,2,1]:[0,1,2]){const q=i+j;P.push(p[q*3],p[q*3+1],p[q*3+2]);N.push(n[q*3],n[q*3+1],n[q*3+2]);U.push(u[q*2],u[q*2+1])}}
    const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(P,3));o.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));o.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));o.computeBoundingSphere();o.computeBoundingBox();return o};
  const withWheels=(k,body)=>{const L=[[body,null]],w=GL[k+'_wheel'].geometry;for(let i=0;i<4;i++){const[x,y,z]=wheelAt(k,i),m=new THREE.Matrix4().makeTranslation(x,y,z);if(x<0)m.multiply(new THREE.Matrix4().makeScale(-1,1,1));L.push([w,m])}return join(L)};
  const gc={};const glbWheel=(k,mir)=>{if(!GL[k+'_wheel'])return null;const q=k+'w'+(mir?1:0);return gc[q]||(gc[q]=join([[GL[k+'_wheel'].geometry,mir?new THREE.Matrix4().makeScale(-1,1,1):null]]))};
  const hiBody=k=>GL[k+'_hi']?gc[k+'b']||(gc[k+'b']=join([[GL[k+'_hi'].geometry,null]])):null;
  // the full car with its cabin, wheels on: the one you drive
  const hi=k=>GL[k+'_hi']?gc[k+'h']||(gc[k+'h']=withWheels(k,GL[k+'_hi'].geometry)):null;
  const eye=k=>GL[k+'_eye']?GL[k+'_eye'].position.clone():null;
  // the steering wheel: its geometry and its place in the car (turn it about its own z)
  const steer=k=>{const o=GL[k+'_steer'];return o?{geo:o.geometry,pos:o.position.clone(),quat:o.quaternion.clone()}:null};
  const cockpit=()=>GL.Cockpit?{geo:GL.Cockpit.geometry,eye:eye('Shahi'),w:D.Shahi.W*2}:null;
  // cars.glb is split by blender/glb_lean.py: base.glb (all three traffic bodies, wheels, eye points) comes once the city is up; a car's detailed
  // body and steering wheel (<k>.glb), or the cockpit for ordinary cars, only when want(k) asks, which is when you get into one.
  const got={};const fetchGL=(f,done,bad)=>{const U='assets/real/cars/'+f+'.glb?v=4',ok=g=>{g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.name)GL[o.name]=o});done()};
    // the gzipped copy when the page can unpack it (blender/patch_speed.py), else the plain file
    if(typeof gzBuf==='function')gzBuf(U).then(b=>new THREE.GLTFLoader().parse(b,'',ok,bad)).catch(bad);else new THREE.GLTFLoader().load(U,ok,undefined,bad)};
  const want=(k,cb)=>{const f=D[k]?k:'cockpit',q=got[f]||(got[f]={on:0,L:[]});if(q.on===2){if(cb)cb();return}if(cb)q.L.push(cb);if(q.on)return;q.on=1;
    fetchGL(f,()=>{q.on=2;for(const c of q.L.splice(0))try{c()}catch(e){console.warn(e)}},()=>{q.on=0;q.L.length=0})};
  const load=()=>{if(asked)return;asked=true;fetchGL('base',()=>{
    for(const k of Object.keys(D)){const m=GL[k+'_mid'];if(!m)continue;const n=withWheels(k,m.geometry);
      // geo(k) and geo(k,false) are cached under different keys; both near versions take the new shape
      for(const c of new Set([cache[k+undefined],cache[k+false]]))if(c){['position','normal','uv'].forEach(a=>c.setAttribute(a,n.attributes[a]));c.computeBoundingSphere();c.computeBoundingBox()}}
    for(const f of ON.splice(0))try{f()}catch(_){}
    },()=>{})};
  const ready=()=>!!GL.Vayu_mid,onload=f=>{if(ready())f();else ON.push(f)};
  return{D,geo,car,mat,textures,side,keys:Object.keys(D),load,ready,onload,want,hi,eye,steer,cockpit}})();
