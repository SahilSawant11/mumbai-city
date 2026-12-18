  const METRO=[];
  // ---- Coastal Road ramps with their tunnel mouths, metro entrances (blender/south_map.py has where they are)
  {const LN=h=>[16,8,0].map(s=>((h>>s&255)/255)**2.2),W8=LN(0xe9e6de),CN=LN(0xb9b4aa),CD=LN(0x8d8a84),DK=LN(0x1b1d22),BL=LN(0x2c6f9e),GL=LN(0x2a3f5c),STL=LN(0x9aa0a4),
     mk=()=>{const P=[],K=[],I=[];let n=0;const Q=(a,b,c,d,k)=>{for(const p of[a,b,c,d]){P.push(p[0]*100,p[1]*100,p[2]*100);K.push(...k)}I.push(n,n+1,n+2,n,n+2,n+3);n+=4};
       return{Q,box:(x,y,z,w,h,d,a,k)=>{const c=Math.cos(a),s=Math.sin(a),T=(u,v,e)=>[x+u*w/2*c+e*d/2*s,y+(v+1)*h/2,z-u*w/2*s+e*d/2*c];for(const[p,q,r,t]of[[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1]],[[-1,-1,-1],[-1,-1,1],[-1,1,1],[-1,1,-1]],[[1,-1,-1],[1,-1,1],[1,1,1],[1,1,-1]],[[-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]],[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1]]])Q(T(...p),T(...q),T(...r),T(...t),k)},
         done:m=>{if(!n)return;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aC',new THREE.Float32BufferAttribute(K,3));g.setIndex(new THREE.Uint32BufferAttribute(I,1));const o=new THREE.Mesh(g,m||lmMat);o.frustumCulled=false;o.userData.cm=true;scene.add(o);return o}}},
     M=mk(),lit=mk(),litM=new THREE.ShaderMaterial({uniforms:U,side:THREE.DoubleSide,vertexShader:`attribute vec3 aC;varying vec3 vC;void main(){vC=aC;gl_Position=projectionMatrix*modelViewMatrix*vec4(position*.01,1.);}`,fragmentShader:`varying vec3 vC;void main(){gl_FragColor=vec4(vC*1.6,1.);}`}),
     sign=(w,h,f,x,y,z,a,sx,sy,em=.25)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.encoding=THREE.sRGBEncoding;t.anisotropy=8;const m=new THREE.MeshLambertMaterial({map:t,emissiveMap:t,emissive:new THREE.Color(em,em,em),side:THREE.DoubleSide});m.onBeforeCompile=q=>shRecv(q);const o=new THREE.Mesh(new THREE.PlaneGeometry(sx,sy),m);o.position.set(x,y,z);o.rotation.y=a;scene.add(o);details.push(o)},
     tx=(g,s,x,y,px,c,al='center')=>{g.fillStyle=c;g.textAlign=al;g.textBaseline='middle';g.font='700 '+px+'px "Mukta","Noto Sans Devanagari",sans-serif';g.fillText(s,x,y)};
   (C.ramp||[]).forEach((R,ri)=>{const hw=R[0],l=R.slice(1),pts=[];along(l,4,(x,z,dx,dz)=>pts.push([x,z,dx,dz]));const n=pts.length,top=.5,fl=(x,z)=>.5+hgt(x,z);
     // smooth the directions so the walls meet at the bends
     const N=pts.map((p,i)=>{let x=0,z=0;for(let k=-2;k<3;k++){const q=pts[Math.max(0,Math.min(n-1,i+k))];x+=q[2];z+=q[3]}const m=Math.hypot(x,z);return[z/m,-x/m]});
     const at=(i,o,y)=>[pts[i][0]+N[i][0]*o,y,pts[i][1]+N[i][1]*o];
     for(let i=0;i<n-1;i++){const a=fl(pts[i][0],pts[i][1]),b=fl(pts[i+1][0],pts[i+1][1]);if(top-b<.12)break;const s=i*4;
       for(const k of[-1,1]){const o=k*hw,o2=k*(hw+.45);M.Q(at(i,o,a-.4),at(i+1,o,b-.4),at(i+1,o,top+1),at(i,o,top+1),i%6<5?CN:CD);M.Q(at(i,o,top+1),at(i+1,o,top+1),at(i+1,o2,top+1),at(i,o2,top+1),W8);M.Q(at(i,o2,-.2),at(i+1,o2,-.2),at(i+1,o2,top+1),at(i,o2,top+1),W8);
         if(top-a>2)M.Q(at(i,o-k*.04,a+.9),at(i+1,o-k*.04,b+.9),at(i+1,o-k*.04,b+1.7),at(i,o-k*.04,a+1.7),BL);M.Q(at(i,o-k*.35,a),at(i+1,o-k*.35,b),at(i+1,o-k*.3,b+.75),at(i,o-k*.3,a+.75),i%2?W8:DK);
         const m=at(i,o2,0);if(i%2===0)NPs.push([m[0],m[2],.4,4.2,1.2,Math.atan2(pts[i][2],pts[i][3])])}
       if(s<14){M.Q(at(i,-hw,top-.1),at(i+1,-hw,top-.1),at(i+1,hw,top-.1),at(i,hw,top-.1),CD);for(const k of[-.5,.5])lit.Q(at(i,k*hw-.16,top-.35),at(i+1,k*hw-.16,top-.35),at(i+1,k*hw+.16,top-.35),at(i,k*hw+.16,top-.35),[1,.9,.72])}}
     // the mouth: back wall in the dark, a headwall with a stepped frame, name board over the lanes
     const f0=fl(pts[0][0],pts[0][1]);M.Q(at(0,-hw,f0),at(0,hw,f0),at(0,hw,top),at(0,-hw,top),LN(0x0b0c0e));
     const j=3,[x,z,dx,dz]=pts[j],a=Math.atan2(dx,dz),bx=(u,y,v,w,h,d,k)=>M.box(x+N[j][0]*u+dx*v,y,z+N[j][1]*u+dz*v,w,h,d,a,k);
     bx(0,top-2.1,0,hw*2+3,3.9,1.1,W8);bx(0,top+1.8,0,hw*2+3.6,.35,1.5,CN);bx(0,top-2.3,.25,hw*2,.3,1.2,BL);for(const k of[-1,1]){bx(k*(hw+1.1),f0-.5,.1,1.6,top-f0+3.2,1.7,CN);bx(k*(hw+1.1),top+2.7,.1,1.1,.5,1.2,BL)}
     lit.box(x+dx*.6,top-2.36,z+dz*.6,hw*2-.6,.08,.16,a,[.55,.85,1]);
     sign(1024,150,(g,w,h)=>{g.fillStyle='#14507e';g.fillRect(0,0,w,h);g.strokeStyle='#e9f1f5';g.lineWidth=5;g.strokeRect(9,9,w-18,h-18);tx(g,'मुंबई किनारी रस्ता',w/2,50,56,'#fff');tx(g,'MUMBAI COASTAL ROAD',w/2,108,44,'#ffe9a8')},x+dx*.58,top-.15,z+dz*.58,a,hw*1.75,hw*.27,.35);
     NPs.push([x,z,hw+1.6,.7,2.2,a]);
     // boards over the road where the ramp starts
     const e=pts[Math.min(n-1,Math.round(n*.80))],ea=Math.atan2(e[2],e[3])+(ri?Math.PI:0),gx=-e[3],gz=e[2];for(const k of[-1,1])M.box(e[0]+gx*k*(hw+.9),0,e[1]+gz*k*(hw+.9),.35,7.2,.35,ea,STL);M.box(e[0],6.6,e[1],hw*2+2.2,.35,.35,ea,STL);
     sign(768,200,(g,w,h)=>{g.fillStyle='#0d6a3c';g.fillRect(0,0,w,h);g.strokeStyle='#fff';g.lineWidth=6;g.strokeRect(8,8,w-16,h-16);tx(g,ri?'वरळी · वांद्रे':'मरीन ड्राइव्ह',w/2,66,64,'#fff');tx(g,ri?'WORLI · BANDRA  ↑':'MARINE DRIVE  ↑',w/2,142,52,'#fff')},e[0]+Math.sin(ea)*.25,6.4,e[1]+Math.cos(ea)*.25,ea,hw*1.5,hw*.39,.2)});
   // Aqua Line entrances: grey stone plinth and steps, glass sides, a white flat roof over a lit stair going down, the round sign on a post
   (C.metro||[]).forEach(([x0,z0,g0,mr,en])=>{let best=null;for(let r=0;r<26&&!best;r+=2)for(let t=0;t<12&&!best;t++){const x=x0+Math.cos(t*.5236)*r,z=z0+Math.sin(t*.5236)*r;if(!onRoad(x,z,4.2)&&!polys.some(b=>b[0]>1&&Math.abs(b[2][0]-x)<120&&Math.abs(b[2][1]-z)<120&&[[0,0],[4,0],[-4,0],[0,4],[0,-4],[3,3],[-3,-3],[3,-3],[-3,3]].some(([u,v])=>ptIn(b[2],x+u,z+v))))best=[x,z]}
     if(!best)return;const[x,z]=best;METRO.push([x,z]);let a=0,bd=1e9;for(let t=0;t<24;t++)for(let r=3;r<40;r+=2){const q=t*.2618;if(onRoad(x+Math.sin(q)*r,z+Math.cos(q)*r,0)){if(r<bd){bd=r;a=q}break}}a+=Math.PI/2;// steps face along the pavement
     const s=Math.sin(a),c=Math.cos(a),y=hgt(x,z)+.5,B=(T,u,h0,v,w,h,d,k)=>T.box(x+c*u+s*v,y+h0,z-s*u+c*v,w,h,d,a,k);
     B(M,0,0,-.6,5,.6,7.4,CD);for(let i=0;i<4;i++)B(M,0,0,3.3+i*.34,5,.6-i*.15,.34,CN);B(M,0,4.1,0,6,.55,9.4,W8);B(M,0,4.0,0,5.6,.12,9,LN(0xf3f3f0));B(M,0,.6,-4.1,5,3.5,.3,CD);
     for(const k of[-1,1]){B(M,k*2.4,.6,-.6,.1,3.4,7.2,GL);for(let i=0;i<5;i++)B(M,k*2.45,.6,-4+i*1.75,.16,3.45,.16,STL);B(M,k*2.4,0,4,.12,1.5,1.5,STL)}
     B(M,0,.61,-.9,3.9,.02,5.6,LN(0x0e1013));for(let i=0;i<4;i++)for(const u of[-1.3,0,1.3])B(lit,u,3.94,-3+i*1.7,.22,.05,.22,[1,.95,.85]);
     sign(1024,128,(g,w,h)=>{g.fillStyle='#22262d';g.fillRect(0,0,w,h);g.fillStyle='#1597bb';g.fillRect(0,0,130,h);g.fillRect(w-200,0,200,h);tx(g,g0,65,66,60,'#fff');tx(g,mr,160,42,50,'#fff','left');tx(g,en,160,94,38,'#fff','left');tx(g,'Aqua Line 3',w-100,66,32,'#fff')},x+s*4.74,y+4.38,z+c*4.74,a,5,.62,.5);
     const px=x+c*3.6+s*4.6,pz=z-s*3.6+c*4.6;M.box(px,y,pz,.14,3.6,.14,a,DK);sign(256,256,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#181c22';g.beginPath();g.arc(128,128,126,0,7);g.fill();[['#35b44a',-.5],['#ee5a36',.55],['#2a8fd0',1.57]].forEach(([k,r])=>{g.save();g.translate(128,128);g.rotate(r);g.fillStyle=k;for(const q of[-34,0,34])g.fillRect(-88,q-11,176,22);g.restore()});g.globalCompositeOperation='destination-in';g.beginPath();g.arc(128,128,126,0,7);g.fill()},px,y+4.2,pz+.0,a,1.5,1.5,.5);
     NPs.push([x-s*.6,z-c*.6,2.6,4,4.7,a]);NPgate.push([x,z,0,1],[x+s*5,z+c*5,0,1])});
   M.done();const q=lit.done(litM);if(q)q.userData.noCast=true}
