  // ---- inside the car (blender/real_cabin.js, put into real_drive.js by blender/patch_drive.py): what you see from the driver's seat, for
  // every car. The cabin's materials get their own colours, grain and light from the windows; the two blank screens become a live
  // instrument panel and a map; the mirrors show the road going away behind; your own forearms and hands, in what you are wearing, hold
  // the wheel and turn it. CAB.on(k, eye, steer) builds it, CAB.tick(M, ...) places it, CAB.off() takes it away.
  const CAB=(()=>{let G=null,A=[],cur=null,dist=0,dt8=0;const V=(x,y,z)=>new THREE.Vector3(x,y,z),K={};
    // where the screens and mirrors are, read from the model once: the gauge-coloured faces, the glass of the door mirrors, the block under the roof
    const scan=(k,g,e)=>{if(K[k])return K[k];const P=g.attributes.position.array,U=g.attributes.uv.array,I=g.index&&g.index.array,n=I?I.length:P.length/3,S=[],mk=()=>({a:V(9,9,9),b:V(-9,-9,-9),n:0}),dr=mk(),ps=mk(),mid=mk(),p=[V(),V(),V()],t=V(),q=V(),N=V();
      const grow=(o,v)=>{for(const x of p){o.a.min(x);o.b.max(x)}o.n++};
      for(let i=0;i<n;i+=3){const j=[0,1,2].map(q=>I?I[i+q]:i+q),id=Math.floor(U[j[0]*2]*16);p.forEach((v,q)=>v.fromArray(P,j[q]*3));const cx=(p[0].x+p[1].x+p[2].x)/3,cy=(p[0].y+p[1].y+p[2].y)/3,cz=(p[0].z+p[1].z+p[2].z)/3;
        if(id===14){t.subVectors(p[1],p[0]);q.subVectors(p[2],p[0]);N.crossVectors(t,q).normalize();if(N.z>0)N.negate();let s=S.find(s=>Math.abs(s.x-cx)<.2);if(!s)S.push(s={...mk(),x:cx,N:N.clone()});grow(s)}
        else if(id===2&&Math.abs(cx)>.84&&cy>e.y-.32&&cy<e.y+.08&&cz>e.z+.3&&cz<e.z+1.0){t.subVectors(p[1],p[0]);q.subVectors(p[2],p[0]);N.crossVectors(t,q);if(Math.abs(N.z)>.8*N.length()&&N.length()>2e-4)grow(cx<0?dr:ps)}
        else if(Math.abs(cx)<.17&&cy>e.y+.07&&cy<e.y+.42&&cz>e.z+.25&&cz<e.z+.85&&(id===8||id===9||id===3||id===2)&&Math.max(p[0].x,p[1].x,p[2].x)-Math.min(p[0].x,p[1].x,p[2].x)<.3)grow(mid)}
      S.sort((a,b)=>a.x-b.x);return K[k]={S,dr,ps,mid}};
    const D=document,cv=(w,h)=>{const c=D.createElement('canvas');c.width=w;c.height=h;const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=4;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;return{c,g:c.getContext('2d'),t}};
    let T1=null,T2=null;
    // the instrument panel: everything that matters above the rim of the wheel. Revs along the top, speed in the middle, gear left, condition right
    const gauge=(sp,rev,gear,hp)=>{const{g,t}=T1,W=640,H=230;const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#0b1120');gr.addColorStop(1,'#1c2947');g.fillStyle=gr;g.fillRect(0,0,W,H);
      for(let i=0;i<32;i++){const f=i/32;g.fillStyle=f<rev?f>.82?'#ff4b3a':'#ffd21f':'#2b3858';g.fillRect(18+i*19,12,14,i%4?16:24)}
      g.textBaseline='alphabetic';g.textAlign='center';g.fillStyle='#ffffff';g.font='600 176px Teko,sans-serif';g.fillText(sp,W/2,170);g.fillStyle='#a9bbdf';g.font='600 36px Teko,sans-serif';g.fillText('km/h',W/2,208);
      g.fillStyle='#ffd21f';g.font='600 130px Teko,sans-serif';g.fillText(gear,84,152);
      g.fillStyle='#a9bbdf';g.font='600 38px Teko,sans-serif';g.fillText('CAR',W-84,86);g.fillStyle='#2b3858';g.fillRect(W-144,100,120,30);g.fillStyle=hp<.35?'#ff4b3a':'#5fe08a';g.fillRect(W-144,100,120*hp,30);t.needsUpdate=true};
    // the centre screen: the game's own map, the time and where you are
    const nav=()=>{const{g,t}=T2,W=640,H=350,m=D.querySelector('#mini canvas'),h=D.querySelector('#here b');g.fillStyle='#10131b';g.fillRect(0,0,W,H);
      if(m&&m.width>10){const s=Math.min(m.width,m.height);g.imageSmoothingQuality='high';g.drawImage(m,0,(m.height-s*.72)/2,s,s*.72,0,0,W*.72,H)}
      g.fillStyle='#141927';g.fillRect(W*.72,0,W*.28,H);g.textAlign='center';g.fillStyle='#fff6e0';g.font='600 92px Teko,sans-serif';const x=W*.86,hr=hourNow(),hh=Math.floor(hr)%24,mm=Math.floor(hr%1*60);g.fillText((hh%12||12)+':'+String(mm).padStart(2,'0'),x,84);g.font='600 38px Teko,sans-serif';g.fillStyle='#a9bbdf';g.fillText(hh<12?'AM':'PM',x,122);
      g.fillStyle='#ffd21f';g.font='600 44px Teko,sans-serif';const w=(h&&h.textContent||'Mumbai').split(' ');w.slice(0,3).forEach((q,i)=>g.fillText(q,x,200+i*44));g.fillStyle='#4c5a7a';g.fillRect(W*.75,146,W*.22,3);t.needsUpdate=true};
    // a mirror: sky, a skyline, and the road with its lines running away from you, all from the hour's own colours
    const mm=new THREE.ShaderMaterial({uniforms:{...U,uD:{value:0},uA2:{value:0}},side:THREE.DoubleSide,vertexShader:`varying vec2 vQ;varying float vO;attribute float aO;void main(){vQ=uv;vO=aO;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader:`uniform vec3 uZen,uHor,uAmb,uSunCol;uniform float uD,uNight,uA2;varying vec2 vQ;varying float vO;${NOISE}
       void main(){vec2 q=vec2((vQ.x-.5)*2.+vO+uA2,vQ.y-.52);float n=smoothstep(.2,.9,uNight);vec3 c=mix(uHor,uZen,smoothstep(0.,.7,q.y)),L=uAmb*1.1+uSunCol*.4*(1.-n);
        float b=.05+.16*floor(fract(sin(floor(q.x*9.)*41.7)*437.5)*4.)/4.+.10*smoothstep(.15,1.2,abs(q.x-vO*.3));if(q.y>0.&&q.y<b){vec2 w=vec2(q.x*54.,q.y*62.);c=vec3(.50,.42,.34)*L*(.65+.35*step(.45,fract(w.x))*step(.4,fract(w.y)));c+=vec3(1.,.66,.3)*n*step(.62,fract(sin(dot(floor(w),vec2(12.9,78.2)))*43758.5))*step(.45,fract(w.x))*step(.4,fract(w.y))*.9;}
        if(q.y<=0.){float z=.16/max(-q.y,.004),x=q.x*z*2.2;vec3 r=vec3(.17,.165,.17)*(.9+.2*vn(vec2(x*3.,z*3.-uD*.4)));float f=fract((z*3.1-uD)/9.);r=mix(r,vec3(.80),step(abs(x-.55),.035)*step(.5,f)*exp(-z*.05));r=mix(r,vec3(.80),step(abs(x+1.6),.04)+0.);r=mix(r,vec3(.17,.27,.10)*(.7+.5*vn(vec2(x*6.,z*4.-uD))),step(1.9,abs(x-.1)));c=r*L+vec3(1.,.6,.25)*n*.05;c=mix(c,uHor,smoothstep(3.,40.,z)*.6);}
        vec2 e=abs(vQ-.5)*2.;c*=.86*(1.-.5*pow(max(e.x,e.y),14.));gl_FragColor=vec4(pow(max(c,vec3(0.)),vec3(1.6)),1.);}`});
    const plane=(w,h,p,N,m,o)=>{const g=new THREE.PlaneGeometry(w,h);if(o!=null)g.setAttribute('aO',new THREE.BufferAttribute(new Float32Array(4).fill(o),1));const q=new THREE.Mesh(g,m),z=N.clone().normalize(),x=V(0,1,0).cross(z).normalize(),y=z.clone().cross(x);q.matrixAutoUpdate=false;q.matrix.makeBasis(x,y,z).setPosition(p);q.frustumCulled=false;q.userData.noCast=true;return q};
    // ---- the arms: cut from the body you are wearing, straight from its rest pose, the fingers rolled round the rim. In that pose the arm hangs down,
    // fingers down, palm to the thigh. f: elbow to fingers, n: out of the palm, a: across the knuckles
    const arm=(sd,src)=>{const g=src.geometry,P=g.attributes.position,Q=g.attributes.normal,T=g.attributes.uv,J=g.attributes.skinIndex,W=g.attributes.skinWeight,B=src.skeleton.bones.map(b=>b.name),I=g.index,ok=new Set(['L','R'].filter(s=>s===sd).flatMap(s=>[B.indexOf('fore'+s),B.indexOf('hand'+s)])),s=sd==='L'?1:-1;
      const E=V(.249*s,1.165,-.004),H=V(.291*s,.893,.042),f=H.clone().sub(E).normalize(),n=V(-s,0,0);n.addScaledVector(f,-n.dot(f)).normalize();const a=f.clone().cross(n),wt=i=>{let w=0;for(const c of['getX','getY','getZ','getW'])if(ok.has(J[c](i)))w+=W[c](i);return w},Ps=[],Ns=[],Uv=[],p=V(),nn=V(),d0=.062,r=.0285;
      const put=i=>{p.fromBufferAttribute(P,i).sub(H);nn.fromBufferAttribute(Q,i);const d=p.dot(f),h=p.dot(n),b=p.dot(a),nf=nn.dot(f),nh=nn.dot(n),nb=nn.dot(a);let F=d,N=h,mf=nf,mn=nh;if(d>d0){const ph=Math.min(2.75,(d-d0)/(r+.004)),R=r-h;F=d0+Math.sin(ph)*R;N=r-Math.cos(ph)*R;mf=nf*Math.cos(ph)-nh*Math.sin(ph);mn=nf*Math.sin(ph)+nh*Math.cos(ph)}Ps.push(b,N,F);Ns.push(nb,mn,mf);Uv.push(T.getX(i),T.getY(i))};
      const c=I?I.count:P.count;for(let i=0;i<c;i+=3){const j=[0,1,2].map(q=>I?I.getX(i+q):i+q);if(j.every(x=>wt(x)>.5))j.forEach(put)}
      if(!Ps.length)return null;const o=new THREE.BufferGeometry();o.setAttribute('position',new THREE.Float32BufferAttribute(Ps,3));o.setAttribute('normal',new THREE.Float32BufferAttribute(Ns,3));o.setAttribute('uv',new THREE.Float32BufferAttribute(Uv,2));
      const m0=src.material,m=new THREE.MeshStandardMaterial({map:m0.map,normalMap:m0.normalMap,normalScale:m0.normalScale.clone(),roughness:m0.roughness,metalness:0,side:THREE.DoubleSide,color:0xffffff});const ob=m0.onBeforeCompile;m.onBeforeCompile=function(q){ob.call(this,q)};if(FIT.look)FIT.look(m,m0);
      const q=new THREE.Mesh(o,m);q.matrixAutoUpdate=false;q.frustumCulled=false;q.userData={noCast:true,s,d0,r};return q};
    const on=(k,g,e,st,base)=>{off();if(!T1){T1=cv(640,230);T2=cv(640,350)}const I=scan(k,g,e);G=new THREE.Group();G.matrixAutoUpdate=false;cur={k,e,st,base};
      const sc=[];I.S.slice(0,2).forEach((s,i)=>{const w=s.b.x-s.a.x,h=Math.hypot(s.b.y-s.a.y,i?s.b.z-s.a.z:0),p=s.a.clone().add(s.b).multiplyScalar(.5).addScaledVector(s.N,.014),m=new THREE.MeshBasicMaterial({map:(i?T2:T1).t});G.add(plane(w*.97,h*.95,p,s.N,m));sc.push(m)});cur.sc=sc;
      const fc=(b,o,yaw)=>{if(b.n<2)return;const w=b.b.x-b.a.x,h=b.b.y-b.a.y;if(w<.05||h<.03||w>.45)return;const p=b.a.clone().add(b.b).multiplyScalar(.5);p.z=b.a.z-.006;const m=plane(w*.93,h*.90,p,V(yaw,0,-1),mm,o);G.add(m)};fc(I.dr,-.55,.10);fc(I.ps,.55,-.10);if(I.mid.n>1){const b=I.mid,x=(b.a.x+b.b.x)/2,hw=Math.min(.115,(b.b.x-b.a.x)*.42);b.a.x=x-hw;b.b.x=x+hw}fc(I.mid,0,-.04);
      const bm=HA.meshes.find(o=>o.material.map&&o.material.roughness>.7&&!o.material.isMeshBasicMaterial);if(bm&&st)for(const sd of['L','R']){const m=arm(sd,bm);if(m){A.push(m);G.add(m)}}
      scene.add(G);dt8=0};
    const off=()=>{if(!G)return;scene.remove(G);G.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material&&o.material!==mm)o.material.dispose()});G=null;A=[];cur=null};
    const g1=V(),t1=V(),f1=V(),n1=V(),el=V(),ct=V(),m1=new THREE.Matrix4(),q1=new THREE.Quaternion(),zz=V(0,0,1);
    const tick=(M,c,dt,sp)=>{if(!G)return;G.matrix.copy(M);if(cur.base)G.matrix.multiply(cur.base);G.matrixWorldNeedsUpdate=true;dist+=(c.vf||0)*dt;mm.uniforms.uD.value=dist*.9%900;mm.uniforms.uA2.value+=((c.yr||0)*.5-mm.uniforms.uA2.value)*Math.min(1,dt*4);
      const nt=U.uNight.value;for(const m of cur.sc)m.color.setScalar(.95-.35*nt);
      if((dt8-=dt)<0){dt8=.1;const v=Math.round(sp*3.6),gr=Math.abs(c.vf||0)<.3?'P':c.vf<0?'R':'D',step=11,rv=Math.min(1,.14+(sp%step)/step*.62+Math.min(.2,sp/200));gauge(v,sp<.3?.12:rv,gr,Math.max(0,c.hp/1000));if((cur.n=(cur.n||0)+1)%3===1)nav()}
      // hands at ten to three; they go round with the wheel as far as arms do, then let it slide through
      const s=cur.st,turn=cur.base?0:-(c.st||0)*2.2,T=Math.max(-.95,Math.min(.95,turn));for(const m of A){const u=m.userData,th=(u.s>0?.52:Math.PI-.52)+T,R=s.R;ct.set(Math.cos(th)*R,Math.sin(th)*R,0).applyQuaternion(s.quat).add(s.pos);t1.set(-Math.sin(th),Math.cos(th),0).applyQuaternion(s.quat);
        el.set(cur.e.x+u.s*.34,cur.e.y-.66,cur.e.z+.10);f1.subVectors(ct,el).normalize();f1.addScaledVector(t1,-f1.dot(t1)).normalize();n1.crossVectors(t1,f1);g1.subVectors(s.pos,ct);if(n1.dot(g1)<0){t1.negate();n1.negate()}
        // (a, n, f) are the hand's own axes; the middle of the curl sits on the rim
        m1.makeBasis(t1,n1,f1);if(m1.determinant()<0)m1.makeBasis(t1.negate(),n1,f1);g1.set(0,u.r,u.d0).applyMatrix4(m1);m.matrix.copy(m1).setPosition(ct.sub(g1));m.matrixWorldNeedsUpdate=true}};
    // the cabin's own look, added to the car's shader while you sit in it: colours by part, grain, light from the windows, the panel's glow at night
    const SKIN=`if(uPov>.5&&pt<.5&&gs<.5){float id=floor(vT.x*16.);vec3 b=d0;float gr=0.,ro2=ro;
      if(id==12.){b=vec3(.46,.26,.15);gr=.30;ro2=.5;}else if(id==13.||id==3.){b=vec3(.135,.135,.15);gr=.22;ro2=.7;}else if(id==15.){b=vec3(.42,.40,.37);gr=.35;ro2=.95;}else if(id==8.||id==9.){b=vec3(.105,.105,.118);gr=.12;ro2=.45;}
      if(id==12.||id==13.||id==15.||id==3.||id==8.||id==9.){float q=vn(vCb.xz*430.+vCb.y*310.)*.6+vn(vCb.yx*210.+vCb.z*190.)*.4;b*=1.+gr*(q-.5)*1.6;vec3 e=envR(R,S,uNight);float up=.62+.38*N.y,fw=max(dot(N,vF1),0.);
       c=LIN(b*(uAmb*(up+.45*fw)*1.05+vec3(.05)+uSunCol*(max(dot(N,S),0.)*1.35*sh+.10)));c+=e*(1.-ro2)*(.03+.22*pow(1.-nv,5.));c+=LIN(uSunCol)*pow(max(dot(R,S),0.),mix(8.,60.,1.-ro2))*(1.-ro2)*.35*sh;
       float gd=distance(vCb,uGl);c+=LIN(b)*vec3(.55,.75,1.)*smoothstep(.2,.9,uNight)*.9/(1.+gd*gd*16.);c+=LIN(b)*vec3(1.,.62,.3)*smoothstep(.2,.9,uNight)*.10;}
      else if(id==2.||id==10.)c*=.72;}`;
    return{on,off,tick,SKIN,get in(){return!!G}}})();
