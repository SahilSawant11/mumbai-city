  // ---- Wankhede on match nights (blender/real_wankhede.js, added by blender/patch_wankhede.py, run last by md.sh).
  // Match nights run 6:30 to 11 pm on the game clock. The stands fill from 5 pm and empty after 11; at other times the ground is empty:
  // covers on the square, no players, LED boards dark and the big screens just say WANKHEDE. On a match night: lit LED boards with
  // made-up sponsors, the big screens show a live score for two made-up teams, the floodlights glare like LED lights, faint beams hang
  // in the sea air (half strength on phones, none on the low tier), and the field is lit bright and even. The crowd's roar is in AMB.
  // Cost: 1 board ring, 2 screens, 4 glare sprites, up to 4 beams, 1 field glow, 1 cover: about 12 cheap draws, all skipped far away.
  if(LM3.Wankhede){const X=611,Z=3439,y0=hgt(X,Z)+.5,T=THREE,G=new T.Group(),LOWT=typeof QT!=='undefined'&&QT===0,PH=typeof LITE!=='undefined'&&LITE;
   const WKM=self.WKM={on:0,fill:0,live:0};U.uWkF={value:0};G.frustumCulled=false;scene.add(G);
   const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=4;return{c,x:c.getContext('2d'),t}};
   const P=(a,r)=>[X+Math.cos(a*Math.PI/180)*r,Z-Math.sin(a*Math.PI/180)*r],nf=o=>{o.frustumCulled=false;o.userData.noCast=true;G.add(o);return o};
   // LED boards round the rope (made-up sponsors, no real brands)
   const NM=['SEA FACE BANK','DABBA EXPRESS','KOLI TELECOM','MARINE COLA','TAPRI CHAI','LOCAL LINE PAINTS','NAKA MOTORS','MONSOON TYRES'],FG=['#ffb23e','#ffffff','#4fc3ff','#ff5a4a','#ffd34d','#7dffb0','#ffffff','#ff9b3d'],BG=['#0b2a5c','#c0262d','#101418','#0d3b2a','#2b1240','#101418','#a8461b','#0b2a5c'];
   const bd=cvs(PH?2048:4096,PH?32:64);{const{x,c}=bd,n=16;x.font='bold '+(c.height*.62|0)+'px sans-serif';x.textAlign='center';x.textBaseline='middle';for(let i=0;i<n;i++){const k=i%NM.length;x.fillStyle=BG[k];x.fillRect(i*c.width/n,0,c.width/n,c.height);x.fillStyle=FG[k];x.fillText(NM[k],(i+.5)*c.width/n,c.height/2+1)}}
   bd.t.wrapS=T.RepeatWrapping;bd.t.repeat.set(-3,1);bd.t.needsUpdate=true;
   const ring=nf(new T.Mesh(new T.CylinderGeometry(70.8,70.8,1,PH?128:256,1,true),new T.MeshBasicMaterial({map:bd.t,side:T.BackSide,toneMapped:false,fog:false})));ring.position.set(X,y0+.72,Z);
   // the two big screens
   const scr=[186,21].map(a=>{const s=cvs(1024,400),[px,pz]=P(a,92),m=nf(new T.Mesh(new T.PlaneGeometry(19.5,7.4),new T.MeshBasicMaterial({map:s.t,toneMapped:false,fog:false,side:T.DoubleSide})));m.position.set(px,y0+21.2,pz);m.lookAt(X,y0+21.2,Z);return s});
   let shown='';const score=h=>{let k,L;if(WKM.on<.5){k='off';L=null}else{const t1=(h-18.5)/2*20,t2=(h-20.75)/2*20,inn=h<20.75?1:2,ov=Math.max(0,Math.min(20,inn===1?t1:t2)),b=Math.floor(ov*6),o=Math.floor(b/6)+'.'+b%6,
       r=n=>Math.floor(n*7.9+3*Math.sin(n*1.7)),w=n=>Math.min(9,Math.floor(n/5.5));k=inn+':'+b;
       L=inn===1?['SEA LINK SAILORS',r(ov)+'/'+w(ov),o+' OV','v DECCAN RIDERS']:['DECCAN RIDERS',Math.floor(r(ov)*.95)+'/'+w(ov+3),o+' OV','TARGET '+(r(20)+1)]}
     if(k===shown)return;shown=k;for(const s of scr){const{x,c}=s;x.fillStyle='#05070c';x.fillRect(0,0,c.width,c.height);
       if(!L){x.fillStyle='#1a2233';x.font='bold 72px sans-serif';x.textAlign='center';x.fillText('WANKHEDE',c.width/2,c.height/2+24);x.textAlign='left'}
       else{const g=x.createLinearGradient(0,0,0,c.height);g.addColorStop(0,'#16306b');g.addColorStop(1,'#0a1430');x.fillStyle=g;x.fillRect(8,8,c.width-16,c.height-16);
         x.fillStyle='#ffb23e';x.font='bold 54px sans-serif';x.fillText(L[0],40,90);x.fillStyle='#fff';x.font='bold 150px sans-serif';x.fillText(L[1],40,250);
         x.font='bold 56px sans-serif';x.fillStyle='#cfe0ff';x.fillText(L[2],560,190);x.fillStyle='#ffb23e';x.fillRect(40,300,c.width-80,6);x.fillStyle='#fff';x.font='bold 46px sans-serif';x.fillText(L[3],40,365)}
       s.t.needsUpdate=true}};
   // floodlight glare and beams
   const gl=cvs(128,128);{const{x}=gl,r=x.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.12,'rgba(240,248,255,.85)');r.addColorStop(.4,'rgba(200,220,255,.18)');r.addColorStop(1,'rgba(200,220,255,0)');x.fillStyle=r;x.fillRect(0,0,128,128);gl.t.needsUpdate=true}
   const bu={o:{value:0}},bmat=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,uniforms:bu,
     vertexShader:'varying float v;varying vec3 n,w;void main(){v=-position.y;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*p;}',
     fragmentShader:'uniform float o;varying float v;varying vec3 n,w;void main(){float e=abs(dot(normalize(n),normalize(cameraPosition-w)));gl_FragColor=vec4(vec3(.85,.92,1.)*o*pow(e,1.5)*(1.-smoothstep(10.,120.,v)*.7),1.);}'});
   const glare=[],beams=[];for(const d of[48,157,214,354]){const[px,pz]=P(d,111.6),hd=new T.Vector3(px,y0+57,pz),fc=new T.Vector3(X,y0,Z);
     const sp=nf(new T.Sprite(new T.SpriteMaterial({map:gl.t,blending:T.AdditiveBlending,depthWrite:false,transparent:true,toneMapped:false,fog:false})));sp.scale.set(34,34,1);sp.position.copy(hd);glare.push(sp);
     if(!LOWT){const L=hd.distanceTo(fc),cg=new T.ConeGeometry(48,L,PH?24:48,1,true);cg.translate(0,-L/2,0);const b=nf(new T.Mesh(cg,bmat));b.position.copy(hd);b.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),fc.clone().sub(hd).normalize());beams.push(b)}}
   // the field lit like a broadcast
   const fg=cvs(256,256);{const{x}=fg,r=x.createRadialGradient(128,128,0,128,128,128);r.addColorStop(0,'rgba(210,255,190,.55)');r.addColorStop(.85,'rgba(200,255,180,.42)');r.addColorStop(1,'rgba(200,255,180,0)');x.fillStyle=r;x.fillRect(0,0,256,256);fg.t.needsUpdate=true}
   const fm=nf(new T.Mesh(new T.CircleGeometry(72,64),new T.MeshBasicMaterial({map:fg.t,transparent:true,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false,opacity:0,fog:false})));fm.rotation.x=-Math.PI/2;fm.position.set(X,y0+.36,Z);
   // covers on the square when there is no match
   const cov=new T.Group();{const a=new T.Mesh(new T.BoxGeometry(14,.25,26),new T.MeshLambertMaterial({color:0xd9dde2})),s=new T.Mesh(new T.BoxGeometry(14.2,.05,2),new T.MeshLambertMaterial({color:0x2a5aa8}));a.position.y=.12;cov.add(a);for(const z of[-8,0,8]){const q=s.clone();q.position.set(0,.27,z);cov.add(q)}}
   cov.position.set(X,y0+.33,Z);nf(cov);
   const sm=(a,b,v)=>{const t=Math.max(0,Math.min(1,(v-a)/(b-a)));return t*t*(3-2*t)};
   let acc=9;extra.push(dt=>{acc+=dt||0;const cp=cam.position,far=(cp.x-X)**2+(cp.z-Z)**2>900*900||cp.y>700;G.visible=!far;if(acc<.25)return;acc=0;
     const h=typeof hourNow==='function'?hourNow():19,nt=U.uNight.value;WKM.on=h>=18.5&&h<23?1:0;WKM.fill=Math.min(sm(17,18.5,h),1-sm(23,23.8,h));U.uWkF.value=WKM.fill*.965;
     const lit=WKM.on*sm(.25,.6,nt);WKM.live=lit;score(h);
     ring.material.color.setScalar(WKM.on?.75+.5*sm(.2,.6,nt):.12);for(const s of glare)s.visible=lit>.05;bu.o.value=.015*lit*(PH?.5:1);for(const b of beams)b.visible=lit>.05;
     fm.material.opacity=.12*lit;fm.visible=lit>.02;cov.visible=WKM.fill<.02})}
